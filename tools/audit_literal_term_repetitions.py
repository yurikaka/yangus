#!/usr/bin/env python3
"""Find literal repetitions masked by other terminology tokens in one record."""
import argparse, collections, hashlib, json, re
from pathlib import Path
import term_tokens, tokenize_terminology

ROOT = Path(__file__).resolve().parent.parent

def sha(data):
    return hashlib.sha256(data).hexdigest()

def scan():
    registry = term_tokens.load_registry()
    terms = collections.defaultdict(list)
    for domain in ('atlas', 'internal'):
        for key, values in registry[domain].items():
            if (domain == 'internal' and key in registry['atlas']) or len(key) < 2:
                continue
            for index, value in enumerate(values):
                chinese = term_tokens.expand(value, registry)
                if len(chinese) >= 2:
                    terms[key].append((domain, index, chinese))
    pattern = re.compile('(?=(' + '|'.join(re.escape(k) for k in sorted(terms, key=lambda x: (-len(x), x))) + '))')
    rows = []
    hashes = {}
    for path in tokenize_terminology.paths():
        raw = path.read_bytes()
        rel = str(path.relative_to(ROOT))
        hashes[rel] = sha(raw)
        groups = collections.defaultdict(list)
        for index, entry in enumerate(json.loads(raw)):
            if isinstance(entry.get('source'), str) and isinstance(entry.get('translation'), str):
                groups[entry.get('id', f'#{index}')].append((index, entry))
        for ident, group in groups.items():
            source = ''.join(e['source'].strip() for _, e in group)
            literal = ''.join(term_tokens.MARKER.sub('', e['translation']).strip() for _, e in group)
            for key in sorted(set(m.group(1) for m in pattern.finditer(source))):
                for domain, variant, chinese in terms[key]:
                    if chinese in literal:
                        rows.append({'path': rel, 'id': ident, 'source_term': key, 'translation': chinese,
                                     'domain': domain, 'variant': variant, 'source': source,
                                     'literal': literal, 'entries': [i for i, _ in group]})
    return {'method': '在同一记录拼接原文，在译文中移除术语标记后搜索已登记译名；可发现同记录中已绑定和未绑定的重复用词。',
            'limitations': '仅列候选，可能是普通词、完整名称子串、指代或误匹配；源词同一起点只匹配最长项，不覆盖日文异体、未入库词、动态数据或被标记拆开的字面词。不能据此宣称零遗漏。',
            'input_sha256': hashes,
            'glossary_sha256': {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in (term_tokens.ATLAS, term_tokens.INTERNAL)},
            'count': len(rows), 'candidates': rows}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = scan()
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('candidates', result['count'])

if __name__ == '__main__':
    main()
