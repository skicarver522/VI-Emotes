import pathlib, tempfile, unittest
from PIL import Image
from build_emote_atlas import build_atlases

class AtlasTests(unittest.TestCase):
    def test_original_and_imported_icons_survive_packing_and_page_boundaries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            ids = ['floss', 'bestmates', 'fn_t_pose', 'fn_conga', 'birdbrain']
            colors = [(255, 255, 255, 255), (255, 0, 255, 128), (255, 0, 0, 255),
                      (0, 255, 0, 255), (0, 0, 255, 255)]
            for eid, color in zip(ids, colors):
                folder = root / 'media' / eid
                folder.mkdir(parents=True)
                Image.new('RGBA', (32, 32), color).save(folder / 'icon.png')
            result = build_atlases(root / 'media', ids, root / 'output', tile=16, columns=2, rows=2)
            self.assertEqual(set(result['icons']), set(ids))
            self.assertEqual(len(result['files']), 2)
            for eid, color in zip(ids, colors):
                entry = result['icons'][eid]
                with Image.open(root / 'output' / entry['file']) as atlas:
                    self.assertEqual(atlas.size, (entry['width'], entry['height']))
                    self.assertEqual(atlas.getpixel((entry['x'] + 8, entry['y'] + 8)), color)
                    self.assertEqual(atlas.getpixel((entry['x'] - 1, entry['y'] - 1)), (0, 0, 0, 0))
                    self.assertLessEqual(entry['x'] + result['tile'], atlas.width)
                    self.assertLessEqual(entry['y'] + result['tile'], atlas.height)

if __name__ == '__main__':
    unittest.main()
