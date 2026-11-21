#!/usr/bin/env python3
"""Validate candidate-span edits and preserve all opaque message bytes."""
import argparse,json,unicodedata
import message_table

def skeleton(record):
 raw=bytes.fromhex(record['raw_hex']);out=bytearray();pos=0
 for span in record['candidate_text']:
  off=span['record_offset'];out.extend(raw[pos:off]);out.extend(b'\xff\xff');pos=off+3+span['utf16_code_units']*2
 out.extend(raw[pos:]);return bytes(out)

def check(before,after,edits,width_limit=30):
 a=message_table.parse(before);b=message_table.parse(after)
 if a['groups']!=b['groups'] or len(a['messages'])!=len(b['messages']):raise ValueError('message groups changed')
 targets={}
 for e in edits:
  k=(e['id'],e['span'])
  if k in targets:raise ValueError('duplicate edit')
  targets[k]=e
 seen=set();warnings=[]
 for x,y in zip(a['messages'],b['messages']):
  if x['id']!=y['id'] or skeleton(x)!=skeleton(y):raise ValueError('record identity or opaque bytes changed: '+x['id'])
  if len(x['candidate_text'])!=len(y['candidate_text']):raise ValueError('text span count changed: '+x['id'])
  for i,(old,new) in enumerate(zip(x['candidate_text'],y['candidate_text'])):
   key=(x['id'],i);edit=targets.get(key)
   if edit:
    if edit['source']!=old['text'] or edit['translation']!=new['text']:raise ValueError('source or translated text mismatch')
    seen.add(key)
    units=sum(2 if unicodedata.east_asian_width(c) in ('W','F') else 1 for c in new['text'])
    if units>width_limit:warnings.append({'id':x['id'],'span':i,'estimated_width':units})
   elif old['text']!=new['text']:raise ValueError('unexpected text change')
 if seen!=targets.keys():raise ValueError('unused edits')
 return {'record_count':len(a['messages']),'edited_records':len({k[0] for k in seen}),'edited_spans':len(seen),'estimated_width_warnings':warnings,'warning':'Width is only an East Asian character-count heuristic; actual UI rendering must be tested.'}

def main():
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('translated');p.add_argument('edits');a=p.parse_args()
 with open(a.source,'rb') as f:x=f.read()
 with open(a.translated,'rb') as f:y=f.read()
 with open(a.edits,encoding='utf-8') as f:e=json.load(f)
 print(json.dumps(check(x,y,e),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
