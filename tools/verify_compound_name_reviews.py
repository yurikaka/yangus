#!/usr/bin/env python3
"""Check that unlinked automatic compound candidates have current decisions."""
import hashlib
import json
from pathlib import Path
import bind_compound_glossary_terms
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / 'reports/复合术语自动候选逐项判断.json'


def verify(internal, registry, report):
    _, candidates = bind_compound_glossary_terms.bind(internal, registry)
    current = {e['source']: e.get('translations', []) for e in internal['entries']}
    pending = {(e['source'], e['variant']): e for e in candidates
               if '{{term:' not in current[e['source']][e['variant']]}
    reviewed = {(e['source'], e['variant']): e for e in report['entries']}
    stale = []
    for key in pending.keys() & reviewed.keys():
        a, b = pending[key], reviewed[key]
        if (b['current'] != current[key[0]][key[1]] or b['proposed'] != a['after']
                or not b.get('decision') or not b.get('reason')):
            stale.append(key)
    return {'unreviewed': sorted(pending.keys() - reviewed.keys()),
            'removed': sorted(reviewed.keys() - pending.keys()), 'stale': sorted(stale)}


def main():
    raw = term_tokens.INTERNAL.read_bytes()
    report = json.loads(REPORT.read_text(encoding='utf-8'))
    result = verify(json.loads(raw), term_tokens.load_registry(), report)
    result['stale_glossary'] = report['glossary_sha256'] != hashlib.sha256(raw).hexdigest()
    print(json.dumps(result, ensure_ascii=False))
    if any(result.values()):
        raise SystemExit('compound review must be refreshed')


if __name__ == '__main__':
    main()
