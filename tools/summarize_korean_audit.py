#!/usr/bin/env python3
"""Generate review queues from the raw Korean-change record audit."""
import collections,json,re
from pathlib import Path
root=Path(__file__).resolve().parent.parent
p=root/'reports/korean_changed_records_v3.json';m=json.loads(p.read_text(encoding='utf-8'))
unchanged=[];same_span=[]
for e in m['changed_records']:
 if e['status']=='chinese_raw_unchanged':
  table,id=e['table'],e['id'];group=id.split(':')[0]
  if table in ('4788','154:22') and (group=='f4' or id in ('f0:0009','f0:0010')):kind='玩家输入字符表候选'
  elif all(not ch.isalnum() for t in e['japanese_spans'] for ch in t) and e['japanese_spans']:kind='标点或控制符候选'
  else:kind='待核查原文或控制数据'
  raw=bytes.fromhex(e['japanese_raw_hex'])
  try:utf8=raw.decode('utf-8')
  except UnicodeDecodeError:utf8=None
  unchanged.append({'table':table,'id':id,'category':kind,'japanese_spans':e['japanese_spans'],'japanese_utf8_if_decodable':utf8,'korean_spans':e['korean_spans'],'japanese_raw_hex':e['japanese_raw_hex'],'korean_raw_hex':e['korean_raw_hex']})
 else:
  for span in e['japanese_spans']:
   if len(span)>=2 and span in e['chinese_spans'] and any('\u3400'<=c<='\u9fff' for c in span):
    same_span.append({'table':e['table'],'id':e['id'],'span':span,'japanese_spans':e['japanese_spans'],'chinese_spans':e['chinese_spans']})
out={'archive_sha256':m['archive_sha256'],'counts':dict(collections.Counter(e['category'] for e in unchanged)),
     'unchanged_records':unchanged,'unchanged_han_spans_in_changed_records':same_span}
(root/'reports/korean_audit_review_queue_v3.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# 韩日差异与中文构建逐记录比对','',f"比对归档 SHA-256：`{m['archive_sha256']}`。",'',
'范围：独立槽 4742–4788 共 47 张消息表，以及槽 154 内第 20、21、22 段。使用记录编号对齐日版、韩版和当前中文构建。这里包含资源副本及重复记录；不对比文件或素材之外的未知文本。','',
f"共 {m['summary']['records']} 条记录，其中韩版与日版原始记录不同 {m['summary']['korean_changed']} 条；中文记录相对日版字节不同 {m['summary']['chinese_raw_changed']} 条、完全相同 {m['summary']['chinese_raw_unchanged']} 条。所有表均成功解析并对齐。",'',
'字节不同不代表该记录全部翻译或译文正确，字节相同也不必然是遗漏（中日同形词、标点、控制数据、玩家输入均可能合法）。韩版独立槽 4767、4787 与日版相同，其槽 154 内副本却有改动，应分开统计，不能误解为未扫描。','',
'对中文记录有改动但仍包含与日文完全相同的至少两个字符的含汉字文本片段，另列为候选；中文和日文共用汉字，候选不等于错误。UTF-16 候选片段外还可能有 UTF-8 字符及控制码，相关完整原始字节均保存在机器可读清单。','',
'按初步自动分类，中文原样候选：']
for k,v in out['counts'].items():lines.append(f'- {k}：{v} 条（含副本）。')
lines.extend(['',f"中文记录已变化但保留同形汉字片段：{len(same_span)} 个候选（含副本）。",'',
'需要优先人工核查的例子：槽 4780 的 83:0259、83:0263 含「特殊」「特性」「特技」等；槽 154 第 21 段的 09:0019「毒草」、ec 组场景名称等；这些有的可能是中日同形词，有的可能需要改变，不能仅靠字节判定。槽 4768–4786 的多个昼夜、季节等 UTF-8 数据也必须结合使用位置核查。','',
'玩家输入字符按用户要求保留，不能把整个相关记录未经审查直接当成遗漏或无条件豁免。', '',
'完整数据：`reports/korean_changed_records_v3.json`；较小的复核队列：`reports/korean_audit_review_queue_v3.json`。',
'范围限制：30 个视频字幕脚本另有 `reports/mov_subtitles_all.md` 字节核验；本次未对视频字幕逐句与韩文做语义对应，也未验证韩版修改过的图片文字、其他编码和未知资源。故本次记录扫描不是“所有文本无遗漏”的证明。'])
(root/'reports/korean_audit_summary_v3.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('categories',out['counts'],'same Han span candidates',len(same_span))
