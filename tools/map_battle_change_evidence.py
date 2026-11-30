#!/usr/bin/env python3
"""Map explicitly 4767 historical change events to r327; do not infer full review."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    base_path=ROOT/'reports/文本审查总基线r327.json'; draft_path=ROOT/'translation/battle_messages_draft.json'
    baseline=read(base_path); draft=read(draft_path); log=read(ROOT/'build/confirmed-r327/build-log.json')
    assert sha(draft_path)==log['battle_sha256']
    loc={(p['资源'],p['编号']):g for g in baseline['消息组'] for p in g['位置']}
    current={(e['id'],e['span']):e for e in draft if 'id' in e and 'span' in e}
    assert len(current)==sum('id' in e and 'span' in e for e in draft)
    events=[]; sources={}; counts=collections.Counter()
    for path in sorted((ROOT/'reports').glob('*.json')):
        try: report=read(path)
        except (ValueError,UnicodeDecodeError): continue
        if not isinstance(report,dict) or report.get('slot')!=4767 or not isinstance(report.get('changes'),list): continue
        name=str(path.relative_to(ROOT));sources[name]=sha(path)
        for index,e in enumerate(report['changes']):
            if not isinstance(e,dict): continue
            row={'报告':name,'报告条目序号':index,'历史事件':e}
            ident=e.get('id'); span=e.get('span'); g=loc.get((4767,ident)); c=current.get((ident,span))
            if g:
                row.update({'原版记录SHA256':g['原版记录SHA256'],'构建记录SHA256':g['构建记录SHA256']})
            if e.get('slot', 4767) != 4767: state='报告内其他资源，转对应资源处理'
            elif not all(k in e for k in ('id','span','source','before','after')):
                state='缺少片段字段或控制符事件，待单独核对'
            elif g is None: state='基线无该位置'
            elif c is None: state='当前构建输入无对应片段'
            elif e['source'] != c.get('source'): state='历史与当前输入原文片段不同'
            elif e['source'] not in g['日文候选片段']: state='输入原文与基线候选片段不一致'
            elif c.get('translation') not in g['中文候选片段']: state='当前输入译文与基线候选片段不一致'
            elif e['after'] != c['translation']: state='历史译文与当前不同，待追溯'
            else: state='原文及译文片段与r327一致'
            row['状态']=state;counts[state]+=1;events.append(row)
    matches=[e for e in events if e['状态']=='原文及译文片段与r327一致']
    counts['匹配事件中前后不同']=sum(e['历史事件']['before'] != e['历史事件']['after'] for e in matches)
    counts['匹配不同位置']=len({e['历史事件']['id'] for e in matches})
    counts['匹配不同片段']=len({(e['历史事件']['id'],e['历史事件']['span']) for e in matches})
    output={'基线SHA256':sha(base_path),'战斗输入SHA256':sha(draft_path),'报告SHA256':sources,'方法':'只扫描顶层JSON中明确slot=4767且含changes列表的报告；历史source和after须分别等于r327输入的同ID和span原文、译文，并出现在基线解析片段。记录基线完整原版和构建记录哈希用于定位；事件自身不提供完整历史记录字节，故不是历史完整记录双哈希比对。','限制':'匹配仅证明当前片段与历史修改内容一致，不证明全记录其余片段或控制符未变化、整句语义已判断、理由充分或实机通过。未匹配不意味着错误或未审；不含其他结构、未明确slot报告或子目录。源报告可能未被Git跟踪，事件内容及哈希在本清单保存但不等于完整报告归档。','统计':dict(counts),'事件':events}
    print(json.dumps(output,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__': main()
