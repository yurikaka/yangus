#!/usr/bin/env python3
"""Identify removed glossary entries with exact existing series-source evidence."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / 'translation/glossary_official.tsv'
OUTPUT = ROOT / 'reports/已移出术语系列来源回查.json'
DECISIONS = ROOT / 'reports/已移出同名系列资料逐项判断.json'
BASELINE = ROOT / 'tests/fixtures/glossary_scope_baseline.json'
EXTRA_REPORTS = ('reports/普通楼梯说明移出与怪物异体合并.json',)
EXPLICIT_REMOVALS = {'reports/普通动作力尽退出术语管理.json': ('ちからつきる',)}
ACCEPTED = {'verified', 'verified-alt-spelling', 'dqwiki-no-zh-cn', 'no-zh-anywhere'}


def audit(reports, references, registry, decisions=()):
    decisions = list(decisions)
    by_source = {entry['snapshot']['source']: entry for entry in decisions}
    if len(by_source) != len(decisions):
        raise ValueError('duplicate removed-term decision')
    matches = collections.defaultdict(list)
    for row in references:
        if len(row) >= 7 and row[5] in ACCEPTED and row[6] and row[0] in {'item', 'keyitem', 'spell', 'ability', 'monster'}:
            matches[row[1]].append({'category': row[0], 'status': row[5], 'url': row[6]})
    seen = {}
    entries = []
    for path, report in reports:
        removed = list(report.get('removed_entries', []))
        if 'removed_entry' in report:
            removed.append(report['removed_entry'])
        removed.extend({'source': source} for source in report.get('removed', []))
        removed.extend({'source': source} for source in EXPLICIT_REMOVALS.get(path, ()))
        for entry in removed:
            source = entry['source']
            if source in seen:
                raise ValueError(f'duplicate removed term: {source}')
            seen[source] = path
            if source not in matches and source not in registry['atlas']:
                continue
            snapshot = {'source': source, 'former_category': entry.get('category', ''),
                        'former_translations': entry.get('translations', []), 'removal_report': path,
                        'references': matches[source], 'exact_atlas_match': source in registry['atlas'],
                        'currently_restored': source in registry['internal']}
            decision = by_source.get(source)
            current = bool(decision and decision.get('decision') == '维持移出' and decision.get('reason')
                           and decision.get('snapshot') == snapshot and not snapshot['currently_restored'])
            entries.append({**snapshot, 'review_status': '人工确认维持移出' if current else '待人工复核',
                            'reason': decision['reason'] if current else '',
                            'decision_stale': bool(decision and not current)})
    return entries, seen


def main():
    paths = sorted(set((ROOT / 'reports').glob('*退出术语管理.json')) | {ROOT / p for p in EXTRA_REPORTS})
    reports = [(str(path.relative_to(ROOT)), json.loads(path.read_text(encoding='utf-8'))) for path in paths]
    ref = REFERENCE.read_bytes()
    registry = term_tokens.load_registry()
    decision_raw = DECISIONS.read_bytes()
    entries, seen = audit(reports, list(csv.reader(ref.decode('utf-8').splitlines(), delimiter='\t')), registry, json.loads(decision_raw)['entries'])
    baseline = set(json.loads(BASELINE.read_text(encoding='utf-8'))['domains']['internal']['sources'])
    current = {entry['source'] for entry in json.loads(term_tokens.INTERNAL.read_text(encoding='utf-8'))['entries']}
    uncovered = sorted((baseline - current) - seen.keys())
    result = {'method': '对已登记退出记录的原文与既有系列资料、现存怪物图鉴做完全匹配；记录来源，不自动决定恢复。',
              'limitations': '包含普通退出报告、单项及名称列表，以及已知特殊报告；不能由系列资料自动证明普通词是专名，未命中不代表不属于系列专名。',
              'input_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in [REFERENCE, DECISIONS, BASELINE, term_tokens.INTERNAL, term_tokens.ATLAS, *paths]},
              'counts': {'reports': len(paths), 'removed_records_scanned': len(seen), 'baseline_removed': len(baseline - current), 'baseline_uncovered': len(uncovered), 'source_candidates': len(entries), 'decisions': dict(collections.Counter(e['review_status'] for e in entries))},
              'baseline_uncovered': uncovered, 'entries': entries}
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result['counts'], ensure_ascii=False))
    if uncovered:
        raise SystemExit('baseline removals have no recorded provenance')


if __name__ == '__main__':
    main()
