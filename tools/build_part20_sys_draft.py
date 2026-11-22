#!/usr/bin/env python3
"""Append the 84: group (memory card / save / system messages, 80 records)
to translation/battle_messages_draft.json.

Span translations follow the dump order of each record's candidate_text.
Gap particles after variables/icons ((PS2)を etc.) are handled by raw byte
edits with GAP_DEFAULT; every 84: gap was reviewed and needs no overrides
(を/が/は/に -> delete, の -> 的; the ASCII space left in some gaps is
cosmetic and untouched). Variable positions are kept; wording is arranged
around them (スロット1のメモリーカード -> 卡槽1的记忆卡).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import message_table
from build_battle_messages_draft import GAP_DEFAULT, assert_no_japanese, find_particles

T = {}
def t(mid, *spans):
    T[mid] = list(spans)

t('84:0000', '卡槽', '的记忆卡', '正在检查。', '记忆卡', '请勿拔出。')
t('84:0001', '卡槽', '中的记忆卡', '没有正确插入。')
t('84:0002', '卡槽', '的记忆卡', '尚未格式化。')
t('84:0003', '请将已格式化的记忆卡', '插入卡槽', '，', '然后按●键。')
t('84:0004', '卡槽', '的记忆卡', '已经格式化过了。')
t('84:0005', '卡槽', '的记忆卡', '正在格式化。', '记忆卡', '请勿拔出。')
t('84:0006', '格式化失败。')
t('84:0007', '格式化完成。')
t('84:0008', '卡槽', '的记忆卡', '中', '没有《少年杨格斯与不可思议的迷宫》的', '存档数据。')
t('84:0009', '卡槽', '的记忆卡', '存档数据可能已损坏。')
t('84:0010', '卡槽', '的记忆卡', '没有正确的《少年杨格斯与不可思议的迷宫》', '存档数据。')
t('84:0011', '记录失败。', '要再记录一次吗？')
t('84:0012', '冒险之书', '正在写入卡槽', '的记忆卡', '。', '记忆卡', '请勿拔出。')
t('84:0013', '冒险之书', '记录了冒险。')
t('84:0014', '要继续冒险吗？')
t('84:0015', '辛苦了。', '请就这样关闭电源。')
t('84:0016', '特鲁尼克「唔，记录好像失败了。', '　要再记录一次试试吗？')
t('84:0017', '特鲁尼克「还要继续冒险吗？')
t('84:0018', '特鲁尼克「也是，休息也很重要。', '　那就好好休息吧。')
t('84:0019', '特鲁尼克「知道了。你要继续冒险啊。', '　加油啊，杨格斯。')
t('84:0020', '特鲁尼克「不记录吗。', '　这也是你的自由。')
t('84:0021', '冒险之书', '记录了通关数据。')
t('84:0022', '在没有记忆卡', '的情况下', '，要直接开始游戏吗？')
t('84:0023', '卡槽', '的记忆卡', '剩余容量不足。')
t('84:0024', '要玩《少年杨格斯与不可思议的迷宫》，', '需要剩余容量在', '', '以上的记忆卡', '。')
t('84:0025', '卡槽', '中插入记忆卡', '，', '然后按●键。')
t('84:0026', '卡槽', '的记忆卡', '将创建《少年杨格斯与不可思议的迷宫》的', '存档数据。可以吗？')
t('84:0027', '要玩《少年杨格斯与不可思议的迷宫》，', '需要在记忆卡', '中创建存档数据。')
t('84:0028', '《少年杨格斯与不可思议的迷宫》的', '存档数据已经存在，', '不再创建存档数据。')
t('84:0029', '卡槽', '的记忆卡', '要格式化吗？')
t('84:0030', '卡槽', '的记忆卡', '正在创建存档数据。', '记忆卡', '请勿拔出。')
t('84:0031', '《少年杨格斯与不可思议的迷宫》的', '存档数据创建失败。')
t('84:0032', '要再试一次', '创建存档数据吗？')
t('84:0033', '《少年杨格斯与不可思议的迷宫》的', '存档数据创建完成。')
t('84:0034', '要玩《少年杨格斯与不可思议的迷宫》，', '需要记忆卡', '。')
t('84:0035', '卡槽', '的冒险之书', '正在读取。', '记忆卡', '请勿拔出。')
t('84:0036', '冒险之书', '读取失败。')
t('84:0037', '要重新', '读取冒险之书', '吗？')
t('84:0038', '冒险之书', '读取完毕。')
t('84:0039', '这份冒险之书的数据', '不是正常中断冒险的数据。', '将视为冒险失败，', '返回地面。')
t('84:0040', '给开始新冒险的冒险之书', '取个名字吧。', '（４个字符以内）')
t('84:0041', '由于没有给冒险之书', '命名，', '已取消创建冒险之书。')
t('84:0042', '不能使用这个名字')
t('84:0043', '，可以吗？')
t('84:0044', '这个名字的冒险之书已经存在。', '用相同的名字也可以吗？')
t('84:0045', '的名字将冒险之书', '以「从头开始」的状态创建。', '可以吗？')
t('84:0046', '已中止', '冒险之书的创建。')
t('84:0047', '冒险之书', '正在设置为', '「从头开始」的状态。', '记忆卡', '请勿拔出。')
t('84:0048', '冒险之书的设置失败。')
t('84:0049', '要重新', '设置冒险之书吗？')
t('84:0050', '冒险之书', '将从剧情的最初', '开始《少年杨格斯', '与不可思议的迷宫》。')
t('84:0051', '冒险之书', '将被初始化。', '可以吗？')
t('84:0052', '卡槽', '的冒险之书', '正在初始化。', '记忆卡', '请勿拔出。')
t('84:0053', '冒险之书', '初始化失败。')
t('84:0054', '要再试一次', '冒险之书', '初始化吗？')
t('84:0055', '冒险之书', '初始化完毕。')
t('84:0056', '要初始化的冒险之书', '不存在。')
t('84:0057', '手柄', '没有插入。', '请将手柄', '正确插入', '手柄端子１。')
t('84:0058', '没有插入', '正确的手柄。', '请将正确的手柄', '插入', '手柄端子１。')
t('84:0059', '走下楼梯后，', '将把当前的冒险', '记录到冒险之书，', '并中断冒险。', '可以吗？')
t('84:0060', '的能力', '，请让它忘掉。')
t('84:0061', '真的要忘掉吗？')
t('84:0062', '这些', '能力', '真的要忘掉吗？')
t('84:0063', '请选择', '目的地。')
t('84:0064', '，要前往吗？')
t('84:0065', '牧舍名册中', '有未登记的', '伙伴魔物。')
t('84:0066', '牧舍名册中', '未登记的', '伙伴魔物', '在迷宫中力尽后', '会迷路，', '无法回到牧舍。')
t('84:0067', '带着未登记的', '伙伴魔物，', '就这样前往', '迷宫吗？')
t('84:0068', '放弃冒险', '就等于', '冒险失败。', '要放弃本次冒险，', '返回地面', '吗？')
t('84:0069', '真的要', '扔掉', '吗？')
t('84:0070', '那些道具', '真的要', '扔掉', '吗？')
t('84:0071', '扔掉了', '道具。')
t('84:0072', '不能扔掉装有伙伴的壶！', '请把伙伴寄放到牧舍，', '或把伙伴从壶里放出来后，', '再选择「丢弃」。')
t('84:0073', '将把「设置」中', '指定的内容', '全部', '恢复到', '初始状态。', '可以吗？')
t('84:0074', '「设置」', '已恢复到', '初始状态。')
t('84:0075', '继续推进的话，', '将在不记录的情况下', '结束游戏。')
t('84:0076', '要再', '记录一次吗？')
t('84:0077', '请在主机的浏览器画面中', '删除后，', '重新创建', '存档数据。')
t('84:0078', '就这样开始游戏吗？')
t('84:0079', '在游戏中记录时，', '只能记录到', '本次创建的冒险之书中，', '请注意。')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--table', type=Path, default=Path('build/part21-rest-v1/4767.bin'))
    p.add_argument('--base', type=Path, default=Path('translation/battle_messages_draft.json'))
    p.add_argument('--output', type=Path, default=Path('translation/battle_messages_draft.json'))
    a = p.parse_args()
    parsed = message_table.parse(a.table.read_bytes())
    g84 = [m for m in parsed['messages'] if m['id'].startswith('84:')]
    base = json.loads(a.base.read_text(encoding='utf-8'))
    done = {e['id'] for e in base}
    todo = {m['id'] for m in g84} - done
    if todo != set(T):
        raise SystemExit('mapping mismatch: missing=%s extra=%s' % (sorted(todo - set(T)), sorted(set(T) - todo)))
    by_id = {m['id']: m for m in g84}
    out = list(base)
    raw_edits = 0
    for mid in sorted(todo):
        record = by_id[mid]
        spans = [s['text'] for s in record['candidate_text']]
        translations = T[mid]
        if len(spans) != len(translations):
            raise SystemExit('span count mismatch at %s: %d vs %d' % (mid, len(spans), len(translations)))
        for i, (source, translation) in enumerate(zip(spans, translations)):
            assert_no_japanese(translation, mid)
            out.append({'id': mid, 'span': i, 'source': source, 'translation': translation})
        found = find_particles(record)
        for offset, particle in found:
            replacement = GAP_DEFAULT[particle]
            assert_no_japanese(replacement, mid)
            out.append({'id': mid, 'offset': offset, 'source_hex': particle.encode('utf-8').hex(), 'translation': replacement})
            raw_edits += 1
    a.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('base %d + new %d (incl %d raw gap edits) = %d entries' % (len(base), len(out) - len(base), raw_edits, len(out)))


if __name__ == '__main__':
    main()
