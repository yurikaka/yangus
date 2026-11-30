#!/usr/bin/env python3
"""Match historical shared-scene semantic judgments against r327 input and bytes."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
REPORT=ROOT/'reports/共享文本未登记部分独立审查.json';INPUT=ROOT/'translation/shared_scenes/slot-4742.json';BASE=ROOT/'reports/文本审查总基线r327.json';LOG=ROOT/'build/confirmed-r327/build-log.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(e):
 if 'span' in e:return (e['id'],'span',e['span'])
 if 'offset' in e:return (e['id'],'offset',e['offset'])
 raise ValueError('unknown edit type')
def main():
 raw=REPORT.read_bytes();report=json.loads(raw);current=INPUT.read_bytes();edits=json.loads(current);log=json.loads(LOG.read_bytes());entry=next(e for e in log['extra_edits'] if 4742 in e['slots']);assert sha(current)==entry['sha256']
 lookup={identity(e):e for e in edits};assert len(lookup)==len(edits)
 base_raw=BASE.read_bytes();base=json.loads(base_raw);positions={(p['资源'],p['编号']):g for g in base['消息组'] for p in g['位置']}
 rows=[];counts=collections.Counter();decisions=collections.Counter()
 for n,e in enumerate(report['items']):
  ident=e['id'];g=positions[(4742,ident)];spans=e.get('spans',[]);matches=[]
  for old in spans:
   key=identity(old);now=lookup.get(key);matches.append({'键':list(key[1:]),'历史':old,'当前':now,'完全相同':old==now})
  audit=e.get('control_audit',{});oldjp=audit.get('original_raw_hex');oldcn=audit.get('current_raw_hex');full=bool(oldjp and oldcn and sha(bytes.fromhex(oldjp))==g['原版记录SHA256'] and sha(bytes.fromhex(oldcn))==g['构建记录SHA256'])
  all_equal=bool(spans) and all(s['完全相同'] for s in matches);label=e['decision'];decisions[label]+=1
  counts['记录']+=1
  if all_equal:counts['列出片段均与r327输入一致']+=1
  if full:counts['历史完整双字节与r327一致']+=1
  if not all_equal:counts['片段变化或无片段']+=1
  rows.append({'资源':4742,'编号':ident,'报告条目序号':n,'原版记录SHA256':g['原版记录SHA256'],'构建记录SHA256':g['构建记录SHA256'],'历史判断':label,'理由':e.get('reason'),'术语决定':e.get('terminology_decision'),'列出片段均一致':all_equal,'完整双字节一致':full,'片段对照':matches,'控制符审查':audit or None})
 assert len(rows)==report['queue_count']==1663
 out={'基线SHA256':sha(base_raw),'历史报告SHA256':sha(raw),'历史输入SHA256':report['source_sha256'],'r327输入SHA256':sha(current),'共享资源':entry['slots'],'方法':'逐项比较报告明确列出的全部结构化片段与r327输入；如果报告附有完整原版及当时构建字节，再分别比对r327完整记录双哈希。仅定位4742代表位置，不自动扩散到共享资源。','限制':'历史输入快照哈希与当前不同，片段相同不证明遗漏的动态字节或其他片段一致；建议修正、润色和术语意见均需查看后续判断，不能自动作为待修或已完成。历史报告可能未纳入Git；实机显示另核。','统计':dict(counts),'历史判断分布':dict(decisions),'项目':rows}
 print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
