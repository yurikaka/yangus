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

t('84:0000', '正在检查卡槽', '的记忆卡', '，请稍候。', '请勿拔出记忆卡', '。')
t('84:0001', '卡槽', '中的记忆卡', '未正确插入。')
t('84:0002', '卡槽', '的记忆卡', '尚未格式化。')
t('84:0003', '请将已格式化的记忆卡', '插入卡槽', '后，', '请按●键。')
t('84:0004', '卡槽', '的记忆卡', '已经格式化过了。')
t('84:0005', '正在格式化卡槽', '的记忆卡', '，请稍候。', '请勿拔出记忆卡', '。')
t('84:0006', '格式化失败。')
t('84:0007', '格式化完成。')
t('84:0008', '卡槽', '的记忆卡', '中', '没有《少年杨格斯与不可思议的迷宫》的', '存档数据。')
t('84:0009', '卡槽', '的记忆卡', '存档数据可能已损坏。')
t('84:0010', '卡槽', '的记忆卡', '未找到《少年杨格斯与不可思议的迷宫》的', '有效存档数据。')
t('84:0011', '存档失败。', '要重试吗？')
t('84:0012', '正在将冒险之书', '写入卡槽', '的记忆卡', '，请稍候。', '请勿拔出记忆卡', '。')
t('84:0013', '冒险之书', '已保存。')
t('84:0014', '要继续冒险吗？')
t('84:0015', '辛苦了。', '请关闭电源。')
t('84:0016', '特鲁尼克「唔，好像存档失败了。', '\u3000要再试一次吗？')
t('84:0017', '特鲁尼克「还要继续冒险吗？')
t('84:0018', '特鲁尼克「也是，休息也很重要。', '　那就好好休息吧。')
t('84:0019', '特鲁尼克「知道了。你要继续冒险啊。', '　加油啊，杨格斯。')
t('84:0020', '特鲁尼克「不存档吗？', '　这也是你的自由。')
t('84:0021', '冒险之书', '已保存通关数据。')
t('84:0022', '未插入记忆卡', '，', '要直接开始游戏吗？')
t('84:0023', '卡槽', '的记忆卡', '剩余容量不足。')
t('84:0024', '要玩《少年杨格斯与不可思议的迷宫》，', '请准备至少有', '可用空间的', '记忆卡', '。')
t('84:0025', '请在卡槽', '中插入记忆卡', '然后', '按●键。')
t('84:0026', '在卡槽', '的记忆卡', '将创建《少年杨格斯与不可思议的迷宫》的', '存档数据。可以吗？')
t('84:0027', '要玩《少年杨格斯与不可思议的迷宫》，', '需要在记忆卡', '中创建存档数据。')
t('84:0028', '《少年杨格斯与不可思议的迷宫》的', '存档数据已经存在，', '不再创建存档数据。')
t('84:0029', '卡槽', '的记忆卡', '要格式化这张卡吗？')
t('84:0030', '正在卡槽', '的记忆卡', '上创建存档数据。', '请勿拔出记忆卡', '。')
t('84:0031', '《少年杨格斯与不可思议的迷宫》的', '存档数据创建失败。')
t('84:0032', '要再次尝试', '创建存档数据吗？')
t('84:0033', '《少年杨格斯与不可思议的迷宫》的', '存档数据创建完成。')
t('84:0034', '要玩《少年杨格斯与不可思议的迷宫》，', '需要记忆卡', '。')
t('84:0035', '正在读取卡槽', '的冒险之书', '，请稍候。', '请勿拔出记忆卡', '。')
t('84:0036', '冒险之书', '读取失败。')
t('84:0037', '要重新', '读取冒险之书', '吗？')
t('84:0038', '冒险之书', '读取完毕。')
t('84:0039', '这份冒险之书的数据', '不是正常中断冒险的数据。', '将视为冒险失败，', '返回地面。')
t('84:0040', '请为新建的冒险之书', '取个喜欢的名字，', '最多４个字符。')
t('84:0041', '由于没有给冒险之书', '命名，', '已取消创建冒险之书。')
t('84:0042', '不能使用这个名字')
t('84:0043', '，可以吗？')
t('84:0044', '已有一本冒险之书使用这个名字。', '还要使用同一个名字吗？')
t('84:0045', '将作为新冒险之书', '的名称，从头开始冒险。', '可以吗？')
t('84:0046', '已取消', '创建冒险之书。')
t('84:0047', '正在将冒险之书', '设为', '「从头开始」的状态。', '请勿拔出记忆卡', '。')
t('84:0048', '冒险之书的设置失败。')
t('84:0049', '要重新', '设置冒险之书吗？')
t('84:0050', '冒险之书', '将从剧情开头', '在《少年杨格斯与不可思议的迷宫》中', '展开冒险。')
t('84:0051', '冒险之书', '将被初始化。', '可以吗？')
t('84:0052', '正在初始化卡槽', '的冒险之书', '，请稍候。', '请勿拔出记忆卡', '。')
t('84:0053', '冒险之书', '初始化失败。')
t('84:0054', '要重新执行', '冒险之书', '初始化吗？')
t('84:0055', '冒险之书', '初始化完毕。')
t('84:0056', '要初始化的冒险之书', '不存在。')
t('84:0057', '手柄', '没有插入。', '请将手柄', '正确插入', '手柄端子１。')
t('84:0058', '没有插入', '正确的手柄。', '请将正确的手柄', '插入', '手柄端子１。')
t('84:0059', '走下楼梯后，', '会将当前进度', '保存到冒险之书，', '并中断冒险。', '可以吗？')
t('84:0060', '的能力', '，请让它忘掉。')
t('84:0061', '真的要忘掉吗？')
t('84:0062', '这些', '能力', '真的要忘掉吗？')
t('84:0063', '请选择', '目的地。')
t('84:0064', '要前往吗？')
t('84:0065', '你带着', '尚未登记到牧舍名册的', '伙伴魔物。')
t('84:0066', '尚未登记到', '牧舍名册的', '伙伴魔物', '在迷宫中倒下后', '会走失，', '无法回到牧舍。')
t('84:0067', '带着未登记的', '伙伴魔物，', '就这样前往', '迷宫吗？')
t('84:0068', '放弃冒险', '就等于', '冒险失败。', '要放弃本次冒险，', '返回地面', '吗？')
t('84:0069', '真的要', '丢弃', '吗？')
t('84:0070', '那些道具', '真的要', '丢弃', '吗？')
t('84:0071', '已丢弃', '道具。')
t('84:0072', '不能丢弃装有伙伴的壶！', '请先把伙伴寄放到牧舍，', '或把伙伴从壶里放出来，', '再选择「丢弃」。')
t('84:0073', '将把「设置」中', '指定的内容', '全部', '恢复到', '初始状态。', '可以吗？')
t('84:0074', '「设置」', '已恢复到', '初始状态。')
t('84:0075', '如果继续，', '就会在未保存进度的情况下', '退出游戏。')
t('84:0076', '要再试一次', '保存进度吗？')
t('84:0077', '主机的浏览器界面中，', '请先删除原有存档数据，', '然后重新', '创建存档数据。')
t('84:0078', '就这样开始游戏吗？')
t('84:0079', '请注意，', '在游戏中保存进度，', '只能存入', '这次创建的冒险之书。')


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
