#!/usr/bin/env python3
"""Map selected item-level reports to exact baseline records, never infer approval."""
import argparse
import collections
import hashlib
import json
from pathlib import Path


REPORTS = {
    '迷宫存档饱腹与伙伴条件帮助复核.json': 4787,
    '伙伴捕捉合体与地形帮助复核.json': 4787,
    '迷宫地形陷阱与道具鉴定帮助复核.json': 4787,
    '地图按键与道具列表操作帮助复核.json': 4787,
    '奈落洞窟与地下水道老人教学逐条复核.json': None,
    '灼热洞穴老人教学与配合线索复核.json': 4771,
    '幻雪迷宫老人转述与教学复核.json': 4772,
    '幻雪迷宫重复教学与配合线索复核.json': 4772,
    '盗贼王迷宫老人提示与钥匙线索复核.json': 4773,
    '诅咒地下庭园入场限制逐条复核.json': 4775,
    '秘密通道迷宫携带与伙伴限制复核.json': 4776,
    '爆炸迷宫危险与入场限制复核.json': 4777,
    '忍耐迷宫楼层方向与入场条件复核.json': 4778,
    '忍耐迷宫重复教学与入场警告复核.json': 4778,
    '旅之石板与旅之门教学逐条复核.json': 4779,
    '盗贼王大宫殿入场条件与老人对白复核.json': 4781,
    '漫长迷宫入场限制与老人对白复核.json': 4782,
    '中级隐藏迷宫装备与伙伴限制复核.json': 4783,
    '初级隐藏与头目迷宫老人提示复核.json': None,
    '斗技场怪物屋与盗贼王证明提示复核.json': 4774,
    '迷宫配合所莫力对白逐条及同源核对.json': None,
    '迷宫商店与配合所同源对白复核.json': None,
    '莫力玛丽相遇对白语义与同源核对.json': None,
    '莫力配合限制与玛丽赠礼语义复核.json': None,
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('baseline', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; choose a new path.')
    baseline = json.loads(args.baseline.read_text())
    locations = {(p['资源'], p['编号']): g for g in baseline['消息组'] for p in g['位置']}
    evidence = collections.defaultdict(list)
    counts = collections.Counter()
    source_hashes = {}
    exceptions = []
    for name, default_slot in REPORTS.items():
        path = Path('reports') / name
        raw = path.read_bytes()
        source_hashes[str(path)] = sha(raw)
        report = json.loads(raw)
        for item in report['项目']:
            ident = item.get('编号')
            slot = item.get('资源', item.get('代表资源', default_slot))
            jp = item.get('原版字节', item.get('原文字节', item.get('日文字节', item.get('原文记录字节'))))
            cn = item.get('构建字节', item.get('构建记录字节'))
            if not (isinstance(slot, int) and ident and jp and cn and item.get('判断')):
                counts['报告条目缺少可验证字段'] += 1
                exceptions.append({'报告': str(path), '资源': slot, '编号': ident, '原因': '缺少资源、编号、判断或完整双字节'})
                continue
            targets = [(slot, ident)]
            targets += [(x['资源'], x['编号']) for x in item.get('相同原版及构建记录', [])]
            for target in set(targets):
                group = locations.get(target)
                if group is None:
                    counts['基线无位置'] += 1
                    exceptions.append({'报告': str(path), '资源': target[0], '编号': target[1], '原因': '基线无位置'})
                    continue
                if sha(bytes.fromhex(jp)) != group['原版记录SHA256'] or sha(bytes.fromhex(cn)) != group['构建记录SHA256']:
                    counts['原版或构建字节变化'] += 1
                    exceptions.append({'报告': str(path), '资源': target[0], '编号': target[1], '原因': '原版或构建完整字节不同'})
                    continue
                evidence[target].append({'报告': str(path), '代表资源': slot, '代表编号': ident,
                                         '判断': item['判断'], '理由': item.get('理由', item.get('原因'))})
                counts['匹配事件'] += 1
    rows = [{'资源': s, '编号': i, '原版记录SHA256': locations[(s, i)]['原版记录SHA256'],
             '构建记录SHA256': locations[(s, i)]['构建记录SHA256'], '证据': entries}
            for (s, i), entries in sorted(evidence.items())]
    result = {'基线SHA256': sha(args.baseline.read_bytes()), '报告SHA256': source_hashes,
              '方法': '仅使用列明的逐项报告及其明确列出的同源位置；原版、构建完整记录双哈希均须与基线相符。',
              '限制': '只处理指定报告和可读字段；匹配仅表示存在字节一致的历史判断，不证明判断正确或实机通过。待证判断不计为已完成；未匹配不代表未审。',
              '统计': {**counts, '有匹配证据的位置': len(rows)}, '例外': exceptions, '项目': rows}
    with args.output.open('x', encoding='utf-8') as out:
        json.dump(result, out, ensure_ascii=False, separators=(',', ':'))
        out.write('\n')
    print(json.dumps(result['统计'], ensure_ascii=False))


if __name__ == '__main__':
    main()
