#!/usr/bin/env python3
"""Inspect slot 154's indexed message table without interpreting control codes."""
import argparse,hashlib,json,struct

# Observed in the decompressed, hash-identified Japanese slot 154 only.
SLOT154_SHA256='55daee22daf7f4408fe44bb4af460b5d17e14ed82c8cbf34d4aa6d24c58779f8'

def u32(b,p):
    if p<0 or p+4>len(b):raise ValueError('truncated uint32')
    return struct.unpack_from('<I',b,p)[0]

def locate(slot, part=20):
    if len(slot)<8:raise ValueError('short container')
    n=u32(slot,0);header=u32(slot,4)
    if n!=23 or header!=0x80 or 8+n*4>header:raise ValueError('unexpected container header')
    offsets=[u32(slot,8+i*4) for i in range(n)]
    if offsets!=sorted(offsets) or any(x<header or x>len(slot) for x in offsets):raise ValueError('invalid container offsets')
    if part not in (20,21,22):raise ValueError('unsupported message subresource')
    start=offsets[part];end=offsets[part+1] if part+1<n else len(slot)
    if end<=start:raise ValueError('empty message table')
    return start,end

def candidate_text(raw):
    """Find observed FF FF / byte count / UTF-16BE spans; other bytes stay opaque."""
    spans=[]; pos=0
    while (pos:=raw.find(b'\xff\xff',pos))>=0:
        if pos+3>len(raw):raise ValueError('truncated candidate text header')
        count=raw[pos+2]; end=pos+3+2*count
        if end>len(raw):raise ValueError('candidate text outside record')
        try:text=raw[pos+3:end].decode('utf-16-be')
        except UnicodeDecodeError as exc:raise ValueError('invalid candidate UTF-16BE') from exc
        spans.append({'record_offset':pos,'utf16_code_units':count,'text':text})
        pos=end
    return spans

def parse(data,slot_offset=0):
    if len(data)<12 or u32(data,0)!=1:raise ValueError('unexpected table version')
    groups=u32(data,4);payload_size=u32(data,8)
    if not 1<=groups<=256 or 12+groups*12>len(data):raise ValueError('unexpected group count')
    desc=[]; allptr=[]; expected_table=12+groups*12
    for i in range(groups):
        tag,count,offset=struct.unpack_from('<III',data,12+i*12)
        if count==0 or count>100000 or offset!=expected_table or offset+count*4>len(data):raise ValueError('invalid group index')
        p=list(struct.unpack_from('<%dI'%count,data,offset)); allptr.extend(p)
        desc.append((tag,count,offset,p));expected_table+=count*4
    if not allptr or allptr[0]!=expected_table:raise ValueError('index does not meet payload')
    end=allptr[0]+payload_size
    if end>len(data) or allptr!=sorted(allptr) or any(x<allptr[0] or x>=end for x in allptr):raise ValueError('invalid message pointers')
    boundaries=allptr[1:]+[end];records=[];cursor=0
    for tag,count,table,pointers in desc:
        for i,pos in enumerate(pointers):
            stop=boundaries[cursor];cursor+=1
            raw=data[pos:stop]
            if not raw or raw[-1]!=0x0a:raise ValueError('unexpected record terminator')
            records.append({'id':f'{tag:02x}:{i:04d}','group':tag,'index':i,'index_offset':slot_offset+table+4*i,'resource_offset':pos,'slot_offset':slot_offset+pos,'length':len(raw),'raw_hex':raw.hex(),'candidate_text':candidate_text(raw)})
    return {'group_count':groups,'message_count':len(records),'payload_offset':allptr[0],'payload_size':payload_size,'trailing_bytes':len(data)-end,'groups':[{'tag':t,'count':n,'index_offset':o} for t,n,o,_ in desc],'messages':records}

def main():
    p=argparse.ArgumentParser();p.add_argument('slot154');p.add_argument('output');p.add_argument('--part',type=int,choices=(20,21,22),default=20);a=p.parse_args()
    with open(a.slot154,'rb') as f:slot=f.read()
    sha=hashlib.sha256(slot).hexdigest()
    if sha!=SLOT154_SHA256:raise ValueError('unexpected slot 154 hash: '+sha)
    start,end=locate(slot,a.part);result=parse(slot[start:end],start);result.update(source_sha256=sha,subresource_index=a.part,slot_resource_offset=start,slot_resource_length=end-start,control_codes='unparsed',encoding='mixed; length-prefixed UTF-16BE candidate spans; remaining bytes opaque')
    with open(a.output,'x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print('extracted %d records from 0x%x' %(result['message_count'],start))
if __name__=='__main__':main()
