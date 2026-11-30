#!/usr/bin/env python3
"""Inventory historically suggested changes that still match r327 source spans."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PATHS={'review':'reports/共享主线1663项历史判断与r327对照.json','index':'reports/文本基线r327逐位置证据总索引.json'}
def read(p):return json.loads((ROOT/p).read_bytes())
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
 review=read(PATHS['review']);index=read(PATHS['index']);assert review['基线SHA256']==index['基线SHA256']
 positions={(x['资源'],x['编号']):x for x in index['位置']};documents={k:read(v['路径']) for k,v in index['证据文件SHA256'].items()}
 for k,v in index['证据文件SHA256'].items():assert sha(v['路径'])==v['SHA256']
 tasks={'83:0096':['M04','M08'],'83:0903':['S09','M08'],'83:0974':['S09','M08'],'83:1353':['S11','M08'],'83:1755':['S11','M08'],'83:1924':['S09','M08']}
 rows=[];counts=collections.Counter()
 for e in review['项目']:
  if not e['列出片段均一致'] or e['历史判断'] not in ('建议修正','建议润色','建议统一用语'):continue
  pos=positions[(4742,e['编号'])];later=[]
  for kind in ('individual','shared','additional','current_records'):
   for n in pos['证据'].get(kind,[]):
    r=documents[kind]['项目'][n]
    for item in r['证据']:later.append({'映射':kind,'序号':n,'报告':item.get('报告'),'判断':item.get('判断'),'理由':item.get('理由')})
  for kind in ('three','exceptions','seven','replacement_candidates'):
   for n in pos['证据'].get(kind,[]):later.append({'映射':kind,'序号':n,'说明':'完整记录修正或关联线索，需读原报告'})
  if later:counts['具备其他完整记录证据']+=1
  else:counts['暂无其他完整记录证据']+=1
  counts['建议数']+=1
  rows.append({'资源':4742,'编号':e['编号'],'历史建议':e['历史判断'],'历史理由':e['理由'],'原版记录SHA256':e['原版记录SHA256'],'r327记录SHA256':e['构建记录SHA256'],'报告所列片段完全一致':True,'历史完整字节也一致':e['完整双字节一致'],'其他完整记录证据':later,'控制符历史审查':e['控制符审查'],'现有专项':tasks.get(e['编号'],[]),'下一步':'核对相关报告是否已对本建议给出结论及当前字节；未覆盖的问题按原文、上下文、术语与控制符判断，必要时待实机。'})
 assert len(rows)==24
 out={'来源':{k:{'路径':v,'SHA256':sha(v)} for k,v in PATHS.items()},'统计':dict(counts),'范围':'历史建议修正、润色、统一用语且报告列出的输入片段与r327一致的24个4742位置。','限制':'本表只定位已有证据，其他报告不保证时间上晚于历史意见；片段一致不等于整记录一致，历史建议不自动视为错误或待修改。共享资源是否复用仍需验证。','项目':rows}
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
