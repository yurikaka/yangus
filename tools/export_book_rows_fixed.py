#!/usr/bin/env python3
"""Re-export original book rows at their observed 20-pixel pitch."""
import json
from pathlib import Path
import export_graphics_edit_pack as x

root=x.OUT
old=json.loads((root/'manifest.json').read_text(encoding='utf-8'))['entries']
out=root/'图鉴5-1至5-3_重新裁切'
out.mkdir(exist_ok=False)
items=[]
for e in old:
    if e['slot']!=5 or e['image'] not in (1,2,3):continue
    row=int(e['id'].rsplit('-',1)[1])-1
    if row not in range(6):raise ValueError(e['id'])
    # The last row extends through y=120 in images 2 and 3.
    y0=row*20;y1=120 if row==5 else y0+19
    box=[0,y0,255,y1]
    image=x.decode(x.blob(5,e['image'],False),*e['plane_size'],e['bits'])
    image.crop((0,y0,256,y1+1)).save(out/e['filename'])
    items.append({'id':e['id'],'filename':e['filename'],'slot':5,'image':e['image'],
                  'box_inclusive':box,'repeat_x':256,'source':e['source'],'translation':e['translation']})
(out/'坐标映射.json').write_text(json.dumps({'entries':items},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'说明.md').write_text('''# 图鉴迷宫名称重新裁切\n\n这 18 张取自日版 5-1、5-2、5-3 原始纹理。旧版本误将行间距按 21 像素计算，导致每往下一行错位一像素；本版使用观察到的 20 像素行间距，第六行额外包含原图第 120 行。保留左右两份的左侧一份，完整纹理可在“完整日文原始纹理_显示范围待确认”中查看。\n\n相邻文字及描边距离极近，分割线处可能有少量抗锯齿或描边像素重叠；这些范围尚未由游戏的实际纹理坐标确认。图片仍是调色板索引的灰度预览，不代表游戏真实颜色或透明效果。请保留文件名和尺寸。\n''',encoding='utf-8')
print('导出',len(items),'张')
