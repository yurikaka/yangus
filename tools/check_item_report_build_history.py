#!/usr/bin/env python3
"""Rebuild each committed item-input snapshot and compare historical report hashes."""
import hashlib, json, subprocess
from pathlib import Path
import rebuild_message_table
ROOT=Path(__file__).resolve().parent.parent
DRAFT='translation/part21_full_draft.json'
def digest(data): return hashlib.sha256(data).hexdigest()
def main():
    original=(ROOT/'build/confirmed-r327/4787.bin').read_bytes()
    reports={};names=['箭石食物药草与重要道具名称复核.json','印记名称与说明对应复核.json','能力名称陷阱与符号记录复核.json']
    for name in names:
        p=ROOT/'reports'/name; raw=p.read_bytes();d=json.loads(raw); expected=d.get('original_sha256',d.get('source_sha256'));assert digest(original)==expected
        reports[name]={'报告SHA256':digest(raw),'旧构建SHA256':d['rebuilt_sha256']}
    commits=subprocess.check_output(['git','log','--format=%H%x09%s','--',DRAFT],cwd=ROOT,text=True).splitlines();versions=[]
    for line in commits:
        commit,subject=line.split('\t',1);raw=subprocess.check_output(['git','show',f'{commit}:{DRAFT}'],cwd=ROOT)
        result=rebuild_message_table.rebuild(original,json.loads(raw));h=digest(result)
        versions.append({'commit':commit,'说明':subject,'输入SHA256':digest(raw),'重建整表SHA256':h,'匹配报告':[n for n,r in reports.items() if r['旧构建SHA256']==h]})
    out={'原版整表SHA256':digest(original),'报告':reports,'版本':versions,'统计':{'已提交输入版本':len(versions),'匹配报告哈希的版本':sum(bool(v['匹配报告']) for v in versions)},'限制':'只重建该输入文件在当前分支Git历史中的提交快照；不包括未提交历史、不同输入路径或其他构建方法。未命中不能证明历史报告不真实。'}
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
