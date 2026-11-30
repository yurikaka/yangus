#!/usr/bin/env python3
"""Locate explicit complete-byte and parent-scoped fragment evidence for unresolved records."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'reports/文本逐项历史差异追溯.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def walk(o,slot=None,ident=None):
 if isinstance(o,dict):
  slot=o.get('资源',o.get('slot',slot));ident=o.get('编号',o.get('id',ident))
  if isinstance(slot,int) and isinstance(ident,str):yield slot,ident,o
  for v in o.values():yield from walk(v,slot,ident)
 elif isinstance(o,list):
  for v in o:yield from walk(v,slot,ident)
def main():
 raw=SRC.read_bytes();src=json.loads(raw);targets={(e['资源'],e['编号']):e for e in src['项目'] if not e['候选修改报告']};found=collections.defaultdict(list);hashes={}
 for p in sorted((ROOT/'reports').glob('*.json')):
  if p==SRC or p.name=='文本历史差异七项补充线索.json':continue
  try:b=p.read_bytes();doc=json.loads(b)
  except (ValueError,UnicodeDecodeError):continue
  for slot,ident,e in walk(doc):
   target=targets.get((slot,ident))
   if not target:continue
   jp=next((e[k] for k in ('日文字节','原版raw_hex','原版字节','原文字节','日文字节','原文记录字节') if isinstance(e.get(k),str)),None)
   after=next((e[k] for k in ('修改后字节','构建字节','构建记录字节') if isinstance(e.get(k),str)),None)
   kind=None
   if jp==target['历史原版字节'] and after==target['r327构建字节'] and (e.get('判断') or e.get('原因')):kind='完整原版和当前构建字节匹配'
   else:
    j=e.get('日文',e.get('source'));before=e.get('修改前',e.get('before'));after_text=e.get('修改后',e.get('after'))
    if isinstance(j,str) and isinstance(before,str) and isinstance(after_text,str) and before and after_text and before.encode('utf-16-be').hex() in target['历史构建字节'] and after_text in target['r327译文片段']:
     kind='旧译字节与当前译文片段相符，需核原文片段'
   if kind:
    name=str(p.relative_to(ROOT));hashes[name]=sha(b);found[(slot,ident)].append({'报告':name,'线索类型':kind,'记录':e})
 rows=[]
 for key,t in sorted(targets.items()):rows.append({'资源':key[0],'编号':key[1],'r327原版字节':t['历史原版字节'],'r327构建字节':t['r327构建字节'],'旧报告':t['报告'],'线索':found[key]})
 out={'输入SHA256':sha(raw),'相关报告SHA256':hashes,'方法':'搜索明确相同资源和编号的完整原版及r327构建字节，或父项指定资源编号的前后片段线索；原文与r327一致的完整字节判断可以定位历史依据。','限制':'片段线索尚须检查对应日文和历史事件顺序；完整字节证据可能仅针对图标、语序等局部，不自动代表整句审查完成。未命中不代表没有报告或错误。','统计':{'目标记录':len(rows),'有完整字节线索':sum(any(e['线索类型'].startswith('完整') for e in r['线索']) for r in rows),'仅片段线索':sum(bool(r['线索']) and not any(e['线索类型'].startswith('完整') for e in r['线索']) for r in rows),'无线索':sum(not r['线索'] for r in rows)},'项目':rows}
 print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
