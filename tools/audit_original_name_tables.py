#!/usr/bin/env python3
"""Inventory term references against the hash-identified original name tables."""
import argparse,collections,hashlib,json
from pathlib import Path
import message_table,term_tokens

ROOT=Path(__file__).resolve().parent.parent
INPUT=ROOT/'translation/part21_full_draft.json'
GROUPS={f'{n:02x}' for n in range(16)}|{'14','15','32','33','34','35','3b','3c','3d','3e','7d','7e','7f','80','8e','8f','90','e9','ea','ec','ed','ee','f5'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--slot154',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=a.slot154.read_bytes();digest=hashlib.sha256(raw).hexdigest()
 if digest!=message_table.SLOT154_SHA256:raise ValueError('unexpected original slot 154')
 start,end=message_table.locate(raw,21);records=message_table.parse(raw[start:end])['messages'];registry=term_tokens.load_registry();edits=collections.defaultdict(list)
 source_bytes=INPUT.read_bytes()
 for e in json.loads(source_bytes):edits[e.get('id')].append(e)
 results=[];counts=collections.Counter()
 for record in records:
  ident=record['id'];group=ident.split(':')[0]
  if group not in GROUPS:continue
  spans=record['candidate_text'];items=edits.get(ident,[]);b=bytes.fromhex(record['raw_hex']);row={'id':ident,'source_spans':[e['text'] for e in spans]}
  if b==b'\x0a' and not items:status='原版空记录'
  elif not spans and len(items)==1 and set(items[0])=={'id','offset','source_hex','translation'} and items[0]['offset']==0 and term_tokens.MARKER.fullmatch(items[0]['translation']) and b==bytes.fromhex(items[0]['source_hex'])+b'\x0a':
   row['raw_hex']=record['raw_hex'];row['translation']=items[0]['translation'];row['expanded_translation']=term_tokens.expand(items[0]['translation'],registry);status='原始编码完整术语引用'
  elif len(spans)==1 and len(items)==1 and items[0].get('span')==0 and items[0].get('source')==spans[0]['text']:
   item=items[0];text=item['translation'];row['translation']=text;row['expanded_translation']=term_tokens.expand(text,registry)
   if term_tokens.MARKER.fullmatch(text):status='完整术语引用'
   elif spans[0]['text'].startswith(('ダミー','能力名称予備','心得予備')) or set(spans[0]['text'])=={'？'} or spans[0]['text'] in ('－－－－－－－－－－','？？？のこころ','不正なダンジョン名','印スロット'):
    status='占位或非名称'
   elif group=='0d' and spans[0]['text']=='ゴールド':status='普通货币名'
   elif term_tokens.MARKER.search(text):status='部分术语引用待审'
   else:status='字面待审'
  else:
   status='特殊结构待审';row['edit_count']=len(items);row['raw_hex']=record['raw_hex']
  row['status']=status;counts[(group,status)]+=1;results.append(row)
 summary={g:{status:n for (group,status),n in sorted(counts.items()) if group==g} for g in sorted(GROUPS)}
 report={'method':'以哈希确认的原版154槽21段名称表为基准，逐记录比较结构化输入，区分完整引用、字面、部分引用、空记录和特殊结构；占位项单列。','limitations':'仅检查列出的原版名称表；完整标记不证明语义或身份正确，也不覆盖正文简称、不同片段、图片或其他未登记资源。字面和特殊结构需人工判断。','original_slot_sha256':digest,'structured_input_sha256':hashlib.sha256(source_bytes).hexdigest(),'glossary_sha256':{str(q.relative_to(ROOT)):hashlib.sha256(q.read_bytes()).hexdigest() for q in (term_tokens.ATLAS,term_tokens.INTERNAL)},'summary':summary,'entries':results}
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('records',len(results),'statuses',dict(collections.Counter(e['status'] for e in results)))
if __name__=='__main__':main()
