#!/usr/bin/env python3
"""Inspect the ELF-embedded font/fimg/fref chunks without decoding texture data."""
import argparse,collections,hashlib,json,struct

def inspect(data,base):
 if base<0 or base+32>len(data) or data[base:base+4]!=b'font':raise ValueError('font header missing')
 size=struct.unpack_from('<I',data,base+4)[0];end=base+size
 if size<24 or end>len(data) or data[base+8:base+12]!=b'fimg':raise ValueError('invalid font size or fimg')
 imgsize=struct.unpack_from('<I',data,base+12)[0];ref=base+8+imgsize
 if imgsize<16 or ref+8>end or data[ref:ref+4]!=b'fref':raise ValueError('invalid fimg length or fref')
 reflen=struct.unpack_from('<I',data,ref+4)[0]
 if reflen<8 or reflen%8 or ref+reflen+8!=end:raise ValueError('invalid fref bounds')
 trailer=ref+reflen
 if data[trailer:trailer+4]!=b'_i\x08\x00':raise ValueError('missing _i trailer')
 pairs=[struct.unpack_from('<II',data,i) for i in range(ref+8,trailer,8)]
 if len({x for x,_ in pairs})!=len(pairs) or pairs!=sorted(pairs):raise ValueError('fref keys not unique and sorted')
 ranges=collections.Counter('hangul_syllables' if 0xac00<=x<=0xd7a3 else 'cjk_unified_ideographs' if 0x4e00<=x<=0x9fff else 'other' for x,_ in pairs)
 records={};p=base+16
 while p<ref:
  if p+16>ref or data[p:p+2]!=b'_f':raise ValueError('invalid glyph record')
  n=struct.unpack_from('<H',data,p+2)[0]
  if n<16 or p+n>ref:raise ValueError('invalid glyph record length')
  records[p]=n;p+=n
 if p!=ref:raise ValueError('glyph record alignment mismatch')
 mapped=sum(1 for _,v in pairs if (v&15) in (0,2) and base+8+(v>>4) in records)
 return {'glyph_records':len(records),'mapped_records':mapped,'unresolved_mappings':len(pairs)-mapped,'offset':base,'size':size,'fimg_offset':base+8,'fimg_size_including_header':imgsize,'fimg_header_hex':data[base+16:base+32].hex(),'fref_offset':ref,'fref_size_including_header':reflen,'trailer_hex':data[trailer:end].hex(),'entry_count':len(pairs),'ranges':dict(ranges),'font_sha256':hashlib.sha256(data[base:end]).hexdigest(),'entries':[{'key':x,'value':y} for x,y in pairs]}

def main():
 p=argparse.ArgumentParser();p.add_argument('elf');p.add_argument('offset',type=lambda x:int(x,0));a=p.parse_args()
 with open(a.elf,'rb') as f:data=f.read()
 result=inspect(data,a.offset);result['elf_sha256']=hashlib.sha256(data).hexdigest();result['warning']='fref value semantics, image format and glyph rendering are not yet verified'
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
