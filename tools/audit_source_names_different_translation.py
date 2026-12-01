#!/usr/bin/env python3
"""List source-name matches whose term and current translations are absent.

Candidates need human review: matches include substrings, ordinary words,
pronouns, descriptions and names embedded inside different complete names.
"""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
import audit_overlapping_literal_terms
import term_tokens
import tokenize_terminology

ROOT = Path(__file__).resolve().parent.parent


def has_substantial_variant(text, variants):
    return any(len(variant) >= 2 and variant in text for variant in variants)


def dependencies(text, registry):
    result = set()
    def visit(value, stack):
        for marker in term_tokens.MARKER.finditer(value):
            domain, key, index, _, _, _ = marker.groups()
            item = (domain, key, int(index or 0))
            if item in stack:
                raise ValueError(f'cyclic terminology reference: {domain}:{key}')
            result.add((domain, key))
            visit(registry[domain][key][item[2]], stack | {item})
    visit(text, set())
    return result


def scan(minimum_length=3):
    registry = term_tokens.load_registry()
    terms = collections.defaultdict(list)
    for domain, items in registry.items():
        for key, values in items.items():
            if len(key) < minimum_length or ':' in key or (domain == 'internal' and key in registry['atlas']):
                continue
            terms[key].append((domain, [term_tokens.expand(v, registry) for v in values]))
    trie = audit_overlapping_literal_terms.build_trie(terms)
    hashes = {}
    rows = []
    for path in tokenize_terminology.paths():
        raw = path.read_bytes()
        rel = str(path.relative_to(ROOT))
        hashes[rel] = hashlib.sha256(raw).hexdigest()
        groups = collections.defaultdict(list)
        for index, entry in enumerate(json.loads(raw)):
            if not isinstance(entry, dict):
                continue
            if isinstance(entry.get('source'), str) and isinstance(entry.get('translation'), str):
                ident = entry.get('id') or f'#{index}'
                groups[ident].append((index, entry))
        for ident, group in groups.items():
            source = re.sub(r'\s+', '', ''.join(e['source'] for _, e in group))
            tagged = ''.join(e['translation'] for _, e in group)
            translated = term_tokens.expand(tagged, registry)
            bound = dependencies(tagged, registry)
            for key in sorted(audit_overlapping_literal_terms.find_keys(source, trie)):
                for domain, variants in terms[key]:
                    # One-character variants such as “累” are too common to
                    # suppress candidates merely because they occur nearby.
                    if (domain, key) in bound or has_substantial_variant(translated, variants):
                        continue
                    rows.append({'path': rel, 'id': ident, 'entries': [i for i, _ in group],
                                 'source_term': key, 'domain': domain, 'variants': variants,
                                 'source': source, 'translation': translated, 'tagged': tagged})
    return {'method': f'逐记录拼接原文并移除空白，查找不少于{minimum_length}个字符的全部图鉴及内部词条；排除当前记录已引用该词或包含不少于两字的现译变体的情况。',
            'limitations': f'候选不等于遗漏：可能是普通词、代词、不同完整名称的子串或跨词重叠。未收录名称、短于{minimum_length}个字符的词、异体、动态字节、空白不同的译文以及恰好含现译但未绑定的情况可能漏检；不扫描含冒号的内部编号或虚拟词条。须逐项核实。',
            'input_sha256': hashes,
            'glossary_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (term_tokens.ATLAS, term_tokens.INTERNAL)},
            'count': len(rows), 'candidates': rows}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--minimum-length', type=int, default=3, choices=(2, 3))
    args = parser.parse_args()
    result = scan(args.minimum_length)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('candidates', result['count'])


if __name__ == '__main__':
    main()
