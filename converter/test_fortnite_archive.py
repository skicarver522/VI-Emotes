"""Offline geometric checks for the archive importer (no game or Blender required)."""
import json,struct,unittest,tempfile,pathlib,re,types
import numpy as np
from fortnite_archive_to_vian import GLB,norm,read_catalog,write_catalog,anatomical_frame,qm,qr,expand_spine,clean_name,TRAVERSAL_NAMES,convert,joaat

class ImportTests(unittest.TestCase):
    def test_finger_knuckles_and_tips_follow_their_own_source_joints(self):
        # Animate the distal joint alone: it must not bend a middle joint or
        # the metacarpal. Exercise both complete and older three-joint rigs.
        for with_palm_bones in (True,False):
            for side in ('l','r'):
                nodes=[{'name':'pelvis','children':[1,2,3,4,5]},
                       {'name':'head','translation':[0,1,0]},
                       {'name':'upperarm_l','translation':[-.2,.5,0]},
                       {'name':'upperarm_r','translation':[.2,.5,0]},
                       {'name':'foot_l','translation':[-.1,-1,0]},
                       {'name':'foot_r','translation':[.1,-1,0]}]
                hand=len(nodes);nodes.append({'name':f'hand_{side}','translation':[.4,0,0],'children':[]})
                nodes[2 if side=='l' else 3]['children']=[hand]
                for finger in ('thumb','index','middle','ring','pinky'):
                    chain=[] if finger=='thumb' or not with_palm_bones else [f'{finger}_metacarpal_{side}']
                    chain += [f'{finger}_{j:02d}_{side}' for j in range(1,4)]
                    p=hand
                    for name in chain:
                        index=len(nodes);nodes[p].setdefault('children',[]).append(index)
                        nodes.append({'name':name,'translation':[.03,0,0]});p=index
                tip=next(i for i,n in enumerate(nodes)if n['name']==f'index_03_{side}')
                raw=struct.pack('<2f8f',0,1,0,0,0,1,0,0,np.sin(.3),np.cos(.3))
                doc={'nodes':nodes,'bufferViews':[{'byteOffset':0},{'byteOffset':8}],
                     'accessors':[{'bufferView':0,'componentType':5126,'type':'SCALAR','count':2},
                                  {'bufferView':1,'componentType':5126,'type':'VEC4','count':2}],
                     'animations':[{'samplers':[{'input':0,'output':1}],
                                    'channels':[{'sampler':0,'target':{'node':tip,'path':'rotation'}}]}]}
                js=json.dumps(doc).encode();js+=b' '*((-len(js))%4)
                glb=GLB(struct.pack('<4sII',b'glTF',2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
                with tempfile.TemporaryDirectory()as directory:
                    path=pathlib.Path(directory)/'fingers.vian'
                    convert(glb,{'sections':[{'Time':0,'Length':1,'Loop':False}]},path)
                    b=path.read_bytes();bones=struct.unpack_from('<I',b,16)[0]
                    entries=[struct.unpack_from('<IIiiI3f',b,68+i*32)for i in range(bones)]
                    bytag={e[0]:i for i,e in enumerate(entries)}
                    q=np.frombuffer(b,dtype='<f4',offset=68+bones*32).reshape(-1,3+4*bones)[:,3:].reshape(-1,bones,4)
                    for finger in range(1,5):
                        previous=bytag[joaat(f'SKEL_{side.upper()}_Hand')]
                        for joint in range(0 if with_palm_bones else 1,4):
                            e=bytag[joaat(f'SKEL_{side.upper()}_Finger{finger}{joint}')]
                            self.assertEqual(entries[e][2],previous);previous=e
                            delta=2*np.arccos(np.clip(abs(np.dot(q[0,e],q[-1,e])),0,1))
                            self.assertAlmostEqual(delta,.58 if finger==1 and joint==3 else 0,delta=1e-3)
    def test_neutral_pelvis_uses_rotation_delta_not_a_spine_landmark_frame(self):
        # A neutral source pelvis must remain neutral even when the destination's
        # first vertebra is only millimetres away and mostly horizontally offset.
        nodes=[{'name':'root','children':[1]},
               {'name':'pelvis','translation':[0,1,0],'children':[2,7,8]},
               {'name':'spine_01','translation':[0,.1,0],'children':[3]},
               {'name':'spine_02','translation':[0,.2,0],'children':[4,5,6]},
               {'name':'head','translation':[0,.3,0]},
               {'name':'upperarm_l','translation':[-.2,.1,0]},
               {'name':'upperarm_r','translation':[.2,.1,0]},
               {'name':'foot_l','translation':[-.1,-1,0]},
               {'name':'foot_r','translation':[.1,-1,0]}]
        data=struct.pack('<2f',0,1)
        doc={'nodes':nodes,'bufferViews':[{'byteOffset':0}],
             'accessors':[{'bufferView':0,'componentType':5126,'type':'SCALAR','count':2}],
             'animations':[{'samplers':[{'input':0}], 'channels':[]}]}
        js=json.dumps(doc).encode();js+=b' '*((-len(js))%4)
        glb=GLB(struct.pack('<4sII',b'glTF',2,28+len(js)+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
        with tempfile.TemporaryDirectory()as directory:
            path=pathlib.Path(directory)/'neutral.vian'
            convert(glb,{'sections':[{'Time':0,'Length':1,'Loop':True}]},path)
            b=path.read_bytes();bones=struct.unpack_from('<I',b,16)[0]
            entries=[struct.unpack_from('<IIiiI3f',b,68+i*32)for i in range(bones)]
            index=next(i for i,e in enumerate(entries)if e[0]==joaat('SKEL_Pelvis'))
            self.assertTrue(entries[index][4]&8,'pelvis must bypass the short spine-landmark calibration')
            values=np.frombuffer(b,dtype='<f4',offset=68+bones*32).reshape(-1,3+4*bones)
            np.testing.assert_allclose(values[:,3+index*4:7+index*4],np.tile([0,0,0,1],(len(values),1)),atol=1e-6)
    def fixture(self):
        raw=struct.pack('<2f6f8f',0,1,1,0,0,3,0,0,0,0,0,1,0,0,1,0)
        d={'asset':{'version':'2.0'},'nodes':[{'children':[1],'scale':[2,1,1]},{'translation':[1,0,0]}],
           'bufferViews':[{'byteOffset':0},{'byteOffset':8},{'byteOffset':32}],
           'accessors':[{'bufferView':0,'componentType':5126,'type':'SCALAR','count':2},{'bufferView':1,'componentType':5126,'type':'VEC3','count':2},{'bufferView':2,'componentType':5126,'type':'VEC4','count':2}],
           'animations':[{'samplers':[{'input':0,'output':1},{'input':0,'output':2}],
                          'channels':[{'sampler':0,'target':{'node':1,'path':'translation'}},{'sampler':1,'target':{'node':0,'path':'rotation'}}]}]}
        js=json.dumps(d).encode();js+=b' '*((-len(js))%4)
        return GLB(struct.pack('<4sII',b'glTF',2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
    def test_scaled_parent_rotation_and_coordinate_basis(self):
        world=self.fixture().world(np.array([.5]))
        np.testing.assert_allclose(world[1][0][0],[0,0,4],atol=1e-6)
    def test_bind_pose_is_not_first_animation_frame(self):
        world=self.fixture().world(np.array([.5]),False)
        np.testing.assert_allclose(world[1][0][0],[2,0,0],atol=1e-6)
    def test_relevant_bones_keep_animated_ancestor_transforms(self):
        glb=self.fixture();all_bones=glb.world(np.array([.1,.5,.9]))
        selected=glb.world(np.array([.1,.5,.9]),relevant={1})
        np.testing.assert_allclose(selected[1][0],all_bones[1][0])
        np.testing.assert_allclose(selected[1][1],all_bones[1][1])
    def test_dedup_unicode_and_punctuation(self):
        self.assertEqual(norm('  Blinding Lights! '),norm('BLINDING-LIGHTS'))
        self.assertEqual(norm('cliché'),norm('Cliche'))
        self.assertEqual(norm('Miku Miku ni Shite Ageruâ™ª'),norm('Miku Miku ni Shite Ageru'))
        self.assertEqual(clean_name('Peléâ€™s Air Punch'),'Pelé’s Air Punch')
    def test_traversal_list_keeps_stationary_emotes_stationary(self):
        self.assertIn(norm("Lil' Warthog"),TRAVERSAL_NAMES)
        self.assertIn(norm('Get Griddy'),TRAVERSAL_NAMES)
        self.assertNotIn(norm('Baller'),TRAVERSAL_NAMES)
    def test_split_catalog_preserves_order_and_dedup_metadata(self):
        rows=[f'    {{ id = "emote_{i}", label = "Dance {i}", source_hash = "{i:064x}", source_ids = {{"alias{i}"}} }},'for i in range(50)]
        text='return {\n'+'\n'.join(rows)+'\n}\n'
        with tempfile.TemporaryDirectory()as directory:
            path=pathlib.Path(directory)/'vi_emotes_rdr.luau'
            write_catalog(path,text,limit=1500)
            self.assertEqual(read_catalog(path),text)
            self.assertGreater(len(list(path.parent.glob('vi_emotes_rdr_part*.luau'))),1)
            for part in path.parent.glob('*.luau'):self.assertLessEqual(part.stat().st_size,1500)
            self.assertEqual(len(re.findall(r'\bsource_hash\s*=',read_catalog(path))),50)
    def test_small_catalog_stays_single_module(self):
        text='return {\n    { id = "one", label = "One" },\n}\n'
        with tempfile.TemporaryDirectory()as directory:
            path=pathlib.Path(directory)/'vi_emotes_rdr.luau'
            write_catalog(path,text)
            self.assertEqual(read_catalog(path),text)
            self.assertEqual(len(list(path.parent.glob('*.luau'))),1)
    def test_anatomical_reference_removes_arbitrary_source_roll(self):
        direction=np.array([-.6,0.,-.8]);forward=np.array([0.,1.,0.]);up=np.array([0.,0.,1.])
        reference=anatomical_frame(direction,forward,up)
        delta=np.array([0.,0.,np.sin(.2),np.cos(.2)])
        for roll in [0.,.7,2.3]:
            bind=qm(reference,np.array([np.sin(roll/2),0.,0.,np.cos(roll/2)]))
            inverse=bind.copy();inverse[:3]*=-1
            result=qm(qm(delta,bind),qm(inverse,reference))
            np.testing.assert_allclose(result,qm(delta,reference),atol=1e-10)
            np.testing.assert_allclose(qr(result,np.array([1.,0.,0.])),qr(delta,direction),atol=1e-10)
    def test_spine_spans_all_target_vertebrae_and_keeps_source_endpoints(self):
        glb=types.SimpleNamespace(names={'pelvis':0,**{f'spine_{i:02d}':i for i in range(1,6)}},nodes=[{}]*6)
        poses={i:(np.array([[0.,0.,1+i*.1]]),np.array([[0.,np.sin(i*.05),0.,np.cos(i*.05)]]))for i in range(6)}
        world=dict(poses);bind=dict(poses)
        mapped=expand_spine(glb,[('SKEL_Pelvis',0),('SKEL_Spine0',1)],world,bind)
        tags=dict(mapped)
        self.assertIn('SKEL_Spine_Root',tags)
        self.assertEqual(len([tag for tag in tags if re.fullmatch(r'SKEL_Spine\d',tag)]),7)
        np.testing.assert_allclose(world[tags['SKEL_Spine0']][0],poses[1][0])
        np.testing.assert_allclose(world[tags['SKEL_Spine6']][0],poses[5][0])
        self.assertTrue(all(np.isfinite(world[tags[f'SKEL_Spine{i}']][1]).all()for i in range(7)))

if __name__=='__main__':unittest.main()
