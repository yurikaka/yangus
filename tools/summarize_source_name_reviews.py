#!/usr/bin/env python3
"""Merge current name candidates with reviewed decisions, invalidating drift."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CURRENT = ROOT / 'reports/原文含名称但译文异写候选.json'
REPEAT = ROOT / 'reports/原文异写候选重复语境逐项判断.json'
ATLAS = ROOT / 'reports/图鉴原文含名而译文异写候选逐项判断.json'
CONTEXT = ROOT / 'reports/原文异写候选称谓子串逐项判断.json'


def key(path, ident, term, entries):
    return (path, ident, term, tuple(entries))


def summarize(current, repeat, atlas, context=None):
    new = {key(r['path'], r['id'], r['source_term'], r['entries']): r for r in repeat['decisions']}
    if context:
        for r in context['decisions']:
            ident = key(r['path'], r['id'], r['source_term'], r['entries'])
            if ident in new:
                raise ValueError(f'duplicate review: {ident}')
            new[ident] = r
    old = {key(r['文件'], r['id'], r['匹配日文'], r['条目位置']): r for r in atlas['候选']}
    rows = []
    for r in current['candidates']:
        ident = key(r['path'], r['id'], r['source_term'], r['entries'])
        status, reason, basis = '未判断', '', ''
        n = new.get(ident)
        o = old.get(ident) if r['domain'] == 'atlas' else None
        if n and n['domain'] == r['domain'] and n['source'] == r['source'] and n['translation'] == r['translation'] and n['tagged'] == r['tagged']:
            status, reason, basis = n['decision'], n['reason'], '语境逐项判断'
        elif o and o['原文'] == r['source'] and o['审查时译文'] == r['translation']:
            # Nickname conclusions require their independent marker to remain present.
            if o['决定'] != '已独立绑定' or '怪物预设昵称:' in r['tagged']:
                status, reason, basis = o['决定'], o['原因'], '图鉴异写逐项判断'
        rows.append({'path': r['path'], 'id': r['id'], 'entries': r['entries'], 'domain': r['domain'],
                     'source_term': r['source_term'], 'decision': status, 'reason': reason, 'basis': basis})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inputs = [CURRENT, REPEAT, ATLAS, CONTEXT]
    data = [json.loads(p.read_text(encoding='utf-8')) for p in inputs]
    rows = summarize(*data)
    result = {'method': '按文件、记录、位置和源词对应已有判断；原文或译文变化时失效，重复语境判断还要求标记文本一致。',
              'limitations': '只汇总本次扫描候选；不能证明扫描范围以外的专名均已覆盖。待语境证据不能视为已排除。',
              'input_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
              'count': dict(collections.Counter(r['decision'] for r in rows)), 'entries': rows}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(result['count'])


if __name__ == '__main__':
    main()
