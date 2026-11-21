#!/usr/bin/env python3
"""Create a copy with one equal-size ISO9660 file replaced, then verify."""
import argparse,hashlib,json,os,shutil
import iso9660
SOURCE='e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d'

def digest_region(f,offset,length):
 f.seek(offset);h=hashlib.sha256()
 while length:
  b=f.read(min(length,4*1024*1024))
  if not b:raise ValueError('short file')
  h.update(b);length-=len(b)
 return h.digest()

def main():
 p=argparse.ArgumentParser();p.add_argument('iso');p.add_argument('iso_path');p.add_argument('replacement');p.add_argument('output');p.add_argument('--source-sha256',default=SOURCE,help='explicitly pin a non-original input ISO');a=p.parse_args()
 if os.path.exists(a.output) or os.path.realpath(a.iso)==os.path.realpath(a.output):raise ValueError('output must be new')
 with open(a.iso,'rb') as src,open(a.replacement,'rb') as rep:
  inv=iso9660.scan(src);sha,_=iso9660.digest(src)
  if sha!=a.source_sha256:raise ValueError('unexpected source ISO')
  matches=[x for x in inv['entries'] if x['path']==a.iso_path and not x['flags']&2]
  if len(matches)!=1:raise ValueError('path not found or ambiguous')
  x=matches[0];offset=x['byte_offset'];length=x['size'];total=inv['iso_size']
  if os.fstat(rep.fileno()).st_size!=length:raise ValueError('replacement size differs')
  before=digest_region(src,0,offset);after=digest_region(src,offset+length,total-offset-length);replacement_hash=digest_region(rep,0,length)
  src.seek(0);rep.seek(0)
  with open(a.output,'xb') as out:
   shutil.copyfileobj(src,out,4*1024*1024);out.seek(offset);shutil.copyfileobj(rep,out,4*1024*1024)
 with open(a.output,'rb') as out:
  if os.fstat(out.fileno()).st_size!=total or digest_region(out,0,offset)!=before or digest_region(out,offset+length,total-offset-length)!=after or digest_region(out,offset,length)!=replacement_hash:raise ValueError('output verification failed')
  rebuilt=iso9660.scan(out)
  if rebuilt!=inv:raise ValueError('ISO structure changed')
  out.seek(0);result=hashlib.file_digest(out,'sha256').hexdigest()
 print(json.dumps({'iso_path':a.iso_path,'replacement_sha256':replacement_hash.hex(),'output_sha256':result,'source_sha256':sha,'warning':'Research build: game boot and display are unverified'},indent=2))
if __name__=='__main__':main()
