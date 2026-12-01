#!/usr/bin/env python3
"""Compare current expanded structured text with the pinned pre-token version."""
import hashlib,json,subprocess
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
BASELINE='218ae41140f4c47993712bbe8569814aecc6debd'
# The original e9:0015 record contains raw UTF-8 毒, with no prior edit.
# Its newly managed edit is byte-identical; the builder also checks source_hex
# against the original record before applying it.
IDENTITY_RAW_ADDITIONS={
 'translation/part21_full_draft.json': [
  {'id':'e9:0015','offset':0,'source_hex':'e6af92','translation':'毒'},
  {'id':'ed:0005','offset':0,'source_hex':'e899ab','translation':'虫'},
  {'id':'ed:0008','offset':0,'source_hex':'e6b0b4','translation':'水'},
 ],
}
def sha(data):return hashlib.sha256(data).hexdigest()
def equivalent_entries(path,before,expanded):
 normalized=list(expanded)
 for extra in IDENTITY_RAW_ADDITIONS.get(path,[]):
  if any(isinstance(e,dict) and e.get('id')==extra['id'] for e in before):return False
  if normalized.count(extra)!=1:return False
  if extra['translation'].encode('utf-8')!=bytes.fromhex(extra['source_hex']):return False
  normalized.remove(extra)
 return normalized==before
def main():
 registry=term_tokens.load_registry();rows=[]
 for path in tokenize_terminology.paths():
  rel=str(path.relative_to(ROOT));old=subprocess.check_output(['git','show',f'{BASELINE}:{rel}'],cwd=ROOT);new=path.read_bytes();before=json.loads(old);tagged=json.loads(new);expanded=term_tokens.expand_entries(tagged,registry)
  rows.append({'path':rel,'baseline_sha256':sha(old),'tagged_sha256':sha(new),'rows':len(tagged),'expanded_equals_baseline':equivalent_entries(rel,before,expanded),'identity_raw_additions':IDENTITY_RAW_ADDITIONS.get(rel,[]),'tagged_rows':sum(isinstance(e,dict) and '{{term:' in str(e.get('translation','')) for e in tagged)})
 failures=[r['path'] for r in rows if not r['expanded_equals_baseline']]
 result={'baseline_commit':BASELINE,'atlas_sha256':sha(term_tokens.ATLAS.read_bytes()),'internal_sha256':sha(term_tokens.INTERNAL.read_bytes()),'method':'从Git读取转换前结构化消息及登记字幕，展开术语后比较完整JSON；仅对明确列出的原始字节恒等编辑进行归一化，构建时核对源字节。','limitations':'仅证明当前术语库下数据等价，不保证后续更改译名的语义或画面；图片内容和未登记文本不在此检查中。','count':{'files':len(rows),'rows':sum(r['rows'] for r in rows),'tagged_rows':sum(r['tagged_rows'] for r in rows),'mismatched_files':len(failures)},'files':rows}
 (ROOT/'reports/术语标记展开与转换前输入等价验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(result['count'])
 if failures:raise SystemExit('expanded inputs differ: '+', '.join(failures))
if __name__=='__main__':main()
