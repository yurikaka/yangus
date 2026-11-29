#!/usr/bin/env python3
"""Rasterize one licensed TrueType/OpenType glyph to the experimental 2-bpp grid.

Glyph placement matches the original game font metrics: original kanji ink
spans 28-31 px with bottoms at y=29-30 in the 32-px cell (see
reports/font_and_elf.md).  We therefore render with the Noto baseline at
y=26 (ideograph ink lands at top 0-2 / bottom 29-30) at size 30, centered
horizontally on the baseline anchor.  The previous version centered each
glyph's ink bounding box, which made added glyphs visibly smaller and
ragged next to original kanji (e.g. 也 vs 我).
"""
import argparse,functools,hashlib,json,os
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont

@functools.lru_cache(maxsize=8)
def _font_cmap(font_path,mtime_ns,file_size):
 with TTFont(font_path,lazy=True) as font:return frozenset(font.getBestCmap())

@functools.lru_cache(maxsize=16)
def _pillow_font(font_path,mtime_ns,file_size,size):
 return ImageFont.truetype(font_path,size)

def rasterize(font_path,char,width=32,height=32,size=30):
 if len(char)!=1:raise ValueError('expected one Unicode character')
 font_path=os.fspath(font_path);st=os.stat(font_path)
 if ord(char) not in _font_cmap(font_path,st.st_mtime_ns,st.st_size):raise ValueError('character missing in font cmap')
 ft=_pillow_font(font_path,st.st_mtime_ns,st.st_size,size)
 baseline=round(height*26/32)
 canvas=Image.new('L',(width,height))
 ImageDraw.Draw(canvas).text((width//2,baseline),char,font=ft,fill=255,anchor='ms')
 box=canvas.getbbox()
 if not box:raise ValueError('glyph rasterized empty')
 l,t,r,b=box
 if l<0 or t<0 or r>width or b>height:raise ValueError('glyph does not fit canvas: %r %r'%(char,box))
 values=bytes((x*3+127)//255 for x in canvas.tobytes())
 if not any(values):raise ValueError('glyph rasterized empty')
 return values

def main():
 p=argparse.ArgumentParser();p.add_argument('font');p.add_argument('character');p.add_argument('output');p.add_argument('--width',type=int,default=32);p.add_argument('--size',type=int,default=30);a=p.parse_args()
 if a.width not in (16,24,32):raise ValueError('unsupported width')
 pixels=rasterize(a.font,a.character,a.width,32,a.size)
 with open(a.output,'xb') as f:f.write(pixels)
 with open(a.font,'rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 print(json.dumps({'character':a.character,'codepoint':ord(a.character),'width':a.width,'height':32,'font_sha256':sha,'pixels_sha256':hashlib.sha256(pixels).hexdigest(),'size':a.size},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
