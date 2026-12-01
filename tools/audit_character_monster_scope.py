#!/usr/bin/env python3
"""Cross-check character and monster roster identities against the original table."""
import collections
import hashlib
import json
import re
import subprocess
from pathlib import Path
import audit_source_names_different_translation
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / 'translation/part21_full_draft.json'
OUTPUT = ROOT / 'reports/角色怪物名称表范围身份复核.json'
MANUAL = ROOT / 'reports/神官司祭及树冰龙怪物身份复核.json'
BASELINE = '218ae41140f4c47993712bbe8569814aecc6debd'
CATEGORIES = {'怪物', '角色或怪物', '角色', '角色名', '人名'}


def evidence_current(source, evidence, root=ROOT):
    if evidence.get('kind') == 'story_text':
        path = (root / evidence.get('path', '')).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            return False
        try:
            raw = path.read_bytes()
            row = json.loads(raw)[evidence['entry']]
            return (hashlib.sha256(raw).hexdigest() == evidence['sha256'] and row.get('id') == evidence.get('id')
                    and row.get('source') == evidence['japanese'] and row.get('translation') == evidence['tagged']
                    and source in row.get('source', '')
                    and '{{term:internal:' + source + '}}' in row.get('translation', ''))
        except (ValueError, OSError, IndexError, TypeError, KeyError):
            return False
    if not evidence.get('url') or not evidence.get('sha256'):
        return False
    if evidence.get('kind') == 'game_roster_extract':
        path = (root / evidence.get('extract_path', '')).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            return False
        try:
            extract = json.loads(path.read_text(encoding='utf-8'))
            rows = [entry for entry in extract['entries'] if entry.get('source') == source]
            return (extract.get('source') == evidence['url'] and extract.get('sha256') == evidence['sha256']
                    and len(rows) == 1 and source in rows[0].get('excerpt', ''))
        except (ValueError, OSError, TypeError, KeyError):
            return False
    if evidence.get('kind') == 'atlas_identity':
        path = (root / evidence.get('atlas_path', '')).resolve()
        identity_path = (root / evidence.get('identity_report', '')).resolve()
        if not path.is_relative_to(root.resolve()) or not identity_path.is_relative_to(root.resolve()):
            return False
        try:
            raw = path.read_bytes()
            identity = json.loads(identity_path.read_text(encoding='utf-8'))
            matches = [row for row in json.loads(raw)['entries'] if row.get('source') == source]
            verified = [row for row in identity['entries'] if row.get('source') == source and
                        (row.get('status') == '来源日文及中文记录匹配' or
                         (row.get('status') == '其他依据待核对' and row.get('corroborating_name_sources')))]
            return (hashlib.sha256(raw).hexdigest() == evidence['sha256'] and len(matches) == 1
                    and len(verified) == 1 and identity['input_sha256'].get(evidence['atlas_path']) == evidence['sha256'])
        except (ValueError, OSError, TypeError, KeyError):
            return False
    cache = evidence.get('local_cache')
    if not cache:
        return True
    path = (root / cache).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        return False
    try:
        raw = path.read_bytes()
        page = json.loads(raw)
        name_field = r'(?im)^\s*\|\s*(?:kanji|japanese|jpname)\s*=\s*' + re.escape(source) + r'\s*$'
        return (hashlib.sha256(raw).hexdigest() == evidence['sha256']
                and page.get('title') == evidence.get('page')
                and bool(re.search(name_field, page.get('wikitext', ''))))
    except (ValueError, OSError, TypeError):
        return False


def audit(entries, current, baseline, registry, manual=()):
    manual = list(manual)
    by_source = {entry['source']: entry for entry in manual}
    if len(by_source) != len(manual):
        raise ValueError('duplicate character/monster scope decision')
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
        snapshot = {'source': source, 'category': entry['category'], 'translations': entry.get('translations', []), 'ids': ids}
        reviewed = by_source.get(source)
        current_review = bool(reviewed and reviewed.get('decision') == '保留' and reviewed.get('reason')
                              and all(reviewed.get(key) == value for key, value in snapshot.items())
                              and evidence_current(source, reviewed.get('evidence', {}))
                              and not issues)
        result.append({**snapshot, 'status': '名称表身份匹配' if not issues else '待核对', 'issues': issues,
                       'scope_decision': '已核对保留' if current_review else '范围待判断',
                       'scope_review_stale': bool(reviewed and not current_review)})
    return result


def main():
    table_raw = TABLE.read_bytes()
    glossary_raw = term_tokens.INTERNAL.read_bytes()
    atlas_raw = term_tokens.ATLAS.read_bytes()
    manual_raw = MANUAL.read_bytes()
    old_raw = subprocess.check_output(['git', 'show', BASELINE + ':translation/part21_full_draft.json'], cwd=ROOT)
    entries = audit(json.loads(glossary_raw)['entries'], json.loads(table_raw), json.loads(old_raw), term_tokens.load_registry(), json.loads(manual_raw)['entries'])
    issues = [e['source'] for e in entries if e['issues']]
    report = {'method': '按原版角色怪物表精确日文匹配，逐编号比较转换前原文，并验证当前表项引用对应内部词条或其图鉴主条目。',
              'limitations': '只核对名称表身份与引用，不单凭表项断定角色、怪物或普通身份描述；无表内精确匹配的词条不在本报告范围。',
              'baseline_commit': BASELINE,
              'input_sha256': {'current_table': hashlib.sha256(table_raw).hexdigest(),
                               'baseline_table': hashlib.sha256(old_raw).hexdigest(),
                               'internal_glossary': hashlib.sha256(glossary_raw).hexdigest(),
                               'atlas_glossary': hashlib.sha256(atlas_raw).hexdigest(),
                               'manual_review': hashlib.sha256(manual_raw).hexdigest()},
              'counts': {'entries': len(entries), 'issues': len(issues), 'scope_decisions': dict(collections.Counter(e['scope_decision'] for e in entries))}, 'entries': entries}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['counts'], ensure_ascii=False))
    if issues:
        raise SystemExit('roster identity mismatch: ' + ', '.join(issues))


if __name__ == '__main__':
    main()
