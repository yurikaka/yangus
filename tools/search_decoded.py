#!/usr/bin/env python3
"""Find exact encoded text bytes in V3a resources; results are leads, not scripts."""
import argparse,hashlib,json,struct
import fpk,v3a

def main():
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('text');p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int);a=p.parse_args()
 needles={'utf16be':a.text.encode('utf-16-be'),'utf8':a.text.encode('utf-8'),'shift_jis':a.text.encode('shift_jis')}
 lib=v3a.setup();results=[];errors=[]
 with open(a.archive,'rb') as f:
  inv=fpk.read_index(f);end=a.end if a.end is not None else inv['entry_count']
  if not 0<=a.start<=end<=inv['entry_count']:raise ValueError('invalid range')
  for x in inv['entries'][a.start:end]:
   if not x['stored_size']:continue
   try:
    if x['unpacked_size']>64*1024*1024:raise ValueError('resource exceeds 64 MiB limit')
    f.seek(x['offset']);b=f.read(x['stored_size']);payload=b[16:]
    raw=payload if len(payload)==x['unpacked_size'] else v3a.decode_lha(lib,payload,x['unpacked_size'])
    hits={encoding:{'count':raw.count(needle),'first_offset':raw.find(needle)} for encoding,needle in needles.items() if needle in raw}
    if hits:results.append({'id':x['id'],'unpacked_size':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'hits':hits})
   except Exception as e:errors.append({'id':x['id'],'error':str(e)})
 print(json.dumps({'term':a.text,'start':a.start,'end':end,'warning':'byte matches in independently unverified LH5 output; offsets refer to decompressed slot, not necessarily text record boundaries','results':results,'errors':errors},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
