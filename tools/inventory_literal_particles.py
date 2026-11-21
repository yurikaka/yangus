#!/usr/bin/env python3
"""Locate selected UTF-8 byte sequences outside FF FF candidate spans.

This is a byte-pattern inventory, not a control-code parser. Occurrences can be
coincidental and trailing gaps are included; no bytes are interpreted as safe
to change. Input is a decompressed standalone message table.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import message_table

PARTICLES = ('は', 'が', 'を', 'に', 'の', 'と', 'へ', 'も')


def inventory(data, group):
    parsed = message_table.parse(data)
    counts = collections.Counter()
    matches = []
    for record in parsed['messages']:
        if record['group'] != group:
            continue
        raw = bytes.fromhex(record['raw_hex'])
        cursor = 0
        gaps = []
        for span in record['candidate_text']:
            start = span['record_offset']
            gaps.append((cursor, raw[cursor:start]))
            cursor = start + 3 + 2 * span['utf16_code_units']
        gaps.append((cursor, raw[cursor:]))
        for start, gap in gaps:
            for particle in PARTICLES:
                needle = particle.encode('utf-8')
                offset = 0
                while True:
                    at = gap.find(needle, offset)
                    if at < 0:
                        break
                    counts[particle] += 1
                    matches.append({'id': record['id'], 'record_offset': start + at,
                                    'bytes': needle.hex(), 'candidate': particle})
                    offset = at + len(needle)
    return {'source_sha256': hashlib.sha256(data).hexdigest(), 'group': group,
            'counts': dict(counts), 'matches': matches,
            'warning': 'Byte-pattern candidates only; not proof of text, token boundaries, or safe replacement.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('table', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--group', type=lambda s: int(s, 0), default=0x81)
    args = parser.parse_args()
    result = inventory(args.table.read_bytes(), args.group)
    with args.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps({'source_sha256': result['source_sha256'],
                      'counts': result['counts'], 'matches': len(result['matches'])},
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
