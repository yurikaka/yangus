#!/usr/bin/env python3
"""Split 256x256 index previews; these rectangles are not verified game UVs."""
import json,struct
from pathlib import Path
import export_graphics_edit_pack as x

out=x.OUT/'日文原版_256解码分图'
out.mkdir(exist_ok=False)
m=json.loads((x.OUT/'manifest.json').read_text(encoding='utf-8'))['entries']
textures={};entries=[]
for e in m:
 slot,img=e['slot'],e['image']
 if slot in range(10,153) and img==0:
  box=[0,0,255,65]; kind='地名'
 elif slot==5 and img in (1,2,3):
  row=int(e['id'].rsplit('-',1)[1])-1
  if row not in range(6):raise ValueError(e['id'])
  box=[0,row*40,255,240 if row==5 else row*40+39];kind='图鉴名称'
 elif slot==5 and img==4:
  a,b,c,d=e['box_inclusive'];box=[a,2*b,c,2*d+1];kind='图鉴标签'
 else:continue
 if (slot,img) not in textures:
  raw=x.blob(slot,img,False);w,h=struct.unpack_from('<II',raw,0x120)
  if (w,h)!=(256,256):raise ValueError((slot,img,w,h))
  textures[(slot,img)]=x.decode(raw,256,256,4)
 im=textures[(slot,img)];a,b,c,d=box
 if not(0<=a<=c<256 and 0<=b<=d<256):raise ValueError(e['id'])
 f=out/e['filename']
 if f.exists():raise FileExistsError(f)
 im.crop((a,b,c+1,d+1)).save(f)
 entries.append({'id':e['id'],'filename':e['filename'],'source':e['source'],
   'translation':e['translation'],'slot':slot,'image':img,'kind':kind,
   'plane_size':[256,256],'box_inclusive':box,'png_size':[c-a+1,d-b+1],
   'coordinate_status':'temporary; game UV not verified'})
(out/'分图坐标映射.json').write_text(json.dumps({'entries':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'使用说明.md').write_text('''# 256×256 解码后的日文分图\n\n本目录包含 142 张地名、18 张图鉴迷宫名、8 张图鉴标签，共 168 张；原版资源按 256×256、4 位索引解码后切分。完整纹理在同级“日文原始纹理_256宽解码核对”，对应关系在本目录的分图坐标映射.json。\n\n图鉴名称按临时每 40 像素一行切分（第六行另含第 240 行），相邻文字和描边实际有跨越分界的情况，例如 5-1-3 顶边有上一行少量残留，且本行可能贴边；不能把分图边界理解为已确认的游戏显示范围。图鉴标签和地名范围由先前覆盖框换算得到，也未经游戏 UV 验证。编辑前请核对完整纹理；若需完全干净的独立文字，须进一步确定各字形像素归属，不能仅靠水平裁切。\n\n图像是色板索引的灰度预览，不表示游戏内真实颜色与透明度。请保留文件名与尺寸；现有构建器采用旧纹理视图，导入工具需要另行调整并验证。\n''',encoding='utf-8')
print('分图',len(entries),'完整纹理',len(textures))
