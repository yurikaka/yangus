#!/usr/bin/env python3
"""Inventory glossary entries and identify evidence for initial scope review."""
import collections
import hashlib
import json
from pathlib import Path
import audit_source_names_different_translation
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / 'translation/part21_full_draft.json'
OUTPUT = ROOT / 'reports/术语库筛选总清单.json'
MANUAL = ROOT / 'reports/术语库范围人工逐项判断.json'
# These groups are game name tables, not dialogue substring matches.
GROUPS = {
    '道具': set(f'{i:02x}' for i in range(16)) | {'15'},
    '能力或咒文': {'ee'}, '咒文': {'ee'}, '能力名': {'ee'}, '技能': {'ee'},
    '印记': {'8e'}, '怪物': {'80'}, '角色或怪物': {'80'},
    '角色': {'80'}, '角色名': {'80'}, '人名': {'80'},
    '陷阱': {'f5'}, '迷宫名称': {'8f'}, '地名': {'8f', 'ec'},
    '地点': {'8f', 'ec'}, '设施': {'ec'},
}


def classify_internal(entry, names, ids):
    source = entry['source']
    category = entry.get('category', '')
    if category == '怪物预设昵称':
        ident = source.removeprefix('怪物预设昵称:')
        rows = ids.get(ident, [])
        marker = '{{term:internal:' + source + '}}'
        if (source.startswith('怪物预设昵称:') and ident.startswith(('7d:', '7e:'))
                and any(row.get('translation') == marker for row in rows)):
            return '名册依据', [ident]
        return '待人工核对', []
    accepted = GROUPS.get(category, set())
    matches = sorted(ident for ident in names.get(source, ()) if ident.split(':')[0] in accepted)
    if matches:
        return '名册依据', matches
    return '待人工核对', []


def manual_is_current(entry, review, root=ROOT):
    if (review.get('decision') != '保留' or not review.get('reason')
            or review.get('source') != entry.get('source')
            or review.get('category') != entry.get('category')
            or review.get('translations') != entry.get('translations')):
        return False
    evidence = review.get('evidence', {})
    evidence_path = evidence.get('path', '')
    if not isinstance(evidence_path, str) or not evidence_path or Path(evidence_path).is_absolute():
        return False
    path = (root / evidence_path).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        return False
    if evidence.get('kind') == 'atlas_alias':
        if evidence.get('path') != 'translation/glossary_monster_atlas.json':
            return False
        try:
            matches = [row for row in json.loads(path.read_text(encoding='utf-8'))['entries']
                       if row.get('source') == entry['source']]
        except (ValueError, KeyError, TypeError):
            return False
        return (len(matches) == 1 and matches[0] == evidence.get('atlas_entry')
                and entry.get('translations') == ['{{term:atlas:' + entry['source'] + '}}']
                and matches[0].get('basis') in {'DQM4', 'DQM3', 'DQTACT', 'DQTACT（与当前译名一致）', '用户明确指定', '既有来源或用户指定保留'})
    if evidence.get('kind') == 'banner':
        if evidence.get('path') != 'translation/banners.json' or entry.get('category') != '地名':
            return False
        try:
            row = json.loads(path.read_text(encoding='utf-8'))[evidence['key']]
        except (ValueError, KeyError, TypeError):
            return False
        return (row.get('source') == evidence.get('source') == entry['source']
                and row.get('translation') == evidence.get('translation'))
    try:
        rows = json.loads(path.read_text(encoding='utf-8'))
        selected = [rows[i] for i in evidence['entries']]
        source = ''.join(row['source'] for row in selected)
        tagged = ''.join(row['translation'] for row in selected)
    except (ValueError, IndexError, KeyError, TypeError):
        return False
    identifiers_match = (len(selected) == 1 and selected[0].get('id') is None if evidence.get('id') is None
                         else all(row.get('id') == evidence['id'] for row in selected))
    has_reference = any(m.group(1) == 'internal' and m.group(2) == entry['source']
                        for m in term_tokens.MARKER.finditer(tagged))
    if not has_reference and evidence.get('kind') == 'text_dependency':
        try:
            has_reference = ('internal', entry['source']) in audit_source_names_different_translation.dependencies(
                tagged, term_tokens.load_registry())
        except (KeyError, ValueError):
            return False
    return (bool(selected) and identifiers_match
            and source == evidence.get('source') and tagged == evidence.get('tagged')
            and entry['source'] in source and has_reference)


def audit():
    table_bytes = INPUT.read_bytes()
    names = collections.defaultdict(set)
    ids = collections.defaultdict(list)
    for row in json.loads(table_bytes):
        if not isinstance(row, dict) or not isinstance(row.get('id'), str):
            continue
        ids[row['id']].append(row)
        if isinstance(row.get('source'), str):
            names[row['source']].add(row['id'])
    manual_bytes = MANUAL.read_bytes()
    manual_entries = json.loads(manual_bytes)['entries']
    manual = {(e['domain'], e['source']): e for e in manual_entries}
    if len(manual) != len(manual_entries):
        raise ValueError('duplicate manual glossary decision')
    result = []
    hashes = {str(INPUT.relative_to(ROOT)): hashlib.sha256(table_bytes).hexdigest(),
              str(MANUAL.relative_to(ROOT)): hashlib.sha256(manual_bytes).hexdigest()}
    for review in manual_entries:
        path = ROOT / review['evidence']['path']
        hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    for domain, path in [('atlas', term_tokens.ATLAS), ('internal', term_tokens.INTERNAL)]:
        raw = path.read_bytes(); hashes[str(path.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest()
        for entry in json.loads(raw)['entries']:
            source = entry['source']
            if domain == 'atlas':
                basis = entry.get('basis', '')
                status = '图鉴或用户依据' if basis in {'DQM4', 'DQM3', 'DQTACT', 'DQTACT（与当前译名一致）', '用户明确指定', '既有来源或用户指定保留'} else '待人工核对'
                evidence = basis
                values = [entry.get('translation')]
            else:
                status, evidence = classify_internal(entry, names, ids)
                values = entry.get('translations', [])
                review = manual.get((domain, source))
                if status == '待人工核对' and review and manual_is_current(entry, review):
                    status = '人工核对保留'
                    evidence = review['evidence']
            result.append({'domain': domain, 'source': source, 'category': entry.get('category', '图鉴'),
                           'translations': values, 'status': status, 'evidence': evidence,
                           'documented_basis': entry.get('basis', '')})
    return {'method': '逐条列出当前两份词库；原版名称表或已登记DQ图鉴／用户来源标为初步依据；人工判断须与词条、原文及标记快照一致。',
            'limitations': '初步依据证明来源类型，不能单凭分类断言翻译正确或所有通用词已排除；未匹配不代表应删除。',
            'input_sha256': hashes,
            'counts': dict(collections.Counter(e['status'] for e in result)), 'entries': result}


def main():
    result = audit()
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'counts': result['counts'], 'entries': len(result['entries'])}, ensure_ascii=False))


if __name__ == '__main__':
    main()
