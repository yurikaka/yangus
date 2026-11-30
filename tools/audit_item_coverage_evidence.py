#!/usr/bin/env python3
"""Check the provenance and exact coverage claims of the 4787 historical index."""
import collections, hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def main():
    index_path=ROOT/'reports/4787逐条复核覆盖.json'; base_path=ROOT/'reports/文本审查总基线r327.json'
    idx=read(index_path); base=read(base_path)
    originals=ROOT/'build/confirmed-r327/4787.bin'; assert sha(originals)==idx['source_sha256']
    locations={p['编号']:g for g in base['消息组'] for p in g['位置'] if p['资源']==4787}
    assert len(locations)==3461
    build_hashes=collections.defaultdict(list)
    for path in sorted((ROOT/'build').glob('*/4787-translated.bin')):build_hashes[sha(path)].append(str(path.relative_to(ROOT)))
    report_names=sorted({n for refs in idx['records'].values() for n in refs}); sources={}; report_info={}; declared={}
    for name in report_names:
        p=ROOT/'reports'/name; d=read(p); assert d.get('slot')==4787
        names=set(d.get('checked_ids',[])); ranges=[]
        for value in d.get('reviewed',[]):
            match=re.fullmatch(r'([0-9a-f]{2}):(\d{4})[–-](\d{4})',value)
            if not match:raise ValueError((name,value))
            group,lo,hi=match.groups(); ranges.append(value)
            names.update(f'{group}:{n:04d}' for n in range(int(lo),int(hi)+1))
        sources[name]=sha(p); declared[name]=names
        old_hash=d.get('original_sha256',d.get('source_sha256')); built_hash=d.get('rebuilt_sha256')
        report_info[name]={'报告SHA256':sources[name], '明确编号数量':len(d.get('checked_ids',[])), '范围':ranges,'原版整表哈希':old_hash,'原版哈希与r327一致':old_hash==sha(originals) if old_hash else None,'旧译文整表哈希':built_hash,'本地哈希匹配构建':build_hashes.get(built_hash,[]) if built_hash else [],'判断':d.get('judgment'),'说明':d.get('notes')}
    rows=[];count=collections.Counter(); problems=[]
    for ident,g in sorted(locations.items()):
        refs=idx['records'].get(ident,[]); matches=[]
        for name in refs:
            d=read(ROOT/'reports'/name)
            if ident not in declared[name]:problems.append({'编号':ident,'报告':name,'原因':'索引引用但报告未明确列出或覆盖'})
            kind='明确编号' if ident in d.get('checked_ids',[]) else '范围' if ident in declared[name] else '无法验证引用'
            matches.append({'报告':name,'声明方式':kind})
        if not refs:count['索引未列出']+=1
        if any(x['声明方式']=='明确编号' for x in matches):count['有明确编号范围证据']+=1
        if any(x['声明方式']=='范围' for x in matches):count['有区间范围证据']+=1
        if not g['日文候选片段']:count['无日文候选片段']+=1
        rows.append({'编号':ident,'原版记录SHA256':g['原版记录SHA256'],'构建记录SHA256':g['构建记录SHA256'],'日文候选片段':g['日文候选片段'],'中文候选片段':g['中文候选片段'],'历史范围引用':matches})
    extra=sorted(set(idx['records'])-set(locations));count['基线位置']=len(locations);count['索引额外编号']=len(extra);count['引用不符事件']=len(problems)
    out={'基线SHA256':sha(base_path),'范围索引SHA256':sha(index_path),'原版表SHA256':sha(originals),'方法':'逐项展开历史报告明确编号及区间，核对既有索引；对原版和旧译文整表哈希查找本地4787-translated.bin，不以范围替代逐条判断。','限制':'明确编号也可能仅证明列入核查范围，报告通常无逐条判断。旧译文整表哈希无法匹配不等于内容不同；没有查找其他命名、归档内资源或重建历史版本。无候选文本不等于不可用或应排除。原报告未必被Git跟踪，此清单并非完整归档。','统计':dict(count),'报告':report_info,'索引多余编号':extra,'引用不符':problems,'项目':rows}
    print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
