#!/usr/bin/env python3
"""Audit recognized kana in built FPK message tables, including embedded copies.

This inventory reports both UTF-16 candidate spans and UTF-8 byte patterns in
unparsed gaps. It cannot establish that a byte pattern is displayed, nor find
text in an unknown encoding or asset family. No findings are silently waived.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import audit_embedded_kana
import fpk
import message_table
import v3a


def inspect_table(data):
    parsed = message_table.parse(data)
    matches = []
    for record in parsed['messages']:
        for index, span in enumerate(record['candidate_text']):
            if any('\u3040' <= c <= '\u30ff' for c in span['text']):
                matches.append({'kind': 'utf16_candidate', 'id': record['id'],
                                'span': index, 'text': span['text']})
    matches.extend({'kind': 'utf8_gap', **hit}
                   for hit in audit_embedded_kana.inventory(data)['matches'])
    return {'records': len(parsed['messages']), 'matches': matches}


def run(archive):
    with archive.open('rb') as f:
        index = fpk.read_index(f)
        def get(n):
            entry = index['entries'][n]
            if not entry['stored_size']:
                raise ValueError(f'missing slot {n}')
            f.seek(entry['offset'])
            raw = v3a.decompress(f.read(entry['stored_size']))
            if len(raw) != entry['unpacked_size']:
                raise ValueError(f'slot {n} size mismatch')
            return raw
        tables = {str(n): get(n) for n in range(4742, 4789)}
        container = get(154)
    for part, standalone in ((20, 4767), (21, 4787), (22, 4788)):
        start, end = message_table.locate(container, part)
        embedded = container[start:end]
        left = message_table.parse(embedded)['messages']
        right = message_table.parse(tables[str(standalone)])['messages']
        if [(x['id'], x['raw_hex']) for x in left] != [(x['id'], x['raw_hex']) for x in right]:
            raise ValueError(f'embedded part {part} differs from slot {standalone}')
        tables[f'154:{part}'] = embedded
    results = {name: inspect_table(data) for name, data in tables.items()}
    with archive.open('rb') as f:
        archive_sha256 = hashlib.file_digest(f, 'sha256').hexdigest()
    return {'archive_sha256': archive_sha256,
            'standalone_slots': list(range(4742, 4789)), 'embedded_parts': [20, 21, 22],
            'embedded_records_match_standalone': True,
            'counts': dict(collections.Counter(m['kind'] for r in results.values() for m in r['matches'])),
            'tables': results,
            'limitations': 'Recognized tables and patterns only. Hits need contextual review; other formats and encodings are not covered.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    result = run(a.archive)
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps({'archive_sha256': result['archive_sha256'], 'counts': result['counts'],
                      'embedded_records_match_standalone': result['embedded_records_match_standalone']}))


if __name__ == '__main__':
    main()
