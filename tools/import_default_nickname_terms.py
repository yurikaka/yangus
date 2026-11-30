#!/usr/bin/env python3
"""Give each pre-existing monster auto-nickname a contextual term key."""
import json
from pathlib import Path
import term_tokens

ROOT=Path(__file__).resolve().parent.parent
INPUT=ROOT/'translation/part21_full_draft.json'
GLOSSARY=ROOT/'translation/glossary_internal.json'
REPORT=ROOT/'reports/怪物预设昵称术语绑定.json'
def main():
 registry=term_tokens.load_registry();rows=json.loads(INPUT.read_text(encoding='utf-8'));glossary=json.loads(GLOSSARY.read_text(encoding='utf-8'));existing={e['source'] for e in glossary['entries']};changes=[]
 for index,row in enumerate(rows):
  group,_,number=row.get('id','').partition(':')
  if group not in ('7d','7e') or not number.isdigit() or int(number)<69:continue
  source=row.get('source');before=row.get('translation')
  if not isinstance(source,str) or not source or not isinstance(before,str) or not before:raise ValueError(f'invalid nickname row: {row}')
  key='怪物预设昵称:'+row['id']
  if key in existing:raise ValueError('duplicate contextual nickname: '+key)
  existing.add(key);glossary['entries'].append({'source':key,'translations':[before],'category':'怪物预设昵称','status':'游戏预设现用译名，待审查','basis':f'part21_full_draft.json {row["id"]}；原文 {source}','notes':'这是游戏预设昵称而非玩家输入；按表和编号独立管理，不按同名自动合并。'})
  after='{{term:internal:'+key+'}}';changes.append({'path':str(INPUT.relative_to(ROOT)),'entry':index,'id':row['id'],'source':source,'before':before,'after':after,'expanded_before':term_tokens.expand(before,registry),'reason':'怪物预设昵称按资源编号独立管理，保留已有依赖和现用译文。'});row['translation']=after
 GLOSSARY.write_text(json.dumps(glossary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');INPUT.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 REPORT.write_text(json.dumps({'scope':'7d与7e中编号69及之后已登记的预设昵称，资源编号作为上下文键，不处理玩家输入；前69项为角色或其他数据。','limitations':'继承现用译文，不证明昵称的语义与显示已经审查；未登记记录不在范围内。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('bound',len(changes))
if __name__=='__main__':main()
