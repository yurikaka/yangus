#!/usr/bin/env python3
"""Match historically proposed replacement bytes to actual r327 records."""
import collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'reports/文本审查总基线r327.json';MANIFEST=ROOT/'translation/shared_scenes/manifest_with_prison.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 b=BASE.read_bytes();base=json.loads(b);loc={(p['资源'],p['编号']):g for g in base['消息组'] for p in g['位置']};manifest=json.loads(MANIFEST.read_bytes())
 inputs={f'translation/shared_scenes/{e["edits"]}':e['slots'] for e in manifest}
 inputs.update({'translation/opening_events_draft.json':[4748],'translation/menu_settings_draft.json':[4788],'translation/battle_messages_draft.json':[4767],'translation/part21_full_draft.json':[4787]})
 rows=[];sources={};counts=collections.Counter()
 for p in sorted((ROOT/'reports').glob('*.json')):
  try:raw=p.read_bytes();doc=json.loads(raw)
  except (ValueError,UnicodeDecodeError):continue
  if not isinstance(doc,dict) or not isinstance(doc.get('records'),list):continue
  for n,e in enumerate(doc['records']):
   if not isinstance(e,dict) or not isinstance(e.get('verified_candidate_raw_hex'),str) or not isinstance(e.get('id'),str):continue
   try:built_hash=sha(bytes.fromhex(e['verified_candidate_raw_hex']));jp_hash=sha(bytes.fromhex(e['original_raw_hex'])) if isinstance(e.get('original_raw_hex'),str) else None
   except ValueError:continue
   slots=e.get('slots') or ([e['slot']] if isinstance(e.get('slot'),int) else inputs.get(e.get('input'),[]))
   if not isinstance(slots,list) or not all(isinstance(s,int) for s in slots):continue
   name=str(p.relative_to(ROOT));sources[name]=sha(raw)
   for slot in slots:
    g=loc.get((slot,e['id']))
    if not g:counts['基线无位置']+=1;continue
    cm=built_hash==g['构建记录SHA256'];jm=jp_hash==g['原版记录SHA256'] if jp_hash else None
    status='候选构建及原版完整字节一致' if cm and jm else '仅候选构建完整字节一致' if cm and jm is None else '候选构建一致但原版不同' if cm else '候选构建与r327不同'
    counts[status]+=1
    rows.append({'资源':slot,'编号':e['id'],'报告':name,'报告序号':n,'历史判断':e.get('decision'),'历史理由':e.get('reason',e.get('basis')),'替换文本':e.get('replacement_text'),'原版记录SHA256':g['原版记录SHA256'],'构建记录SHA256':g['构建记录SHA256'],'候选记录SHA256':built_hash,'报告原版记录SHA256':jp_hash,'状态':status})
 counts['涉及不同位置_双字节一致']=len({(e['资源'],e['编号']) for e in rows if e['状态']=='候选构建及原版完整字节一致'})
 out={'基线SHA256':sha(b),'manifest_SHA256':sha(MANIFEST.read_bytes()),'来源报告SHA256':sources,'方法':'按报告显式slots、slot或r327构建清单输入路径确定位置，比较历史建议候选完整字节与r327；仅报告含完整原版字节时可核验双哈希。','限制':'候选字节匹配不证明修正一定由该报告实施，也不证明语义及运行画面正确；当前不同不代表建议未被处理。缺少原版字节仅归为构建匹配，不能升级为双哈希；同文其他上下文不自动传播。','统计':dict(counts),'项目':rows}
 print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':main()
