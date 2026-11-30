#!/usr/bin/env python3
"""Find traceable evidence for historical 4767 fragment differences."""
import collections, hashlib, json, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DRAFT='translation/battle_messages_draft.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def walk(obj):
    if isinstance(obj,dict):
        if all(k in obj for k in ('id','span','source','before','after')): yield obj
        for value in obj.values(): yield from walk(value)
    elif isinstance(obj,list):
        for value in obj: yield from walk(value)
def main():
    mapped=ROOT/'reports/战斗历史修改片段与r327映射.json'; inp=read(mapped)
    events=[e for e in inp['事件'] if e['状态']=='历史译文与当前不同，待追溯']
    draft=read(ROOT/DRAFT); current={(e['id'],e['span']):e for e in draft if 'id' in e and 'span' in e}
    commits=subprocess.check_output(['git','log','--format=%H%x09%s','--',DRAFT],cwd=ROOT,text=True).splitlines()
    snapshots=[]
    for line in reversed(commits):
        commit,subject=line.split('\t',1)
        entries=json.loads(subprocess.check_output(['git','show',f'{commit}:{DRAFT}'],cwd=ROOT))
        snapshots.append((commit,subject,{(e['id'],e['span']):e for e in entries if 'id' in e and 'span' in e}))
    reports=collections.defaultdict(list); source_hash={}
    for p in sorted((ROOT/'reports').glob('*.json')):
        if p==mapped or p.name=='战斗历史修改差异追溯.json':continue
        try: data=read(p)
        except (ValueError,UnicodeDecodeError):continue
        if not isinstance(data,dict):continue
        name=str(p.relative_to(ROOT))
        for e in walk(data):
            if e.get('slot',data.get('slot',4767)) != 4767: continue
            if e.get('file',DRAFT)!=DRAFT: continue
            key=(e['id'],str(e['span']),e['source'],e['before'],e['after'])
            reports[key].append({'报告':name,'事件':e})
    rows=[];counts=collections.Counter()
    for item in events:
        e=item['历史事件'];key=(e['id'],e['span']); now=current[key]['translation']
        index=(e['id'],str(e['span']),e['source'],e['after'],now)
        hits=[h for h in reports[index] if h['报告'] != item['报告']]
        for h in hits:source_hash[h['报告']]=sha(ROOT/h['报告'])
        transitions=[]; prev=None
        for commit,subject,values in snapshots:
            v=values.get(key); value=v.get('translation') if v and v.get('source')==e['source'] else None
            if value!=prev:
                transitions.append({'commit':commit,'说明':subject,'从':prev,'到':value});prev=value
        direct=[t for t in transitions if t['从']==e['after'] and t['到']==now]
        state='存在同位置同原文前后匹配的报告' if hits else ('Git存在直接变化' if direct else '未找到直接证据')
        counts[state]+=1
        rows.append({'资源':4767,'编号':e['id'],'片段':e['span'],'日文':e['source'],'历史修改前':e['before'],'历史修改后':e['after'],'r327译文':now,'r327等于历史修改前':now==e['before'],'历史报告':item['报告'],'原版记录SHA256':item['原版记录SHA256'],'构建记录SHA256':item['构建记录SHA256'],'直接匹配报告':hits,'Git已提交版本变化':transitions,'状态':state})
    out={'映射SHA256':sha(mapped),'构建输入SHA256':sha(ROOT/DRAFT),'匹配报告SHA256':source_hash,'方法':'对差异事件搜索顶层JSON内同资源、编号、片段、原文及旧新译文完全匹配的记录，另逐个读取Git中战斗输入各提交的片段快照；相同片段的其他位置不作为证据。','限制':'报告匹配未验证时间顺序和完整上下文，不保证原因充分；Git只覆盖已提交快照，工作区历史变更及未跟踪报告可能早于初次提交。未找到直接证据不等于错误。当前等于历史修改前也不单独证明发生撤回。','统计':dict(counts),'事件':rows}
    print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
