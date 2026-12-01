#!/usr/bin/env python3
"""Cross-check character and monster roster identities against the original table."""
import collections
import hashlib
import json
import subprocess
from pathlib import Path
import audit_source_names_different_translation
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / 'translation/part21_full_draft.json'
OUTPUT = ROOT / 'reports/角色怪物名称表范围身份复核.json'
BASELINE = '218ae41140f4c47993712bbe8569814aecc6debd'
CATEGORIES = {'怪物', '角色或怪物', '角色', '角色名', '人名'}


def audit(entries, current, baseline, registry):
    names = collections.defaultdict(list)
    prior = collections.defaultdict(list)
    for row in current:
        if isinstance(row, dict) and str(row.get('id', '')).startswith('80:'):
            names[row.get('source')].append(row)
    for row in baseline:
        if isinstance(row, dict) and isinstance(row.get('id'), str):
            prior[row['id']].append(row)
    result = []
    for entry in entries:
        if entry.get('category') not in CATEGORIES:
            continue
        source = entry['source']
        candidates = names[source]
        if not candidates:
            continue
        issues = []
        ids = []
        for row in candidates:
            ident = row['id']
            ids.append(ident)
            if len(prior[ident]) != 1 or prior[ident][0].get('source') != source:
                issues.append(f'{ident}: 转换前原文或编号不匹配')
            try:
                dependencies = audit_source_names_different_translation.dependencies(row.get('translation', ''), registry)
            except (ValueError, KeyError) as error:
                issues.append(f'{ident}: {error}')
                continue
            alias = registry['internal'].get(source) == ['{{term:atlas:' + source + '}}']
            referenced = ('internal', source) in dependencies or (alias and ('atlas', source) in dependencies)
            if not referenced:
                issues.append(f'{ident}: 未引用该内部名称词条或其图鉴主条目')
        result.append({'source': source, 'category': entry['category'], 'translations': entry.get('translations', []),
                       'ids': ids, 'status': '名称表身份匹配' if not issues else '待核对', 'issues': issues})
    return result


def main():
    table_raw = TABLE.read_bytes()
    glossary_raw = term_tokens.INTERNAL.read_bytes()
    atlas_raw = term_tokens.ATLAS.read_bytes()
    old_raw = subprocess.check_output(['git', 'show', BASELINE + ':translation/part21_full_draft.json'], cwd=ROOT)
    entries = audit(json.loads(glossary_raw)['entries'], json.loads(table_raw), json.loads(old_raw), term_tokens.load_registry())
    issues = [e['source'] for e in entries if e['issues']]
    report = {'method': '按原版角色怪物表精确日文匹配，逐编号比较转换前原文，并验证当前表项引用对应内部词条或其图鉴主条目。',
              'limitations': '只核对名称表身份与引用，不单凭表项断定角色、怪物或普通身份描述；无表内精确匹配的词条不在本报告范围。',
              'baseline_commit': BASELINE,
              'input_sha256': {'current_table': hashlib.sha256(table_raw).hexdigest(),
                               'baseline_table': hashlib.sha256(old_raw).hexdigest(),
                               'internal_glossary': hashlib.sha256(glossary_raw).hexdigest(),
                               'atlas_glossary': hashlib.sha256(atlas_raw).hexdigest()},
              'counts': {'entries': len(entries), 'issues': len(issues)}, 'entries': entries}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['counts'], ensure_ascii=False))
    if issues:
        raise SystemExit('roster identity mismatch: ' + ', '.join(issues))


if __name__ == '__main__':
    main()
