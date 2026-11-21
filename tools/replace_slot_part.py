#!/usr/bin/env python3
"""Experimental slot 154 container reassembly, not a game-ready build."""
import argparse,hashlib,json,struct
import message_table as m

def replace(slot,part,replacement):
    start,end=m.locate(slot,part);m.parse(slot[start:end]);m.parse(replacement)
    if replacement==slot[start:end]:return slot
    # The observed following section starts are 64-byte aligned. Preserve the
    # complete existing tail of the new table and pad only before the next one.
    padding=(-len(replacement))%64
    modified=bytearray(slot[:start]+replacement+b'\0'*padding+slot[end:])
    shift=len(replacement)+padding-(end-start)
    for i in range(23):
        ptr=struct.unpack_from('<I',slot,8+i*4)[0]
        if i>part:struct.pack_into('<I',modified,8+i*4,ptr+shift)
    newstart,newend=m.locate(modified,part)
    if newstart!=start or newend!=start+len(replacement)+padding:raise ValueError('container validation failed')
    m.parse(modified[newstart:newend])
    # Verify all other bytes beyond table and index are preserved.
    if modified[newend:]!=slot[end:]:raise ValueError('tail changed')
    return bytes(modified)

def main():
    p=argparse.ArgumentParser();p.add_argument('slot154');p.add_argument('table');p.add_argument('output');p.add_argument('--part',type=int,choices=(20,21,22),default=20);a=p.parse_args()
    with open(a.slot154,'rb') as f:slot=f.read()
    if hashlib.sha256(slot).hexdigest()!=m.SLOT154_SHA256:raise ValueError('unexpected source slot')
    with open(a.table,'rb') as f:table=f.read()
    out=replace(slot,a.part,table)
    with open(a.output,'xb') as f:f.write(out)
    with open(a.output,'rb') as f:
        if f.read()!=out:raise ValueError('output readback failed')
    print(json.dumps({'part':a.part,'source_size':len(slot),'result_size':len(out),'sha256':hashlib.sha256(out).hexdigest(),'warning':'Experimental; internal references, compression and game behavior unverified'},indent=2))
if __name__=='__main__':main()
