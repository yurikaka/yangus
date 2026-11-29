#!/usr/bin/env python3
"""Replace all CJK glyphs in a built font with Noto Sans SC 500 and verify."""
import hashlib,json,struct,sys
from pathlib import Path
import inspect_font,font_glyph,rasterize_glyph,add_font_load_segment
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'build/full-repro-v43';OUT=ROOT/'build/all-cjk-w500-v1';OUT.mkdir(exist_ok=False)
font=bytearray((BASE/'font.bin').read_bytes());info=inspect_font.inspect(font,0)
ttf=ROOT/'fonts/NotoSansSC-wght500.ttf';entries=[e for e in info['entries'] if 0x3400<=e['key']<=0x9fff or 0xf900<=e['key']<=0xfaff]
if not entries:raise ValueError('no CJK entries')
# Use one parsed map, keeping the paired glyph packing and all metrics intact.
for j,e in enumerate(entries):
 key=e['key'];value=e['value'];selector=value&15;off=info['fimg_offset']+(value>>4)
 if selector not in (0,2) or font[off:off+2]!=b'_f':raise ValueError('bad glyph '+hex(key))
 size=struct.unpack_from('<H',font,off+2)[0];width=struct.unpack_from('<I',font,off+12)[0]
 if width!=32 or size!=16+width*16:raise ValueError('unsupported glyph '+hex(key))
 pix=rasterize_glyph.rasterize(ttf,chr(key))
 for y in range(32):
  for xx in range(width):
   pos=off+16+y*(width//2)+xx//2;shift=selector+4*(xx%2);font[pos]=(font[pos]&~(3<<shift))|(pix[y*width+xx]<<shift)
 if (j+1)%500==0:print('updated',j+1,'/',len(entries),flush=True)
new=bytes(font);original=(BASE/'font.bin').read_bytes();after=inspect_font.inspect(new,0)
if info['entries']!=after['entries']:raise ValueError('font map changed')
# Independent glyph decode must match the exact raster output for every key.
for j,e in enumerate(entries):
 key=e['key'];g=font_glyph.glyph_info(new,0,key)
 if font_glyph.decode(new,g)!=rasterize_glyph.rasterize(ttf,chr(key)):raise ValueError('glyph mismatch '+hex(key))
 if (j+1)%500==0:print('verified',j+1,'/',len(entries),flush=True)
# Each non-CJK glyph must be pixel-identical.
count=0
for e in info['entries']:
 key=e['key']
 if 0x3400<=key<=0x9fff or 0xf900<=key<=0xfaff:continue
 try:
  before=font_glyph.decode(original,font_glyph.glyph_info(original,0,key));now=font_glyph.decode(new,font_glyph.glyph_info(new,0,key))
 except ValueError:continue
 if before!=now:raise ValueError('non-CJK glyph changed '+hex(key))
 count+=1
(OUT/'font.bin').write_bytes(new)
elf,offset=add_font_load_segment.build((BASE/'original.elf').read_bytes(),new,base=0x01800000,allow_glyph_changes=True)
if len(elf)!=(BASE/'translated.elf').stat().st_size:raise ValueError('ELF length changed')
(OUT/'translated.elf').write_bytes(elf)
report={'font':'Noto Sans SC weight 500','cjk_verified':len(entries),'non_cjk_unchanged':count,'font_sha256':hashlib.sha256(new).hexdigest(),'elf_sha256':hashlib.sha256(elf).hexdigest(),'sample_codepoints':['春','秋','鸟','鱼','兽']}
(OUT/'font-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True)
