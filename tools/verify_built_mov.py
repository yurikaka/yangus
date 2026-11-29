#!/usr/bin/env python3
"""Verify movie subtitle regions and all other movie bytes against a source ISO."""
import argparse
import hashlib
import json
from pathlib import Path

import iso9660
import patch_mov_subtitles


def read_exact(f, offset, length):
    f.seek(offset)
    data = f.read(length)
    if len(data) != length:
        raise ValueError('short ISO read')
    return data


def equal_region(a, apos, b, bpos, length):
    a.seek(apos); b.seek(bpos)
    while length:
        size = min(length, 4 * 1024 * 1024)
        x = a.read(size); y = b.read(size)
        if len(x) != size or len(y) != size or x != y:
            return False
        length -= size
    return True


def digest(f):
    f.seek(0)
    return hashlib.file_digest(f, 'sha256').hexdigest()


def verify(source, target, manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if set(manifest) != set(patch_mov_subtitles.SCRIPTS):
        raise ValueError('manifest and registered scripts differ')
    grouped = {}
    for name, spec in patch_mov_subtitles.SCRIPTS.items():
        grouped.setdefault(spec['file'], []).append((name, spec))
    result = {}
    with source.open('rb') as old, target.open('rb') as new:
        old_index = {e['path']: e for e in iso9660.scan(old)['entries']}
        new_index = {e['path']: e for e in iso9660.scan(new)['entries']}
        for file_name, specs in sorted(grouped.items()):
            original, built = old_index[file_name], new_index[file_name]
            if original['size'] != built['size']:
                raise ValueError(f'movie size changed: {file_name}')
            cursor = 0; total = 0
            for name, spec in sorted(specs, key=lambda pair: pair[1]['rel_offset']):
                start, length = spec['rel_offset'], spec['length']
                if start < cursor or start + length > original['size']:
                    raise ValueError(f'overlapping or invalid region: {name}')
                if not equal_region(old, original['byte_offset'] + cursor,
                                    new, built['byte_offset'] + cursor, start - cursor):
                    raise ValueError(f'non-subtitle movie bytes differ before {name}')
                before = read_exact(old, original['byte_offset'] + start, length)
                if hashlib.sha256(before).hexdigest() != spec['original_sha256']:
                    raise ValueError(f'original script hash mismatch: {name}')
                edits = json.loads((manifest_path.parent / manifest[name]).resolve().read_text(encoding='utf-8'))
                payload = patch_mov_subtitles.render(edits)
                if len(payload) > length:
                    raise ValueError(f'script too long: {name}')
                actual = read_exact(new, built['byte_offset'] + start, length)
                if actual != payload + bytes(length - len(payload)):
                    raise ValueError(f'built subtitle differs from draft: {name}')
                cursor = start + length; total += len(edits)
            if not equal_region(old, original['byte_offset'] + cursor,
                                new, built['byte_offset'] + cursor, original['size'] - cursor):
                raise ValueError(f'non-subtitle movie bytes differ after last script: {file_name}')
            result[file_name] = {'scripts': len(specs), 'entries': total,
                                 'movie_bytes': original['size'], 'other_bytes_match': True}
        return {'source_iso_sha256': digest(old), 'target_iso_sha256': digest(new),
                'files': result,
                'limitations': 'Verifies registered byte regions, not subtitle display, sync, audio playback, or unregistered text formats.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path); p.add_argument('target', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--manifest', type=Path, default=Path('translation/mov_scripts/manifest.json'))
    a = p.parse_args()
    result = verify(a.source, a.target, a.manifest)
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
