#!/usr/bin/env python3
"""Compare differing historical replacement candidates to r327 structured input spans."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SOURCE='reports/历史文本修正候选与r327记录比对.json';MANIFEST='translation/shared_scenes/manifest_with_prison.json';LOG='build/confirmed-r327/build-log.json'
def data(p):return json.loads((ROOT/p).read_bytes())
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
 ref=data(SOURCE);manifest=data(MANIFEST);log=data(LOG);expected={f'translation/shared_scenes/{e["edits"]}':next(x['sha256'] for x in log['extra_edits'] if x['slots']==e['slots']) for e in manifest}
 expected.update({'translation/opening_events_draft.json':log['opening_sha256'],'translation/battle_messages_draft.json':log['battle_sha256'],'translation/menu_settings_draft.json':log['menu_sha256'],'translation/part21_full_draft.json':log['items_sha256']})
 cache={};reports={};rows=[];counts=collections.Counter()
 for r in ref['项目']:
  if r['状态']!='候选构建与r327不同':continue
  name=r['报告']
  if name not in reports:
   if sha(name)!=ref['来源报告SHA256'][name]:raise ValueError(f'historical report changed: {name}')
   reports[name]=data(name)
  e=reports[name]['records'][r['报告序号']];path=e.get('input')
  if path not in expected or sha(path)!=expected[path]:raise ValueError(f'r327 input mismatch: {path}')
  if path not in cache:
   es=data(path);cache[path]={(x['id'],x['span']):x for x in es if 'id' in x and 'span' in x}
  spans=[]
  for v in e.get('candidate_spans',[]):
   cur=cache[path].get((e['id'],v.get('span')));actual=cur.get('translation') if cur else None
   spans.append({'span':v.get('span'),'历史候选':v.get('translation'),'r327输入':actual,'一致':actual==v.get('translation') and cur is not None})
  label='所列候选片段均一致' if spans and all(x['一致'] for x in spans) else '候选片段有变化或缺失'
  counts[label]+=1
  rows.append({'资源':r['资源'],'编号':r['编号'],'报告':name,'报告序号':r['报告序号'],'输入':path,'输入SHA256':expected[path],'历史判断':e.get('decision'),'状态':label,'片段':spans})
 out={'来源SHA256':sha(SOURCE),'方法':'仅取候选完整字节与r327不同的记录，核验其对应r327结构化输入哈希；逐一比较报告列出的候选片段与当前输入相同编号、span的译文。','限制':'候选片段一致仅说明所列译文相同，不证明完整记录、原文映射、未列动态字节或语义正确；不同不代表应改回旧候选。共享位置重复计数，后续按语境去重。','统计':dict(counts),'项目':rows}
 print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
