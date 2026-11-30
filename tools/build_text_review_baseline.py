#!/usr/bin/env python3
"""Inventory a verified build without treating coverage or equality as review."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import fpk
import message_table
import v3a


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('build', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; choose a new path to preserve the baseline.')
    archive = args.build / 'user-images/IMAGE-191.BIN'
    log = json.loads((args.build / 'build-log.json').read_text())
    groups = {}
    counts = collections.Counter()
    with archive.open('rb') as stream:
        index = fpk.read_index(stream)['entries']
        for slot in range(4742, 4789):
            category = '战斗' if slot == 4767 else '道具技能名册' if slot == 4787 else '菜单' if slot == 4788 else '场景'
            original_path = args.build / f'{slot}.bin'
            original = message_table.parse(original_path.read_bytes())['messages']
            entry = index[slot]
            stream.seek(entry['offset'])
            built = message_table.parse(v3a.decompress(stream.read(entry['stored_size'])))['messages']
            left = {r['id']: r for r in original}
            right = {r['id']: r for r in built}
            if len(left) != len(original) or len(right) != len(built) or left.keys() != right.keys():
                raise ValueError(f'slot {slot}: duplicate or mismatched IDs')
            for ident, before in left.items():
                after = right[ident]
                original_bytes, built_bytes = bytes.fromhex(before['raw_hex']), bytes.fromhex(after['raw_hex'])
                jp, cn = [x['text'] for x in before['candidate_text']], [x['text'] for x in after['candidate_text']]
                key = (category, digest(original_bytes), digest(built_bytes))
                # Full byte equality is only a grouping candidate; context and
                # applicability still require review before reusing a decision.
                group = groups.setdefault(key, {'类别': category, '原版记录SHA256': key[1], '构建记录SHA256': key[2],
                    '日文候选片段': jp, '中文候选片段': cn, '位置': [], '状态': '待分类', '证据': []})
                group['位置'].append({'资源': slot, '编号': ident})
                counts[category] += 1
    manifest_path = Path('translation/mov_scripts/manifest.json')
    manifest = json.loads(manifest_path.read_text())
    subtitles = []
    subtitle_sources = {}
    for name, relative in sorted(manifest.items()):
        path = (manifest_path.parent / relative).resolve()
        subtitle_sources[name] = {'路径': str(path.relative_to(Path.cwd())), 'SHA256': digest(path.read_bytes())}
        for ordinal, row in enumerate(json.loads(path.read_text()), 1):
            subtitles.append({'脚本': name, '序号': ordinal, '开始帧': row.get('start_frame'),
                              '持续帧': row.get('duration'), '日文': row.get('source'),
                              '中文': row.get('translation'), '状态': '待分类', '证据': []})
    with archive.open('rb') as stream:
        archive_sha = hashlib.file_digest(stream, 'sha256').hexdigest()
    result = {'基线': str(args.build), '构建ISO_SHA256': log['output_iso_sha256'],
        '归档SHA256': archive_sha, '字幕清单SHA256': digest(manifest_path.read_bytes()), '字幕源文件': subtitle_sources,
        '范围': '独立消息资源4742–4788的全部解析记录及登记的字幕脚本；154内镜像不重复计数。',
        '限制': '候选片段并非全部文本；数字、UTF-8、控制码及非文本记录均保留，待人工分类。全字节同组仅为可复核候选，非自动审查结论；不同上下文不得直接复用。未覆盖其他未知格式、图片文字或未登记字幕。',
        '统计': {'消息记录': dict(counts), '消息合计': sum(counts.values()), '同字节候选组': len(groups),
                 '字幕脚本': len(manifest), '字幕条目': len(subtitles)},
        '消息组': list(groups.values()), '字幕': subtitles}
    with args.output.open('x', encoding='utf-8') as out:
        json.dump(result, out, ensure_ascii=False, separators=(',', ':'))
        out.write('\n')
    print(json.dumps(result['统计'], ensure_ascii=False))


if __name__ == '__main__':
    main()
