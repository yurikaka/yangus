"""Package the versioned texture inputs for the existing image encoder."""
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / 'assets/confirmed_textures'


def prepare(directory, inputs=INPUTS):
    inputs = Path(inputs).resolve()
    data = json.loads((inputs / 'manifest.json').read_text(encoding='utf-8'))
    entries = data['entries']
    ids, names, paths = set(), set(), set()
    files = {}
    for entry in entries:
        ident, name, asset = entry['id'], entry['filename'], entry['asset']
        path = (inputs / asset).resolve()
        if not path.is_relative_to(inputs / 'images') or not path.is_file():
            raise ValueError(f'Invalid or missing texture asset: {asset}')
        if ident in ids or name in names or path in paths:
            raise ValueError(f'Duplicate texture ID, filename, or asset: {ident}')
        if Path(name).name != name or not name.endswith('.png'):
            raise ValueError(f'Invalid texture filename: {name}')
        ids.add(ident); names.add(name); paths.add(path)
        files[name] = path.read_bytes()
    images = directory / 'confirmed-images.zip'
    manifest = directory / 'confirmed-images.json'
    with zipfile.ZipFile(images, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            archive.writestr(zipfile.ZipInfo(name), files[name], compress_type=zipfile.ZIP_DEFLATED)
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return images, manifest
