#!/usr/bin/env python3
"""Export index previews using the 256x256 transfer dimensions of selected wZIMs."""
import hashlib,json,struct
from pathlib import Path
import export_graphics_edit_pack as x

out=x.OUT/'日文原始纹理_256宽解码核对'
out.mkdir(exist_ok=False)
manifest=json.loads((x.OUT/'manifest.json').read_text(encoding='utf-8'))['entries']
groups={}
for e in manifest:
 if e['slot'] in range(10,153) and e['image']==0 or e['slot']==5 and e['image'] in (1,2,3,4):
  groups.setdefault((e['slot'],e['image']),[]).append(e)
rows=[]
for (slot,img),es in sorted(groups.items()):
 blob=x.blob(slot,img,False)
 width,height=struct.unpack_from('<II',blob,0x120)
 if (width,height)!=(256,256):raise ValueError((slot,img,width,height))
 raw=blob[0x160:0x160+32768]
 im=x.decode(blob,256,256,4)
 px=im.tobytes();packed=bytes((px[i]//17)|((px[i+1]//17)<<4) for i in range(0,len(px),2))
 if packed!=raw:raise ValueError('round-trip failed')
 name=f'纹理{slot}-{img}.png';im.save(out/name)
 rows.append({'slot':slot,'image':img,'filename':name,'size':[256,256],
              'decoded_format':'4-bit low nibble first index preview',
              'blob_sha256':hashlib.sha256(blob).hexdigest(),
              'entries':[{'id':e['id'],'source':e['source'],'translation':e['translation']} for e in es]})
(out/'对应关系.json').write_text(json.dumps({'textures':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'说明.md').write_text('''# 256 宽度重新解码的日文纹理\n\n这些纹理的图形传输头记录宽高均为 256，原 512×128 预览错误地把奇偶扫描行排列到左右两半。本目录将 4 位索引数据按 256×256 展开，共 146 张纹理，且逐张检查索引重新打包后与原始数据一致。图鉴 5-1 至 5-4 各有一张，地名纹理共 142 张。\n\n这里仍是索引灰度而非游戏实际颜色和透明度。数据头给出的 256×256 以及图像外观支持此布局，但游戏内纹理解释和实际 UV 尚未完整验证。完整纹理不等于单个图像在游戏中显示的范围。\n\n5-1 的相邻文字在部分水平行仍有接近或重叠像素，不能简单保证每一张分图既保留完整文字又不含邻行。此前 512×128 的分图、左右副本和 20 像素行距结论均不可靠，请勿用于编辑或回写。其他纹理尚未因本项检查而完成重新验证。\n''',encoding='utf-8')
print('corrected full textures:',len(rows))
