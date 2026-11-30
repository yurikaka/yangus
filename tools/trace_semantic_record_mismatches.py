#!/usr/bin/env python3
"""Trace historical complete-record mismatches using explicit fragment changes."""
import collections,hashlib,json,re
from pathlib import Path
import message_table
ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'reports/文本语义逐项历史证据扩展映射.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def walk(o):
 if isinstance(o,dict):
  if ('编号' in o or 'id' in o) and ('修改前' in o or 'before' in o) and ('修改后' in o or 'after' in o):yield o
  for v in o.values():yield from walk(v)
 elif isinstance(o,list):
  for v in o:yield from walk(v)
def main():
 data=SOURCE.read_bytes();mapping=json.loads(data);index=collections.defaultdict(list);hashes={}
 base=(ROOT/'reports/文本审查总基线r327.json').read_bytes();assert sha(base)==mapping['基线SHA256'];baseline={(p['资源'],p['编号']):g for g in json.loads(base)['消息组'] for p in g['位置']}
 for p in sorted((ROOT/'reports').glob('*.json')):
  if p==SOURCE or p.name=='文本逐项历史差异追溯.json':continue
  try:raw=p.read_bytes();doc=json.loads(raw)
  except (ValueError,UnicodeDecodeError):continue
  if not isinstance(doc,dict):continue
  for e in walk(doc):
   slot=e.get('资源',e.get('slot',doc.get('资源',doc.get('slot'))));ident=e.get('编号',e.get('id'));span=e.get('片段',e.get('span'))
   if not isinstance(slot,int) or not isinstance(ident,str) or not isinstance(span,int):continue
   before=e.get('修改前',e.get('before'));after=e.get('修改后',e.get('after'));jp=e.get('日文',e.get('source'))
   if not all(isinstance(x,str) for x in (before,after,jp)):continue
   index[(slot,ident)].append({'报告':str(p.relative_to(ROOT)),'片段':span,'日文':jp,'修改前':before,'修改后':after,'原因':e.get('原因',e.get('reason'))})
 records={};rows=[];counts=collections.Counter()
 for item in mapping['例外']:
  slot=item['资源'];ident=item['编号']
  if slot not in records:
   records[slot]={}
   for label,suffix in [('原版','.bin'),('当前','-translated.bin')]:
    p=ROOT/f'build/confirmed-r327/{slot}{suffix}';table=message_table.parse(p.read_bytes())['messages'];records[slot][label]={r['id']:r for r in table}
  before=records[slot]['原版'].get(ident);current=records[slot]['当前'].get(ident)
  if not before or not current:
   rows.append({**item,'状态':'r327源文件无对应记录'});counts['r327源文件无对应记录']+=1;continue
  p=ROOT/item['报告'];source=json.loads(p.read_bytes())[item['数组']][item['序号']]
  jkey=next(k for k in ('原版raw_hex','原版字节','原文字节','日文字节','原文记录字节') if k in source)
  ckey=next(k for k in source if k in ('构建字节','构建记录字节') or re.fullmatch(r'r\d+_raw_hex',k))
  oldj=source[jkey];oldc=source[ckey];jp_same=oldj==before['raw_hex'];cur_same=oldc==current['raw_hex']
  reference=baseline[(slot,ident)];assert sha(bytes.fromhex(before['raw_hex']))==reference['原版记录SHA256'] and sha(bytes.fromhex(current['raw_hex']))==reference['构建记录SHA256']
  current_text=[x['text'] for x in current['candidate_text']];jp_text=[x['text'] for x in before['candidate_text']]
  hits=[]
  for e in index[(slot,ident)]:
   i=e['片段'];valid=i<len(jp_text) and jp_text[i]==e['日文'] and e['修改后'] in current_text and e['修改前'].encode('utf-16-be').hex() in oldc
   if valid:
    e=dict(e);e['与当前原文片段和译文候选匹配']=True;hits.append(e);hashes[e['报告']]=sha((ROOT/e['报告']).read_bytes())
  state='原版一致且找到当前片段相符的修改报告' if jp_same and hits else '原版一致，未找到当前片段相符的修改报告' if jp_same else '原版字节不同，须核来源'
  counts[state]+=1;rows.append({**item,'原版相同':jp_same,'历史构建等于r327':cur_same,'历史判断':source['判断'],'历史原版字节':oldj,'历史构建字节':oldc,'r327构建字节':current['raw_hex'],'r327译文片段':current_text,'候选修改报告':hits,'状态':state})
 out={'来源映射SHA256':sha(data),'相关报告SHA256':hashes,'方法':'比较历史原版和构建完整字节与r327；搜索明确资源、编号、片段及前后文本的修改记录，仅当该片段的日文与r327原版相同且修改前文本出现在历史完整字节且修改后文本出现在当前译文候选中时关联。','限制':'修改报告命中仅提供当前片段的候选追溯，匹配旧译文字节不证明其属于相同片段，也不证明其他片段未变化或报告发生时间；未命中并不代表错误或未审。仅搜索顶层JSON，未覆盖其他报告结构。','统计':dict(counts),'项目':rows}
 print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
