#!/usr/bin/env python3
"""Inventory glossary entries and identify evidence for initial scope review."""
import collections
import hashlib
import json
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / 'translation/part21_full_draft.json'
OUTPUT = ROOT / 'reports/术语库筛选总清单.json'
# These groups are game name tables, not dialogue substring matches.
GROUPS = {
    '道具': set(f'{i:02x}' for i in range(16)),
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
    result = []
    hashes = {str(INPUT.relative_to(ROOT)): hashlib.sha256(table_bytes).hexdigest()}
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
            result.append({'domain': domain, 'source': source, 'category': entry.get('category', '图鉴'),
                           'translations': values, 'status': status, 'evidence': evidence,
                           'documented_basis': entry.get('basis', '')})
    return {'method': '逐条列出当前两份词库；只有原版明确名称表记录或已登记DQ图鉴／用户来源的条目标为有初步依据，其余留待人工判断。',
            'limitations': '初步依据证明来源类型，不能单凭分类断言翻译正确或所有通用词已排除；未匹配不代表应删除。',
            'input_sha256': hashes,
            'counts': dict(collections.Counter(e['status'] for e in result)), 'entries': result}


def main():
    result = audit()
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'counts': result['counts'], 'entries': len(result['entries'])}, ensure_ascii=False))


if __name__ == '__main__':
    main()
