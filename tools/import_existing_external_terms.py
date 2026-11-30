#!/usr/bin/env python3
"""Import previously sourced terms absent from both active structured glossaries."""
import csv,json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent
TSV=ROOT/'translation/glossary_official.tsv';INTERNAL=ROOT/'translation/glossary_internal.json';ITEMS=ROOT/'translation/part21_full_draft.json'
CATEGORIES={'item':'道具','monster':'怪物','spell':'咒文'}
def main():
 registry=term_tokens.load_registry();internal=json.loads(INTERNAL.read_text(encoding='utf-8'));items=json.loads(ITEMS.read_text(encoding='utf-8'));added=[];seen=set()
 with TSV.open(encoding='utf-8',newline='') as f:
  for row in csv.reader(f,delimiter='\t'):
   if len(row)!=7:continue
   category,ja,english,zh,description,status,url=row
   if not ja or not zh or ja in registry['atlas'] or ja in registry['internal'] or status not in ('verified','verified-alt-spelling','fandom-chinese'):continue
   if ja in seen:raise ValueError('duplicate external source: '+ja)
   seen.add(ja);selected=zh
   matches={term_tokens.expand(e['translation'],registry) for e in items if category=='monster' and e.get('id','').startswith('80:') and e.get('source')==ja and isinstance(e.get('translation'),str)}
   if status=='fandom-chinese' and matches:
    if len(matches)!=1:raise ValueError('ambiguous current monster name: '+ja)
    selected=next(iter(matches))
   entry={'source':ja,'translations':[selected],'category':CATEGORIES.get(category,category),'status':'既有外部来源，待语境核查','basis':f'translation/glossary_official.tsv；状态 {status}；{url}','notes':'继承项目已有资料，不据此宣称官方简体译名；fandom繁体词在当前名册已有明确简体译法时保留现用译名。'}
   internal['entries'].append(entry);added.append({'source':ja,'translation':selected,'source_translation':zh,'source_status':status,'url':url,'category':category})
 INTERNAL.write_text(json.dumps(internal,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (ROOT/'reports/已有外部术语表补入结构化词库.json').write_text(json.dumps({'scope':'旧术语表中有中文且未在两份结构化词库收录的日文键；已收录DQM及用户决定不覆盖。','limitations':'原表来源和身份对应仍需按记录证据核查；不宣称均为官方简体。','entries':added},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('added',len(added))
if __name__=='__main__':main()
