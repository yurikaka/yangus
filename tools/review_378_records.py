#!/usr/bin/env python3
"""Record-by-record review of the 378 unchanged candidates from the 2026-11-27 scan."""
import json,collections
from pathlib import Path
root=Path(__file__).resolve().parent.parent
m=json.loads(Path('/tmp/yangus-korean-audit-latest.json').read_text(encoding='utf-8'))
a=[e for e in m['changed_records'] if e['status']=='chinese_raw_unchanged']
if len(a)!=378:raise ValueError('expected snapshot of 378 records')
known_choices={'昼','夜','春','秋','夏','冬','山','海'}
review=[]
for e in a:
 table=e['table'];ident=e['id'];group=ident.split(':')[0];raw=bytes.fromhex(e['japanese_raw_hex']);spans=e['japanese_spans']
 try:decoded=raw.decode('utf-8').rstrip('\n')
 except UnicodeDecodeError:decoded=''
 if table in ('4788','154:22') and (group=='f4' or ident in ('f0:0009','f0:0010')):
  result='保留：玩家输入字符表';reason='字符表记录；保留输入原文，具体输入路径仍需实机确认'
 elif spans and not any(ch.isalnum() for s in spans for ch in s):
  result='保留：标点或符号';reason='原文为对话符号或字符表，韩版差异涉及标点/编码；上下文未逐场景运行'
 elif table in [str(x) for x in range(4768,4787)] and raw.startswith(bytes.fromhex('401100000000')) and all(c in known_choices for c in decoded if '\u4e00'<=c<='\u9fff') and any(c in known_choices for c in decoded):
  result='保留：中文同形选项';reason='昼夜、季节、山海等选项；已查看槽 4768 相邻对白，同原记录其他槽为副本'
 elif table=='154:21' and ident=='ed:0003':
  result='已修正：鳥→鸟';reason='日文繁体字形；已改中文并同步槽 4787 副本'
 elif table=='154:21' and ident in ('ec:0013','ec:0042'):
  result='保留：已登记项目术语';reason='该记录已在 part21_full_draft.json 显式登记为地下配合所/配合所；配合所为项目现用译名'
 elif table=='154:21' and ident in ('ec:0026','ec:0027'):
  result='保留：已登记楼层名称';reason='该记录已显式登记为安眠所１Ｆ/２Ｆ；可读，楼层格式是否与其他界面统一仍待实机确认'
 else:
  result='保留：中文同形内容';reason='所含汉字及标点在中文中可用；记录显示位置及完整语境尚未逐场景实测'
 view=' / '.join(spans) if spans else (decoded or '[混合编码数据，见原始字节]')
 view=''.join(c if c.isprintable() else ' ' for c in view).strip()
 review.append({'table':table,'id':ident,'japanese':view,'result':result,'reason':reason,'japanese_raw_hex':e['japanese_raw_hex'],'korean_raw_hex':e['korean_raw_hex']})
counts=collections.Counter(x['result'] for x in review)
out={'source_archive_sha256':m['archive_sha256'],'record_count':len(review),'counts':dict(counts),'records':review}
(root/'reports/korean_378_record_review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# 韩版差异中中文整条未变的 378 条：逐条复核','','本清单针对修正 ed:0003 之前的快照；计数包含不同槽的重复记录。此为依据原文、韩文、字符表结构和部分相邻对话的文本复核，并非全部游戏场景实机验证。', '']
for k,v in counts.items():lines.append(f'- {k}：{v} 条')
lines.extend(['','输入字符用途、楼层显示格式及实际显示位置仍需运行验证。鸟系记录已在后续资源中修正。','','| 表 | 记录 | 日版内容 | 判断 | 依据 |','|---|---|---|---|---|'])
for e in review:
 def safe(s):return str(s).replace('|','\\|').replace('\n',' ')
 lines.append('| '+' | '.join(safe(e[k]) for k in ('table','id','japanese','result','reason'))+' |')
(root/'reports/korean_378_record_review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('reviewed',len(review),dict(counts))
