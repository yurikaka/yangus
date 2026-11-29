#!/usr/bin/env python3
"""Export original regions without padding; coordinates are not verified game UVs."""
import json
from pathlib import Path
import export_graphics_edit_pack as x

out=x.OUT/'日文原版_不扩边分图'
m=json.loads((x.OUT/'manifest.json').read_text(encoding='utf-8'))
out.mkdir(exist_ok=False)
entries=[]
def save(e, ident, jp, cn, box):
    im=x.decode(x.blob(e['slot'],e['image'],False),*e['plane_size'],e['bits'])
    a,b,c,d=box
    if not (0<=a<=c<im.width and 0<=b<=d<im.height):raise ValueError(ident)
    name=f'{x.safe(ident)}_{x.safe(jp)}_{x.safe(cn)}.png'
    path=out/name
    if path.exists():raise FileExistsError(path)
    im.crop((a,b,c+1,d+1)).save(path)
    entries.append({'id':ident,'filename':name,'slot':e['slot'],'image':e['image'],
                    'box_inclusive':box,'repeat_x':e['repeat_x'], 'original_entry':e['id']})
for e in m['entries']:
    if e['id']=='标题153-2-1':
        for k,(jp,cn,box) in enumerate([
            ('不思議のダンジョン','不可思议的迷宫',[0,0,255,41]),
            ('不思議の盗賊王','不可思议的盗贼王',[0,42,255,83]),
            ('もっと不思議の冒険記','更不可思议的冒险记',[0,84,255,127])],1):
            save(e,f'标题153-2-1-{k}',jp,cn,box)
    elif e['id']=='标题153-0-1':
        save(e,e['id'],e['source'],e['translation'],[0,0,511,255])
    else:
        save(e,e['id'],e['source'],e['translation'],e['box_inclusive'])
(out/'坐标映射.json').write_text(json.dumps({'entries':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'说明.md').write_text('''# 日文原版不扩边分图\n\n使用日版纹理导出，不采用此前向外扩 8 像素的方法。标题 153-0 的完整标志原先被裁掉，现改为整张纹理；标题 153-2 的三个标题分开输出，完整图可在“完整日文原始纹理_显示范围待确认”中找到。标题等叠加图形本身含多个词时，作为一个整体保留。\n\n其余分图沿用已有覆盖框，虽然已检查部分密集排列区域，但尚未逐张证明所有日文图形都未截断或混入其他文字，也不是游戏实际显示范围。请结合完整纹理及索引核对；发现问题请以完整纹理为依据。\n\n图片是色板索引的灰度预览，不是游戏真实颜色与透明度。请保持文件名、尺寸并只修改目标图形；部分资源有相似的多份纹理内容，但不能假定完全一致。坐标映射记录裁切位置。\n''',encoding='utf-8')
print('exported',len(entries))
