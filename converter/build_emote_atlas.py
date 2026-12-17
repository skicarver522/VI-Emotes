"""Pack wheel icons into a bounded number of textures (requires Pillow)."""
import argparse, json, math, pathlib, re
from PIL import Image

def build_atlases(media, ids, output, *, tile=128, columns=16, rows=16, padding=2):
    media, output = pathlib.Path(media), pathlib.Path(output)
    if len(ids) != len(set(ids)) or any(not re.fullmatch(r'[A-Za-z0-9_]+', eid) for eid in ids):
        raise ValueError('Icon IDs must be unique safe names')
    if min(tile, columns, rows) < 1 or padding < 1 or max(columns, rows) * (tile + padding * 2) > 4096:
        raise ValueError('Invalid atlas dimensions')
    output.mkdir(parents=True, exist_ok=True)
    stride, capacity = tile + padding * 2, columns * rows
    result = {'tile': tile, 'icons': {}, 'files': []}
    for start in range(0, len(ids), capacity):
        group = ids[start:start + capacity]
        width, height = columns * stride, math.ceil(len(group) / columns) * stride
        atlas = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        name = f'emote_icons_{start // capacity + 1}.png'
        for index, eid in enumerate(group):
            with Image.open(media / eid / 'icon.png') as image:
                icon = image.convert('RGBA')
            if not icon.getchannel('A').getbbox():
                raise ValueError(f'Empty icon: {eid}')
            icon.thumbnail((tile, tile), Image.Resampling.LANCZOS)
            x, y = (index % columns) * stride + padding, (index // columns) * stride + padding
            # Copy RGBA directly: using alpha as a paste mask would square the alpha.
            atlas.paste(icon, (x + (tile - icon.width) // 2, y + (tile - icon.height) // 2))
            result['icons'][eid] = {'file': name, 'x': x, 'y': y, 'width': width, 'height': height}
        atlas.save(output / name, optimize=True)
        result['files'].append(name)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--media', type=pathlib.Path, required=True)
    parser.add_argument('--catalog', type=pathlib.Path, required=True)
    parser.add_argument('--output', type=pathlib.Path, required=True)
    parser.add_argument('--module', type=pathlib.Path, required=True)
    args = parser.parse_args()
    from fortnite_archive_to_vian import read_catalog
    ids = re.findall(r'\bid = "([^"]+)"', read_catalog(args.catalog))
    result = build_atlases(args.media, ids, args.output)
    lines = ['-- Generated icon regions; coordinates are in pixels.', 'return {', f'    tile = {result["tile"]},', '    icons = {']
    for eid, entry in result['icons'].items():
        path = 'vi_emotes/ui/' + entry['file']
        lines.append(f'        ["{eid}"] = {{ "{path}", {entry["x"]}, {entry["y"]}, {entry["width"]}, {entry["height"]} }},')
    lines.extend(['    },', '}', ''])
    args.module.parent.mkdir(parents=True, exist_ok=True)
    args.module.write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'icons': len(ids), 'textures': len(result['files'])}))

if __name__ == '__main__':
    main()
