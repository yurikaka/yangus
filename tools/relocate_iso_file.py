#!/usr/bin/env python3
"""Relocate one root ISO9660 file into verified zero sectors on a new copy.

Experiment only: ISO-unlisted reads and real PS2 disc layout compatibility are
not ruled out by the checks below.
"""
import argparse,hashlib,json,os,shutil,struct
import iso9660
from replace_iso_file import digest_region

def root_record(f,inv,path):
 root=inv['root'];data=iso9660.read_at(f,root['extent']*2048,root['size']);pos=0;found=[]
 while pos<len(data):
  n=data[pos]
  if not n:pos=(pos//2048+1)*2048;continue
  if n<34 or pos+n>len(data):raise ValueError('bad directory record')
  rec=iso9660.record(data[pos:pos+n])
  if '/'+rec['name']==path:found.append((root['extent']*2048+pos,rec))
  pos+=n
 if len(found)!=1:raise ValueError('root file record not unique')
 return found[0]

def zero_region(f,off,size):
 f.seek(off)
 while size:
  b=f.read(min(size,4*1024*1024))
  if not b or any(b):return False
  size-=len(b)
 return True

def main():
 p=argparse.ArgumentParser();p.add_argument('iso');p.add_argument('iso_path');p.add_argument('replacement');p.add_argument('output');p.add_argument('--source-sha256',required=True);a=p.parse_args()
 if '/' in a.iso_path[1:] or not a.iso_path.startswith('/'):raise ValueError('only root files supported')
 if os.path.exists(a.output) or os.path.realpath(a.iso)==os.path.realpath(a.output):raise ValueError('output must be new')
 with open(a.iso,'rb') as src,open(a.replacement,'rb') as rep:
  inv=iso9660.scan(src);sourcehash,_=iso9660.digest(src)
  if sourcehash!=a.source_sha256:raise ValueError('source hash mismatch')
  location,rec=root_record(src,inv,a.iso_path);entry=next(x for x in inv['entries'] if x['path']==a.iso_path)
  if rec['flags']&2 or rec['extent']!=entry['extent'] or rec['size']!=entry['size']:raise ValueError('unexpected source file record')
  # Place after all listed files, leaving the last physical sector untouched.
  last=max(x['byte_offset']+x['size'] for x in inv['entries']);dest=(last+2047)//2048*2048;size=os.fstat(rep.fileno()).st_size
  if not size or dest+size>inv['iso_size']-2048 or not zero_region(src,dest,size):raise ValueError('destination is not verified zero padding')
  record_off=location+2;record_end=record_off+16
  if record_end>dest:raise ValueError('unexpected region order')
  before=digest_region(src,0,record_off);middle=digest_region(src,record_end,dest-record_end);tail=digest_region(src,dest+size,inv['iso_size']-dest-size);filehash=digest_region(rep,0,size)
  with open(a.output,'xb') as out:
   src.seek(0);shutil.copyfileobj(src,out,4*1024*1024)
   out.seek(record_off);out.write(struct.pack('<I',dest//2048)+struct.pack('>I',dest//2048)+struct.pack('<I',size)+struct.pack('>I',size))
   out.seek(dest);rep.seek(0);shutil.copyfileobj(rep,out,4*1024*1024)
 with open(a.output,'rb') as out:
  result=iso9660.scan(out);other=[x for x in inv['entries'] if x['path']!=a.iso_path];otherout=[x for x in result['entries'] if x['path']!=a.iso_path]
  changed=next(x for x in result['entries'] if x['path']==a.iso_path)
  if other!=otherout or changed['byte_offset']!=dest or changed['size']!=size or os.fstat(out.fileno()).st_size!=inv['iso_size']:raise ValueError('directory validation failed')
  if digest_region(out,0,record_off)!=before or digest_region(out,record_end,dest-record_end)!=middle or digest_region(out,dest+size,inv['iso_size']-dest-size)!=tail or digest_region(out,dest,size)!=filehash:raise ValueError('output comparison failed')
  out.seek(0);outputhash=hashlib.file_digest(out,'sha256').hexdigest()
 print(json.dumps({'source_sha256':sourcehash,'output_sha256':outputhash,'new_extent':dest//2048,'new_offset':dest,'new_size':size,'original_offset':entry['byte_offset'],'original_size':entry['size'],'replacement_sha256':filehash.hex(),'warning':'Experimental: unlisted disc reads and PS2 hardware not verified'},indent=2))
if __name__=='__main__':main()
