#!/usr/bin/env python3
"""Verify the saved DQM3 Japanese/Chinese join against its source snapshots."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOTS = ROOT / 'reports/图鉴来源快照'


def main():
    raw = json.loads((SNAPSHOTS / 'DQM3多语言原始数据.json').read_text(encoding='utf-8'))
    query = json.loads((SNAPSHOTS / 'DQM3中文编号查询.json').read_text(encoding='utf-8'))
    chinese = {}
    for value in query['query']['results'].values():
        for number in value['printouts'].get('编号', []):
            if str(number).isdigit():
                number = int(number)
                if number in chinese:
                    raise ValueError(f'duplicate Chinese atlas number: {number}')
                chinese[number] = value['fulltext']
    expected = []
    seen = set()
    for entry in raw:
        number = entry.get('Number')
        if number is None:
            continue
        if number in seen:
            raise ValueError(f'duplicate Japanese atlas number: {number}')
        seen.add(number)
        if number not in chinese or not entry.get('JapaneseName'):
            raise ValueError(f'missing bilingual atlas data: {number}')
        expected.append({'number': number, 'ja': entry['JapaneseName'],
                         'zh': chinese[number], 'english': entry['Name']})
    joined = json.loads((ROOT / 'reports/DQM3编号日中对照.json').read_text(encoding='utf-8'))['entries']
    if joined != expected:
        raise ValueError('saved DQM3 join differs from source snapshots')
    print(f'Verified {len(joined)} DQM3 entries against saved source snapshots')


if __name__ == '__main__':
    main()
