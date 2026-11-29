#!/usr/bin/env python3
"""Inventory every Korean-changed record against original and current FPK.

Raw-record comparison identifies candidates only. It cannot decide whether an
unchanged Japanese-source record needs translation or whether a changed record
is correct, and preserves all raw evidence for later audit.
"""
import argparse,collections,hashlib,json
from pathlib import Path
import fpk,v3a,message_table

ROOT=Path(__file__).resolve().parent.parent
SCAN=Path('/tmp/yangus-scan')

def read_fpk(path,slots):
 result={}
 with path.open('rb') as f:
  index=fpk.read_index(f)
  for s in slots:
   e=index['entries'][s]
   if not e['stored_size']:raise ValueError(f'missing built slot {s}')
   f.seek(e['offset']);data=v3a.decompress(f.read(e['stored_size']))
   if len(data)!=e['unpacked_size']:raise ValueError(f'bad size {s}')
   result[s]=data
 return result

def spans(r):return [s['text'] for s in r['candidate_text']]
def classify(r):
 t=''.join(spans(r));return {'kana':any('\u3040'<=c<='\u30ff' for c in t),'han':any('\u3400'<=c<='\u9fff' for c in t),'hangul':any('\uac00'<=c<='\ud7a3' or '\u1100'<=c<='\u11ff' for c in t)}

def main():
 p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
 slots=list(range(4742,4789));built=read_fpk(args.archive,slots+[154]);report=[];summary=collections.Counter();problems=[]
 tables=[(str(s),(SCAN/'jp'/f'{s}.bin').read_bytes(),(SCAN/'kr'/f'{s}.bin').read_bytes(),built[s]) for s in slots]
 for part in (20,21,22):
  arrays=[]
  for data in ((SCAN/'jp/154.bin').read_bytes(),(SCAN/'kr/154.bin').read_bytes(),built[154]):
   a,b=message_table.locate(data,part);arrays.append(data[a:b])
  tables.append((f'154:{part}',*arrays))
 for name,jp,kr,cn in tables:
  try:
   parsed=[message_table.parse(a)['messages'] for a in (jp,kr,cn)]
   sets=[{r['id']:r for r in rows} for rows in parsed]
   if len({tuple(d.keys()) for d in sets})!=1:raise ValueError('record IDs differ')
  except Exception as exc:problems.append({'table':name,'error':str(exc)});continue
  count=collections.Counter()
  for ident in sets[0]:
   a,b,c=[d[ident] for d in sets];ja=a['raw_hex'];ko=b['raw_hex'];zh=c['raw_hex'];count['records']+=1
   if ja==ko:continue
   count['korean_changed']+=1;unchanged=ja==zh;count['chinese_raw_unchanged' if unchanged else 'chinese_raw_changed']+=1
   flags=classify(a);fcn=classify(c)
   if unchanged and flags['kana']:count['unchanged_kana']+=1
   if unchanged and flags['han']:count['unchanged_han']+=1
   report.append({'table':name,'id':ident,'status':'chinese_raw_unchanged' if unchanged else 'chinese_raw_changed',
       'source_class':flags,'built_class':fcn,'japanese_spans':spans(a),'korean_spans':spans(b),'chinese_spans':spans(c),
       'japanese_raw_hex':ja,'korean_raw_hex':ko,'chinese_raw_hex':zh})
  summary.update(count)
  print(name,dict(count),flush=True)
 with args.archive.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 result={'archive_sha256':digest,'scope':'47 standalone message tables plus three embedded copies; record byte difference does not prove translation or error',
         'summary':dict(summary),'problems':problems,'changed_records':report}
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print('TOTAL',dict(summary),'errors',len(problems),'output',args.output,flush=True)
if __name__=='__main__':main()
