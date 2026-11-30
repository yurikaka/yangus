#!/usr/bin/env python3
"""Import unambiguous game item-name rows without changing their current text."""
import collections,json
from pathlib import Path
import term_tokens

ROOT=Path(__file__).resolve().parent.parent
ITEMS=ROOT/'translation/part21_full_draft.json'
GLOSSARY=ROOT/'translation/glossary_internal.json'
REPORT=ROOT/'reports/道具名称表术语补入记录.json'

def main():
 registry=term_tokens.load_registry()
 rows=json.loads(ITEMS.read_text(encoding='utf-8'))
 glossary=json.loads(GLOSSARY.read_text(encoding='utf-8'))
 candidates=collections.defaultdict(list)
 for row in rows:
  source=row.get('source','');translation=row.get('translation','')
  if int(row['id'].split(':')[0],16)>15 or not source.strip() or not translation.strip():continue
  if source.startswith('ダミー') or source=='ゴールド':continue
  candidates[source].append(row)
 added=[];skipped=[]
 for source,group in candidates.items():
  if source in registry['internal'] or source in registry['atlas']:continue
  values={term_tokens.expand(row['translation'],registry) for row in group}
  if len(values)!=1:
   skipped.append({'source':source,'values':sorted(values),'reason':'同一日文对应多种现用译名，需人工核查'});continue
  value=next(iter(values))
  # Preserve any existing nested references when they have identical expansion.
  text=group[0]['translation']
  entry={'source':source,'translations':[text],'category':'道具','status':'游戏道具名称表现用译名，待语义审查','basis':'translation/part21_full_draft.json 道具名称表','notes':'继承当前构建译文，不代表已核实官方译名；独立词条支持以后修订。'}
  glossary['entries'].append(entry)
  added.append({'source':source,'translation':value,'stored_translation':text,'ids':sorted({row['id'] for row in group})})
 GLOSSARY.write_text(json.dumps(glossary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 REPORT.write_text(json.dumps({'scope':'游戏道具名称表 00 至 0f 中尚未入库、现用译名唯一的名称；排除占位数据和金币通用词。','limitations':'仅继承现用译文，不证明译名正确；未登记或其他表中的名称不在本次范围。','entries':added,'skipped':skipped},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('added',len(added),'skipped',len(skipped))
if __name__=='__main__':main()
