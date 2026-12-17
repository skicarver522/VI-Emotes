"""Validate an imported overlay before packaging it (stdlib + numpy)."""
import argparse,json,pathlib,re,struct,wave
import numpy as np
from fortnite_archive_to_vian import norm,read_catalog

def validate(output):
    output=pathlib.Path(output);report=json.loads((output/'import-report.json').read_text(encoding='utf-8'))
    text=read_catalog(output/'scripts/lib/vi_emotes_rdr.luau')
    ids=re.findall(r'\bid\s*=\s*"([^"]+)"',text)
    assert len(ids)==len(set(ids)), 'Duplicate catalog ID'
    labels=[json.loads('"'+x+'"')for x in re.findall(r'\blabel\s*=\s*"((?:\\.|[^"\\])*)"',text)]
    assert len(labels)==len({norm(s)for s in labels}), 'Duplicate normalized label'
    fingerprints=[r['fingerprint']for r in report['added']]
    assert len(fingerprints)==len(set(fingerprints)), 'Duplicate animation fingerprint'
    waves=0
    for r in report['added']:
        p=output/'scripts/vi_emotes/poses'/f"{r['id']}.vian";b=p.read_bytes()
        assert b[:4]==b'VIAN';version,fps,frames,bones,loops,start,flags=struct.unpack_from('<IfIIIII',b,4)
        assert version==3 and fps==30 and frames==r['frames'] and 0<=start<frames and 0<bones<256 and flags in (3,7)
        offset=68+bones*32;stride=3+bones*4
        assert len(b)==offset+frames*stride*4
        a=np.frombuffer(b,dtype='<f4',offset=offset).reshape(frames,stride)
        assert np.isfinite(a).all()
        norms=np.linalg.norm(a[:,3:].reshape(frames,bones,4),axis=-1)
        assert np.max(abs(norms-1))<1e-4
        for i in range(bones):
            tag,alt,parent,child,mode,x,y,z=struct.unpack_from('<IIiiI3f',b,68+i*32)
            assert -1<=parent<bones and -1<=child<bones and (mode&3)==3 and (x,y,z)==(1,0,0)
        folder=output/'scripts/vi_emotes/rdr'/r['id']
        assert (folder/'loop.wav').is_file()
        for p in folder.glob('*.wav'):
            assert p.stat().st_size<128*1024*1024
            with wave.open(str(p),'rb')as w:
                assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==24000 and w.getnframes()>0
                assert len(w.readframes(w.getnframes()))==w.getnframes()*2
            waves+=1
    result={'catalog':len(ids),'added':len(report['added']),'skipped':len(report['skipped']),'failed':len(report['failed']),'wav_files':waves,'duplicate_ids':0,'duplicate_labels':0,'duplicate_animations':0}
    (output/'validation.json').write_text(json.dumps(result,indent=2));print(result)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output');validate(p.parse_args().output)
