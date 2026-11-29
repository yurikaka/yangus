#!/usr/bin/env python3
"""Experimental message-table rewriter; no container/ISO rebuilding."""
import argparse,hashlib,json,struct
import message_table as m

def rebuild(table,edits):
    parsed=m.parse(table); lookup={r['id']:r for r in parsed['messages']}
    if len(lookup)!=len(parsed['messages']):raise ValueError('ambiguous record IDs')
    changes={};raw_changes={}
    for edit in edits:
        if set(edit)=={'id','span','source','translation'}:
            key=(edit['id'],edit['span'])
            if key in changes:raise ValueError('duplicate edit')
            r=lookup.get(edit['id']);i=edit['span']
            if not r or type(i)!=int or i<0 or i>=len(r['candidate_text']):raise ValueError('unknown message span')
            if r['candidate_text'][i]['text']!=edit['source']:raise ValueError('source mismatch for '+str(key))
            if not isinstance(edit['translation'],str):raise ValueError('translation must be a string')
            encoded=edit['translation'].encode('utf-16-be');n=len(encoded)//2
            if n>255:raise ValueError('translation exceeds 255 UTF-16 code units')
            changes[key]=b'\xff\xff'+bytes([n])+encoded
        elif set(edit) in ({'id','offset','source_hex','translation'}, {'id','offset','source_hex','translation','suffix_hex'}):
            r=lookup.get(edit['id'])
            if not r:raise ValueError('unknown message id')
            raw=bytes.fromhex(r['raw_hex']);src=bytes.fromhex(edit['source_hex']);off=edit['offset']
            if not src:raise ValueError('empty raw source')
            if type(off)!=int or off<0 or off+len(src)>len(raw):raise ValueError('raw edit outside record')
            if raw[off:off+len(src)]!=src:raise ValueError('raw source mismatch for '+edit['id'])
            if not isinstance(edit['translation'],str):raise ValueError('translation must be a string')
            for span in r['candidate_text']:
                s0=span['record_offset'];s1=s0+3+2*span['utf16_code_units']
                if off<s1 and s0<off+len(src):raise ValueError('raw edit overlaps candidate span')
            suffix=bytes.fromhex(edit.get('suffix_hex',''))
            if suffix and suffix!=src:raise ValueError('control suffix must preserve the exact source bytes')
            raw_changes.setdefault(edit['id'],[]).append((off,off+len(src),edit['translation'].encode('utf-8')+suffix))
        else:raise ValueError('edit requires id, span, source, translation or id, offset, source_hex, translation')
    head=bytearray(table[:parsed['payload_offset']]);payload=bytearray();used=set()
    for rec in parsed['messages']:
        raw=bytes.fromhex(rec['raw_hex']);p=0;new=bytearray();spliced=[]
        for i,span in enumerate(rec['candidate_text']):
            start=span['record_offset'];end=start+3+2*span['utf16_code_units'];key=(rec['id'],i)
            data=changes.get(key)
            if data is None:continue
            spliced.append((start,end,data));used.add(key)
        spliced+=raw_changes.get(rec['id'],[]);spliced.sort()
        for (a,b,_),(c,d,_) in zip(spliced,spliced[1:]):
            if c<b:raise ValueError('overlapping edits in '+rec['id'])
        for start,end,data in spliced:
            new.extend(raw[p:start]);new.extend(data);p=end
        new.extend(raw[p:]);struct.pack_into('<I',head,rec['index_offset'],len(head)+len(payload));payload.extend(new)
    if used!=set(changes):raise ValueError('unused edits')
    struct.pack_into('<I',head,8,len(payload));end=parsed['payload_offset']+parsed['payload_size']
    output=bytes(head)+bytes(payload)+table[end:]
    rebuilt=m.parse(output)
    if rebuilt['message_count']!=parsed['message_count'] or rebuilt['groups']!=parsed['groups']:raise ValueError('reparse mismatch')
    return output

def main():
    p=argparse.ArgumentParser();p.add_argument('slot154');p.add_argument('edits_json');p.add_argument('output');p.add_argument('--part',type=int,choices=(20,21,22),default=20);p.add_argument('--standalone-sha256',help='require this source SHA-256 and treat input as a standalone table');a=p.parse_args()
    with open(a.slot154,'rb') as f:slot=f.read()
    actual=hashlib.sha256(slot).hexdigest()
    if actual!=(a.standalone_sha256 or m.SLOT154_SHA256):raise ValueError('unexpected source hash')
    with open(a.edits_json,encoding='utf-8') as f:edits=json.load(f)
    if not isinstance(edits,list):raise ValueError('edits must be a JSON array')
    if a.standalone_sha256:start,end=0,len(slot)
    else:start,end=m.locate(slot,a.part)
    new=rebuild(slot[start:end],edits)
    with open(a.output,'xb') as f:f.write(new)
    with open(a.output,'rb') as f:
        if f.read()!=new:raise ValueError('output readback failed')
    print(json.dumps({'part':None if a.standalone_sha256 else a.part,'source_size':end-start,'result_size':len(new),'edits':len(edits),'sha256':hashlib.sha256(new).hexdigest(),'warning':'Experimental standalone message table; not a game-ready resource'},indent=2))
if __name__=='__main__':main()
