#!/usr/bin/env python3
"""Import unambiguous item, dungeon, seal and trap names from game tables."""
import collections,json
from pathlib import Path
import term_tokens

ROOT=Path(__file__).resolve().parent.parent
ROWS=ROOT/'translation/part21_full_draft.json'
GLOSSARY=ROOT/'translation/glossary_internal.json'
REPORT=ROOT/'reports/系统名称表术语补入记录.json'
CATEGORIES={'14':'食物','15':'重要道具','8e':'印记','8f':'迷宫','f5':'陷阱'}
def main():
 registry=term_tokens.load_registry();rows=json.loads(ROWS.read_text(encoding='utf-8'));glossary=json.loads(GLOSSARY.read_text(encoding='utf-8'));groups=collections.defaultdict(list)
 for row in rows:
  group=row.get('id','').split(':')[0];source=row.get('source','');translation=row.get('translation','')
  if group not in CATEGORIES or not source or not translation:continue
  if source.startswith('ダミー') or source in ('？？？','？？？のこころ','不正なダンジョン名','印スロット'):continue
  groups[source].append(row)
 added=[];skipped=[]
 for source,group in groups.items():
  if source in registry['atlas'] or source in registry['internal']:continue
  values={term_tokens.expand(e['translation'],registry) for e in group}
  if len(values)!=1:skipped.append({'source':source,'translations':sorted(values)});continue
  value=next(iter(values));text=group[0]['translation'];category=CATEGORIES[group[0]['id'].split(':')[0]]
  glossary['entries'].append({'source':source,'translations':[text],'category':category,'status':'游戏名称表现用译名，待语义和来源审查','basis':'translation/part21_full_draft.json 游戏名称表','notes':'继承现有译文及已确认的组合依赖，不据此认定为官方译名。'})
  added.append({'source':source,'translation':value,'stored_translation':text,'category':category,'ids':sorted(e['id'] for e in group)})
 GLOSSARY.write_text(json.dumps(glossary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 REPORT.write_text(json.dumps({'scope':'14、15、8e、8f、f5名称表的食物、重要道具、印记、迷宫和陷阱，排除占位与通用槽位。','limitations':'仅继承现有译名，不证明语义和来源已审定。','entries':added,'skipped':skipped},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('added',len(added),'skipped',len(skipped))
if __name__=='__main__':main()
