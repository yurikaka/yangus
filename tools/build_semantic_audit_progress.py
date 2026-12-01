#!/usr/bin/env python3
"""Build a disjoint evidence inventory for the text-semantic audit plan.

The result counts resource positions and available historical evidence, never
claims that a position passed full semantic review. A referenced old report may
address only part of a sentence, and shared resources remain distinct positions.
"""
import collections
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    'baseline': 'reports/文本审查总基线r327.json',
    'index': 'reports/文本基线r327逐位置证据总索引.json',
    'queue': 'reports/文本r327分域审查批次清单.json',
    'flags': 'reports/文本历史判断标签及待证标记.json',
    'catalog': 'reports/历史审查报告格式与证据源目录.json',
    'subtitles': 'reports/字幕历史逐句复核范围与r327逐条比对.json',
    'extras': 'reports/字幕图片及历史反馈分域任务清单.json',
}
OUTPUT = ROOT / 'reports/文本语义审计计划进度快照.json'
FULL = {'replacement_candidates', 'current_records', 'additional', 'individual', 'shared',
        'three', 'exceptions', 'seven', 'shared_review_full'}
FRAGMENT = {'battle', 'items', 'shared_review_spans'}
RANGE = {'item_scope'}
KNOWN = FULL | FRAGMENT | RANGE


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def calculate(index, queue):
    positions = {}
    for row in index['位置']:
        key = (row['资源'], row['编号'])
        if key in positions:
            raise ValueError(f'duplicate index position: {key}')
        unknown = {k for k, v in row['证据'].items() if v and k not in KNOWN}
        if unknown:
            raise ValueError(f'unclassified evidence keys: {sorted(unknown)}')
        positions[key] = row
    assigned = set()
    domains = collections.defaultdict(collections.Counter)
    categories = collections.defaultdict(collections.Counter)
    for batch in queue['批次']:
        for item in batch['位置']:
            key = (batch['资源'], item['编号'])
            if key in assigned or key not in positions:
                raise ValueError(f'duplicate or unknown batch position: {key}')
            assigned.add(key)
            row = positions[key]
            keys = {k for k, v in row['证据'].items() if v}
            status = ('完整字节定位证据' if keys & FULL else '仅片段匹配' if keys & FRAGMENT
                      else '仅历史范围' if keys & RANGE else '未映射证据')
            domains[batch['工作队列']][status] += 1
            categories[row['类别']][status] += 1
    if assigned != positions.keys():
        raise ValueError(f'unassigned index positions: {len(positions.keys() - assigned)}')
    return {'总位置': len(positions),
            '按队列': {key: dict(value) for key, value in sorted(domains.items())},
            '按资源类别': {key: dict(value) for key, value in sorted(categories.items())},
            '批次状态': dict(collections.Counter(b['状态'] for b in queue['批次']))}


def validate_subtitles(baseline_rows, evidence_rows):
    baseline = {}
    for row in baseline_rows:
        key = (row['脚本'], row['序号'])
        if key in baseline:
            raise ValueError(f'duplicate baseline subtitle: {key}')
        baseline[key] = row
    seen = set()
    for row in evidence_rows:
        key = (row['脚本'], row['序号'])
        if key in seen or key not in baseline:
            raise ValueError(f'duplicate or unknown subtitle evidence: {key}')
        seen.add(key)
        current = baseline[key]
        if any(row.get(a) != current.get(b) for a, b in (('当前帧', '开始帧'), ('当前日文', '日文'), ('当前译文', '中文'))):
            raise ValueError(f'subtitle evidence differs from baseline: {key}')
    if seen != baseline.keys():
        raise ValueError('subtitle evidence does not cover baseline')
    return collections.Counter(row['状态'] for row in evidence_rows)


def main():
    raw = {k: (ROOT / p).read_bytes() for k, p in FILES.items()}
    data = {k: json.loads(v) for k, v in raw.items()}
    baseline_sha = sha(raw['baseline'])
    queue = data['queue']
    if (queue['基线SHA256'] != baseline_sha or queue['逐位置索引SHA256'] != sha(raw['index'])
            or queue['待证标记SHA256'] != sha(raw['flags'])
            or data['index']['基线SHA256'] != baseline_sha
            or data['flags']['总索引SHA256'] != sha(raw['index'])
            or data['subtitles']['总基线SHA256'] != baseline_sha):
        raise ValueError('baseline, index, flags, queue or subtitle evidence is stale')
    for source in data['index']['证据文件SHA256'].values():
        path = ROOT / source['路径']
        if not path.is_file() or sha(path.read_bytes()) != source['SHA256']:
            raise ValueError(f'indexed evidence missing or changed: {path}')
    calculated = calculate(data['index'], queue)
    paths = [e['路径'] for e in data['catalog']['报告']]
    tracked = set(subprocess.check_output(['git', 'ls-files', '-z', '--', *paths], cwd=ROOT).decode().split('\0'))
    source_counts = collections.Counter()
    untracked = []
    for entry in data['catalog']['报告']:
        path = ROOT / entry['路径']
        if not path.is_file():
            source_counts['缺失'] += 1
        elif sha(path.read_bytes()) != entry['SHA256']:
            source_counts['哈希变化'] += 1
        else:
            source_counts['存在且哈希一致'] += 1
        if entry['路径'] in tracked:
            source_counts['已纳入Git'] += 1
        else:
            untracked.append(entry['路径'])
    source_counts['未纳入Git'] = len(untracked)
    for path, digest in data['subtitles']['来源报告SHA256'].items():
        source = ROOT / path
        if not source.is_file() or sha(source.read_bytes()) != digest:
            raise ValueError(f'subtitle review source missing or changed: {path}')
    subtitle = data['subtitles']['统计']
    subtitle_counts = validate_subtitles(data['baseline']['字幕'], data['subtitles']['项目'])
    for status, count in subtitle_counts.items():
        if subtitle.get(status) != count:
            raise ValueError(f'subtitle status count mismatch: {status}')
    result = {
        '方法': '以资源+编号为唯一键，完整字节定位、仅片段匹配、仅范围、未映射按优先顺序互斥统计；这些是证据状态而非语义完成状态。',
        '限制': ['完整字节定位仍可能只判断了局部问题，不能当成整句审查通过。',
                 '未映射不代表未审；当前无统一可信的逐句完成率。',
                 '资源副本、占位、控制数据及玩家输入均未从分母自动剔除。',
                 '来源目录只覆盖其列明的顶层报告；未跟踪文件当前存在不代表可随提交重现。',
                 '字幕是历史范围证据，音频同步、时长和显示另行核查。'],
        'input_sha256': {FILES[k]: sha(v) for k, v in raw.items()},
        '基线ISO_SHA256': data['baseline']['构建ISO_SHA256'],
        '消息证据状态': calculated,
        '原始标签线索': data['flags']['统计'],
        '字幕历史范围': subtitle,
        '分域附加任务': data['extras']['统计'],
        '历史报告目录': {'目录报告数': len(paths), **dict(source_counts), '未纳入Git路径': sorted(untracked)},
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'消息证据状态': calculated, '历史报告': dict(source_counts), '字幕': subtitle}, ensure_ascii=False))


if __name__ == '__main__':
    main()
