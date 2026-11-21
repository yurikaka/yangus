#!/usr/bin/env python3
"""Patch one embedded subtitle script inside a MOV*JP.BIN file in an ISO.

The script region is located through the ISO9660 directory (no hardcoded ISO
offset), verified against the recorded original SHA-256, then rewritten in
place with the translated entries. The new script must fit the original
region; leftover bytes are zeroed, matching the approach observed in the
Korean reference patch. Frame timings are never changed.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iso9660

SCRIPTS = {
    'mov00_prologue': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x15BA000,
        'length': 0x41F,
        'original_sha256': 'da5321afd6181d422017ad4af1c9a8d3e6ad868f2134f3c0c389e7a7cc770891',
    },
}


def render(entries):
    # Entries are "start\tduration\ttext\r\n"; the final entry ends without
    # the CRLF (both the original and the Korean patch terminate with zeros).
    lines = []
    for e in entries:
        lines.append(f"{e['start_frame']}\t{e['duration']}\t{e['translation']}")
    return "\r\n".join(lines).encode('utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('iso', help='ISO to patch in place (read-write)')
    ap.add_argument('script', choices=sorted(SCRIPTS))
    ap.add_argument('draft', type=Path)
    args = ap.parse_args()
    spec = SCRIPTS[args.script]
    draft = json.loads(args.draft.read_text(encoding='utf-8'))
    if not draft:
        raise ValueError('empty draft')
    for e in draft:
        if set(e) != {'start_frame', 'duration', 'source', 'translation'}:
            raise ValueError('invalid draft entry keys')
        if not e['translation'].strip():
            raise ValueError('empty translation')
    new = render(draft)
    if len(new) > spec['length']:
        raise ValueError(f"translated script too long: {len(new)} > {spec['length']}")

    with open(args.iso, 'r+b') as f:
        info = iso9660.scan(f)
        match = [x for x in info['entries'] if x['path'] == spec['file']]
        if len(match) != 1:
            raise ValueError('movie file not found: ' + spec['file'])
        base = match[0]['byte_offset']
        f.seek(base + spec['rel_offset'])
        region = f.read(spec['length'])
        digest = hashlib.sha256(region).hexdigest()
        if digest != spec['original_sha256']:
            raise ValueError(f"original script region hash mismatch: {digest}")
        f.seek(base + spec['rel_offset'])
        f.write(new)
        f.write(b'\x00' * (spec['length'] - len(new)))
    print(json.dumps({
        'iso': args.iso,
        'script': args.script,
        'entries': len(draft),
        'script_bytes': len(new),
        'region_bytes': spec['length'],
        'padded': spec['length'] - len(new),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
