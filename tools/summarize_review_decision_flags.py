#!/usr/bin/env python3
"""Preserve explicit historical judgment labels; flag pending evidence without inferring completeness."""
import collections, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE='reports/文本基线r327逐位置证据总索引.json'
FILES={'current_records':'reports/共享及场景当前字节判断证据映射.json','additional':'reports/文本语义逐项历史证据扩展映射.json','individual':'reports/文本审查基线逐项证据映射第一批.json','shared':'reports/文本审查基线主线共享证据映射.json'}
def read(p):return json.loads((ROOT/p).read_bytes())
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    inventory=read(BASE);src={k:read(p) for k,p in FILES.items()}
    for k,p in FILES.items():assert inventory['证据文件SHA256'][k]['SHA256']==sha(p)
    out=[];counts=collections.Counter(); labels=collections.Counter()
    for row in inventory['位置']:
        ev=[]
        for kind in FILES:
            for index in row['证据'].get(kind,[]):
                item=src[kind]['项目'][index];assert (item['资源'],item['编号'])==(row['资源'],row['编号'])
                for judgment in item['证据']:
                    label=judgment['判断'];reason=judgment.get('理由') or '';labels[label]+=1
                    ev.append({'来源索引':kind,'数组序号':index,**judgment})
        if not ev:continue
        # Only explicit words are indexed. Their absence is not evidence of completion.
        pending=any('暂缓' in e['判断'] for e in ev)
        runtime=any('待实机' in e['判断'] or '待实机' in (e.get('理由') or '') or '须实机' in (e.get('理由') or '') for e in ev)
        context=any('待上下文' in e['判断'] or '需要核对' in (e.get('理由') or '') for e in ev)
        for key,value in [('明确暂缓',pending),('明确待实机字样',runtime),('明确待上下文或需要核对字样',context)]:
            if value:counts[key]+=1
        out.append({'资源':row['资源'],'编号':row['编号'],'原版记录SHA256':row['原版记录SHA256'],'构建记录SHA256':row['构建记录SHA256'],'明确暂缓':pending,'明确待实机字样':runtime,'明确待上下文或需要核对字样':context,'历史判断':ev})
    counts['含判断的资源位置']=len(out)
    data={'总索引SHA256':sha(BASE),'来源文件SHA256':{k:sha(p) for k,p in FILES.items()},'方法':'保留已映射的逐项判断原文及理由，仅索引明确包含暂缓、待实机、须实机、待上下文或需要核对的字样；各标志可重叠。','限制':'只处理四份判断映射，不含后续修正证据和其他报告；关键词未命中不证明无需实机或上下文，不判断历史结论是否涵盖整句或仍有效。相同字节的多位置不自动视作可复用。','统计':dict(counts),'判断标签事件次数':dict(labels),'项目':out}
    print(json.dumps(data,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
