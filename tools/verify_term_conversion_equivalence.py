#!/usr/bin/env python3
"""Compare current expanded structured text with the pinned pre-token version."""
import hashlib,json,subprocess
from pathlib import Path
import term_tokens,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
BASELINE='218ae41140f4c47993712bbe8569814aecc6debd'
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 registry=term_tokens.load_registry();rows=[]
 for path in tokenize_terminology.paths():
  rel=str(path.relative_to(ROOT));old=subprocess.check_output(['git','show',f'{BASELINE}:{rel}'],cwd=ROOT);new=path.read_bytes();before=json.loads(old);tagged=json.loads(new);expanded=term_tokens.expand_entries(tagged,registry)
  rows.append({'path':rel,'baseline_sha256':sha(old),'tagged_sha256':sha(new),'rows':len(tagged),'expanded_equals_baseline':expanded==before,'tagged_rows':sum(isinstance(e,dict) and '{{term:' in str(e.get('translation','')) for e in tagged)})
 failures=[r['path'] for r in rows if not r['expanded_equals_baseline']]
 result={'baseline_commit':BASELINE,'atlas_sha256':sha(term_tokens.ATLAS.read_bytes()),'internal_sha256':sha(term_tokens.INTERNAL.read_bytes()),'method':'从Git读取转换前每一份结构化消息及登记字幕；将当前输入按术语库展开后比较完整JSON数据。','limitations':'仅证明当前术语库下数据等价，不保证后续更改译名的语义或画面；图片内容和未登记文本不在此检查中。','count':{'files':len(rows),'rows':sum(r['rows'] for r in rows),'tagged_rows':sum(r['tagged_rows'] for r in rows),'mismatched_files':len(failures)},'files':rows}
 (ROOT/'reports/术语标记展开与转换前输入等价验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(result['count'])
 if failures:raise SystemExit('expanded inputs differ: '+', '.join(failures))
if __name__=='__main__':main()
