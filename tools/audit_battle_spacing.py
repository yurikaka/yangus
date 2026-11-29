#!/usr/bin/env python3
"""List battle translation spans with leading ASCII spaces for manual review.

The source bytes are evidence, not a decoded control-code specification.
Some spaces are deliberate layout; a hit is not itself an error.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    records = {r['id']: r for r in json.loads(
        (ROOT / 'reports/part20_dump.json').read_text(encoding='utf-8'))['messages']}
    edits = json.loads((ROOT / 'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
    hits = []
    for edit in edits:
        if not edit.get('id', '').startswith('81:') or 'span' not in edit:
            continue
        if not edit['translation'].startswith(' '):
            continue
        record = records[edit['id']]
        span = record['candidate_text'][edit['span']]
        offset = span['record_offset']
        raw = bytes.fromhex(record['raw_hex'])
        hits.append({'id': edit['id'], 'span': edit['span'], 'source': span['text'],
                     'translation': edit['translation'],
                     'preceding_bytes': raw[max(0, offset - 12):offset].hex()})
    print(json.dumps({'count': len(hits), 'candidates': hits,
                      'limitation': 'Candidates require contextual review; other kinds of spacing are not covered.'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
