#!/usr/bin/env python3
"""Fix the two Gerda choice labels in all 19 duplicated scenario tables."""
import collections,json
from pathlib import Path
import fpk,v3a,message_table,rebuild_message_table,check_translation,pack_v3a,replace_fpk_entries
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'build/bird-quiz-fixed-v1';OUT.mkdir(exist_ok=False)
report=json.loads((ROOT/'reports/korean_changed_cn_changed_script_audit.json').read_text(encoding='utf-8'))
by_slot=collections.defaultdict(list)
for e in report['records']:
 if any(h['char']=='鳥' for h in e['hits']):by_slot[int(e['table'])].append(e['id'])
if sorted(by_slot)!=list(range(4768,4787)) or any(len(v)!=2 for v in by_slot.values()):raise ValueError('unexpected candidate inventory')
archive=ROOT/'build/han-simplified-v2/IMAGE-fixed.BIN';rep={};updates={};checked=[]
with archive.open('rb') as fh:
 inv=fpk.read_index(fh)
 for slot,ids in sorted(by_slot.items()):
  x=inv['entries'][slot];fh.seek(x['offset']);current=v3a.decompress(fh.read(x['stored_size']))
  original=(Path('/tmp/yangus-scan/jp')/f'{slot}.bin').read_bytes()
  origrecords={r['id']:r for r in message_table.parse(original)['messages']};currentrecords={r['id']:r for r in message_table.parse(current)['messages']}
  srcpath=ROOT/f'translation/shared_scenes/slot-{slot}.json';existing=json.loads(srcpath.read_text(encoding='utf-8'));source_edits=[];current_edits=[]
  for ident in ids:
   row=currentrecords[ident];raw=bytes.fromhex(row['raw_hex']);sr=bytes.fromhex(origrecords[ident]['raw_hex']);old='鳥'.encode();off=raw.find(old);origoff=sr.find(old)
   if raw.count(old)!=1 or sr.count(old)!=1 or off<0 or origoff<0:raise ValueError((slot,ident,'not exactly one'))
   expected='海豚'
   if [s['text'] for s in row['candidate_text']]!=[expected]:raise ValueError((slot,ident,'unexpected other option'))
   current_edits.append({'id':ident,'offset':off,'source_hex':old.hex(),'translation':'鸟'})
   source_edits.append({'id':ident,'offset':origoff,'source_hex':old.hex(),'translation':'鸟'})
  new=rebuild_message_table.rebuild(current,current_edits);check_translation.check(current,new,current_edits)
  for e in source_edits:
   if any(v.get('id')==e['id'] and v.get('offset')==e['offset'] for v in existing):raise ValueError('source edit already exists')
  new_source=existing+source_edits
  reproduced=rebuild_message_table.rebuild(original,new_source);check_translation.check(original,reproduced,new_source)
  if [(r['id'],r['raw_hex']) for r in message_table.parse(new)['messages']]!=[(r['id'],r['raw_hex']) for r in message_table.parse(reproduced)['messages']]:raise ValueError('rebuild mismatch '+str(slot))
  packed,blocks=pack_v3a.pack(new,ROOT/'build/lha-repro/lha-8192',ROOT/'build/lha-repro/lha-tracer')
  (OUT/f'{slot}.bin').write_bytes(new);(OUT/f'{slot}.v3a').write_bytes(packed);rep[slot]=(packed,new);updates[srcpath]=new_source
  checked.extend({'slot':slot,**e} for e in current_edits)
res=replace_fpk_entries.replace_many(archive,rep,OUT/'IMAGE-fixed.BIN')
# Commit source edits only after the archive passes allocation and round-trip verification.
for path,edits in updates.items():path.write_text(json.dumps(edits,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'verification.json').write_text(json.dumps({'records':checked,'archive':res},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'fixed_records':len(checked),'slots':len(by_slot),'archive':res},ensure_ascii=False),flush=True)
