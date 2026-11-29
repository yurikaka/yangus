#!/usr/bin/env python3
"""Apply embedded 16-color PS2 CLUT to 256x256 original texture exports."""
import json,struct
from PIL import Image
import export_graphics_edit_pack as x

out=x.OUT/'日文原版_256彩色预览'
out.mkdir(exist_ok=False)
full=out/'完整纹理';full.mkdir()
cut=out/'分图';cut.mkdir()
src=x.OUT/'日文原版_256解码分图'
entries=json.loads((src/'分图坐标映射.json').read_text(encoding='utf-8'))['entries']
planes={}
for e in entries:
 key=(e['slot'],e['image'])
 if key in planes: continue
 b=x.blob(*key,False)
 if struct.unpack_from('<II',b,0x120)!=(256,256) or struct.unpack_from('<I',b,0x34)[0]!=32768:raise ValueError(key)
 pos=0x160+32768+0xc0
 palette=b[pos:pos+64]
 if len(palette)!=64: raise ValueError(key)
 # The CLUT transfer header identifies a 8x2 RGBA32 table. GS alpha 0x80 is 1.0.
 if struct.unpack_from('<II',b,0x160+32768+0x80)!=(8,2):raise ValueError(f'unexpected palette transfer {key}')
 colors=[(*palette[i:i+3],min(255,palette[i+3]*2)) for i in range(0,64,4)]
 indices=x.decode(b,256,256,4).tobytes()
 image=Image.new('RGBA',(256,256));image.putdata([colors[v//17] for v in indices]);planes[key]=image
 image.save(full/f'纹理{key[0]}-{key[1]}.png')
for e in entries:
 a,b,c,d=e['box_inclusive']
 planes[(e['slot'],e['image'])].crop((a,b,c+1,d+1)).save(cut/e['filename'])
(out/'分图坐标映射.json').write_text(json.dumps({'entries':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'使用说明.md').write_text('''# 日文原版彩色纹理预览\n\n包含 146 张完整纹理和 168 张对应分图。每张图的调色板来自原始资源的像素数据之后：16 个 RGBA32 条目；alpha 以 PS2 约定将 0x80 视为完全不透明转换到 PNG。图像内容按 256×256 4 位索引展开，图鉴、地名与分图映射见 JSON。\n\n这是真实内嵌色板数据生成的 RGBA 预览，但游戏实际的混合模式、渲染状态与运行时色板尚未逐项验证，最终显示可能有所不同。分图位置不是已确认的游戏 UV；图鉴名称在行边界有邻行像素，不能保证单图完全干净。请结合完整纹理查看，编辑时保留文件名和像素尺寸。修改后的图片需重新量化到有限色板并测试编码及游戏效果。\n''',encoding='utf-8')
print('完整纹理',len(planes),'分图',len(entries))
