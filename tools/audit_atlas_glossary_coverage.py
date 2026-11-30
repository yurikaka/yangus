#!/usr/bin/env python3
"""Audit which locally extracted atlas names have an accepted glossary entry."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
FILES={'DQM4':'reports/DQM4怪物日中图鉴.json','DQM3':'reports/DQM3编号日中对照.json','DQTACT':'reports/dqtact图鉴名称提取.json'}
GLOSS='translation/glossary_monster_atlas.json'; INTERNAL='translation/glossary_internal.json'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_bytes())
def main():
 accepted=read(GLOSS)['entries'];lookup={e['source']:e for e in accepted};assert len(lookup)==len(accepted)
 rows=[];stats={}
 for name,path in FILES.items():
  entries=read(path)['entries'];unique=collections.defaultdict(set);refs=collections.defaultdict(list);missing=0
  for e in entries:
   ja=e.get('ja');zh=e.get('zh');valid=bool(ja and zh and (name!='DQM4' or e.get('has_chinese') is True))
   if valid:
    unique[ja].add(zh);refs[ja].append({k:e[k] for k in ('zh','url','number','meta','english') if k in e})
   else:missing+=1
  s=collections.Counter();s['提取行数']=len(entries);s['无可用日中对应行']=missing;s['有日中对应的不同日文名']=len(unique)
  for ja,zh in sorted(unique.items()):
   chosen=lookup.get(ja);same=bool(chosen and chosen['translation'] in zh)
   label='已收录且译名相同' if same else '已收录但译名不同' if chosen else '未收录至怪物定稿库'
   s[label]+=1
   rows.append({'来源':name,'日文':ja,'来源中文候选':sorted(zh),'来源记录':refs[ja],'当前定稿':chosen,'状态':label})
  stats[name]=dict(s)
 result={'怪物定稿库SHA256':sha(GLOSS),'内部库SHA256':sha(INTERNAL),'本地抽取文件':{k:{'path':v,'SHA256':sha(v)} for k,v in FILES.items()},'定稿库来源分布':dict(collections.Counter(e['basis'] for e in accepted)),'统计':stats,'限制':'仅对照本地已有抽取结果，不能证明外部图鉴抓取完整、DQM3编号关联均正确或条目适用于本作。未收录不等于项目缺失或应采用；来源冲突须按用户优先级、日文身份及已确认译名判断。外部表与定稿库重复计数不可相加。','项目':rows}
 print(json.dumps(result,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
