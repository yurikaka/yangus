#!/usr/bin/env python3
"""Bind reviewed Japanese spelling variants to their canonical terms."""
import json
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
ALIASES={'カーぺー','笑いぶくろ','ごーるどまん','ぼくしゃ','ぼくしゃめいぼ','あんみんじょ'}
def main():
 registry=term_tokens.load_registry();allowed={('internal',k) for k in ALIASES};changes=[]
 for path in tokenize_terminology.paths():
  entries=json.loads(path.read_text(encoding='utf-8'));updated=False
  for index,e in enumerate(entries):
   if not isinstance(e,dict) or not isinstance(e.get('source'),str) or not isinstance(e.get('translation'),str):continue
   if not any(k in e['source'] for k in ALIASES):continue
   before=e['translation'];parts=[];last=0
   for m in term_tokens.MARKER.finditer(before):
    text,_=tokenize_terminology.convert(e['source'],before[last:m.start()],registry,allowed);parts.append(text);parts.append(m.group());last=m.end()
   text,_=tokenize_terminology.convert(e['source'],before[last:],registry,allowed);parts.append(text);after=''.join(parts)
   if before==after:continue
   assert term_tokens.expand(before,registry)==term_tokens.expand(after,registry)
   e['translation']=after;updated=True;changes.append({'path':str(path.relative_to(ROOT)),'entry':index,'id':e.get('id'),'source':e['source'],'before':before,'after':after,'reason':'原文假名或混合字形与已确认术语为同一名称。'})
  if updated:path.write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'reports/术语标记原文异体写法绑定.json').write_text(json.dumps({'scope':'明确核对的六种原文写法，引用对应规范术语。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('entries',len(changes))
if __name__=='__main__':main()
