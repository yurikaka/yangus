#!/usr/bin/env python3
"""Link shorter known terms inside internal compound terms without changing output."""
import argparse,copy,json
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent

def bind(internal,registry):
 result=copy.deepcopy(internal);changes=[]
 for e in result['entries']:
  source=e.get('source','')
  if not source:continue
  reduced={domain:{k:v for k,v in terms.items() if len(k)<len(source)} for domain,terms in registry.items()}
  for i,value in enumerate(e.get('translations',[])):
   expanded=term_tokens.expand(value,registry);converted,refs=tokenize_terminology.convert(source,expanded,reduced)
   if refs:
    if term_tokens.expand(converted,registry)!=expanded:raise ValueError('compound changed output')
    e['translations'][i]=converted;changes.append({'source':source,'variant':i,'before':expanded,'after':converted,'references':refs})
 return result,changes

def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');p.add_argument('--report',type=Path,required=True);a=p.parse_args();path=ROOT/'translation/glossary_internal.json';internal=json.loads(path.read_text(encoding='utf-8'));registry=term_tokens.load_registry();result,changes=bind(internal,registry)
 if a.write:path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 a.report.write_text(json.dumps({'method':'仅对日文源词包含更短词条且现有中文译名也包含对应译名的组合项建立引用；更短源词保证无自引用，展开必须完全一致。','limitations':'仅覆盖可安全自动匹配的组合；未匹配不代表不存在依赖。','changes':changes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('compound variants',len(changes))
if __name__=='__main__':main()
