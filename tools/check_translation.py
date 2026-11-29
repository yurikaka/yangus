#!/usr/bin/env python3
"""Validate candidate-span edits and registered raw gap edits; all other opaque bytes must be preserved."""
import argparse,json,unicodedata
import message_table

def skeleton(raw):
 out=bytearray();pos=0
 for span in message_table.candidate_text(raw):
  off=span['record_offset'];out.extend(raw[pos:off]);out.extend(b'\xff\xff');pos=off+3+span['utf16_code_units']*2
 out.extend(raw[pos:]);return bytes(out)

def apply_raw_edits(raw,raw_edits):
 out=bytearray();pos=0
 for off,src,dst in sorted(raw_edits):
  if off<pos or raw[off:off+len(src)]!=src:raise ValueError('raw edit mismatch or overlap')
  out.extend(raw[pos:off]);out.extend(dst);pos=off+len(src)
 out.extend(raw[pos:]);return bytes(out)

def check(before,after,edits,width_limit=30):
 a=message_table.parse(before);b=message_table.parse(after)
 if a['groups']!=b['groups'] or len(a['messages'])!=len(b['messages']):raise ValueError('message groups changed')
 targets={};raw_targets={}
 for e in edits:
  if 'span' in e:
   k=(e['id'],e['span'])
   if k in targets:raise ValueError('duplicate edit')
   targets[k]=e
  else:
   k=(e['id'],e['offset'],e['source_hex'])
   if k in raw_targets:raise ValueError('duplicate edit')
   raw_targets[k]=e
 seen=set();seen_raw=set();warnings=[]
 for x,y in zip(a['messages'],b['messages']):
  if x['id']!=y['id']:raise ValueError('record identity changed: '+x['id'])
  raw_edits=[(k[1],bytes.fromhex(k[2]),raw_targets[k]['translation'].encode('utf-8')+bytes.fromhex(raw_targets[k].get('suffix_hex',''))) for k in raw_targets if k[0]==x['id']]
  seen_raw|={k for k in raw_targets if k[0]==x['id']}
  if skeleton(apply_raw_edits(bytes.fromhex(x['raw_hex']),raw_edits))!=skeleton(bytes.fromhex(y['raw_hex'])):raise ValueError('record identity or opaque bytes changed: '+x['id'])
  if len(x['candidate_text'])!=len(y['candidate_text']):raise ValueError('text span count changed: '+x['id'])
  for i,(old,new) in enumerate(zip(x['candidate_text'],y['candidate_text'])):
   key=(x['id'],i);edit=targets.get(key)
   if edit:
    if edit['source']!=old['text'] or edit['translation']!=new['text']:raise ValueError('source or translated text mismatch')
    seen.add(key)
    units=sum(2 if unicodedata.east_asian_width(c) in ('W','F') else 1 for c in new['text'])
    if units>width_limit:warnings.append({'id':x['id'],'span':i,'estimated_width':units})
   elif old['text']!=new['text']:raise ValueError('unexpected text change')
 if seen!=targets.keys() or seen_raw!=raw_targets.keys():raise ValueError('unused edits')
 return {'record_count':len(a['messages']),'edited_records':len({k[0] for k in seen}|{k[0] for k in seen_raw}),'edited_spans':len(seen),'edited_raw_bytes':len(seen_raw),'estimated_width_warnings':warnings,'warning':'Width is only an East Asian character-count heuristic; actual UI rendering must be tested.'}

def main():
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('translated');p.add_argument('edits');a=p.parse_args()
 with open(a.source,'rb') as f:x=f.read()
 with open(a.translated,'rb') as f:y=f.read()
 with open(a.edits,encoding='utf-8') as f:e=json.load(f)
 print(json.dumps(check(x,y,e),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
