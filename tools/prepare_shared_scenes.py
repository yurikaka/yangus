#!/usr/bin/env python3
"""Prepare per-table edits for identical records in selected V3a message slots."""
import argparse
import hashlib
import json
from pathlib import Path

import fpk
import reuse_exact_records
import v3a


def main():
    p = argparse.ArgumentParser()
    p.add_argument('archive', type=Path)
    p.add_argument('source_table', type=Path)
    p.add_argument('source_edits', type=Path)
    p.add_argument('outdir', type=Path)
    p.add_argument('slots', nargs='+', type=int)
    a = p.parse_args()
    if len(set(a.slots)) != len(a.slots) or any(n <= 0 for n in a.slots):
        raise ValueError('invalid or duplicate slot')
    source = a.source_table.read_bytes()
    edits = json.loads(a.source_edits.read_text(encoding='utf-8'))
    a.outdir.mkdir(parents=True, exist_ok=False)
    groups = {}
    with a.archive.open('rb') as f:
        index = fpk.read_index(f)
        for n in a.slots:
            if n >= index['entry_count'] or index['entries'][n]['format'] != 'V3a':
                raise ValueError('invalid slot ' + str(n))
            entry = index['entries'][n]; f.seek(entry['offset'])
            raw = v3a.decompress(f.read(entry['stored_size']))
            digest = hashlib.sha256(raw).hexdigest()
            if digest in groups:
                groups[digest]['slots'].append(n)
                continue
            output, conflicts = reuse_exact_records.reuse(source, raw, edits)
            if conflicts:
                raise ValueError('conflicting translations in slot ' + str(n))
            if not output:
                raise ValueError('no matching records in slot ' + str(n))
            name = f'slot-{n}.json'
            (a.outdir / name).write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            groups[digest] = {'slots': [n], 'edits': name,
                              'records': len({e['id'] for e in output}), 'spans': len(output)}
    manifest = [{'slots': x['slots'], 'edits': x['edits']} for x in groups.values()]
    (a.outdir / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (a.outdir / 'inventory.json').write_text(json.dumps(list(groups.values()), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'slots': len(a.slots), 'unique_tables': len(groups),
                      'record_instances': sum(x['records'] * len(x['slots']) for x in groups.values()),
                      'manifest': str(a.outdir / 'manifest.json')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
