#!/usr/bin/env python3
"""Read-only ISO9660 inventory and extraction; no third-party dependencies."""
import argparse, hashlib, json, os, struct
from pathlib import Path
SECTOR=2048

def both32(b, offset):
    a=struct.unpack_from('<I',b,offset)[0]; z=struct.unpack_from('>I',b,offset+4)[0]
    if a != z: raise ValueError('ISO both-endian integer mismatch')
    return a

def record(b):
    n=b[32]; name=b[33:33+n]
    return {'name':name.decode('ascii'), 'extent':both32(b,2), 'size':both32(b,10), 'flags':b[25], 'date_raw':b[18:25].hex(), 'volume_sequence':struct.unpack_from('<H',b,28)[0]}

def read_at(f, off, size):
    f.seek(off); b=f.read(size)
    if len(b)!=size: raise ValueError('truncated ISO')
    return b

def scan(f):
    size=os.fstat(f.fileno()).st_size
    descriptors=[]; pvd=None
    for sector in range(16, 256):
        d=read_at(f,sector*SECTOR,SECTOR)
        if d[1:6]!=b'CD001' or d[6]!=1: raise ValueError('invalid volume descriptor')
        descriptors.append({'sector':sector,'type':d[0]})
        if d[0]==1 and pvd is None: pvd=d
        if d[0]==255: break
    else: raise ValueError('missing volume descriptor terminator')
    if pvd is None: raise ValueError('missing primary descriptor')
    logical=struct.unpack_from('<H',pvd,128)[0]
    if logical!=SECTOR or struct.unpack_from('>H',pvd,130)[0]!=SECTOR: raise ValueError('unsupported logical block size')
    root=record(pvd[156:]); entries=[]; seen=set()
    def visit(rec,path):
        extent, length=rec['extent'],rec['size']
        if extent*SECTOR+length>size: raise ValueError('extent out of bounds: '+path)
        if rec['flags'] & 2:
            key=(extent,length)
            if key in seen: raise ValueError('directory cycle or alias: '+path)
            seen.add(key)
            data=read_at(f,extent*SECTOR,length); pos=0
            while pos<len(data):
                n=data[pos]
                if not n: pos=(pos//SECTOR+1)*SECTOR; continue
                if n<34 or pos+n>len(data) or pos//SECTOR!=(pos+n-1)//SECTOR: raise ValueError('bad directory record')
                child=record(data[pos:pos+n]); pos+=n
                if child['name'] in ('\x00','\x01'): continue
                childpath=path+'/'+child['name']; child['path']=childpath; child['byte_offset']=child['extent']*SECTOR
                if child['flags'] & 0x80: raise ValueError('multi-extent file unsupported')
                entries.append(child); visit(child,childpath)
    visit(root,'')
    return {'iso_size':size,'volume_id':pvd[40:72].decode('ascii').rstrip(),'volume_space_sectors':both32(pvd,80),'descriptors':descriptors,'root':root,'entries':entries}

def digest(f):
    f.seek(0); h=hashlib.sha256(); h1=hashlib.sha1()
    while True:
        b=f.read(4*1024*1024)
        if not b: break
        h.update(b); h1.update(b)
    return h.hexdigest(),h1.hexdigest()

def main():
    p=argparse.ArgumentParser(); p.add_argument('iso'); sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('inventory'); e=sub.add_parser('extract'); e.add_argument('path'); e.add_argument('output')
    a=p.parse_args()
    with open(a.iso,'rb') as f:
        inv=scan(f)
        if a.action=='inventory':
            inv['sha256'], inv['sha1']=digest(f)
            print(json.dumps(inv,indent=2,ensure_ascii=False))
        else:
            matches=[x for x in inv['entries'] if x['path']==a.path and not x['flags']&2]
            if len(matches)!=1: raise ValueError('file path not found or ambiguous')
            x=matches[0]; output=Path(a.output)
            if output.exists() or os.path.realpath(output)==os.path.realpath(a.iso): raise ValueError('output already exists')
            h=hashlib.sha256(); f.seek(x['byte_offset']); left=x['size']
            with output.open('xb') as out:
                while left:
                    b=f.read(min(left,4*1024*1024))
                    if not b: raise ValueError('truncated file')
                    out.write(b); h.update(b); left-=len(b)
            with output.open('rb') as check:
                h2=hashlib.file_digest(check,'sha256').hexdigest()
            if h.hexdigest()!=h2: raise ValueError('extraction verification failed')
            print(json.dumps({'source':x,'sha256':h2,'output':str(output)},indent=2))
if __name__=='__main__': main()
