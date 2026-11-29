#!/usr/bin/env python3
"""Fix identified Japanese forms in both copies of the item/name message table."""
import json,sys
from pathlib import Path
import fpk,v3a,message_table,rebuild_message_table,replace_slot_part,check_translation,pack_v3a,replace_fpk_entries
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'build/user14-graphics-v3';OUT=ROOT/'build/han-simplified-v1';OUT.mkdir(exist_ok=False)
pairs=[('7d:0040','鳥','鸟'),('7e:0040','鳥','鸟'),('80:0040','鳥','鸟'),('7d:0041','魚','鱼'),('7e:0041','魚','鱼'),('80:0041','魚','鱼'),('ed:0002','獣','兽')]
edits=[{'id':i,'offset':0,'source_hex':a.encode().hex(),'translation':b} for i,a,b in pairs]
(OUT/'edits.json').write_text(json.dumps(edits,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=ROOT/'translation/part21_full_draft.json';all_edits=json.loads(p.read_text(encoding='utf-8'))
for e in edits:
 if any(v['id']==e['id'] for v in all_edits):raise ValueError('existing translation id '+e['id'])
all_edits.extend(edits);p.write_text(json.dumps(all_edits,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
archive=BASE/'IMAGE-user14.BIN'
with archive.open('rb') as f:
 inv=fpk.read_index(f);raw={}
 for n in (154,4787):
  e=inv['entries'][n];f.seek(e['offset']);raw[n]=v3a.decompress(f.read(e['stored_size']))
a,b=message_table.locate(raw[154],21);emb=raw[154][a:b]
if [(x['id'],x['raw_hex']) for x in message_table.parse(emb)['messages']]!=[(x['id'],x['raw_hex']) for x in message_table.parse(raw[4787])['messages']]:raise ValueError('message copies mismatch')
new=rebuild_message_table.rebuild(emb,edits);other=rebuild_message_table.rebuild(raw[4787],edits)
check_translation.check(emb,new,edits);check_translation.check(raw[4787],other,edits)
if [(x['id'],x['raw_hex']) for x in message_table.parse(new)['messages']]!=[(x['id'],x['raw_hex']) for x in message_table.parse(other)['messages']]:raise ValueError('rebuilt copies mismatch')
new154=replace_slot_part.replace(raw[154],21,new);changed={154:new154,4787:other};rep={}
for n,data in changed.items():
 packed,blocks=pack_v3a.pack(data,ROOT/'build/lha-repro/lha-8192',ROOT/'build/lha-repro/lha-tracer')
 (OUT/f'{n}.bin').write_bytes(data);(OUT/f'{n}.v3a').write_bytes(packed);rep[n]=(packed,data)
result=replace_fpk_entries.replace_many(archive,rep,OUT/'IMAGE-fixed.BIN');(OUT/'archive-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'fixed_records':len(pairs),'source_characters':'鳥魚獣','target_characters':'鸟鱼兽','archive_check':result},ensure_ascii=False))
