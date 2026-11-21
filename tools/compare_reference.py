#!/usr/bin/env python3
"""Map PPF records and actual differing bytes to ISO files and FPK entries."""
import argparse,bisect,collections,json,struct

def main():
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('patch');p.add_argument('iso_inventory');p.add_argument('fpk_inventory');a=p.parse_args()
 inv=json.load(open(a.iso_inventory)); fpk=json.load(open(a.fpk_inventory)); files=sorted((x['byte_offset'],x['byte_offset']+x['size'],x['path']) for x in inv['entries'] if not x['flags']&2)
 image=next(x for x in inv['entries'] if x['path']=='/IMAGE.BIN;1'); base=image['byte_offset']; entries=[(base+x['offset'],base+x['offset']+x['stored_size'],str(x['id'])) for x in fpk['entries'] if x['stored_size']];starts=[x[0] for x in entries]
 totals=collections.defaultdict(lambda:[0,0,0]); archives=collections.defaultdict(lambda:[0,0,0]);outside=0;last=0;records=0
 with open(a.source,'rb') as src,open(a.patch,'rb') as patch:
  patch.seek(1084)
  while h:=patch.read(9):
   if len(h)!=9:raise ValueError('truncated record')
   off,n=struct.unpack('<QB',h);data=patch.read(n)
   if len(data)!=n or not n or off<last:raise ValueError('invalid record')
   last=off+n;records+=1;src.seek(off);orig=src.read(n)
   if len(orig)!=n:raise ValueError('out of bounds')
   # Group per byte to correctly account for crossing file/entry boundaries.
   touched=set();touched_entry=set()
   for i,(x,y) in enumerate(zip(orig,data)):
    pos=off+i; name=next((name for lo,hi,name in files if lo<=pos<hi),'[outside ISO files]'); d=totals[name];d[1]+=1;d[2]+=x!=y;touched.add(name)
    if name=='/IMAGE.BIN;1':
     j=bisect.bisect_right(starts,pos)-1; key=entries[j][2] if j>=0 and pos<entries[j][1] else '[header/table/padding]';v=archives[key];v[1]+=1;v[2]+=x!=y;touched_entry.add(key)
   for k in touched:totals[k][0]+=1
   for k in touched_entry:archives[k][0]+=1
 def convert(d):return {k:{'records':v[0],'payload_bytes':v[1],'changed_bytes':v[2]} for k,v in sorted(d.items())}
 print(json.dumps({'records':records,'iso_files':convert(totals),'fpk_entries':convert(archives)},indent=2))
if __name__=='__main__':main()
