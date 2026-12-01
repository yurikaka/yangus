#!/usr/bin/env python3
"""Verify atlas reference identity against existing local source extracts."""
import collections
import hashlib
import json
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {'DQM4': ROOT / 'reports/DQM4怪物日中图鉴.json',
           'DQM3': ROOT / 'reports/DQM3编号日中对照.json',
           'DQTACT': ROOT / 'reports/dqtact图鉴名称提取.json'}
OUTPUT = ROOT / 'reports/怪物图鉴范围来源身份复核.json'


def audit(atlas, sources):
    indexes = {}
    for name, rows in sources.items():
        index = collections.defaultdict(list)
        for row in rows:
            index[row.get('ja')].append(row)
        indexes[name] = index
    results = []
    for entry in atlas:
        basis = entry.get('basis')
        name = 'DQTACT' if basis == 'DQTACT（与当前译名一致）' else basis
        if name not in indexes:
            corroborated = []
            for candidate, index in indexes.items():
                refs = entry.get('references', {}).get(candidate, [])
                rows = index.get(entry['source'], [])
                if any(a.get('zh') == b.get('zh') and bool(a.get('zh'))
                       and (a.get('number') == b.get('number') if candidate == 'DQM3' else a.get('url') == b.get('url') and bool(a.get('url')))
                       and (candidate != 'DQM4' or a.get('has_chinese') is True)
                       for a in rows for b in refs):
                    corroborated.append(candidate)
            results.append({'source': entry['source'], 'basis': basis, 'status': '其他依据待核对',
                            'corroborating_name_sources': corroborated})
            continue
        refs = entry.get('references', {}).get(name, [])
        rows = indexes[name].get(entry['source'], [])
        matched = any(a.get('zh') == b.get('zh') and bool(a.get('zh'))
                      and (a.get('number') == b.get('number') if name == 'DQM3' else a.get('url') == b.get('url') and bool(a.get('url')))
                      and (name != 'DQM4' or a.get('has_chinese') is True)
                      for a in rows for b in refs)
        results.append({'source': entry['source'], 'basis': basis,
                        'status': '来源日文及中文记录匹配' if matched else '来源待核对'})
    return results


def main():
    atlas = term_tokens.ATLAS.read_bytes()
    source_bytes = {name: path.read_bytes() for name, path in SOURCES.items()}
    sources = {name: json.loads(raw)['entries'] for name, raw in source_bytes.items()}
    entries = audit(json.loads(atlas)['entries'], sources)
    counts = dict(collections.Counter(e['status'] for e in entries))
    report = {'method': '按图鉴日文名精确关联；DQM3核对编号和中文，DQM4及DQTACT核对链接和中文；DQM4还要求来源确有中文。',
              'limitations': '只验证现有摘录与词条来源记录的身份一致，不验证来源抓取过程、译名是否官方或当前译文是否准确；其他依据单独列出。',
              'input_sha256': {str(term_tokens.ATLAS.relative_to(ROOT)): hashlib.sha256(atlas).hexdigest(),
                               **{str(SOURCES[n].relative_to(ROOT)): hashlib.sha256(b).hexdigest() for n, b in source_bytes.items()}},
              'counts': counts, 'entries': entries}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(counts, ensure_ascii=False))
    if counts.get('来源待核对', 0):
        raise SystemExit('atlas source identities require review')


if __name__ == '__main__':
    main()
