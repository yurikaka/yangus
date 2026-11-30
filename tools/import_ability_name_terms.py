#!/usr/bin/env python3
"""Import currently displayed ability names from the game's ee name table."""
import collections,json
from pathlib import Path
import term_tokens

ROOT=Path(__file__).resolve().parent.parent
ROWS=ROOT/'translation/part21_full_draft.json'
GLOSSARY=ROOT/'translation/glossary_internal.json'
REPORT=ROOT/'reports/能力名称表术语补入记录.json'
# These are distinct abilities, even though existing text references a shorter
# similar ability or spell. Do not make their future translations dependent.
INDEPENDENT={'ちからをためる','ベホイミ','バシルーラ'}
def main():
 registry=term_tokens.load_registry();rows=json.loads(ROWS.read_text(encoding='utf-8'));glossary=json.loads(GLOSSARY.read_text(encoding='utf-8'));groups=collections.defaultdict(list)
 for row in rows:
  source=row.get('source','');translation=row.get('translation','')
  if not row.get('id','').startswith('ee:') or not source or not translation:continue
  if source.startswith('能力名称予備') or set(source)=={'－'}:continue
  groups[source].append(row)
 added=[];skipped=[]
 for source,group in groups.items():
  if source in registry['atlas'] or source in registry['internal']:continue
  values={term_tokens.expand(e['translation'],registry) for e in group}
  if len(values)!=1:skipped.append({'source':source,'translations':sorted(values)});continue
  value=next(iter(values));text=value if source in INDEPENDENT else group[0]['translation']
  glossary['entries'].append({'source':source,'translations':[text],'category':'能力或咒文','status':'游戏能力名称表现用译名，待语义和来源审查','basis':'translation/part21_full_draft.json ee 能力名称表','notes':'保留现用译文，不据此认定为官方译名。不同能力名称各自独立。'})
  added.append({'source':source,'translation':value,'stored_translation':text,'ids':sorted(e['id'] for e in group),'independent_from_shorter_name':source in INDEPENDENT})
 GLOSSARY.write_text(json.dumps(glossary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 REPORT.write_text(json.dumps({'scope':'ee 能力名称表中未入库且当前译名唯一的条目，排除占位项。','limitations':'继承现有译文，不代表译名和外部来源已审定；其他资源及异体仍需核查。','entries':added,'skipped':skipped},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('added',len(added),'skipped',len(skipped))
if __name__=='__main__':main()
