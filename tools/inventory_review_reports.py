#!/usr/bin/env python3
"""Catalog local report schemas without treating their contents as decisions."""
import argparse
import collections
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; choose another path.')
    entries, errors = [], []
    counts = collections.Counter()
    for path in sorted(Path('reports').glob('*.json')):
        if path == args.output or path.name == '历史审查报告格式与证据源目录.json' or path.name.startswith('文本审查'):
            continue
        try:
            raw = path.read_bytes()
            data = json.loads(raw)
        except (OSError, ValueError) as exc:
            errors.append({'路径': str(path), '原因': type(exc).__name__})
            continue
        arrays = []
        if isinstance(data, dict):
            for key, value in data.items():
                if not isinstance(value, list) or not value or not all(isinstance(x, dict) for x in value):
                    continue
                fields = collections.Counter(k for row in value for k in row)
                arrays.append({'字段': key, '条数': len(value), '项字段出现次数': dict(sorted(fields.items()))})
        entries.append({'路径': str(path), 'SHA256': hashlib.sha256(raw).hexdigest(),
                        '顶层类型': type(data).__name__, '逐项数组': arrays})
        counts['报告文件'] += 1
        counts['含字典数组报告'] += bool(arrays)
    result = {'范围': 'reports目录顶层JSON，排除文本审查基线及其映射；不遍历子目录或非JSON报告。',
              '方法': '只盘点顶层字典数组及字段出现频次，保留文件哈希；没有推断报告范围、审查质量或适用性。',
              '限制': '数组可能是候选、变更或证据而非结论；无数组不代表没有审查记录。需要按格式人工确认映射规则。',
              '统计': {**counts, '读取失败': len(errors)}, '读取失败': errors, '报告': entries}
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, separators=(',', ':'))
        stream.write('\n')
    print(json.dumps(result['统计'], ensure_ascii=False))


if __name__ == '__main__':
    main()
