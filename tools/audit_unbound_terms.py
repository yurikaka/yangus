#!/usr/bin/env python3
"""Find potential same-record terminology occurrences without a linked token."""
import argparse,collections,hashlib,json,re
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();registry=term_tokens.load_registry();terms={}
 for domain in ('atlas','internal'):
  for key,values in registry[domain].items():
   if domain=='internal' and key in registry['atlas']:continue
   for i,value in enumerate(values):
    text=term_tokens.expand(value,registry)
    if len(key)>=1 and len(text)>=2:terms.setdefault(key,[]).append((domain,i,text))
 pattern=re.compile('|'.join(re.escape(k) for k in sorted(terms,key=lambda s:(-len(s),s))))
 def canonical(identity):
  seen=set()
  while identity not in seen:
   seen.add(identity);domain,key,index=identity;value=registry[domain][key][index];match=term_tokens.MARKER.fullmatch(value)
   if not match:break
   d,k,n,start,end,style=match.groups()
   if start is not None or style is not None:break
   identity=(d,k,int(n or 0))
  return identity
 def dependencies(text):
  result=collections.Counter()
  def visit(value,seen):
   for m in term_tokens.MARKER.finditer(value):
    domain,key,index,_,_,_=m.groups();variant=int(index or 0);identity=(domain,key,variant)
    if identity in seen:raise ValueError('cycle')
    result[(domain,key,variant)]+=1;visit(registry[domain][key][variant],seen|{identity})
  visit(text,set());return result
 counts=collections.Counter({'候选':0});rows=[];files={}
 for path in tokenize_terminology.paths():
  raw=path.read_bytes();entries=json.loads(raw);by=collections.defaultdict(list)
  for i,e in enumerate(entries):
   if not isinstance(e,dict) or not isinstance(e.get('source'),str) or not isinstance(e.get('translation'),str):continue
   ident=e.get('id',f'#{i}');by[ident].append((i,e))
  name=str(path.relative_to(ROOT));files[name]=hashlib.sha256(raw).hexdigest()
  for ident,group in by.items():
   source=''.join(e['source'].strip() for _,e in group);translation=''.join(term_tokens.expand(e['translation'],registry).strip() for _,e in group);deps=collections.Counter()
   for _,e in group:deps.update(dependencies(e['translation']))
   for key,n in collections.Counter(m.group() for m in pattern.finditer(source)).items():
    matches=[(domain,i,zh) for domain,i,zh in terms[key] if zh in translation]
    if len(matches)!=1:continue
    domain,i,zh=matches[0];bound=deps[canonical((domain,key,i))];occ=translation.count(zh)
    if bound>=min(n,occ):continue
    counts['候选']+=1;rows.append({'文件':name,'id':ident,'源词':key,'译词':zh,'字典':domain,'变体':i,'日文匹配次数':n,'中文文本出现次数':occ,'已有引用次数':bound,'结构化位置':[j for j,_ in group]})
 result={'method':'按单个资源记录拼接日文/展开后的中文候选，最长日文匹配优先；检查唯一中文译名及直接或组合词依赖标记次数。','limitations':'只产生候选：动态字节、断开的词、日文共形词、代词、省略、误归属和词语嵌套均可能导致误报或漏报；不自动判定应建立引用。仅覆盖已登记结构化文本及现有术语库。','统计':dict(counts),'输入SHA256':files,'术语库SHA256':{str(term_tokens.ATLAS.relative_to(ROOT)):hashlib.sha256(term_tokens.ATLAS.read_bytes()).hexdigest(),str(term_tokens.INTERNAL.relative_to(ROOT)):hashlib.sha256(term_tokens.INTERNAL.read_bytes()).hexdigest()},'候选':rows}
 a.output.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');print(dict(counts))
if __name__=='__main__':main()
