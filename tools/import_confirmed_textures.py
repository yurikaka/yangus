#!/usr/bin/env python3
"""Convert an edited PNG ZIP and its export index into structured build inputs."""
import argparse
import json
import zipfile
from pathlib import Path
import prepare_confirmed_images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('index', type=Path, help='JSON index describing the ZIP PNGs and their stable IDs')
    args = parser.parse_args()
    root = prepare_confirmed_images.INPUTS
    manifest_path = root / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    existing = {e['id']: e for e in manifest['entries']}
    incoming = json.loads(args.index.read_text(encoding='utf-8'))['entries']
    if len({e['id'] for e in incoming}) != len(incoming) or len({e['filename'] for e in incoming}) != len(incoming):
        raise ValueError('Duplicate IDs or filenames in import index')
    with zipfile.ZipFile(args.archive) as archive:
        names = [i.filename for i in archive.infolist() if i.filename.endswith('.png')]
        if len(names) != len(set(names)) or set(names) != {e['filename'] for e in incoming}:
            raise ValueError('ZIP PNGs must match the index exactly')
        updates = []
        for entry in incoming:
            ident = entry['id']
            if ident not in existing:
                raise ValueError(f'Unknown texture ID: {ident}; add its game coordinates to the manifest first')
            old = existing[ident]
            asset = (root / old['asset']).resolve()
            if not asset.is_relative_to((root / 'images').resolve()):
                raise ValueError(f'Invalid asset path for {ident}')
            content = archive.read(entry['filename'])
            if not content.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError(f'Not a PNG: {entry["filename"]}')
            merged = dict(old)
            merged.update({k: v for k, v in entry.items() if k not in ('asset', 'asset_sha256', 'index_asset', 'index_sha256')})
            for key in ('index_asset', 'index_sha256', 'source_png_sha256', 'original_texture_sha256', 'palette_sha256', 'bits'):
                merged.pop(key, None)
            updates.append((old, merged, asset, content))
    for old, merged, asset, content in updates:
        asset.write_bytes(content)
        old.clear()
        old.update(merged)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Imported {len(updates)} textures into {root}')


if __name__ == '__main__':
    main()
