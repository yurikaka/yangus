#!/usr/bin/env python3
"""Find literal translations even when source terms overlap longer names."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import term_tokens
import tokenize_terminology

ROOT = Path(__file__).resolve().parent.parent

def build_trie(keys):
    trie = {}
    for key in keys:
        node = trie
        for ch in key:
            node = node.setdefault(ch, {})
        node.setdefault(None, []).append(key)
    return trie

def find_keys(source, trie):
    found = set()
    for start in range(len(source)):
        node = trie
        for ch in source[start:]:
            node = node.get(ch)
            if node is None:
                break
            found.update(node.get(None, ()))
    return found

def eligible_translation(domain, value):
    return len(value) >= 2 or (domain == 'atlas' and len(value) == 1)

def scan():
    registry = term_tokens.load_registry()
    terms = collections.defaultdict(list)
    for domain, items in registry.items():
        for key, values in items.items():
            if len(key) < 2 or (domain == 'internal' and key in registry['atlas']):
                continue
            for index, value in enumerate(values):
                zh = term_tokens.expand(value, registry)
                if eligible_translation(domain, zh):
                    terms[key].append((domain, index, zh))
    trie = build_trie(terms)
    rows = []
    hashes = {}
    for path in tokenize_terminology.paths():
        raw = path.read_bytes()
        rel = str(path.relative_to(ROOT))
        hashes[rel] = hashlib.sha256(raw).hexdigest()
        groups = collections.defaultdict(list)
        for index, entry in enumerate(json.loads(raw)):
            if isinstance(entry.get('source'), str) and isinstance(entry.get('translation'), str):
                groups[entry.get('id', f'#{index}')].append((index, entry))
        for ident, group in groups.items():
            source = ''.join(e['source'].strip() for _, e in group)
            literal = ''.join(term_tokens.MARKER.sub('', e['translation']).strip() for _, e in group)
            for key in sorted(find_keys(source, trie)):
                for domain, index, zh in terms[key]:
                    if zh in literal:
                        rows.append({'path': rel, 'id': ident, 'source_term': key, 'translation': zh,
                                     'domain': domain, 'variant': index, 'source': source,
                                     'literal': literal, 'entries': [i for i, _ in group]})
    return {'method': '在同一记录中按所有起点和长度查找词库日文，并在移除标记后的中文中寻找现译；词条相互重叠时均检查。',
            'limitations': '只生成语境候选，不证明同一实体；图鉴单字译名易产生普通词误报。未收录名称、异体、动态数据、跨标记的字面内容仍可能漏检。',
            'input_sha256': hashes,
            'glossary_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (term_tokens.ATLAS, term_tokens.INTERNAL)},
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
