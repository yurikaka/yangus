#!/usr/bin/env python3
"""Inventory possible UTF-8 kana outside UTF-16 candidate text spans.

This is a byte-pattern inventory, not a control-code parser: a hit is not
proof of displayed text or permission to edit it. Player-input tables and
control glyphs require separate review. Input is a decoded message table.
"""
import argparse
import hashlib
import json
from pathlib import Path
import message_table


def inventory(data):
    parsed = message_table.parse(data)
    results = []
    for record in parsed['messages']:
        raw = bytes.fromhex(record['raw_hex'])
        spans = [(s['record_offset'], s['record_offset'] + 3 + 2 * s['utf16_code_units'])
                 for s in record['candidate_text']]
        for offset in range(len(raw) - 2):
            if any(offset < end and start < offset + 3 for start, end in spans):
                continue
            part = raw[offset:offset+3]
            try:
                char = part.decode('utf-8')
            except UnicodeDecodeError:
                continue
            if len(char) == 1 and '\u3040' <= char <= '\u30ff':
                results.append({'id':record['id'], 'record_offset':offset,
                                'candidate':char, 'source_hex':part.hex()})
    return {'source_sha256':hashlib.sha256(data).hexdigest(), 'matches':results,
            'warning':'Unparsed gap byte patterns; manual classification required.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('table', type=Path); p.add_argument('output', type=Path)
    a = p.parse_args()
    result = inventory(a.table.read_bytes())
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print(json.dumps({'matches':len(result['matches']), 'source_sha256':result['source_sha256']}))


if __name__ == '__main__':
    main()
