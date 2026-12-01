#!/usr/bin/env python3
"""Verify representative glossary-only changes propagate through message inputs."""
import collections,copy,hashlib,json
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
SAMPLES={'モリー':('莫力','莫尔测试'),'ヤンガス':('杨格斯','扬斯测试'),'ゲルダ':('歌尔达','歌达测试'),'カンダタ':('犍陀多','坎达测试')}
def main():
 original=term_tokens.load_registry();modified=copy.deepcopy(original);stats={k:collections.Counter() for k in SAMPLES};hashes={};dotted=collections.Counter()
 for key,(old,new) in SAMPLES.items():
  if term_tokens.expand(modified['atlas'][key][0],original)!=old:raise ValueError(f'baseline term changed: {key}')
  modified['atlas'][key]=[new]
 for path in tokenize_terminology.paths():
  raw=path.read_bytes();hashes[str(path.relative_to(ROOT))]=hashlib.sha256(raw).hexdigest()
  for e in json.loads(raw):
   if not isinstance(e,dict) or not isinstance(e.get('translation'),str):continue
   before=term_tokens.expand(e['translation'],original);after=term_tokens.expand(e['translation'],modified)
   if '{{term:atlas:ヤンガス@dots}}' in e['translation']:
    dotted['引用条数']+=1
    expected_before='·'.join(SAMPLES['ヤンガス'][0]);expected_after='·'.join(SAMPLES['ヤンガス'][1])
    if expected_before not in before or expected_after not in after or expected_before in after:
     raise ValueError('dotted name did not follow glossary update')
   for key,(old,new) in SAMPLES.items():
    if old in before:
     stats[key]['修改前出现条数']+=1
     if new in after:stats[key]['替代译名出现条数']+=1
     if old in after:stats[key]['旧名仍出现条数']+=1
 if any(v['修改前出现条数']==0 or v['旧名仍出现条数'] or v['替代译名出现条数']!=v['修改前出现条数'] for v in stats.values()):raise ValueError('some representative terms did not propagate')
 if dotted['引用条数']==0:raise ValueError('dotted name example not covered')
 result={'method':'只在内存复制术语库并替换四个人名译名，不修改结构化输入或磁盘术语库；展开全部登记消息及字幕，统计原名出现条数、新名出现及旧名残留。','limitations':'仅覆盖四个人名和当前登记的文本输入；逐字间隔仅检查明确的杨格斯标记，不覆盖其他排版、其他术语、文本语义、换行、字幕长度或画面，也不在此生成修改名称后的ISO。','输入SHA256':hashes,'samples':{k:{'原译':v[0],'测试译名':v[1],'修改前出现条数':stats[k]['修改前出现条数'],'替代译名出现条数':stats[k]['替代译名出现条数'],'旧名仍出现条数':stats[k]['旧名仍出现条数']} for k,v in SAMPLES.items()}}
 result['逐字间隔杨格斯']={'引用条数':dotted['引用条数'],'原显示':'·'.join(SAMPLES['ヤンガス'][0]),'修改后显示':'·'.join(SAMPLES['ヤンガス'][1])}
 (ROOT/'reports/术语库单独修改传播验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'samples':result['samples'],'逐字间隔杨格斯':result['逐字间隔杨格斯']},ensure_ascii=False))
if __name__=='__main__':main()
