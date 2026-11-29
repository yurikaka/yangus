"""Validate and enumerate the structured texture build inputs."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / 'assets/confirmed_textures'


def load(inputs=INPUTS):
    inputs = Path(inputs).resolve()
    data = json.loads((inputs / 'manifest.json').read_text(encoding='utf-8'))
    ids, names, paths = set(), set(), set()
    files = []
    for entry in data['entries']:
        if not all(key in entry for key in ('index_asset', 'index_sha256', 'bits', 'box_inclusive', 'palette_sha256', 'original_texture_sha256')):
            raise ValueError(f"Texture requires palette adaptation: {entry.get('id', '?')}")
        ident, name, asset = entry['id'], entry['filename'], entry['index_asset']
        path = (inputs / asset).resolve()
        if not path.is_relative_to(inputs / 'indices') or not path.is_file():
            raise ValueError(f'Invalid or missing texture asset: {asset}')
        if ident in ids or name in names or path in paths:
            raise ValueError(f'Duplicate texture ID, filename, or asset: {ident}')
        if Path(name).name != name or not name.endswith('.png'):
            raise ValueError(f'Invalid texture filename: {name}')
        ids.add(ident); names.add(name); paths.add(path)
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != entry['index_sha256']:
            raise ValueError(f'Texture index checksum mismatch: {ident}')
        x0, y0, x1, y1 = entry['box_inclusive']
        if len(content) != (x1-x0+1)*(y1-y0+1) or entry['bits'] not in (4, 8) or (entry['bits'] == 4 and any(v > 15 for v in content)):
            raise ValueError(f'Invalid texture index data: {ident}')
        files.append((entry, path))
    return data, files


def digest(files):
    """Hash each named asset unambiguously in stable order."""
    result = hashlib.sha256()
    for entry, path in sorted(files, key=lambda item: item[0]['filename']):
        name = entry['filename'].encode('utf-8')
        content = path.read_bytes()
        result.update(len(name).to_bytes(8, 'big')); result.update(name)
        result.update(len(content).to_bytes(8, 'big')); result.update(content)
    return result.hexdigest()
