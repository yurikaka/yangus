#!/usr/bin/env python3
"""Experimental fixed-size donor glyph replacement; donor character is removed."""
import argparse,hashlib,json,struct
import font_glyph,inspect_font

def remap(elf,base,donor,target,pixels):
 info=inspect_font.inspect(elf,base);mapping={x['key']:x['value'] for x in info['entries']}
 if donor==target or donor not in mapping or target in mapping:raise ValueError('donor missing or target already present')
 if not (0<=target<=0x10ffff) or 0xd800<=target<=0xdfff:raise ValueError('invalid Unicode target')
 glyph=font_glyph.glyph_info(elf,base,donor);partner_selector=2 if glyph['selector']==0 else 0
 partners=[k for k,v in mapping.items() if v>>4==mapping[donor]>>4 and (v&15)==partner_selector]
 if len(partners)!=1:raise ValueError('glyph does not have exactly one partner')
 partner=font_glyph.glyph_info(elf,base,partners[0]);partner_pixels=font_glyph.decode(elf,partner)
 out=bytearray(font_glyph.replace(elf,glyph,pixels));value=mapping.pop(donor);mapping[target]=value
 start=info['fref_offset']+8
 for i,(key,val) in enumerate(sorted(mapping.items())):struct.pack_into('<II',out,start+8*i,key,val)
 verified=inspect_font.inspect(out,base);newmap={x['key']:x['value'] for x in verified['entries']}
 if newmap!=mapping or font_glyph.decode(out,font_glyph.glyph_info(out,base,target))!=pixels or font_glyph.decode(out,font_glyph.glyph_info(out,base,partners[0]))!=partner_pixels:raise ValueError('readback verification failed')
 return bytes(out),partners[0]

def main():
 p=argparse.ArgumentParser();p.add_argument('elf');p.add_argument('font_offset',type=lambda x:int(x,0));p.add_argument('donor',type=lambda x:int(x,0));p.add_argument('target',type=lambda x:int(x,0));p.add_argument('pixels');p.add_argument('output');p.add_argument('--source-sha256',required=True);a=p.parse_args()
 with open(a.elf,'rb') as f:data=f.read()
 if hashlib.sha256(data).hexdigest()!=a.source_sha256:raise ValueError('source hash mismatch')
 with open(a.pixels,'rb') as f:pixels=f.read()
 out,partner=remap(data,a.font_offset,a.donor,a.target,pixels)
 with open(a.output,'xb') as f:f.write(out)
 print(json.dumps({'source_sha256':a.source_sha256,'result_sha256':hashlib.sha256(out).hexdigest(),'donor':a.donor,'target':a.target,'partner_preserved':partner,'warning':'Experimental: donor character is lost; game behavior unverified'},indent=2))
if __name__=='__main__':main()
