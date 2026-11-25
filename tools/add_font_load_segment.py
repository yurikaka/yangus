#!/usr/bin/env python3
"""Create experimental ELF with a separate load segment for an expanded font.

Static segment non-overlap is checked. Game heap, stack and loader behavior
are unknown; output is not a release build.
"""
import argparse,hashlib,json,struct
import inspect_font

SOURCE='9e3fb22cf3fc67a36f565d9295331473a5b1a94710daec286bd470da649d0829'
FONT_OFFSET=0x2efe40
BASE=0x01e00000

def build(elf,font,base=BASE,allow_glyph_changes=False):
 if hashlib.sha256(elf).hexdigest()!=SOURCE:raise ValueError('unexpected source ELF')
 oldfont=inspect_font.inspect(elf,FONT_OFFSET);newfont=inspect_font.inspect(font,0)
 if newfont['size']!=len(font):raise ValueError('font contains trailing bytes')
 oldmap={x['key']:x['value'] for x in oldfont['entries']};newmap={x['key']:x['value'] for x in newfont['entries']}
 end_marker=oldfont['fimg_size_including_header']<<4
 for k,v in oldmap.items():
  expected=(newfont['fimg_size_including_header']<<4) if v==end_marker else v
  if newmap.get(k)!=expected:raise ValueError('original font mapping changed')
 if not allow_glyph_changes and font[16:oldfont['fref_offset']-FONT_OFFSET]!=elf[FONT_OFFSET+16:oldfont['fref_offset']]:raise ValueError('original glyph bytes changed')
 if elf[:6]!=b'\x7fELF\x01\x01':raise ValueError('unsupported ELF')
 phoff=struct.unpack_from('<I',elf,28)[0];phentsize,phnum=struct.unpack_from('<HH',elf,42)
 if phentsize!=32 or phnum!=3 or phoff!=52:raise ValueError('unexpected program headers')
 phnew=phoff+phnum*phentsize
 if elf[phnew:phnew+32]!=bytes(32):raise ValueError('no zero program header slot')
 aligned=(len(elf)+4095)&~4095
 if base%4096 or base<0x00100000 or base+len(font)>0x02000000:raise ValueError('font exceeds EE RAM')
 for i in range(phnum):
  typ,off,va,pa,filesz,memsz,flags,align=struct.unpack_from('<8I',elf,phoff+i*32)
  if typ==1 and base<va+memsz and va<base+len(font):raise ValueError('static LOAD overlap')
 if elf[0x75fd8:0x75fdc]!=bytes.fromhex('3f00053c') or elf[0x75fe4:0x75fe8]!=bytes.fromhex('40eea524'):raise ValueError('unexpected font pointer instructions')
 out=bytearray(elf);struct.pack_into('<H',out,44,4)
 struct.pack_into('<8I',out,phnew,1,aligned,base,base,len(font),len(font),6,4096)
 struct.pack_into('<I',out,0x75fd8,0x3c050000|((base+0x8000)>>16))
 struct.pack_into('<I',out,0x75fe4,0x24a50000|(base&0xffff))
 out.extend(bytes(aligned-len(out)));out.extend(font)
 if out[aligned:]!=font or struct.unpack_from('<H',out,44)[0]!=4:raise ValueError('ELF output verification failed')
 return bytes(out),aligned

def main():
 p=argparse.ArgumentParser();p.add_argument('elf');p.add_argument('font');p.add_argument('output');p.add_argument('--load-address',type=lambda x:int(x,0),default=BASE);p.add_argument('--allow-glyph-changes',action='store_true');a=p.parse_args()
 with open(a.elf,'rb') as f:elf=f.read()
 with open(a.font,'rb') as f:font=f.read()
 out,off=build(elf,font,a.load_address,allow_glyph_changes=a.allow_glyph_changes)
 with open(a.output,'xb') as f:f.write(out)
 print(json.dumps({'source_sha256':SOURCE,'output_sha256':hashlib.sha256(out).hexdigest(),'output_size':len(out),'new_file_offset':off,'new_vaddr':a.load_address,'font_bytes':len(font),'warning':'Experimental: dynamic memory overlap and runtime loader behavior unverified'},indent=2))
if __name__=='__main__':main()
