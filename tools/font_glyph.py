#!/usr/bin/env python3
"""Read/write experimentally decoded two-bit paired glyphs in a font chunk."""
import argparse,hashlib,json,struct
import inspect_font

def glyph_info(elf,base,key):
 info=inspect_font.inspect(elf,base);matches=[x for x in info['entries'] if x['key']==key]
 if len(matches)!=1:raise ValueError('font key not found')
 value=matches[0]['value'];selector=value&15;off=info['fimg_offset']+(value>>4);img_end=info['fref_offset']
 if selector not in (0,2) or off<info['fimg_offset']+8 or off+16>img_end or elf[off:off+2]!=b'_f':raise ValueError('not a supported glyph mapping')
 size=struct.unpack_from('<H',elf,off+2)[0];advance0,advance1,width=struct.unpack_from('<III',elf,off+4)
 if width==0 or width%2 or size!=16+width*16 or off+size>img_end:raise ValueError('unsupported glyph record shape')
 return {'key':key,'record_offset':off,'record_size':size,'selector':selector,'width':width,'height':32,'advance_fields':[advance0,advance1]}

def decode(elf,info):
 w=info['width'];sel=info['selector'];data=elf[info['record_offset']+16:info['record_offset']+info['record_size']]
 return bytes((data[y*(w//2)+x//2]>>(sel+4*(x%2)))&3 for y in range(32) for x in range(w))

def replace(elf,info,pixels):
 w=info['width'];sel=info['selector']
 if len(pixels)!=w*32 or any(v>3 for v in pixels):raise ValueError('pixels must have width*32 values in 0..3')
 result=bytearray(elf);base=info['record_offset']+16
 for y in range(32):
  for x in range(w):
   off=base+y*(w//2)+x//2;shift=sel+4*(x%2);mask=3<<shift
   result[off]=(result[off]&~mask)|(pixels[y*w+x]<<shift)
 return bytes(result)

def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
 for command in ('extract','replace'):
  s=sub.add_parser(command);s.add_argument('elf');s.add_argument('font_offset',type=lambda x:int(x,0));s.add_argument('key',type=lambda x:int(x,0));s.add_argument('pixels');
  if command=='replace':s.add_argument('output')
 a=p.parse_args()
 with open(a.elf,'rb') as f:b=f.read()
 info=glyph_info(b,a.font_offset,a.key)
 if a.cmd=='extract':
  pixels=decode(b,info)
  with open(a.pixels,'xb') as f:f.write(('P5\n%d 32\n3\n'%info['width']).encode()+pixels)
 else:
  # Input is raw values, not PGM: exactly width*32 bytes each in 0..3.
  with open(a.pixels,'rb') as f:pixels=f.read()
  out=replace(b,info,pixels)
  if decode(out,info)!=pixels:raise ValueError('glyph readback mismatch')
  with open(a.output,'xb') as f:f.write(out)
 info['source_sha256']=hashlib.sha256(b).hexdigest();print(json.dumps(info,indent=2))
if __name__=='__main__':main()
