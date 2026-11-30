#!/usr/bin/env python3
"""Map item-level reports that explicitly identify shared resource slots."""
import argparse
import collections
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; select a new output.')
    baseline = json.loads(args.baseline.read_text())
    lookup = {(p['资源'], p['编号']): g for g in baseline['消息组'] for p in g['位置']}
    evidence = collections.defaultdict(list)
    exceptions, sources = [], {}
    for path in sorted(Path('reports').glob('*.json')):
        try:
            report = json.loads(path.read_bytes())
        except (ValueError, OSError):
            continue
        if not isinstance(report, dict) or not isinstance(report.get('项目'), list):
            continue
        valid = []
        for item in report['项目']:
            if not isinstance(item, dict):
                continue
            slots = item.get('共享资源', item.get('同字节资源'))
            jp = item.get('日文字节', item.get('原版字节', item.get('原文字节')))
            cn = item.get('构建字节')
            ident, decision = item.get('编号'), item.get('判断')
            if not (isinstance(slots, list) and slots and all(isinstance(s, int) for s in slots)
                    and isinstance(jp, str) and isinstance(cn, str) and ident and decision):
                continue
            try:
                jp_hash, cn_hash = sha(bytes.fromhex(jp)), sha(bytes.fromhex(cn))
            except ValueError:
                continue
            valid.append(item)
            for slot in slots:
                key = (slot, ident)
                actual = lookup.get(key)
                if not actual or actual['原版记录SHA256'] != jp_hash or actual['构建记录SHA256'] != cn_hash:
                    exceptions.append({'报告': str(path), '资源': slot, '编号': ident,
                                       '原因': '基线无位置或完整双字节不一致'})
                    continue
                evidence[key].append({'报告': str(path), '判断': decision,
                                      '理由': item.get('理由', item.get('原因'))})
        if valid:
            sources[str(path)] = sha(path.read_bytes())
    rows = [{'资源': s, '编号': i, '原版记录SHA256': lookup[(s, i)]['原版记录SHA256'],
             '构建记录SHA256': lookup[(s, i)]['构建记录SHA256'], '证据': entries}
            for (s, i), entries in sorted(evidence.items())]
    result = {'基线SHA256': sha(args.baseline.read_bytes()), '报告SHA256': sources,
              '方法': '仅处理项目内明确给出共享资源列表、逐条判断与完整原版／构建字节的记录；逐位置核验双哈希。',
              '限制': '匹配仅表示有当前字节一致的历史判断，可能为待证或仅针对部分问题；不能视为完整语义审查。例外不等于错误，未匹配不代表未审。',
              '统计': {'报告数': len(sources), '匹配位置': len(rows), '匹配事件': sum(len(r['证据']) for r in rows), '例外': len(exceptions)},
              '例外': exceptions, '项目': rows}
    with args.output.open('x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(json.dumps(result['统计'], ensure_ascii=False))


if __name__ == '__main__':
    main()
