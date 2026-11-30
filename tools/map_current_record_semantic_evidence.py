#!/usr/bin/env python3
"""Find explicit item judgments matching both complete r327 message records."""
import collections,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'reports/文本审查总基线r327.json'
JP=('原版raw_hex','原版字节','原文字节','日文字节','原文记录字节')
CN=('当前字节',)
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
 raw=BASE.read_bytes();base=json.loads(raw);locations={(p['资源'],p['编号']):g for g in base['消息组'] for p in g['位置']}
 found=collections.defaultdict(list);exceptions=[];source={};stats=collections.Counter()
 for path in sorted((ROOT/'reports').glob('*.json')):
  try:b=path.read_bytes();doc=json.loads(b)
  except (ValueError,UnicodeDecodeError):continue
  if not isinstance(doc,dict):continue
  for field in ('项目','条目'):
   if not isinstance(doc.get(field),list):continue
   for i,e in enumerate(doc[field]):
    if not isinstance(e,dict) or not e.get('判断'):continue
    jkeys=[k for k in JP if isinstance(e.get(k),str)];ckeys=[k for k in e if k in CN and isinstance(e[k],str)]
    if len(jkeys)!=1 or len(ckeys)!=1:continue
    shared=doc.get('共享资源',[]);slot=e.get('资源',e.get('代表资源',doc.get('资源',doc.get('slot'))));slot=slot if isinstance(slot,int) else (shared[0] if isinstance(shared,list) and shared and isinstance(shared[0],int) else None);ident=e.get('编号',e.get('id'))
    if not isinstance(slot,int) or not isinstance(ident,str):continue
    try:jh=digest(bytes.fromhex(e[jkeys[0]]));ch=digest(bytes.fromhex(e[ckeys[0]]))
    except ValueError:continue
    name=str(path.relative_to(ROOT));source[name]=digest(b);targets={(slot,ident)}
    if isinstance(shared,list):targets.update((n,ident) for n in shared if isinstance(n,int))
    for n in e.get('同字节资源',[]):
     if isinstance(n,int):targets.add((n,ident))
    for p in e.get('相同原版及构建记录',[]):
     if isinstance(p,dict) and isinstance(p.get('资源'),int) and isinstance(p.get('编号'),str):targets.add((p['资源'],p['编号']))
    for key in sorted(targets):
     g=locations.get(key)
     if g is None or g['原版记录SHA256']!=jh or g['构建记录SHA256']!=ch:
      stats['位置或完整字节不匹配']+=1;exceptions.append({'报告':name,'数组':field,'序号':i,'资源':key[0],'编号':key[1],'原因':'基线无位置' if g is None else '原版或构建完整字节不同'});continue
     stats['匹配事件']+=1;found[key].append({'报告':name,'数组':field,'序号':i,'代表资源':slot,'代表编号':ident,'判断':e['判断'],'理由':e.get('理由',e.get('原因')),'历史构建字节字段':ckeys[0]})
 rows=[]
 for (slot,ident),entries in sorted(found.items()):
  g=locations[(slot,ident)];rows.append({'资源':slot,'编号':ident,'原版记录SHA256':g['原版记录SHA256'],'构建记录SHA256':g['构建记录SHA256'],'证据':entries})
 stats['匹配位置']=len(rows);stats['来源报告数']=len(source)
 result={'基线SHA256':digest(raw),'来源报告SHA256':source,'方法':'扫描顶层JSON的项目或条目数组；仅接受有明确资源编号或报告共享资源、判断及原版/当前完整字节的条目，并对两份字节与r327基线双哈希匹配；仅传播报告明确列出的同字节资源。','限制':'仅检索指定字段形式，不包括其他报告结构、子目录或无法验证的范围；判断可能仅针对局部或待证。字节不同不代表错误或未审。源报告可能未被Git跟踪；清单保存判断及哈希而非完整报告。','统计':dict(stats),'例外':exceptions,'项目':rows}
 print(json.dumps(result,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
