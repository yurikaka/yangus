#!/usr/bin/env python3
"""Rasterize one licensed TrueType/OpenType glyph to the experimental 2-bpp grid."""
import argparse,hashlib,json
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont

def rasterize(font_path,char,width=32,height=32,size=28):
 if len(char)!=1:raise ValueError('expected one Unicode character')
 with TTFont(font_path,lazy=True) as font:
  if ord(char) not in font.getBestCmap():raise ValueError('character missing in font cmap')
 ft=ImageFont.truetype(font_path,size);box=ft.getbbox(char)
 if not box:raise ValueError('empty glyph bounding box')
 l,t,r,b=box;w,h=r-l,b-t
 if w>width or h>height or w<=0 or h<=0:raise ValueError('glyph does not fit canvas')
 canvas=Image.new('L',(width,height));ImageDraw.Draw(canvas).text(((width-w)//2-l,(height-h)//2-t),char,font=ft,fill=255)
 values=bytes((x*3+127)//255 for x in canvas.tobytes())
 if not any(values):raise ValueError('glyph rasterized empty')
 return values

def main():
 p=argparse.ArgumentParser();p.add_argument('font');p.add_argument('character');p.add_argument('output');p.add_argument('--width',type=int,default=32);p.add_argument('--size',type=int,default=28);a=p.parse_args()
 if a.width not in (16,24,32):raise ValueError('unsupported width')
 pixels=rasterize(a.font,a.character,a.width,32,a.size)
 with open(a.output,'xb') as f:f.write(pixels)
 with open(a.font,'rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 print(json.dumps({'character':a.character,'codepoint':ord(a.character),'width':a.width,'height':32,'font_sha256':sha,'pixels_sha256':hashlib.sha256(pixels).hexdigest(),'size':a.size},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
