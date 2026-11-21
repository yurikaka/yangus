#!/usr/bin/env python3
"""Reuse fully translated records only when their complete original bytes match."""
import argparse
import collections
import json
from pathlib import Path

import message_table


def reuse(source, target, edits):
    source_records = message_table.parse(source)['messages']
    target_records = message_table.parse(target)['messages']
    by_id = collections.defaultdict(dict)
    for edit in edits:
        key = edit['id']; index = edit['span']
        if index in by_id[key]:
            raise ValueError('duplicate edit')
        by_id[key][index] = edit
    choices = collections.defaultdict(set)
    for record in source_records:
        spans = record['candidate_text']; entries = by_id.get(record['id'], {})
        if not spans or set(entries) != set(range(len(spans))):
            continue
        if any(entries[i]['source'] != span['text'] for i, span in enumerate(spans)):
            raise ValueError('source edit does not match record ' + record['id'])
        choices[record['raw_hex']].add(tuple(entries[i]['translation'] for i in range(len(spans))))
    output = []; conflicts = []
    for record in target_records:
        options = choices.get(record['raw_hex'], set())
        if len(options) > 1:
            conflicts.append(record['id']); continue
        if not options:
            continue
        translations = next(iter(options))
        for i, span in enumerate(record['candidate_text']):
            output.append({'id': record['id'], 'span': i, 'source': span['text'],
                           'translation': translations[i]})
    return output, conflicts


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path); p.add_argument('target', type=Path)
    p.add_argument('edits', type=Path); p.add_argument('output', type=Path)
    a = p.parse_args()
    output, conflicts = reuse(a.source.read_bytes(), a.target.read_bytes(),
                              json.loads(a.edits.read_text(encoding='utf-8')))
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2); f.write('\n')
    print(json.dumps({'records': len({e['id'] for e in output}), 'spans': len(output),
                      'conflicts_skipped': conflicts}, ensure_ascii=False))


if __name__ == '__main__':
    main()
