#!/usr/bin/env python3
"""Reconcile the existing scope reviews against every current glossary entry."""
import collections
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import audit_glossary_scope
import term_tokens
import verify_glossary_expansion
import verify_glossary_scope_baseline

ROOT = Path(__file__).resolve().parent.parent
REPORTS = {
    'atlas': ROOT / 'reports/怪物图鉴范围来源身份复核.json',
    'nicknames': ROOT / 'reports/怪物预设昵称范围逐项复核.json',
    'abilities': ROOT / 'reports/能力名称表术语范围逐项复核.json',
    'roster': ROOT / 'reports/角色怪物名称表范围身份复核.json',
    'items': ROOT / 'reports/道具术语范围来源复核清单.json',
    'remaining_roster': ROOT / 'reports/地点咒文及咒文印记名称表复核.json',
    'removed': ROOT / 'reports/已移出术语系列来源回查.json',
}
OUTPUT = ROOT / 'reports/术语范围逐条覆盖核对.json'


def check(ledger, reports, registry_sources):
    failures = []
    by_key = {}
    for entry in ledger:
        key = (entry['domain'], entry['source'])
        if key in by_key:
            failures.append(f'duplicate glossary entry: {key}')
        by_key[key] = entry
    for domain in ('internal', 'atlas'):
        actual = {source for d, source in by_key if d == domain}
        if actual != set(registry_sources[domain]):
            failures.append(f'ledger does not cover current {domain} entries')
    coverage = {}

    def assign(domain, rows, predicate, label):
        seen = set()
        for row in rows:
            source = row['source']
            key = (domain, source)
            if key in seen:
                failures.append(f'duplicate {label} review: {source}')
                continue
            seen.add(key)
            if key not in by_key:
                failures.append(f'{label} review has missing glossary entry: {source}')
            elif not predicate(row):
                failures.append(f'{label} review pending or stale: {source}')
            else:
                coverage.setdefault(key, []).append(label)

    assign('atlas', reports['atlas']['entries'], lambda e: e.get('status') == '来源日文及中文记录匹配' or
           (e.get('status') == '其他依据待核对' and bool(e.get('corroborating_name_sources'))), '图鉴日文来源')
    assign('internal', reports['nicknames']['entries'], lambda e: e.get('decision') == '保留' and not e.get('issues'), '预设昵称')
    assign('internal', reports['abilities']['entries'], lambda e: e.get('decision') == '保留' and not e.get('issues'), '正式技能')
    assign('internal', reports['roster']['entries'], lambda e: e.get('scope_decision') == '已核对保留' and not e.get('issues') and not e.get('scope_review_stale'), '角色怪物')
    assign('internal', reports['items']['entries'], lambda e: e.get('scope_decision') == '人工确认保留' and not e.get('decision_stale'), '道具逐项')
    assign('internal', reports['remaining_roster']['entries'], lambda e: e.get('decision') == '保留' and not e.get('issues'), '地点与咒文')
    for key, entry in by_key.items():
        if entry['domain'] == 'internal' and entry.get('status') == '人工核对保留':
            coverage.setdefault(key, []).append('人工证据复核')
    for key in by_key:
        if key not in coverage:
            failures.append(f'entry has no valid scope review: {key}')
    removed = reports['removed']
    if removed['counts'].get('baseline_uncovered') != 0:
        failures.append('some baseline removals have no recorded reason')
    for row in removed['entries']:
        if row.get('review_status') != '人工确认维持移出' or row.get('decision_stale'):
            failures.append(f'removed source candidate pending or stale: {row["source"]}')
    counts = collections.Counter(labels[0] for labels in coverage.values())
    return {'entries': len(by_key), 'covered': len(coverage), 'coverage': dict(counts), 'failures': failures}


def main():
    # Regenerate source and decision snapshots first; a stale report is never
    # accepted as proof of the current tree's coverage.
    for script in ('audit_glossary_scope.py', 'audit_item_scope_evidence.py',
                   'audit_removed_glossary_evidence.py', 'audit_nickname_scope.py',
                   'audit_ability_scope.py', 'audit_atlas_source_identity.py',
                   'audit_character_monster_scope.py', 'audit_remaining_name_table_scope.py'):
        subprocess.run([sys.executable, str(ROOT / 'tools' / script)], cwd=ROOT, check=True)
    ledger = audit_glossary_scope.audit()['entries']
    documents = {name: json.loads(path.read_text(encoding='utf-8')) for name, path in REPORTS.items()}
    baseline = json.loads(verify_glossary_scope_baseline.BASELINE.read_text(encoding='utf-8'))
    sources = verify_glossary_scope_baseline.current_sources()
    result = check(ledger, documents, sources)
    added = verify_glossary_scope_baseline.added_terms(baseline, sources)
    if any(added.values()):
        result['failures'].append(f'new glossary identities: {added}')
    errors = verify_glossary_expansion.expansion_errors(term_tokens.load_registry())
    if errors:
        result['failures'].append(f'glossary expansion errors: {errors}')
    result['input_sha256'] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in REPORTS.values()}
    result['limitations'] = '核对本次已记录的范围判断及来源覆盖，不是翻译准确性审查；外部图鉴与民间资料并非自动等同官方译名。'
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('entries', 'covered', 'coverage', 'failures')}, ensure_ascii=False))
    if result['failures']:
        raise SystemExit('glossary scope review incomplete')


if __name__ == '__main__':
    main()
