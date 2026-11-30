#!/usr/bin/env python3
"""Merge existing evidence references into a per-position inventory, not a review verdict."""
import collections, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE='reports/文本审查总基线r327.json'
FILES={'replacement_candidates':'reports/历史文本修正候选与r327记录比对.json','current_records':'reports/共享及场景当前字节判断证据映射.json','shared_review':'reports/共享主线1663项历史判断与r327对照.json','seven':'reports/文本历史差异七项补充线索.json','additional':'reports/文本语义逐项历史证据扩展映射.json','individual':'reports/文本审查基线逐项证据映射第一批.json','shared':'reports/文本审查基线主线共享证据映射.json','three':'reports/文本基线三项旧报告变化修正证据.json','exceptions':'reports/文本基线主线共享例外46项修正追溯.json','battle':'reports/战斗历史修改片段与r327映射.json','items':'reports/道具技能历史修改片段与r327映射.json','item_scope':'reports/道具技能名册历史范围索引r327核对.json'}
def raw(path):return (ROOT/path).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    base_data=raw(BASE);base=json.loads(base_data);baseline_sha=sha(base_data)
    loc={};order=[]
    for group in base['消息组']:
        for pos in group['位置']:
            key=(pos['资源'],pos['编号']);assert key not in loc
            loc[key]={'资源':key[0],'编号':key[1],'类别':group['类别'],'原版记录SHA256':group['原版记录SHA256'],'构建记录SHA256':group['构建记录SHA256'],'无日文候选片段':not bool(group['日文候选片段']),'证据':{}}
            order.append(key)
    data={name:json.loads(raw(path)) for name,path in FILES.items()}
    for name in ('replacement_candidates','current_records','shared_review','additional','individual','shared','exceptions','battle','items','item_scope'):assert data[name]['基线SHA256']==baseline_sha
    def add(key,kind,index):
        if key not in loc: raise ValueError(('unknown location',key,kind,index))
        loc[key]['证据'].setdefault(kind,[]).append(index)
    for name in ('current_records','additional','individual','shared'):
        for i,row in enumerate(data[name]['项目']):
            key=(row['资源'],row['编号']);g=loc[key]
            assert row['原版记录SHA256']==g['原版记录SHA256'] and row['构建记录SHA256']==g['构建记录SHA256']
            add(key,name,i)
    for i,row in enumerate(data['three']['项目']):
        key=(row['资源'],row['编号']);assert sha(bytes.fromhex(row['修改后及r327字节']))==loc[key]['构建记录SHA256'];add(key,'three',i)
    for i,row in enumerate(data['exceptions']['项目']):
        key=(row['资源'],row['编号']);assert row['原版SHA256']==loc[key]['原版记录SHA256'] and row['r327构建SHA256']==loc[key]['构建记录SHA256'];add(key,'exceptions',i)
    for name,slot in [('battle',4767),('items',4787)]:
        for i,row in enumerate(data[name]['事件']):
            if row['状态']!='原文及译文片段与r327一致':continue
            key=(slot,row['历史事件']['id']);g=loc[key]
            assert row['原版记录SHA256']==g['原版记录SHA256'] and row['构建记录SHA256']==g['构建记录SHA256'];add(key,name,i)
    for i,row in enumerate(data['replacement_candidates']['项目']):
        if row['状态']!='候选构建及原版完整字节一致':continue
        key=(row['资源'],row['编号']);g=loc[key]
        assert row['原版记录SHA256']==g['原版记录SHA256'] and row['构建记录SHA256']==g['构建记录SHA256'];add(key,'replacement_candidates',i)
    for i,row in enumerate(data['shared_review']['项目']):
        key=(row['资源'],row['编号']);g=loc[key]
        assert row['原版记录SHA256']==g['原版记录SHA256'] and row['构建记录SHA256']==g['构建记录SHA256']
        if row['列出片段均一致']:add(key,'shared_review_spans',i)
        if row['完整双字节一致']:add(key,'shared_review_full',i)
    for i,row in enumerate(data['seven']['项目']):
        if not any(e['线索类型']=='完整原版和当前构建字节匹配' for e in row['线索']):continue
        key=(row['资源'],row['编号']);g=loc[key]
        assert sha(bytes.fromhex(row['r327原版字节']))==g['原版记录SHA256'] and sha(bytes.fromhex(row['r327构建字节']))==g['构建记录SHA256'];add(key,'seven',i)
    for i,row in enumerate(data['item_scope']['项目']):
        key=(4787,row['编号']);g=loc[key]
        assert row['原版记录SHA256']==g['原版记录SHA256'] and row['构建记录SHA256']==g['构建记录SHA256'];add(key,'item_scope',i)
    counts=collections.defaultdict(collections.Counter)
    for key in sorted(order):
        row=loc[key];e=row['证据'];c=counts[row['类别']];c['记录']+=1
        full=any(k in e for k in ('replacement_candidates','current_records','additional','individual','shared','three','exceptions','seven','shared_review_full'));fragment=any(k in e for k in ('battle','items','shared_review_spans'));scope='item_scope' in e
        if full:c['有当前完整字节定位的判断或修正证据']+=1
        if fragment:c['有当前一致的历史报告片段']+=1
        if scope:c['有历史范围索引']+=1
        if not(full or fragment or scope):c['尚未映射上述证据']+=1
        if row['无日文候选片段']:c['无日文候选片段']+=1
    output={'基线SHA256':baseline_sha,'证据文件SHA256':{k:{'路径':v,'SHA256':sha(raw(v))} for k,v in FILES.items()},'范围':'r327独立消息表51,950个资源位置；不包含字幕与图片。','索引说明':'证据值为对应文件项目或事件数组的零起始序号；同一位置可有多种证据；shared_review_spans和shared_review_full指向shared_review文件。','限制':'完整字节匹配的证据可能仅涉及控制符或局部问题，不代表整句语义通过；片段匹配不能证明整条记录一致；历史修正候选双字节匹配只证明候选与当前相同，不证明采纳因果或判断正确；历史范围不等于逐条审过。尚未映射不等于未审。原报告部分未纳入Git；证据回填不完整。无候选片段不等于占位。','统计':{k:dict(v) for k,v in sorted(counts.items())},'位置':[loc[k] for k in sorted(order)]}
    print(json.dumps(output,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
