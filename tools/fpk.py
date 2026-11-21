#!/usr/bin/env python3
"""Inspect the Yangus image.bin FPK variant; payload decompression is not yet known."""
import argparse, hashlib, json, os, struct

def read_index(f):
    size=os.fstat(f.fileno()).st_size; h=f.read(0x80)
    if h[:4]!=b'fpk\0': raise ValueError('not FPK')
    count,alignment,table_start,_,table_size=struct.unpack_from('<5I',h,8)
    base,declared=struct.unpack_from('<2I',h,40)
    if count>100000 or alignment!=2048 or table_start!=128 or base>size or base+declared!=size or 16*count>table_size: raise ValueError('unsupported FPK header')
    f.seek(table_start); table=f.read(table_size)
    if len(table)!=table_size: raise ValueError('invalid table')
    entries=[]
    for i in range(count):
        flags,off,stored,raw=struct.unpack_from('<4I',table,i*16)
        if flags or off%alignment or base+off+stored>size: raise ValueError('invalid entry '+str(i))
        entry={'id':i,'relative_offset':off,'offset':base+off,'stored_size':stored,'unpacked_size':raw,'flags':flags}
        if stored:
            f.seek(base+off); b=f.read(16)
            if len(b)<16 or b[:4]!=b'\x00V3a' or struct.unpack_from('<II',b,8)!=(raw,stored): raise ValueError('invalid V3a header '+str(i))
            entry.update(format='V3a',field_04=struct.unpack_from('<I',b,4)[0])
        else:
            if off or raw: raise ValueError('invalid empty entry '+str(i))
            entry['format']='empty'
        entries.append(entry)
    spans=sorted((x['relative_offset'],x['relative_offset']+x['stored_size'],x['id']) for x in entries if x['stored_size'])
    for a,b in zip(spans,spans[1:]):
        if a[1]>b[0]: raise ValueError('overlapping entries %s and %s' % (a[2],b[2]))
    return {'size':size,'alignment':alignment,'table_offset':table_start,'table_size':table_size,'data_offset':base,'entry_count':count,'entries':entries}

def main():
    p=argparse.ArgumentParser();p.add_argument('archive');sub=p.add_subparsers(dest='cmd',required=True);sub.add_parser('inventory');e=sub.add_parser('extract');e.add_argument('id',type=int);e.add_argument('output');a=p.parse_args()
    with open(a.archive,'rb') as f:
        inv=read_index(f)
        if a.cmd=='inventory': print(json.dumps(inv,indent=2));return
        if a.id<0 or a.id>=inv['entry_count']: raise ValueError('entry out of range')
        x=inv['entries'][a.id]
        if x['format']=='empty': raise ValueError('empty entry')
        f.seek(x['offset']);data=f.read(x['stored_size']);digest=hashlib.sha256(data).hexdigest()
        with open(a.output,'xb') as o:o.write(data)
        with open(a.output,'rb') as o:
            if hashlib.file_digest(o,'sha256').hexdigest()!=digest: raise ValueError('verification failed')
        print(json.dumps({'entry':x,'sha256':digest},indent=2))
if __name__=='__main__':main()
