#!/usr/bin/env python3
"""List internal ideographic spaces in active translation inputs for review."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    manifest = ROOT / 'translation/shared_scenes/manifest_with_prison.json'
    paths = {manifest.parent / e['edits'] for e in json.loads(manifest.read_text(encoding='utf-8'))}
    paths.update(ROOT / p for p in ('translation/opening_events_draft.json',
                                    'translation/menu_settings_draft.json',
                                    'translation/part21_full_draft.json',
                                    'translation/battle_messages_draft.json'))
    hits = []
    reviewed = []
    preserve = {
        '网格显示': '设置菜单选项对齐', '消息速度': '设置菜单选项对齐',
        '镜头演出': '设置菜单选项对齐', '地图显示': '设置菜单选项对齐',
        '声音输出': '设置菜单选项对齐', '音量': '设置菜单刻度对齐',
        '镜头（上下）': '设置菜单选项对齐', '镜头（左右）': '设置菜单选项对齐',
        '＜能力＞': '界面标签与数值间距', 'ＢＧＭ': '设置菜单刻度对齐',
        'ＳＥ': '设置菜单刻度对齐', '牧舍　带安眠室': '设施名称与状态区分',
        '牧舍　无安眠室': '设施名称与状态区分',
        '道具店　奇利欧小店』': '原文招牌署名的店铺类型与名称间距',
        '○○○○○○　呢。': '保留占位符与后文的间距，待游戏内验证',
        'ＴＨＡＮＫ　ＹＯＵ': '英文词间空格',
        'ＦＯＲ　ＡＬＬ　ＰＬＡＹＩＮＧ': '英文词间空格',
        '「前方　波塔大树」': '路牌标题与地名间距',
        '「前方　迷幻之森': '路牌标题与地名间距',
        '犍陀多达达　犍陀多达达': '原文咒语节拍间距，待显示验证',
        '摩多摩多摩多　摩多弗西奇！': '原文咒语节拍间距，待显示验证',
        '念出「黏糊糊　阶梯—」的': '原文咒语内部间距，待显示验证',
        '浊音点　半浊音点': '输入字符名称的并列间距，待界面验证',
        '犍陀多遗迹　昼之间': '地名及区域并列间距，待界面验证',
        '犍陀多遗迹　夜之间': '地名及区域并列间距，待界面验证',
    }
    for path in sorted(paths):
        for edit in json.loads(path.read_text(encoding='utf-8')):
            if 'span' not in edit:
                continue
            if re.search(r'[^\s]\u3000+[^\s]', edit['translation']):
                item = {'file': str(path.relative_to(ROOT)), 'id': edit['id'],
                        'span': edit['span'], 'source': edit['source'],
                        'translation': edit['translation']}
                # Only classify the known label families in their actual input files.
                prefix = edit['translation'].lstrip('\u3000')
                reason = next((v for k, v in preserve.items() if prefix.startswith(k)), None)
                if reason and (path.name in ('menu_settings_draft.json', 'part21_full_draft.json')
                               or prefix in ('道具店　奇利欧小店』', '○○○○○○　呢。',
                                             'ＴＨＡＮＫ　ＹＯＵ', 'ＦＯＲ　ＡＬＬ　ＰＬＡＹＩＮＧ',
                                             '「前方　波塔大树」', '「前方　迷幻之森',
                                             '犍陀多达达　犍陀多达达', '摩多摩多摩多　摩多弗西奇！',
                                             '念出「黏糊糊　阶梯—」的', '浊音点　半浊音点',
                                             '犍陀多遗迹　昼之间', '犍陀多遗迹　夜之间')):
                    item['reason'] = reason
                    reviewed.append(item)
                else:
                    hits.append(item)
    print(json.dumps({'count': len(hits), 'candidates': hits,
                      'reviewed_preserved_count': len(reviewed), 'reviewed_preserved': reviewed,
                      'limitation': 'Candidates include intentional layout and require contextual review.'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
