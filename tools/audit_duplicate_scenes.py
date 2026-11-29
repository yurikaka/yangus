#!/usr/bin/env python3
"""List differing translations of byte-identical source records for review.

Different translations can be valid in context. This inventory makes no
changes and deliberately does not treat every difference as an error.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import fpk
import message_table
import v3a


def read_tables(path):
    with path.open('rb') as f:
        inv = fpk.read_index(f)
        tables = {}
        for n in range(4742, 4789):
            e = inv['entries'][n]
            if not e['stored_size']:
                raise ValueError(f'empty message slot {n}')
            f.seek(e['offset'])
            tables[n] = message_table.parse(v3a.decompress(f.read(e['stored_size'])))['messages']
        f.seek(0)
        return tables, hashlib.file_digest(f, 'sha256').hexdigest()


def audit(source, built):
    old, source_hash = read_tables(source)
    new, built_hash = read_tables(built)
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    texts = {}
    for n in old:
        a, b = old[n], new[n]
        if [x['id'] for x in a] != [x['id'] for x in b]:
            raise ValueError(f'record ids differ in slot {n}')
        for original, result in zip(a, b):
            texts_in = [s['text'] for s in original['candidate_text']]
            if sum(map(len, texts_in)) < 15 or not any('\u3040' <= c <= '\u30ff' for t in texts_in for c in t):
                continue
            key = original['raw_hex']
            texts[key] = texts_in
            groups[key][result['raw_hex']].append({'slot': n, 'id': original['id'],
                                                    'translated_spans': [s['text'] for s in result['candidate_text']]})
    found = []
    for key, variants in groups.items():
        if len(variants) < 2:
            continue
        found.append({'source_record_sha256': hashlib.sha256(bytes.fromhex(key)).hexdigest(),
                      'source_spans': texts[key], 'variants': list(variants.values())})
    found.sort(key=lambda item: -sum(map(len, item['variants'])))
    return {'source_archive_sha256': source_hash, 'built_archive_sha256': built_hash,
            'groups': found, 'limitations': 'Only byte-identical records with at least 15 candidate text characters and kana are compared. Differences require contextual review; this is not a translation-quality proof.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path); p.add_argument('built', type=Path); p.add_argument('output', type=Path)
    a = p.parse_args(); result = audit(a.source, a.built)
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print(json.dumps({'source_archive_sha256': result['source_archive_sha256'],
                      'built_archive_sha256': result['built_archive_sha256'],
                      'groups_for_review': len(result['groups'])}))


if __name__ == '__main__':
    main()
