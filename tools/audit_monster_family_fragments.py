#!/usr/bin/env python3
"""Audit exact family names after joining spans and removing Japanese spacing."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
import term_tokens
import tokenize_terminology

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = ('スライム系', 'ドラゴン系', '獣系', '鳥系', '植物系', '虫系',
            '悪魔系', 'ゾンビ系', '水系', '物質系')

def joined_source(entries):
    return re.sub(r'\s+', '', ''.join(entry['source'] for entry in entries))

def audit():
    registry = term_tokens.load_registry()
    rows, hashes = [], {}
    for path in tokenize_terminology.paths():
        raw = path.read_bytes()
        name = str(path.relative_to(ROOT))
        hashes[name] = hashlib.sha256(raw).hexdigest()
        groups = collections.defaultdict(list)
        for i, entry in enumerate(json.loads(raw)):
            if isinstance(entry.get('source'), str) and isinstance(entry.get('translation'), str):
                groups[entry.get('id', f'#{i}')].append((i, entry))
        for ident, entries in groups.items():
            source = joined_source([e for _, e in entries])
            text = ''.join(e['translation'] for _, e in entries)
            for key in FAMILIES:
                count = source.count(key)
                if not count:
                    continue
                marker = '{{term:internal:' + key + '}}'
                refs = text.count(marker)
                zh = term_tokens.expand(marker, registry)
                literal = ''.join(term_tokens.MARKER.sub('', e['translation']) for _, e in entries).count(zh)
                rows.append({'path': name, 'id': ident, 'family': key, 'source_count': count,
                             'direct_references': refs, 'literal_count': literal,
                             'entries': [i for i, _ in entries],
                             'status': '待审' if refs < count or literal else '已直接引用'})
    return {'method': '按单个记录拼接日文片段并移除空白，统计10个系别名称、直接标记及同形中文字面。',
            'limitations': '仅覆盖已登记消息和字幕中10个完整日文名称；别名、日文省略、动态字节、跨记录引用、不同译法及标记内部依赖可能漏检或误报。须人工判断候选。',
            'input_sha256': hashes,
            'glossary_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (term_tokens.ATLAS, term_tokens.INTERNAL)},
            'counts': dict(collections.Counter(e['status'] for e in rows)), 'records': rows}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(result['counts'])

if __name__ == '__main__':
    main()
