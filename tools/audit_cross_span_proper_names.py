#!/usr/bin/env python3
"""Find literal known proper names split over adjacent structured spans."""
import collections
import hashlib
import json
from pathlib import Path
import audit_literal_proper_names
import term_tokens
import tokenize_terminology

ROOT = Path(__file__).resolve().parent.parent


def split_matches(left, right, by_first):
    # Keep marker boundaries opaque: stripping markers would join unrelated text.
    left = term_tokens.MARKER.sub('\0', left).rsplit('\0', 1)[-1].rstrip()
    right = term_tokens.MARKER.sub('\0', right).split('\0', 1)[0].lstrip()
    text = left + right
    boundary = len(left)
    found = []
    for pos, ch in enumerate(left):
        for word in by_first.get(ch, ()):
            if pos < boundary < pos + len(word) and text.startswith(word, pos):
                found.append(word)
    return found


def audit():
    registry = term_tokens.load_registry()
    glossary = json.loads(term_tokens.INTERNAL.read_text(encoding='utf-8'))
    proper = {e['source'] for e in glossary['entries'] if e.get('category') in audit_literal_proper_names.CATEGORIES}
    names = collections.defaultdict(set)
    for domain, terms in registry.items():
        for source, variants in terms.items():
            if domain == 'internal' and (source not in proper or source in registry['atlas']):
                continue
            for i, value in enumerate(variants):
                zh = term_tokens.expand(value, registry)
                if len(zh) >= 2:
                    names[zh].add((domain, source, i))
    by_first = collections.defaultdict(list)
    for word in names:
        by_first[word[0]].append(word)
    hits, hashes = [], {}
    for path in tokenize_terminology.paths():
        raw = path.read_bytes()
        name = str(path.relative_to(ROOT))
        hashes[name] = hashlib.sha256(raw).hexdigest()
        rows = json.loads(raw)
        for i, (left, right) in enumerate(zip(rows, rows[1:])):
            if not isinstance(left, dict) or not isinstance(right, dict):
                continue
            if left.get('id') is None or left.get('id') != right.get('id'):
                continue
            if not isinstance(left.get('translation'), str) or not isinstance(right.get('translation'), str):
                continue
            for word in split_matches(left['translation'], right['translation'], by_first):
                hits.append({'path': name, 'id': left['id'], 'entries': [i, i + 1], 'literal': word,
                             'candidates': sorted(names[word]), 'source': [left.get('source'), right.get('source')]})
    return {'method': '在同记录相邻片段的非标记中文边界查找已登记专名；忽略边界空白但保留标记屏障。',
            'limitations': '仅生成候选；不覆盖未入库名称、单字译名、三个以上片段及跨记录引用，空白不一定在画面中可忽略。',
            'input_sha256': hashes,
            'glossary_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (term_tokens.ATLAS, term_tokens.INTERNAL)},
            'count': len(hits), 'candidates': hits}


def main():
    result = audit()
    (ROOT / 'reports/相邻片段中文字面专名扫描.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('candidates', result['count'])


if __name__ == '__main__':
    main()
