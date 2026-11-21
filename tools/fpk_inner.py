#!/usr/bin/env python3
"""Inspect uncompressed nested FPK tables, preserving duplicate extents."""
import argparse,collections,hashlib,json,struct

def scan(data):
    if len(data)<128 or data[:4]!=b'fpk\0':raise ValueError('not FPK')
    count,align,table,table2,table_size=struct.unpack_from('<5I',data,8)
    kind,base,area=struct.unpack_from('<III',data,36)
    if kind!=1 or table!=table2 or table<128 or count>100000 or not align or count*16>table_size or table+table_size>base or base+area>len(data):raise ValueError('unsupported inner FPK header')
    entries=[]
    for i in range(count):
        flag,offset,size,tag=struct.unpack_from('<4I',data,table+i*16)
        if flag or offset%align or offset+size>area:raise ValueError('invalid entry '+str(i))
        entries.append({'id':i,'offset':base+offset,'relative_offset':offset,'size':size,'tag_hex':struct.pack('<I',tag).hex(),'flag':flag})
    # Duplicate extents are common; partial overlap remains unverified, so report it.
    counts=collections.Counter((x['offset'],x['size']) for x in entries if x['size'])
    return {'count':count,'alignment':align,'table_offset':table,'table_size':table_size,'data_offset':base,'data_size':area,'name':data[64:128].split(b'\0')[0].decode('ascii',errors='replace'),'duplicate_extent_groups':sum(n>1 for n in counts.values()),'entries':entries}

def main():
    p=argparse.ArgumentParser();p.add_argument('archive');sub=p.add_subparsers(dest='cmd',required=True);sub.add_parser('inventory');e=sub.add_parser('extract');e.add_argument('id',type=int);e.add_argument('output');a=p.parse_args()
    with open(a.archive,'rb') as f:data=f.read()
    info=scan(data)
    if a.cmd=='inventory':print(json.dumps(info,indent=2));return
    if a.id<0 or a.id>=info['count']:raise ValueError('invalid entry ID')
    x=info['entries'][a.id];blob=data[x['offset']:x['offset']+x['size']]
    with open(a.output,'xb') as f:f.write(blob)
    with open(a.output,'rb') as f:
        if hashlib.file_digest(f,'sha256').digest()!=hashlib.sha256(blob).digest():raise ValueError('verification failed')
    print(json.dumps({'entry':x,'sha256':hashlib.sha256(blob).hexdigest()},indent=2))
if __name__=='__main__':main()
