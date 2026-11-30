#!/usr/bin/env python3
"""Compare prefilled nickname entries with the original message table."""
import argparse,hashlib,json
from pathlib import Path
import message_table,term_tokens

ROOT=Path(__file__).resolve().parent.parent
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--slot154',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 data=args.slot154.read_bytes();digest=hashlib.sha256(data).hexdigest()
 if digest!=message_table.SLOT154_SHA256:raise ValueError('unexpected original slot 154')
 start,end=message_table.locate(data,21);records=message_table.parse(data[start:end])['messages'];rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'));by={}
 for row in rows:by.setdefault(row.get('id'),[]).append(row)
 registry=term_tokens.load_registry();bound=[];empty=[];issues=[]
 for record in records:
  group,number=record['id'].split(':')
  if group not in ('7d','7e') or int(number)<69:continue
  candidates=record['candidate_text'];raw=bytes.fromhex(record['raw_hex']);entries=by.get(record['id'],[])
  if raw==b'\x0a' and not entries:empty.append(record['id']);continue
  if len(candidates)!=1 or len(entries)!=1:
   issues.append({'id':record['id'],'reason':'原文候选或结构化记录不是一条','original_candidates':len(candidates),'entries':len(entries)});continue
  row=entries[0];expected='{{term:internal:怪物预设昵称:'+record['id']+'}}'
  if row.get('span')!=0 or row.get('source')!=candidates[0]['text'] or row.get('translation')!=expected:
   issues.append({'id':record['id'],'reason':'原文或术语引用不匹配'});continue
  bound.append({'id':record['id'],'source':row['source'],'translation':term_tokens.expand(expected,registry)})
 result={'method':'以原版154槽21段7d和7e组编号69起逐条核对原文候选及结构化预设昵称引用；仅原始记录为换行字节的视为空。','limitations':'核对已识别的预设昵称组，不覆盖其他文本或玩家输入，也不证明昵称语义和画面正确。','original_slot_sha256':digest,'bound':bound,'empty':empty,'issues':issues,'counts':{'bound':len(bound),'empty':len(empty),'issues':len(issues)}}
 args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(result['counts'])
 if issues:raise SystemExit('nickname coverage errors')
if __name__=='__main__':main()
