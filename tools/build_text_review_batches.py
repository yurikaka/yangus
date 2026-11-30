#!/usr/bin/env python3
"""Create coverage-preserving provisional work batches without claiming review progress."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE='reports/文本审查总基线r327.json'; INDEX='reports/文本基线r327逐位置证据总索引.json'; FLAGS='reports/文本历史判断标签及待证标记.json'
def read(p):return json.loads((ROOT/p).read_bytes())
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def domain(slot,group):
    if slot==4788:return ('P1','M04','菜单与系统')
    if slot==4767:
        if group in ('81','84'):return ('P1','M04','战斗与系统提示')
        if group=='82':return ('P1','M02','教学迷宫剧情')
        return ('P3','M07','伙伴对白与其余战斗')
    if slot==4787:
        if group in ('7d','7e','80'):return ('P2','M06','名册及默认称谓')
        if group in ('65','66','67','68','69','6a','6b','6c','6d','6e','6f','70','71','79','8d','8e','eb','ef'):return ('P1/P2','M05','道具技能效果与心得')
        return ('P2','M05','道具技能及其他名册')
    if slot in (4742,4759,4760,4761,4762,4763,4764,4765):return ('P1','M02','共享主线候选')
    return ('P1/P3','M03','其他场景，依实际剧情与风险调整')
def main():
    base=read(BASE);index=read(INDEX);flags=read(FLAGS);assert index['基线SHA256']==sha(BASE) and flags['总索引SHA256']==sha(INDEX)
    lookup={(r['资源'],r['编号']):r for r in index['位置']}; assert len(lookup)==51950
    pending={(r['资源'],r['编号']):r for r in flags['项目']}
    group_of={}
    for ordinal,g in enumerate(base['消息组']):
        for p in g['位置']:
            key=(p['资源'],p['编号']);assert key not in group_of
            group_of[key]=(ordinal,len(g['位置']))
    assert set(group_of)==set(lookup)
    partitions=collections.defaultdict(list)
    for key in sorted(lookup):partitions[(key[0],key[1].split(':')[0])].append(key)
    batches=[];seen=set()
    for (slot,group),keys in sorted(partitions.items()):
        for start in range(0,len(keys),50):
            subset=keys[start:start+50];pr,queue,area=domain(slot,group);counts=collections.Counter();rows=[]
            for key in subset:
                assert key not in seen;seen.add(key);r=lookup[key];e=r['证据'];f=pending.get(key,{})
                full=any(k in e for k in ('replacement_candidates','current_records','additional','individual','shared','three','exceptions','seven','shared_review_full'));fragment=any(k in e for k in ('battle','items','shared_review_spans'));scope='item_scope' in e
                for name,val in [('完整字节定位证据',full),('历史片段证据',fragment),('范围索引证据',scope),('未映射上述证据',not(full or fragment or scope)),('无日文候选片段',r['无日文候选片段']),('明确暂缓字样',f.get('明确暂缓',False)),('明确待实机字样',f.get('明确待实机字样',False))]:
                    if val:counts[name]+=1
                ordinal,size=group_of[key];rows.append({'编号':key[1],'同字节候选组序号':ordinal,'同组资源位置数':size})
            batches.append({'批次':f'{slot}-{group}-{start//50+1:03d}','资源':slot,'编号组':group,'首条':subset[0][1],'末条':subset[-1][1],'数量':len(subset),'暂定优先级':pr,'工作队列':queue,'范围':area,'状态':'待分拣证据与上下文','证据统计':dict(counts),'完成条件':'逐项确认适用性、既有证据和语境；对适用项形成原文、现译、术语依据及判断，待证或实机项另登记；若修正则接入构建、验证并提交。','位置':rows})
    assert seen==set(lookup)
    totals=collections.Counter()
    for b in batches:totals[b['工作队列']]+=b['数量']
    output={'基线SHA256':sha(BASE),'逐位置索引SHA256':sha(INDEX),'待证标记SHA256':sha(FLAGS),'规则':'按资源、编号组及最多50个连续排序的位置分批；队列仅为工作分配，P0用户反馈与明确错配先于批次，批内按风险而非编号排序。跨域问题追加专项，完成后返回原队列。','限制':'批次不是独立句数或已审／待审结论；同字节组只是候选，复用前须核上下文和触发。位置被分配到一个主要队列，系统性问题可另行跨队列登记。优先级按资源粗分，需结合实际内容和P0反馈调整。字幕、图片及未知资源单列，未包含在本表。','统计':{'资源位置':len(seen),'批次数':len(batches),'各队列位置':dict(sorted(totals.items()))},'批次':batches}
    print(json.dumps(output,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
