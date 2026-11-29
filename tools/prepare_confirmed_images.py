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
        ident, name, asset = entry['id'], entry['filename'], entry['asset']
        path = (inputs / asset).resolve()
        if not path.is_relative_to(inputs / 'images') or not path.is_file():
            raise ValueError(f'Invalid or missing texture asset: {asset}')
        if ident in ids or name in names or path in paths:
            raise ValueError(f'Duplicate texture ID, filename, or asset: {ident}')
        if Path(name).name != name or not name.endswith('.png'):
            raise ValueError(f'Invalid texture filename: {name}')
        ids.add(ident); names.add(name); paths.add(path)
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
