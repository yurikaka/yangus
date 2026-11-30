#!/usr/bin/env python3
"""Bind uniquely identifiable terminology split across one message's fragments."""
import argparse,collections,hashlib,json
from pathlib import Path
import term_tokens
ROOT=Path(__file__).resolve().parent.parent

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--audit',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);ap.add_argument('--write',action='store_true');a=ap.parse_args()
 audit=json.loads(a.audit.read_text(encoding='utf-8'));registry=term_tokens.load_registry();byfile=collections.defaultdict(list)
 for r in audit['候选']:
  if r['日文匹配次数']==r['中文文本出现次数'] and r['已有引用次数']<r['日文匹配次数']:byfile[r['文件']].append(r)
 report=[];skipped=collections.Counter()
 for name,candidates in sorted(byfile.items()):
  path=ROOT/name;raw=path.read_bytes()
  if hashlib.sha256(raw).hexdigest()!=audit['输入SHA256'][name]:raise ValueError(f'input changed: {name}')
  entries=json.loads(raw);proposals=collections.defaultdict(list)
  for r in candidates:
   matches=[]
   for index in r['结构化位置']:
    text=entries[index]['translation'];ranges=[];last=0
    for m in term_tokens.MARKER.finditer(text):ranges.append((last,m.start()));last=m.end()
    ranges.append((last,len(text)))
    for x,y in ranges:
     start=x
     while True:
      j=text.find(r['译词'],start,y)
      if j<0:break
      matches.append((index,j,j+len(r['译词'])));start=j+len(r['译词'])
   needed=r['日文匹配次数']-r['已有引用次数']
   if len(matches)!=needed:skipped['无法唯一定位独立字面文本']+=1;continue
   variants=registry[r['字典']][r['源词']]
   marker='{{term:'+r['字典']+':'+r['源词']+(f"|{r['变体']}" if len(variants)>1 else '')+'}}'
   for index,start,end in matches:proposals[index].append((start,end,marker,r))
  for index,changes in sorted(proposals.items()):
   collisions=set()
   for i,(a0,a1,_,_) in enumerate(changes):
    for j,(b0,b1,_,_) in enumerate(changes[:i]):
     if a0<b1 and b0<a1:collisions.update((i,j))
   allowed=[c for i,c in enumerate(changes) if i not in collisions];skipped['候选中文范围重叠']+=len(collisions)
   if not allowed:continue
   before=entries[index]['translation'];after=before
   for start,end,marker,r in sorted(allowed,reverse=True,key=lambda x:x[0]):after=after[:start]+marker+after[end:]
   if term_tokens.expand(before,registry)!=term_tokens.expand(after,registry):raise ValueError(f'output changed: {name}:{index}')
   entries[index]['translation']=after
   report.append({'path':name,'entry':index,'id':entries[index].get('id'),'before':before,'after':after,'bindings':[{'source':r['源词'],'translation':r['译词'],'marker':marker} for _,_,marker,r in allowed]})
  if a.write and proposals:path.write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 a.report.write_text(json.dumps({'method':'按同一资源记录，限定日文名称与中文译名出现次数相同且未引用次数与可定位中文字面数一致；仅替换单个文本片段内唯一、非标记的中文字面，重叠候选跳过；展开前后必须一致。','limitations':'不处理含歧义或多次重复的候选；跨资源同文不自动传播。','skipped':dict(skipped),'entries':report},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('entries',len(report),'bindings',sum(len(e['bindings']) for e in report),'skipped',dict(skipped))
if __name__=='__main__':main()
