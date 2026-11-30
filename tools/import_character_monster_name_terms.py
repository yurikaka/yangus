#!/usr/bin/env python3
"""Import current monster names and Torneko from the game name table."""
import collections,json
from pathlib import Path
import term_tokens

ROOT=Path(__file__).resolve().parent.parent
NAMES=ROOT/'translation/part21_full_draft.json'
GLOSSARY=ROOT/'translation/glossary_internal.json'
REPORT=ROOT/'reports/角色怪物名称表术语补入记录.json'

def main():
 registry=term_tokens.load_registry()
 rows=json.loads(NAMES.read_text(encoding='utf-8'))
 glossary=json.loads(GLOSSARY.read_text(encoding='utf-8'))
 candidates=collections.defaultdict(list)
 for row in rows:
  ident=row.get('id','');source=row.get('source','');translation=row.get('translation','')
  if not ident.startswith('80:') or not source or not translation:continue
  number=int(ident.split(':')[1])
  if source!='トルネコ' and (number<84 or source=='モンスターじいさん'):continue
  candidates[source].append(row)
 added=[];skipped=[]
 for source,group in candidates.items():
  if source in registry['atlas'] or source in registry['internal']:continue
  values={term_tokens.expand(e['translation'],registry) for e in group}
  if len(values)!=1:
   skipped.append({'source':source,'values':sorted(values),'reason':'名称表译名不唯一'});continue
  text=group[0]['translation']
  glossary['entries'].append({'source':source,'translations':[text],'category':'角色' if source=='トルネコ' else '角色或怪物','status':'游戏名称表现用译名，待语义和来源审查','basis':'translation/part21_full_draft.json 80 名称表','notes':'继承现用译文，不据此认定为官方译名；保留已有术语依赖。'})
  added.append({'source':source,'translation':next(iter(values)),'stored_translation':text,'ids':sorted(e['id'] for e in group)})
 GLOSSARY.write_text(json.dumps(glossary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 REPORT.write_text(json.dumps({'scope':'80 名称表的特鲁尼克和编号 84 起尚未入库的角色、怪物名称；排除普通称谓怪物老人。','limitations':'保留现有翻译，仅为结构管理；来源、语义和其他角色称谓仍须核查。','entries':added,'skipped':skipped},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('added',len(added),'skipped',len(skipped))
if __name__=='__main__':main()
