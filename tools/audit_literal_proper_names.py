#!/usr/bin/env python3
"""Find literal text resembling a known proper name for contextual review."""
import collections,hashlib,json,re
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
CATEGORIES={'人名','角色名','角色','人物敬称','人物称号','亲昵称呼','地名','地点','地点简称','迷宫','迷宫名称','地点名称后缀','道具','道具名','重要物品','任务物品','剧情道具','怪物','怪物名','怪物名称','活动名称','组织'}
def main():
 registry=term_tokens.load_registry();internal=json.loads((ROOT/'translation/glossary_internal.json').read_text(encoding='utf-8'));proper={e['source'] for e in internal['entries'] if e.get('category') in CATEGORIES};names=collections.defaultdict(set)
 for domain in ('atlas','internal'):
  for ja,values in registry[domain].items():
   if domain=='internal' and (ja not in proper or ja in registry['atlas']):continue
   for i,value in enumerate(values):
    zh=term_tokens.expand(value,registry)
    if len(zh)>=2:names[zh].add((domain,ja,i))
 pattern=re.compile('|'.join(re.escape(x) for x in sorted(names,key=lambda x:(-len(x),x))));rows=[];files={}
 for path in tokenize_terminology.paths():
  raw=path.read_bytes();data=json.loads(raw);file=str(path.relative_to(ROOT));files[file]=hashlib.sha256(raw).hexdigest()
  for n,e in enumerate(data):
   if not isinstance(e,dict) or not isinstance(e.get('translation'),str):continue
   value=e['translation'];ranges=[];last=0
   for m in term_tokens.MARKER.finditer(value):ranges.append((last,m.start()));last=m.end()
   ranges.append((last,len(value)))
   for a,b in ranges:
    for m in pattern.finditer(value,a,b):
     word=m.group();rows.append({'文件':file,'序号':n,'id':e.get('id'),'原文':e.get('source'),'当前片段':value,'字面文字':word,'位置':[m.start(),m.end()],'候选术语':[{'字典':d,'日文':k,'变体':i} for d,k,i in sorted(names[word])]})
 result={'方法':'在现有术语标记以外的文字中查找与怪物库或内部专名相同的中文，最长词优先；仅生成待判断候选。','限制':'同形词可能是普通词、笑声或另一名词；源词可能被省略、改写或跨控制符。本清单既不是遗漏清单，也不能证明未列出的词均已绑定；必须看上下文和日文再决定。','输入SHA256':files,'术语库SHA256':{'atlas':hashlib.sha256(term_tokens.ATLAS.read_bytes()).hexdigest(),'internal':hashlib.sha256(term_tokens.INTERNAL.read_bytes()).hexdigest()},'统计':{'出现次数':len(rows),'不同文字':len({r['字面文字'] for r in rows})},'候选':rows}
 (ROOT/'reports/术语标记剩余同形文本候选.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(result['统计'])
if __name__=='__main__':main()
