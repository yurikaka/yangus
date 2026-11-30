"""Compare historical generator literals using the recorded pre-token source."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ROWS=json.loads((ROOT/'reports/术语标记首次转换记录.json').read_text(encoding='utf-8'))['entries']
BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ROWS}
CROSS=json.loads((ROOT/'reports/术语标记跨片段转换记录.json').read_text(encoding='utf-8'))['entries']
CROSS_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CROSS}
REPEATED=json.loads((ROOT/'reports/术语标记重复出现转换记录.json').read_text(encoding='utf-8'))['entries']
REPEATED_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in REPEATED}
REVIEWED=json.loads((ROOT/'reports/术语标记剩余案例逐项处理.json').read_text(encoding='utf-8'))['changes']
REVIEWED_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in REVIEWED}
SINGLE=json.loads((ROOT/'reports/术语标记单字源词转换记录.json').read_text(encoding='utf-8'))['entries']
SINGLE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in SINGLE}
MULTI=json.loads((ROOT/'reports/术语标记多次出现转换记录.json').read_text(encoding='utf-8'))['entries']
MULTI_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in MULTI}
CONTEXT=json.loads((ROOT/'reports/术语标记语境称谓逐项绑定.json').read_text(encoding='utf-8'))['changes']
CONTEXT_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in CONTEXT}
ALIASES=json.loads((ROOT/'reports/术语标记原文异体写法绑定.json').read_text(encoding='utf-8'))['changes']
ALIASES_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ALIASES}
EXTRA=json.loads((ROOT/'reports/术语标记上下文专名补充绑定.json').read_text(encoding='utf-8'))['changes']
EXTRA_BEFORE={}
for e in EXTRA:EXTRA_BEFORE.setdefault((e['path'],e['entry']),[]).append((e['before'],e['after']))
LITERAL=json.loads((ROOT/'reports/术语标记同形候选逐项绑定.json').read_text(encoding='utf-8'))['changes']
LITERAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in LITERAL}
EXTERNAL=json.loads((ROOT/'reports/已有外部术语补充绑定记录.json').read_text(encoding='utf-8'))['entries']
EXTERNAL_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in EXTERNAL}
PENDING=json.loads((ROOT/'reports/外部术语剩余候选逐项绑定.json').read_text(encoding='utf-8'))['changes']
PENDING_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in PENDING}
ANTIDOTE=json.loads((ROOT/'reports/解毒草原文异体绑定记录.json').read_text(encoding='utf-8'))['entries']
ANTIDOTE_BEFORE={(e['path'],e['entry']):(e['before'],e['after']) for e in ANTIDOTE}
def historic(path,index,row):
 key=(str(Path(path).resolve().relative_to(ROOT)),index)
 value=row['translation']
 if key in ANTIDOTE_BEFORE:
  before,after=ANTIDOTE_BEFORE[key]
  if value==after:value=before
 if key in PENDING_BEFORE:
  before,after=PENDING_BEFORE[key]
  if value==after:value=before
 if key in EXTERNAL_BEFORE:
  before,after=EXTERNAL_BEFORE[key]
  if value==after:value=before
 if key in LITERAL_BEFORE:
  before,after=LITERAL_BEFORE[key]
  if value==after:value=before
 for before,after in reversed(EXTRA_BEFORE.get(key,[])):
  if value==after:value=before
 if key in ALIASES_BEFORE:
  before,after=ALIASES_BEFORE[key]
  if value==after:value=before
 if key in CONTEXT_BEFORE:
  before,after=CONTEXT_BEFORE[key]
  if value==after:value=before
 if key in MULTI_BEFORE:
  before,after=MULTI_BEFORE[key]
  if value==after:value=before
 if key in SINGLE_BEFORE:
  before,after=SINGLE_BEFORE[key]
  if value==after:value=before
 if key in REVIEWED_BEFORE:
  before,after=REVIEWED_BEFORE[key]
  if value==after:value=before
 if key in REPEATED_BEFORE:
  before,after=REPEATED_BEFORE[key]
  if value==after:value=before
 if key in CROSS_BEFORE:
  before,after=CROSS_BEFORE[key]
  if value==after:value=before
 if key in BEFORE:
  before,after=BEFORE[key]
  if value==after:value=before
 return value
