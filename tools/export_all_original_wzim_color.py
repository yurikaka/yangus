#!/usr/bin/env python3
"""Export all 712 previously catalogued JP wZIM blobs with embedded CLUTs."""
import collections,hashlib,json,struct,sys
from pathlib import Path
from PIL import Image
import wzim
import export_graphics_edit_pack as x

out=x.OUT/'全部已盘点日文纹理_彩色完整图'
out.mkdir(exist_ok=False)
original=Path('/tmp/yangus-scan/jp')
slots=[2,4,5,9,*[n for n in range(10,154) if n!=16],154,4732,4737]
manifest=json.loads((x.OUT/'manifest.json').read_text(encoding='utf-8'))['entries']
labels=collections.defaultdict(list)
for e in manifest:labels[(e['slot'],e['image'],0)].append({'id':e['id'],'source':e['source'],'translation':e['translation']})
entries=[];unsupported=[]
for slot in slots:
 path=x.BUILD/f'{slot}.bin'
 if not path.exists():path=original/f'{slot}.bin'
 if not path.exists():unsupported.append({'slot':slot,'reason':'missing slot'});continue
 for outer,inner,blob in wzim.blobs(path.read_bytes()):
  try:
   w,h=struct.unpack_from('<II',blob,0x120);length=struct.unpack_from('<I',blob,0x34)[0]
   if not w or not h or length*8%(w*h):raise ValueError('bad dimensions')
   bits=length*8//(w*h)
   if bits not in (4,8):raise ValueError(f'unsupported bits {bits}')
   pal_at=0x160+length+0xc0; n=16 if bits==4 else 256
   if struct.unpack_from('<II',blob,0x160+length+0x80)!=((8,2) if bits==4 else (16,16)):raise ValueError('unexpected palette dimensions')
   pal=blob[pal_at:pal_at+n*4]
   if len(pal)!=n*4:raise ValueError('incomplete palette')
   colors=[]
   for idx in range(n):
    pidx=idx if bits==4 else ((idx & ~0x18)|((idx&8)<<1)|((idx&16)>>1))
    r,g,b,a=pal[pidx*4:pidx*4+4];colors.append((r,g,b,min(255,a*2)))
   raw=blob[0x160:0x160+length]
   indices=raw if bits==8 else bytes(v for byte in raw for v in (byte&15,byte>>4))
   if len(indices)!=w*h:raise ValueError('pixel length mismatch')
   image=Image.new('RGBA',(w,h));image.putdata([colors[v] for v in indices])
   directory=out/f'资源槽{slot}';directory.mkdir(exist_ok=True)
   name=f'纹理{slot}-{outer}-{inner}.png';image.save(directory/name)
   entries.append({'slot':slot,'outer':outer,'inner':inner,'filename':str(Path(f'资源槽{slot}')/name),
     'size':[w,h],'bits':bits,'blob_sha256':hashlib.sha256(blob).hexdigest(),
     'known_labels':labels.get((slot,outer,inner),[])})
  except (ValueError,struct.error,IndexError) as exc:
   unsupported.append({'slot':slot,'outer':outer,'inner':inner,'reason':str(exc)})
(out/'纹理索引.json').write_text(json.dumps({'source':'日版资源；包含槽154中副本','textures':entries,'not_exported':unsupported},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'使用说明.md').write_text(f'''# 全部已盘点日文 wZIM 纹理：彩色完整图\n\n本目录按资源槽分类，导出此前盘点的 wZIM 图片资源；包括标题 9、153、图鉴、地名、帮助、HUD、状态、名字输入盘，以及槽 154 内的资源副本。共 {len(entries)} 张，未能导出 {len(unsupported)} 张。纹理索引.json 列出原资源槽、子图编号、尺寸、位深、哈希，以及已知汉化文字对应关系；没有对应项并不表示图中没有文字。\n\n每个 PNG 都来自日版原始资源：像素索引和同一资源内的调色板分开读取。4 位色板采用 16 色，8 位色板按 PS2 CLUT 索引重排；将 alpha 0x80 按不透明转换。图像按资源传输头的尺寸线性展开。\n\n这些是完整资源纹理，不一定是游戏实际屏幕画面或完整合成图；屏幕坐标、色板加载、混合模式以及所有纹理的布局未逐项进行游戏内核验，因而个别颜色、透明度或纹理形状可能有偏差。槽 154 中有其他资源的副本，因此可能出现重复。\n\n这里的“全部”指此前盘点的 wZIM 资源，不保证游戏中其他格式、影片或未经盘点的图片也已包含。修改后重新导入需适配原始调色板及资源格式并测试。\n''',encoding='utf-8')
print('textures',len(entries),'not_exported',len(unsupported),'slots',len(slots))
for e in unsupported[:20]:print(e)
