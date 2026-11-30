#!/usr/bin/env python3
"""Build a source-traceable atlas glossary from the structured local snapshot."""
import argparse,csv,json
from collections import defaultdict
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
SNAP=ROOT/'translation/atlas_reference_sources.json';OFFICIAL=ROOT/'translation/glossary_official.tsv';INTERNAL=ROOT/'translation/glossary_internal.json'
PINNED={'カンダタ':'犍陀多','ゲルダ':'歌尔达','モリー':'莫力','じごくのよろい':'地狱甲胄','かげのきし':'阴影骑士'}
def build(snapshot,official,internal):
 refs=defaultdict(lambda:defaultdict(list))
 for source,doc in snapshot['sources'].items():
  for e in doc['entries']:
   ja=e.get('ja');zh=e.get('zh')
   if not ja:continue
   ref={k:e[k] for k in ('zh','url','number','meta','english','has_chinese') if k in e}
   refs[ja][source].append(ref)
 prior={e['source']:e for e in snapshot['prior_decisions']};exceptions={e['ja']:e for e in snapshot['existing_external_exceptions']};intern={e['source']:e for e in internal['entries'] if e.get('source')}
 official_by_ja=defaultdict(list)
 for r in official:
  if len(r)==7 and r[1] and r[3] and r[5] in ('verified','fandom-chinese'):official_by_ja[r[1]].append({'translation':r[3],'status':r[5],'url':r[6]})
 result=[];ambiguous=[]
 for ja in sorted(set(refs)|set(prior)|set(PINNED)):
  candidates=refs[ja];selected=None;basis=None;url=None;blocked=False
  if ja in PINNED:selected=PINNED[ja];basis='用户明确指定'
  for source in ('DQM4','DQM3'):
   if selected:break
   usable=[r for r in candidates.get(source,[]) if r.get('zh') and (source!='DQM4' or r.get('has_chinese') is True)]
   values={r['zh'] for r in usable}
   if len(values)>1:ambiguous.append({'source':ja,'atlas':source,'candidates':sorted(values)});blocked=True;break
   if values:selected=next(iter(values));basis=source;url=next((r.get('url') for r in usable if r.get('url')),None)
  if blocked:continue
  if not selected and ja in exceptions:
   selected=exceptions[ja]['current'];basis='既有来源或用户指定保留'
  if not selected and ja in prior:
   selected=prior[ja]['translation'];basis=prior[ja]['basis'];url=prior[ja].get('url')
  if not selected and official_by_ja.get(ja):
   vals={r['translation'] for r in official_by_ja[ja]}
   if len(vals)==1:selected=next(iter(vals));basis='既有外部译名';url=official_by_ja[ja][0]['url']
   else:ambiguous.append({'source':ja,'atlas':'既有外部译名','candidates':sorted(vals)})
  if not selected and ja in intern and intern[ja].get('translations'):
   vals=intern[ja]['translations'];status=intern[ja].get('status','')
   if len(vals)==1 and status not in ('项目暂定','项目原创'):selected=vals[0];basis='既有内部术语决定'
  if not selected:
   usable=[r for r in candidates.get('DQTACT',[]) if r.get('zh')];vals={r['zh'] for r in usable}
   if len(vals)==1:selected=next(iter(vals));basis='DQTACT';url=next((r.get('url') for r in usable if r.get('url')),None)
   elif len(vals)>1:ambiguous.append({'source':ja,'atlas':'DQTACT','candidates':sorted(vals)})
  if not selected:continue
  entry={'source':ja,'translation':selected,'basis':basis,'references':dict(candidates)}
  if url:entry['url']=url
  if ja in prior:entry['prior_decision']=prior[ja]
  if ja in exceptions:entry['prior_exception']=exceptions[ja]
  if official_by_ja.get(ja):entry['existing_external_names']=official_by_ja[ja]
  if basis=='DQM3':entry['evidence']='本地资料按图鉴编号关联日文与中文；未逐项独立核验。'
  if basis=='DQM4':entry['evidence']='本地DQM4列表提供日文与中文；列表提取的逐项来源保存在references。'
  result.append(entry)
 registry={'atlas':{e['source']:[e['translation']] for e in result},'internal':{e['source']:e.get('translations',[]) for e in internal['entries'] if e.get('source') and e.get('translations')}}
 for e in result:
  src=e['source']; reduced={d:{k:v for k,v in terms.items() if len(k)<len(src)} for d,terms in registry.items()}
  # These are distinct names, despite containing the spelling of another name.
  if src in {'ベホイミスライム','ジャミラス','マカロン','デュランダル','ホイミン'}:continue
  value=e['translation']; expanded=term_tokens.expand(value,registry); converted,_=tokenize_terminology.convert(src,expanded,reduced)
  if term_tokens.expand(converted,registry)!=expanded:raise ValueError('compound term output changed')
  e['translation']=converted
 return {'description':'按用户指定优先级整理的本地图鉴术语；DQM4中文优先，其次DQM3；DQTACT仅覆盖项目原创或无更高优先来源；用户明确指定名称保留。来源候选和原始证据一并保留。','entries':result,'ambiguous':ambiguous}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 with OFFICIAL.open(encoding='utf-8',newline='') as f:official=list(csv.reader(f,delimiter='\t'))
 result=build(json.loads(SNAP.read_text(encoding='utf-8')),official,json.loads(INTERNAL.read_text(encoding='utf-8')))
 args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(f"entries={len(result['entries'])} ambiguous={len(result['ambiguous'])}")
if __name__=='__main__':main()
