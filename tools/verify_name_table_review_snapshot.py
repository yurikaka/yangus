#!/usr/bin/env python3
"""Detect stale or missing decisions for nontrivial name-table records."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIT = ROOT / 'reports/原版名称表术语覆盖清单.json'
REVIEW = ROOT / 'reports/原版名称表残项当前判断与快照.json'
STATUSES = {'特殊结构待审', '字面待审', '部分术语引用待审'}


def verify(audit, review):
    current = {r['id']: r for r in audit['entries'] if r['status'] in STATUSES}
    decisions = {}
    for row in review['entries']:
        ident = row['id']
        if ident in decisions:
            raise ValueError(f'duplicate decision: {ident}')
        decisions[ident] = row
    return {'unreviewed': sorted(current.keys() - decisions.keys()),
            'stale': sorted(k for k in current.keys() & decisions.keys() if current[k] != decisions[k]['snapshot']),
            'removed': sorted(decisions.keys() - current.keys())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', type=Path, default=AUDIT)
    parser.add_argument('--review', type=Path, default=REVIEW)
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text(encoding='utf-8'))
    result = verify(audit, json.loads(args.review.read_text(encoding='utf-8')))
    expected = {'translation/part21_full_draft.json': audit['structured_input_sha256'],
                **audit['glossary_sha256']}
    result['stale_inputs'] = sorted(name for name, digest in expected.items()
                                    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest)
    print(json.dumps(result, ensure_ascii=False))
    if any(result.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
