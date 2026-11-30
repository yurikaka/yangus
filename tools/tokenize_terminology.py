#!/usr/bin/env python3
"""Replace unambiguous source/translation term occurrences with build-time markers."""
import argparse,collections,hashlib,json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent

def paths():
 base=ROOT/'translation';manifest=json.loads((base/'shared_scenes/manifest_with_prison.json').read_text(encoding='utf-8'));mov=json.loads((base/'mov_scripts/manifest.json').read_text(encoding='utf-8'))
 result=[base/name for name in ('opening_events_draft.json','menu_settings_draft.json','part21_full_draft.json','battle_messages_draft.json')]
 result += [base/'shared_scenes'/e['edits'] for e in manifest]
 result += [base/'mov_scripts'/rel for rel in mov.values()]
 return list(dict.fromkeys(p.resolve() for p in result))

def occurrences(text,term):
 out=[];i=0
 while True:
  i=text.find(term,i)
  if i<0:return out
  out.append((i,i+len(term)));i+=len(term)

def convert(source,translation,registry,allowed=None):
 if '{{term:' in translation:return translation,[]
 options=[]
 # Choose atlas for identical keys so a single glossary update changes all uses.
 for domain in ('atlas','internal'):
  for ja,variants in registry[domain].items():
   if allowed is not None and (domain,ja) not in allowed:continue
   if domain=='internal' and ja in registry['atlas']:continue
   if ja not in source or (len(ja)==1 and source.strip()!=ja):continue
   for n,value in enumerate(variants):
    zh=term_tokens.expand(value,registry)
    if zh not in translation:continue
    source_hits=occurrences(source,ja);target_hits=occurrences(translation,zh)
    if len(source_hits)!=len(target_hits):continue
    marker='{{term:'+domain+':'+ja+(f'|{n}' if len(variants)>1 else '')+'}}'
    options.append({'ja':ja,'zh':zh,'marker':marker,'src':source_hits,'dst':target_hits})
 # Longer Japanese and Chinese terms win; never overlap either occurrence.
 options.sort(key=lambda x:(-len(x['ja']),-len(x['zh']),x['ja'],x['marker']))
 used_src=[];used_dst=[];chosen=[]
 for o in options:
  def overlaps(a,b):return any(x<d and c<y for x,y in a for c,d in b)
  if overlaps(o['src'],used_src) or overlaps(o['dst'],used_dst):continue
  # Equal Chinese matches for different Japanese strings are ambiguous.
  if any(p['zh']==o['zh'] and p['ja']!=o['ja'] and p['dst']==o['dst'] for p in options):continue
  chosen.append(o);used_src+=o['src'];used_dst+=o['dst']
 replacements=[]
 for o in chosen:
  for a,b in o['dst']:replacements.append((a,b,o['marker'],o['ja'],o['zh']))
 result=translation
 for a,b,marker,_,_ in sorted(replacements,reverse=True):result=result[:a]+marker+result[b:]
 if term_tokens.expand(result,registry)!=translation:raise ValueError('tokenization changed translation')
 return result,[{'source_term':ja,'prior':zh,'marker':m} for _,_,m,ja,zh in replacements]

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
 registry=term_tokens.load_registry();all_rows=[];files={}
 for path in paths():
  raw=path.read_bytes();data=json.loads(raw);assert isinstance(data,list);count=0
  for i,e in enumerate(data):
   if not isinstance(e,dict) or not isinstance(e.get('source'),str) or not isinstance(e.get('translation'),str):continue
   before=e['translation'];after,terms=convert(e['source'],before,registry)
   if terms:
    count+=1;e['translation']=after;all_rows.append({'path':str(path.relative_to(ROOT)),'entry':i,'id':e.get('id'),'start_frame':e.get('start_frame'),'source':e['source'],'before':before,'after':after,'terms':terms})
  if count:
   output=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
   files[str(path.relative_to(ROOT))]={'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(output).hexdigest(),'entries':count}
   if args.write:path.write_bytes(output)
 result={'method':'仅当同一结构化片段中日文和中文术语出现次数相等、各自不重叠且不存在中文同形歧义时插入标记；按更长日文术语优先。每项展开后必须与原译文完全一致。','limitations':'不处理跨片段引用、日中称谓不同步或动态字节；未标记者仍需进一步逐项映射，不能宣称全量完成。','files':files,'entries':all_rows}
 args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('files',len(files),'entries',len(all_rows),'references',sum(len(e['terms']) for e in all_rows))
if __name__=='__main__':main()
