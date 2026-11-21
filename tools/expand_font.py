#!/usr/bin/env python3
"""Build a standalone expanded font resource; integration is not yet supported."""
import argparse,hashlib,json,struct
import font_glyph,inspect_font

def expand(font, additions):
    info=inspect_font.inspect(font,0)
    if info['size']!=len(font):raise ValueError('expected standalone font without trailing data')
    if not additions:return font
    if len(additions)%2:raise ValueError('glyphs must be supplied in pairs')
    old={e['key']:e['value'] for e in info['entries']};keys=[k for k,_ in additions]
    if len(keys)!=len(set(keys)) or any(k in old or k<0 or k>0xffff or 0xd800<=k<=0xdfff for k in keys):raise ValueError('invalid, duplicate or already-present key')
    if any(len(p)!=1024 or any(v>3 for v in p) for _,p in additions):raise ValueError('each glyph must have 1024 values in 0..3')
    # Existing fimg bytes remain byte-for-byte unchanged; append 32x32 pairs.
    old_img=font[8:info['fref_offset']];records=bytearray();mapping=dict(old)
    for n in range(0,len(additions),2):
        record_relative=len(old_img)+len(records)
        for selector,(key,_) in zip((0,2),additions[n:n+2]):mapping[key]=(record_relative<<4)|selector
        records.extend(b'_f'+struct.pack('<HIII',528,33,33,32)+bytes(512))
    new_img_size=len(old_img)+len(records)
    # The Japanese 0xFFE2 mapping points exactly to the old fimg end. Its
    # meaning is unknown; preserve this relationship rather than pointing it
    # at a newly inserted glyph. Runtime behavior must still be verified.
    old_end_value=info['fimg_size_including_header']<<4
    endpoints=[k for k,v in old.items() if v==old_end_value]
    for key in endpoints:mapping[key]=new_img_size<<4
    image=bytearray(old_img);struct.pack_into('<I',image,4,new_img_size);image.extend(records)
    entries=b''.join(struct.pack('<II',k,v) for k,v in sorted(mapping.items()))
    ref=b'fref'+struct.pack('<I',8+len(entries))+entries
    trailer=bytes.fromhex(info['trailer_hex']);total=8+len(image)+len(ref)+len(trailer)
    result=b'font'+struct.pack('<I',total)+bytes(image)+ref+trailer
    for key,pixels in additions:
        gi=font_glyph.glyph_info(result,0,key);result=font_glyph.replace(result,gi,pixels)
    new=inspect_font.inspect(result,0);newmap={x['key']:x['value'] for x in new['entries']}
    if newmap!=mapping or result[16:info['fref_offset']]!=font[16:info['fref_offset']]:raise ValueError('existing image or mapping changed')
    for key,pixels in additions:
        if font_glyph.decode(result,font_glyph.glyph_info(result,0,key))!=pixels:raise ValueError('glyph verification failed')
    return result

def main():
 p=argparse.ArgumentParser();p.add_argument('elf');p.add_argument('font_offset',type=lambda x:int(x,0));p.add_argument('manifest');p.add_argument('output');p.add_argument('--source-sha256',required=True);a=p.parse_args()
 with open(a.elf,'rb') as f:elf=f.read()
 if hashlib.sha256(elf).hexdigest()!=a.source_sha256:raise ValueError('source hash mismatch')
 info=inspect_font.inspect(elf,a.font_offset);src=elf[a.font_offset:a.font_offset+info['size']]
 with open(a.manifest,encoding='utf-8') as f:items=json.load(f)
 additions=[]
 for item in items:
  if set(item)!={'character','pixels'} or len(item['character'])!=1:raise ValueError('invalid glyph manifest')
  with open(item['pixels'],'rb') as f:pixels=f.read()
  additions.append((ord(item['character']),pixels))
 result=expand(src,additions)
 with open(a.output,'xb') as f:f.write(result)
 print(json.dumps({'source_font_sha256':hashlib.sha256(src).hexdigest(),'output_sha256':hashlib.sha256(result).hexdigest(),'source_size':len(src),'output_size':len(result),'added_keys':[hex(k) for k,_ in additions],'warning':'Standalone experimental font; not integrated or validated in game'},indent=2))
if __name__=='__main__':main()
