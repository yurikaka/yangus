#!/usr/bin/env python3
"""Compare Japanese messages with the unverified Korean LH5 diagnostic prefix."""
import argparse,collections,hashlib,json,struct
import message_table as m

EXPECTED_PREFIX='5957b66f6b04f2e47ddc46c45fac7228753e1354af012162302999c7b8eaf130'
def main():
 p=argparse.ArgumentParser();p.add_argument('japanese_slot');p.add_argument('korean_prefix');a=p.parse_args()
 with open(a.japanese_slot,'rb') as f:j=f.read()
 with open(a.korean_prefix,'rb') as f:k=f.read()
 if hashlib.sha256(j).hexdigest()!=m.SLOT154_SHA256 or hashlib.sha256(k).hexdigest()!=EXPECTED_PREFIX:raise ValueError('unexpected input hashes')
 start,end=m.locate(j);orig=m.parse(j[start:end],start)
 # Korean prefix is incomplete: validate just this selected subresource range.
 if len(k)<100 or struct.unpack_from('<II',k,0)!=(23,0x80):raise ValueError('unexpected container header')
 offsets=struct.unpack_from('<23I',k,8);ks,ke=offsets[20:22]
 if not 0x80<=ks<ke<=len(k):raise ValueError('message segment outside decoded prefix')
 kor=m.parse(k[ks:ke],ks)
 if [(x['tag'],x['count']) for x in orig['groups']]!=[(x['tag'],x['count']) for x in kor['groups']]:raise ValueError('group layout differs')
 counts={};markers={}
 for name,parsed in [('original',orig),('korean_prefix',kor)]:
  values=collections.Counter();records=0
  for record in parsed['messages']:
   b=bytes.fromhex(record['raw_hex']);records+=b'\x40\x3a' in b
   for i in range(len(b)-2):
    if b[i:i+2]==b'\x40\x3a':values[b[i+2]]+=1
  counts[name]={'records':len(parsed['messages']),'candidate_utf16be_spans':sum(len(r['candidate_text']) for r in parsed['messages']),'records_with_403a':records,'marker_next_byte_counts':dict(sorted(values.items()))}
 result={'warning':'Korean data is an unverified partial decoder output; observations are provisional. Byte patterns are not proven opcodes.','original_slot_sha256':m.SLOT154_SHA256,'korean_prefix_sha256':EXPECTED_PREFIX,'korean_range':[ks,ke],'groups':orig['groups'],'counts':counts,'same_span_count':sum(len(a['candidate_text'])==len(b['candidate_text']) for a,b in zip(orig['messages'],kor['messages']))}
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
