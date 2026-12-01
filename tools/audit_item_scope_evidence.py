#!/usr/bin/env python3
"""Inventory current item-name evidence without deciding whether names are proper."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
ITEMS = term_tokens.INTERNAL
REFERENCE = ROOT / 'translation/glossary_official.tsv'
OUTPUT = ROOT / 'reports/道具术语范围来源复核清单.json'
DECISIONS = ROOT / 'reports/道具术语范围逐项决定.json'


def audit(glossary, rows, registry, decisions=()):
    decisions = list(decisions)
    by_source = {entry['source']: entry for entry in decisions}
    if len(by_source) != len(decisions):
        raise ValueError('duplicate item scope decision')
    references = collections.defaultdict(list)
    for row in rows:
        if len(row) >= 7 and row[0] == 'item':
            references[row[1]].append({'status': row[5], 'url': row[6], 'english': row[2], 'chinese': row[3]})
    result = []
    for entry in glossary['entries']:
        if entry.get('category') != '道具':
            continue
        markers = []
        for variant, value in enumerate(entry.get('translations', [])):
            for match in term_tokens.MARKER.finditer(value):
                markers.append({'variant': variant, 'domain': match.group(1), 'source': match.group(2),
                                'valid': match.group(2) in registry[match.group(1)]})
        snapshot = {'source': entry['source'], 'translations': entry.get('translations', []),
                    'references': references[entry['source']], 'nested_terms': markers}
        decision = by_source.get(entry['source'])
        current = bool(decision and decision.get('decision') in {'保留', '待核实'} and decision.get('reason')
                       and all(decision.get(k) == v for k, v in snapshot.items())
                       and all(marker['valid'] for marker in markers))
        accepted = current and decision['decision'] == '保留'
        result.append({**snapshot, 'scope_decision': '人工确认保留' if accepted else '待逐项判断',
                       'reason': decision['reason'] if current else '',
                       'decision_stale': bool(decision and not current)})
    return result


def main():
    raw = ITEMS.read_bytes()
    ref = REFERENCE.read_bytes()
    rows = list(csv.reader(ref.decode('utf-8').splitlines(), delimiter='\t'))
    decision_raw = DECISIONS.read_bytes()
    entries = audit(json.loads(raw), rows, term_tokens.load_registry(), json.loads(decision_raw)['entries'])
    result = {'method': '逐条列出当前道具词条、原有外部来源状态和嵌套术语；不自动判断是否符合专名范围。',
              'limitations': '来源未找到不证明不是DQ专名；有来源、包含专名或存在于游戏名称表也不足以单独判定完整名称的范围。',
              'input_sha256': {str(ITEMS.relative_to(ROOT)): hashlib.sha256(raw).hexdigest(),
                               str(REFERENCE.relative_to(ROOT)): hashlib.sha256(ref).hexdigest(),
                               str(DECISIONS.relative_to(ROOT)): hashlib.sha256(decision_raw).hexdigest(),
                               str(term_tokens.ATLAS.relative_to(ROOT)): hashlib.sha256(term_tokens.ATLAS.read_bytes()).hexdigest()},
              'count': len(entries), 'decisions': dict(collections.Counter(e['scope_decision'] for e in entries)), 'entries': entries}
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'count': len(entries), 'invalid_nested': sum(not m['valid'] for e in entries for m in e['nested_terms'])}, ensure_ascii=False))


if __name__ == '__main__':
    main()
