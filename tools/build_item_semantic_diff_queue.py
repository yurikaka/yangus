#!/usr/bin/env python3
"""Snapshot differences between older item tables and the confirmed 4787 build.

This is a candidate list, not a judgment: compare complete records and mechanics.
"""
import argparse
import hashlib
import json
from pathlib import Path
import fpk
import message_table
import v3a

ROOT = Path(__file__).resolve().parents[1]
FILES = ['items_all_draft.json', 'part21_ui_draft.json', 'part21_full_draft.json']

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def table(path):
    rows = json.loads(path.read_text(encoding='utf-8'))
    result = {}
    for row in rows:
        if not all(k in row for k in ('id', 'span', 'source', 'translation')):
            continue
        key = (row['id'], row['span'], row['source'])
        if key in result:
            raise ValueError(f'duplicate key in {path}: {key}')
        result[key] = row['translation']
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build_dir', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Output already exists; choose a new path to avoid overwriting review decisions.')
    paths = [ROOT / 'translation' / f for f in FILES]
    tables = [table(p) for p in paths]
    raw_path = args.build_dir / '4787.bin'
    archive = args.build_dir / 'user-images/IMAGE-191.BIN'
    original = {r['id']: r for r in message_table.parse(raw_path.read_bytes())['messages']}
    with archive.open('rb') as stream:
        e = fpk.read_index(stream)['entries'][4787]
        stream.seek(e['offset'])
        built = {r['id']: r for r in message_table.parse(v3a.decompress(stream.read(e['stored_size'])))['messages']}
    coverage_path = ROOT / 'reports/4787逐条复核覆盖.json'
    coverage = json.loads(coverage_path.read_text(encoding='utf-8'))['records']
    record_ids = set(original)
    if set(built) != record_ids:
        raise ValueError('original and built record IDs differ')
    if set(coverage) != record_ids:
        raise ValueError('coverage IDs do not match original resource')
    result = []
    comparisons = {}
    for i, label in ((0, 'items_all_vs_full'), (1, 'part21_ui_vs_full')):
        common = set(tables[i]) & set(tables[2])
        missing = set(tables[i]) - set(tables[2])
        if missing:
            raise ValueError(f'{label} has {len(missing)} unmatched source keys')
        differences = [k for k in sorted(common) if tables[i][k] != tables[2][k]]
        comparisons[label] = {'shared_spans': len(common), 'different_spans': len(differences), 'unmatched_spans': len(missing)}
        for id, span, source in differences:
            if id not in original:
                raise ValueError(f'record missing from archive: {id}')
            old = original[id]
            cur = built[id]
            result.append({'id': id, 'span': span, 'source': source, 'older_table': FILES[i],
                           'older_translation': tables[i][(id, span, source)],
                           'current_translation': tables[2][(id, span, source)],
                           'original_text_spans': [x['text'] for x in old['candidate_text']],
                           'built_text_spans': [x['text'] for x in cur['candidate_text']],
                           'original_raw_hex': old['raw_hex'], 'built_raw_hex': cur['raw_hex'],
                           'related_reports': coverage[id],
                           'priority': 'P1' if id.startswith('8d:') else 'P2',
                           'status': '待按完整记录和既有报告判断'})
    doc = {'scope': 'slot 4787 historical table differences, keyed by ID/span/exact Japanese source',
           'build': str(args.build_dir), 'inputs_sha256': {p.name: digest(p) for p in paths},
           'original_slot_sha256': digest(raw_path), 'archive_sha256': digest(archive),
           'coverage_report_sha256': digest(coverage_path),
           'coverage_note': 'All 3461 IDs occur in a report range or placeholder list; this is not proof of sentence-level semantic review.',
           'limitations': 'Only shared source keys; fragment differences are candidates, not errors. Read full bytes and prior evidence before deciding.',
           'comparisons': comparisons, 'candidate_spans': len(result),
           'candidate_records': len({r['id'] for r in result}), 'items': result}
    args.output.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'comparisons': comparisons, 'candidate_spans': len(result), 'candidate_records': doc['candidate_records']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
