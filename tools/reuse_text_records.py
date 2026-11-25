#!/usr/bin/env python3
"""Reuse translations between records whose candidate span texts are identical
even when the raw bytes differ (e.g. color-code variants of the same line).

Builds a map from tuple(source span texts) -> translations using every fully
translated record in the given source slots, then fills target records that
have no translations yet. Only unique, unambiguous matches are applied.
"""
import argparse
import collections
import json
from pathlib import Path

import message_table


def load(slot_dir, draft_dir, slot):
    data = (slot_dir / ('%d.bin' % slot)).read_bytes()
    edits = json.loads((draft_dir / ('slot-%d.json' % slot)).read_text(encoding='utf-8'))
    return message_table.parse(data)['messages'], edits


def main():
    p = argparse.ArgumentParser()
    p.add_argument('target', type=int)
    p.add_argument('--sources', type=int, nargs='+', required=True)
    p.add_argument('--slot-dir', type=Path, default=Path('/tmp/yangus-scan/jp'))
    p.add_argument('--draft-dir', type=Path, default=Path('translation/shared_scenes'))
    a = p.parse_args()

    tmap = collections.defaultdict(set)
    for s in a.sources:
        records, edits = load(a.slot_dir, a.draft_dir, s)
        by_id = collections.defaultdict(dict)
        for e in edits:
            if 'span' in e:
                by_id[e['id']][e['span']] = e['translation']
        for m in records:
            spans = [sp['text'] for sp in m['candidate_text']]
            if not spans:
                continue
            ent = by_id.get(m['id'], {})
            if set(ent) == set(range(len(spans))):
                tmap[tuple(spans)].add(tuple(ent[i] for i in range(len(spans))))

    records, edits = load(a.slot_dir, a.draft_dir, a.target)
    have = {(e['id'], e['span']) for e in edits if 'span' in e}
    news = []
    ambiguous = []
    for m in records:
        spans = [sp['text'] for sp in m['candidate_text']]
        if not spans or not any(x.strip() for x in spans):
            continue
        if any((m['id'], i) in have for i in range(len(spans))):
            continue
        opts = tmap.get(tuple(spans), set())
        if len(opts) > 1:
            ambiguous.append(m['id'])
            continue
        if not opts:
            continue
        tr = next(iter(opts))
        for i in range(len(spans)):
            news.append({'id': m['id'], 'span': i, 'source': spans[i],
                         'translation': tr[i]})
            have.add((m['id'], i))
    if news:
        edits.extend(news)
        (a.draft_dir / ('slot-%d.json' % a.target)).write_text(
            json.dumps(edits, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'target': a.target, 'new_spans': len(news),
                      'records': len({e['id'] for e in news}),
                      'ambiguous_skipped': ambiguous}, ensure_ascii=False))


if __name__ == '__main__':
    main()
