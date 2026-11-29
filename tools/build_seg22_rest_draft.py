#!/usr/bin/env python3
"""Append segment-22 (menu segment, slot 154 part 22 / 4788.bin) remaining
translations to translation/menu_settings_draft.json.

Covers uncovered text records in groups e6 (monster-book relation
categories), f0 (status/record/UI labels), f1 (status descriptions),
f2 (item commands) and f3 (sound-test track names / misc labels).
f4 group has no text and is intentionally skipped.

Numeric placeholder tracks f3:0046-0116 keep their ASCII digits so the
halfwidth->fullwidth glyph remap renders them as fullwidth digits,
matching the original display.

Gap particles: all handled by GAP_DEFAULT (no overrides).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import message_table
from build_battle_messages_draft import GAP_DEFAULT, assert_no_japanese, find_particles

GAP_OVERRIDES = {
}

T = {}
def t(mid, *spans):
    T[mid] = list(spans)

# f0: status / record / UI labels
t('f0:0008', '里面没有东西')
t('f0:0009', 'あいうえお', 'はひふへほ', 'かきくけこ', 'まみむめも', 'さしすせそ', 'たちつてと', 'らりるれろ', 'なにぬねの', 'わをん゛゜', 'ぁぃぅぇぉ', 'ゃゅょっー', '１２３４５', '６７８９０', '剣盾指輪杖', '壷巻物守・')
t('f0:0010', 'アイウエオ', 'ハヒフヘホ', 'カキクケコ', 'マミムメモ', 'サシスセソ', 'タチツテト', 'ラリルレロ', 'ナニヌネノ', 'ワヲン゛゜', 'ァィゥェォ', 'ャュョッー', '１２３４５', '６７８９０', '＋－？！＆', '（）［］～')
t('f0:0011', '返回', '记录', '前进', '结束', '文字输入', '浊点·半浊点', '删除·中止')
t('f0:0012', '牧舍', '安眠所', '肉', '熏肉', '带骨肉', '霜降肉')
t('f0:0013', '攻击力', '力量', '防御力', '守备', '饱腹度', '闪避', '经验值', '运气', '下一等级', '经过时间')
t('f0:0015', '楼梯', '下楼', '保持原样', '存档并中断')
t('f0:0016', '踩踏', '保持原样')
t('f0:0017', '武器', '的强度')
t('f0:0018', '的强度')
t('f0:0020', '那个', '那个', '那个', '那个', '那个', '那个', '那个', '那个', '那个', '那个')
t('f0:0023', '所选', '武器')
t('f0:0024', '所选')
t('f0:0025', '成长上限')
t('f0:0026', '最大ＨＰ', '种族［', '力量', '经验值', '守备', '下一等级', '闪避', '信赖度', '运气')
t('f0:0028', '上限值')
t('f0:0030', '强度［')
t('f0:0031', '本次冒险的结果', '次数')
t('f0:0032', 'ＨＰ', '经验值', '最后的装备', '力量', '守备', '闪避', '运气')
t('f0:0033', '里雷米特石', '使用', '保持原样')
t('f0:0035', '金币数')
t('f0:0036', '冒险之书')
t('f0:0037', '金库金币数', '\u3000\u3000金币数')
t('f0:0040', '金币数', '力量', '攻击力', '守备', '防御力', '闪避', '经验值', '运气', '下一等级', '经过时间')
t('f0:0041', '系】', '成长上限')
t('f0:0042', '最大ＨＰ', '种族', '力量', '经验值', '守备', '下一等级', '闪避', '信赖度', '运气', '命令')
t('f0:0043', '＜能力＞\u3000可学会的数量')
t('f0:0049', '楼梯', '下楼', '保持原样', '存档并中断')
t('f0:0051', '？？？', '？？？', '？？？', '？？？', '？？？', '？？？')
t('f0:0052', '？？？', '？？？', '？？？', '？？？')
t('f0:0054', 'ＢＧＭ\u3000＜', 'ＳＥ\u3000\u3000＜')
t('f0:0055', '音量')
t('f0:0056', '：切换曲目编号', '左右', '：调节音量', '●：播放', '：停止', '▲：关闭')
t('f0:0058', '仓库道具数量')
t('f0:0059', '已交出的小徽章数')
t('f0:0061', '武器', '的强度')
t('f0:0062', '的强度')
t('f0:0063', '所选', '武器')
t('f0:0064', '所选')
t('f0:0065', '？？？', '？？？')
t('f0:0066', '？？？', '？？？')
t('f0:0067', '返回', '记录', '前进', '结束', '文字输入', '浊点·半浊点', '删除')
t('f0:0068', '返回', '记录', '前进', '结束', '文字输入', '浊点·半浊点', '删除')
t('f0:0070', '返回', '记录', '前进', '结束', '文字输入', '浊点·半浊点', '删除·中止')

# f1: status descriptions
t('f1:0038', '不会自然恢复')
t('f1:0045', '饥饿过度，行动时', '会逐渐减少')
t('f1:0055', '恢复较快')

# f2: item commands
t('f2:0061', '？？？？？？？？？')
t('f2:0080', '里雷米特')
t('f2:0141', '名册', '登记')

# f3: sound test track names / misc labels
t('f3:0000', '特鲁尼克主题曲')
t('f3:0001', '莫力主题曲')
t('f3:0002', '波塔鲁族主题曲')
t('f3:0003', '少年杨格斯主题曲')
t('f3:0004', '少女歌尔达主题曲')
t('f3:0005', '犍陀多遗迹')
t('f3:0006', '诡异地下水道（龙骨宝物库）')
t('f3:0007', '奈落洞窟（被诅咒的地下庭园）')
t('f3:0008', '灼热洞穴（古代斗技场）')
t('f3:0009', '幻雪迷宫（梦幻宝物库）')
t('f3:0010', '盗贼王的迷宫（魔导宝物库）')
t('f3:0011', '更加不可思议的迷宫')
t('f3:0012', '商店主题曲')
t('f3:0013', '小偷主题曲')
t('f3:0014', '大混乱主题曲')
t('f3:0015', '怪物屋')
t('f3:0016', '头目战')
t('f3:0017', '最后的战斗')
t('f3:0018', '黑暗主题曲')
t('f3:0019', '标题')
t('f3:0020', '标题菜单')
t('f3:0021', '宣传影片')
t('f3:0022', '结局')
t('f3:0023', '盗贼团主题曲')
t('f3:0024', '悠闲明朗')
t('f3:0025', '温馨动人')
t('f3:0026', '悲伤')
t('f3:0027', '不安')
t('f3:0028', '深深的感动')
t('f3:0029', '不可思议···')
t('f3:0030', '大事件！')
t('f3:0031', '造壶歌')
t('f3:0032', '特鲁尼克主题曲２')
t('f3:0033', '把敌人吸进了壶里')
t('f3:0034', '迷宫探索成功')
t('f3:0035', '全灭')
t('f3:0036', '存档')
t('f3:0037', '升级')
t('f3:0038', '教会')
t('f3:0039', '诅咒')
t('f3:0040', '伙伴')
t('f3:0041', '发现道具')
t('f3:0042', '发现重要道具')
t('f3:0043', '小小的喜悦')
t('f3:0044', '魔物出现')
t('f3:0045', '战斗胜利')
for _n in range(46, 117):
    t('f3:%04d' % _n, '%03d' % _n)
t('f3:0117', '脚下什么都没有')
t('f3:0118', '什么都没带')
t('f3:0119', '谁都不在')
t('f3:0120', '片假名')
t('f3:0121', '平假名')
t('f3:0122', '？？？？？？？？')
t('f3:0123', '杨格斯之家')
t('f3:0124', '牢房')
t('f3:0125', '迷幻之森', '入口')
t('f3:0126', '通关存档')
t('f3:0127', '从头开始')
t('f3:0128', '秘密通道', '中断')
for _n in range(129, 145):
    t('f3:%04d' % _n, '占位')
t('f3:0145', '秘密通道')
t('f3:0146', 'Ｆ中断')
t('f3:0148', '★★')
t('f3:0149', '★★★')
t('f3:0161', '骑乘')
t('f3:0162', '抓附')
t('f3:0163', '头顶')
t('f3:0164', '融合')
t('f3:0165', '没有可移动的目的地')
t('f3:0176', '10')
t('f3:0177', '暂无记录')
t('f3:0178', '－－－－－－－－－－')
t('f3:0179', '探索成功了！')
t('f3:0180', '探索失败了……')
t('f3:0181', '放弃并返回了地面')
t('f3:0182', '入口', '中断')

# e6: monster book relation categories
t('e6:0002', '成长上限')
t('e6:0017', '？？？系')
t('e6:0018', '\u3000\u3000［骑乘系］')
t('e6:0019', '［抓附系］')
t('e6:0020', '\u3000［头顶系］')
t('e6:0021', '\u3000\u3000［融合系］')
t('e6:0024', '\u3000？？？')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--table', type=Path, default=Path('build/part20-chatter-b8/4788.bin'))
    p.add_argument('--base', type=Path, default=Path('translation/menu_settings_draft.json'))
    p.add_argument('--output', type=Path, default=Path('translation/menu_settings_draft.json'))
    a = p.parse_args()
    parsed = message_table.parse(a.table.read_bytes())
    base = json.loads(a.base.read_text(encoding='utf-8'))
    done = {e['id'] for e in base}
    todo = set()
    for m in parsed['messages']:
        if m['id'] in done:
            continue
        if any(s['text'].strip() for s in m['candidate_text']):
            todo.add(m['id'])
    if todo != set(T):
        raise SystemExit('mapping mismatch: missing=%s extra=%s' % (sorted(todo - set(T)), sorted(set(T) - todo)))
    by_id = {m['id']: m for m in parsed['messages']}
    out = list(base)
    raw_edits = 0
    for mid in sorted(todo):
        record = by_id[mid]
        spans = [s['text'] for s in record['candidate_text']]
        translations = T[mid]
        if len(spans) != len(translations):
            raise SystemExit('span count mismatch at %s: %d vs %d' % (mid, len(spans), len(translations)))
        for i, (source, translation) in enumerate(zip(spans, translations)):
            # The player name-entry character grids must retain their original characters.
            if mid not in {'f0:0009', 'f0:0010'} or translation != source:
                assert_no_japanese(translation, mid)
            out.append({'id': mid, 'span': i, 'source': source, 'translation': translation})
        found = find_particles(record)
        replacements = GAP_OVERRIDES.get(mid, [GAP_DEFAULT[p] for _, p in found])
        if len(replacements) != len(found):
            raise SystemExit('gap override count mismatch at %s' % mid)
        for (offset, particle), replacement in zip(found, replacements):
            assert_no_japanese(replacement, mid)
            out.append({'id': mid, 'offset': offset, 'source_hex': particle.encode('utf-8').hex(), 'translation': replacement})
            raw_edits += 1
    a.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('base %d + new %d (incl %d raw gap edits) = %d entries' % (len(base), len(out) - len(base), raw_edits, len(out)))


if __name__ == '__main__':
    main()
