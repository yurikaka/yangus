#!/usr/bin/env python3
"""Translate slot 4768 debug-floor records (83:0151-0391): Morrie debug
room intro, chapter/progress settings, music test track names, dungeon
boss-floor jumps, and the 133 mechanical 'set to' confirmations.
Debug-room only, not reachable in normal play; translated for completeness.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import message_table
from build_battle_messages_draft import GAP_DEFAULT, assert_no_japanese, find_particles

LO, HI = 151, 391
T = {}
def t(mid, *spans):
    T[mid] = list(spans)

t('83:0151', '莫利「来得正好小子。这里是',
  '　　调试楼层哦')
t('83:0152', '莫利「别吃惊　听我说。',
  '　　调查这房间右下和左下的墙壁',
  '　　就能操作剧情的章节哦。')
t('83:0153', '莫利「而且调查右上和左上的墙壁',
  '　　还能细调',
  '　　剧情的进行编号哦。')
t('83:0154', '莫利「详情去看开发者页面的',
  '　　「事件核对表」　就好了哦。',
  '　　那就祝你好运！！')
for i in range(11):
    t('83:%04d' % (155 + i), '章节号设置为「第%d章」' % i)
t('83:0166', '游戏进度已设置为最终')
t('83:0167', '章节号不能再调小了')
t('83:0168', '章节号不能再调大了')
t('83:0169', '增加进行编号')
t('83:0170', '减少进行编号')
t('83:0171', '进行编号不能再调小了')
t('83:0172', '进行编号不能再调大了')
t('83:0173', '没有对应的序列号。', '剧本可能被', '调整过了。')
TRACKS = ['杨格斯主题曲', '格尔达主题曲', '特鲁尼克主题曲', '莫利主题曲',
          '波塔尔族主题曲', '犍陀多遗迹', '地下水脉（龙骨宝物库）',
          '奈落洞窟（被诅咒的地下庭园）', '灼热洞穴（古代斗技场）',
          '幻雪迷宫（梦幻宝物库）', '盗贼王迷宫（魔导宝物库）']
for i, name in enumerate(TRACKS):
    t('83:%04d' % (174 + i), name)
t('83:0185', '盗贼王迷宫', '更加不可思议的迷宫）')
for i, name in enumerate(['商店主题曲', '小偷主题曲', '怪物屋', '头目战',
                          '最后的战斗', '黑暗主题曲', '标题', '标题菜单',
                          '宣传影片', '结局', '盗贼团主题曲', '悠闲明朗',
                          '温馨动人', '不幸', '不安', '深深的感动',
                          '不可思议···', '大事件！', '运水工之歌',
                          '迷宫老人主题曲', '被吸入', '迷宫探索成功', '全灭',
                          '存档', '升级', '教会解咒', '诅咒', '伙伴',
                          '发现道具', '发现重要道具', '小小的喜悦', '魔物出现',
                          '战斗胜利']):
    t('83:%04d' % (186 + i), name)
DUNGEONS = ['迷宫Ａ（有点小不可思议的森林）', '迷宫Ｃ（犍陀多遗迹昼之间）',
            '迷宫Ｄ（犍陀多遗迹夜之间）', '迷宫Ｅ（诡异地下水道）',
            '迷宫Ｆ（奈落洞窟）', '迷宫Ｇ（灼热洞穴）',
            '迷宫Ｈ（幻雪迷宫）', '迷宫Ｊ（盗贼王迷宫）',
            '迷宫Ｋ（盗贼王的大宫殿）', '迷宫Ｌ（古代斗技场）',
            '迷宫Ｍ（被诅咒的地下庭园）', '迷宫Ｎ（龙骨宝物库）',
            '迷宫Ｏ（梦幻宝物库）', '迷宫Ｐ（灼热大洞窟）',
            '迷宫Ｑ（恐怖的大水道）', '迷宫Ｒ（魔导宝物库）',
            '迷宫Ｓ（幻影大雪道）', '迷宫Ｔ（更深迷幻之森）']
for i, name in enumerate(DUNGEONS):
    t('83:%04d' % (219 + i), '要前往' + name + '的', '头目层吗？')
    t('83:%04d' % (237 + i), '设置为' + name + '的', '头目层')
t('83:0255', '没有比这更深的迷宫了')
t('83:0256', '没有比这更浅的迷宫了')
t('83:0257', '未设置迷宫')
t('83:0258', '序列号调整用占位消息')
for i in range(259, 392):
    t('83:%04d' % i, '已设置')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--table', type=Path, default=Path('build/scene-common1/4768.bin'))
    p.add_argument('--base', type=Path, default=Path('translation/shared_scenes/slot-4768.json'))
    p.add_argument('--output', type=Path, default=Path('translation/shared_scenes/slot-4768.json'))
    a = p.parse_args()
    parsed = message_table.parse(a.table.read_bytes())
    scope = [m for m in parsed['messages']
             if m['group'] == 0x83 and LO <= m['index'] <= HI]
    base = json.loads(a.base.read_text(encoding='utf-8'))
    done = {e['id'] for e in base}
    def has_text(m):
        return any(s['text'].strip() for s in m['candidate_text'])
    todo = {m['id'] for m in scope if has_text(m)} - done
    missing = todo - set(T)
    if missing:
        raise SystemExit('ids without translation mapping: %s' % sorted(missing))
    todo = todo & set(T)
    by_id = {m['id']: m for m in scope}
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
        for (offset, particle), replacement in zip(found, [GAP_DEFAULT[q] for _, q in found]):
            assert_no_japanese(replacement, mid)
            out.append({'id': mid, 'offset': offset, 'source_hex': particle.encode('utf-8').hex(), 'translation': replacement})
            raw_edits += 1
    a.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('base %d + new %d (incl %d raw gap edits) = %d entries' % (len(base), len(out) - len(base), raw_edits, len(out)))


if __name__ == '__main__':
    main()
