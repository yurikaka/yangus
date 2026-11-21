#!/usr/bin/env python3
"""Apply this project's verified PPF3 reference to a new copy, never in place."""
import argparse, hashlib, json, os, shutil, struct
from pathlib import Path
SOURCE='e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d'
PATCH='078acb8fa36c616620f79047510f8db2c2388b85ca5ec204b26f3f75fa8e49aa'
TARGET='bfc21a7e2e2ceb597a356ea8840d7424f9728ada7225d7443a471aef41de1084'
def sha(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    a=argparse.ArgumentParser(); a.add_argument('source'); a.add_argument('patch'); a.add_argument('output'); args=a.parse_args()
    if sha(args.source)!=SOURCE or sha(args.patch)!=PATCH: raise ValueError('unexpected source or patch hash')
    if os.path.exists(args.output) or os.path.realpath(args.source)==os.path.realpath(args.output): raise ValueError('output must be a new file')
    with open(args.patch,'rb') as p, open(args.source,'rb') as source:
        h=p.read(60)
        if h[:6]!=b'PPF30\x02' or h[56:60]!=b'\x00\x01\x00\x00': raise ValueError('unsupported PPF header')
        block=p.read(1024); source.seek(0x9320)
        if block!=source.read(1024): raise ValueError('PPF block check failed')
        size=os.fstat(source.fileno()).st_size
        with open(args.output,'xb') as out:
            source.seek(0); shutil.copyfileobj(source,out,4*1024*1024)
            count=total=0; previous=0
            while True:
                record=p.read(9)
                if not record: break
                if len(record)!=9: raise ValueError('truncated PPF record')
                off,n=struct.unpack('<QB',record)
                if not n or off<previous or off+n>size: raise ValueError('invalid PPF record bounds/order')
                data=p.read(n)
                if len(data)!=n: raise ValueError('truncated PPF payload')
                out.seek(off);out.write(data);count+=1;total+=n;previous=off+n
    target=sha(args.output)
    if target!=TARGET: raise ValueError('output SHA-256 mismatch: '+target)
    print(json.dumps({'records':count,'payload_bytes':total,'sha256':target},indent=2))
if __name__=='__main__': main()
