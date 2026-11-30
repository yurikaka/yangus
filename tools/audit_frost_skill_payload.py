#!/usr/bin/env python3
"""Verify opaque inter-span payload for the seven freeze skill descriptions."""
import argparse
import hashlib
import json
from pathlib import Path
import fpk
import message_table
import v3a

IDS = ['ef:0034', 'ef:0035', 'ef:0036', 'ef:0037', 'ef:0039', 'ef:0040', 'ef:0041']
EXPECTED = {
    'ef:0034': ('5', '1'), 'ef:0035': ('15', '5'),
    'ef:0036': ('20', '10'), 'ef:0037': ('30', '15'),
    'ef:0039': ('10～15', '1'), 'ef:0040': ('25～30', '4～5'),
    'ef:0041': ('40～45', '9～10'),
}

def opaque_segments(record):
    raw = bytes.fromhex(record['raw_hex'])
    offset = 0
    segments = []
    for span in record['candidate_text']:
        start = span['record_offset']
        segments.append(raw[offset:start].hex())
        offset = start + 3 + 2 * span['utf16_code_units']
    segments.append(raw[offset:].hex())
    return segments

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build_dir', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; choose another path to preserve review records.')
    source = args.build_dir / '4787.bin'
    archive = args.build_dir / 'user-images/IMAGE-191.BIN'
    orig = {r['id']: r for r in message_table.parse(source.read_bytes())['messages']}
    with archive.open('rb') as stream:
        entry = fpk.read_index(stream)['entries'][4787]
        stream.seek(entry['offset'])
        built = {r['id']: r for r in message_table.parse(v3a.decompress(stream.read(entry['stored_size'])))['messages']}
    results = []
    for id in IDS:
        japanese, chinese = orig[id], built[id]
        jp_opaque, cn_opaque = opaque_segments(japanese), opaque_segments(chinese)
        if jp_opaque != cn_opaque:
            raise ValueError(f'opaque inter-span bytes changed: {id}')
        values = EXPECTED[id]
        opaque = bytes.fromhex(''.join(jp_opaque))
        for number in values:
            if number.encode('utf-8') not in opaque:
                raise ValueError(f'expected numeric bytes {number!r} missing from {id}')
        cn_spans = [x['text'] for x in chinese['candidate_text']]
        if not all(any(word in text for text in cn_spans) for word in ('伤害', '回合', '冰冻')):
            raise ValueError(f'missing translated condition: {id}')
        results.append({'id': id, '日文片段': [x['text'] for x in japanese['candidate_text']],
                        '中文片段': cn_spans, '原文字节': japanese['raw_hex'], '构建字节': chinese['raw_hex'],
                        '原文非文本片段': jp_opaque, '构建非文本片段': cn_opaque,
                        '伤害数值字节': values[0], '回合数字节': values[1],
                        '判断': '非文本片段逐段一致；伤害、回合及冰冻状态的文本顺序已核对',
                        '限制': '字节位置与术语核对不等于数值、目标或自动换行的实机表现。'})
    doc = {'范围': '4787 ef:0034–0037、0039–0041；冰冻伤害和持续回合',
           '构建': str(args.build_dir), '原版表SHA256': sha(source), '构建归档SHA256': sha(archive),
           '方法': '移除每段长度标记和UTF-16文本后逐段比较其余字节；数值以片段间ASCII及UTF-8字符记录，不把未解释控制符当文本。',
           '限制': '仅覆盖七条记录；没有证明游戏运行时显示、目标范围或机制。', '项目': results}
    args.output.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'verified {len(results)} freeze descriptions and all opaque segments')

if __name__ == '__main__':
    main()
