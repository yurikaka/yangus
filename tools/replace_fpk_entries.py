#!/usr/bin/env python3
"""Replace several FPK entries in one copy, verifying every non-target entry."""
import hashlib
import os
import shutil
import struct
from pathlib import Path
import fpk
import v3a


def digest_region(fh, offset, length):
    fh.seek(offset)
    h = hashlib.sha256()
    while length:
        part = fh.read(min(length, 4 * 1024 * 1024))
        if not part:
            raise ValueError('short archive')
        h.update(part)
        length -= len(part)
    return h.digest()


def replace_many(source, replacements, output):
    """replacements maps entry ID to (packed bytes, expected decoded bytes)."""
    source, output = Path(source), Path(output)
    if output.exists() or source.resolve() == output.resolve() or not replacements:
        raise ValueError('output must be new and replacements nonempty')
    with source.open('rb') as src:
        inv = fpk.read_index(src)
        for n, (packed, decoded) in replacements.items():
            if type(n) is not int or not 0 <= n < inv['entry_count']:
                raise ValueError('invalid entry ID')
            entry = inv['entries'][n]
            if not entry['stored_size'] or v3a.decompress(packed) != decoded:
                raise ValueError(f'invalid replacement for slot {n}')
            following = [x['relative_offset'] for x in inv['entries']
                         if x['stored_size'] and x['relative_offset'] > entry['relative_offset']]
            limit = min(following) if following else inv['size'] - inv['data_offset']
            if len(packed) > limit - entry['relative_offset']:
                raise ValueError(f'replacement exceeds allocation for slot {n}')
        other = {e['id']: digest_region(src, e['offset'], e['stored_size'])
                 for e in inv['entries'] if e['stored_size'] and e['id'] not in replacements}
        src.seek(0)
        with output.open('xb') as dst:
            shutil.copyfileobj(src, dst, 4 * 1024 * 1024)
            for n, (packed, decoded) in replacements.items():
                entry = inv['entries'][n]
                dst.seek(entry['offset']); dst.write(packed)
                dst.seek(inv['table_offset'] + n * 16 + 8)
                dst.write(struct.pack('<II', len(packed), len(decoded)))
    with output.open('rb') as fh:
        rebuilt = fpk.read_index(fh)
        for entry in rebuilt['entries']:
            n = entry['id']
            if n not in replacements:
                if entry != inv['entries'][n]:
                    raise ValueError(f'unrelated index changed: {n}')
                if n in other and digest_region(fh, entry['offset'], entry['stored_size']) != other[n]:
                    raise ValueError(f'unrelated data changed: {n}')
            else:
                packed, expected = replacements[n]
                fh.seek(entry['offset']); actual = fh.read(entry['stored_size'])
                if actual != packed or v3a.decompress(actual) != expected:
                    raise ValueError(f'archive readback failed: {n}')
        fh.seek(0)
        digest = hashlib.file_digest(fh, 'sha256').hexdigest()
    return {'entries': len(replacements), 'other_nonempty_entries_verified': len(other), 'output_sha256': digest}
