#!/usr/bin/env python3
"""Export known text areas from selected original color atlases, preserving mapping."""
import collections,json,re
from pathlib import Path
from PIL import Image
import export_graphics_edit_pack as x
root=x.OUT;source=root/'含文字日文纹理_彩色平铺';out=root/'含文字日文彩色_分图平铺';out.mkdir(exist_ok=False)
m=json.loads((source/'纹理索引.json').read_text(encoding='utf-8'))['textures']
known=json.loads((root/'manifest.json').read_text(encoding='utf-8'))['entries'];lookup=collections.defaultdict(list)
for e in known:lookup[(e['slot'],e['image'],0)].append(e)
results=[]
def emit(e,im,ident,jp,cn,box,confidence):
 a,b,c,d=box
 if not(0<=a<=c<im.width and 0<=b<=d<im.height):raise ValueError((ident,box,im.size))
 name=f'{x.safe(ident)}_{x.safe(jp)}_{x.safe(cn)}.png'
 if len(name.encode())>245:raise ValueError(name)
 if (out/name).exists():raise FileExistsError(name)
 im.crop((a,b,c+1,d+1)).save(out/name)
 results.append({'id':ident,'filename':name,'texture':e['filename'],'slot':e['slot'],'outer':e['outer'],'inner':e['inner'],'box_inclusive':box,'source':jp,'translation':cn,'status':confidence})
for e in m:
 s,o,i=e['slot'],e['outer'],e['inner'];im=Image.open(source/e['filename']).convert('RGBA');items=lookup[(s,o,i)]
 if s==153 and o==2:
  for k,(jp,cn,box) in enumerate([('不思議のダンジョン','不可思议的迷宫',[0,0,255,41]),('不思議の盗賊王','不可思议的盗贼王',[0,42,255,83]),('もっと不思議の冒険記','更不可思议的冒险记',[0,84,255,127])],1):emit(e,im,f'标题153-2-{k}',jp,cn,box,'人工分行，未核验游戏坐标')
 elif items:
  for a in items:
   box=a['box_inclusive'][:]
   if 10<=s<=152:box=[0,0,255,65]
   elif s==5 and o in (1,2,3):
    row=int(a['id'].rsplit('-',1)[1])-1;box=[0,row*40,255,240 if row==5 else row*40+39]
   elif s==5 and o==4:box=[box[0],box[1]*2,box[2],box[3]*2+1]
   elif s==153 and o==0:box=[0,0,im.width-1,im.height-1]
   emit(e,im,a['id'],a['source'],a['translation'],box,'原始覆盖框或人工推测，未核验游戏坐标')
 else:
  ident=f'纹理{s}-{o}-{i}'
  emit(e,im,ident,'图中文字待整理','译文待确认',[0,0,im.width-1,im.height-1],'文字图标或未拆分图，保留完整纹理')
(out/'分图索引.json').write_text(json.dumps({'entries':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'使用说明.md').write_text(f'''# 含文字日文彩色分图\n\n共 {len(results)} 张，所有 PNG 平铺在一个目录。已知文字按已有条目切出，文件名包含 ID、日文和已有中文；文字图标及尚未识别译文的图保留完整纹理并标“待确认”。完整日文彩色纹理仍在同级“含文字日文纹理_彩色平铺”，分图索引.json 记录来源和裁切坐标。\n\n标题叠加文字无法安全拆开的保留为整体。图鉴 5-1 至 5-3 每行按 40 像素暂切，已知可能带相邻行像素、也可能截到本行；其他裁切框也尚未逐一核实。地名图仅切出名称，原图中的数字等其他内容请查看完整纹理。已有色板和 alpha 是预览，游戏实际显示范围和混合效果未核验。\n\n只保留目标文字且不丢失笔画的精确分割、所有字形图标的日中对应、以及修改后的回编导入均尚待完成。请保留文件名、像素尺寸并核对完整纹理。\n''',encoding='utf-8')
print('分图:',len(results),'源完整纹理:',len(m),'完整保留待整理:',sum(e['status'].startswith('文字图标') for e in results))
