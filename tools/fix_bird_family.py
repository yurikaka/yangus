#!/usr/bin/env python3
"""Fix the independently identified bird-family label in both copies."""
import json
from pathlib import Path
import fpk,v3a,message_table,rebuild_message_table,replace_slot_part,check_translation,pack_v3a,replace_fpk_entries
R=Path(__file__).resolve().parent.parent;O=R/'build/han-simplified-v2';O.mkdir(exist_ok=False)
edit={'id':'ed:0003','offset':0,'source_hex':'鳥'.encode().hex(),'translation':'鸟'}
p=R/'translation/part21_full_draft.json';data=json.loads(p.read_text(encoding='utf-8'))
if any(e['id']==edit['id'] for e in data):raise ValueError('already present')
data.append(edit);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
archive=R/'build/han-simplified-v1/IMAGE-fixed.BIN'
with archive.open('rb') as f:
 inv=fpk.read_index(f);records={}
 for n in (154,4787):
  e=inv['entries'][n];f.seek(e['offset']);records[n]=v3a.decompress(f.read(e['stored_size']))
a,b=message_table.locate(records[154],21);part=records[154][a:b]
if [(r['id'],r['raw_hex']) for r in message_table.parse(part)['messages']]!=[(r['id'],r['raw_hex']) for r in message_table.parse(records[4787])['messages']]:raise ValueError('copies differ')
fixed=rebuild_message_table.rebuild(part,[edit]);standalone=rebuild_message_table.rebuild(records[4787],[edit]);check_translation.check(part,fixed,[edit]);check_translation.check(records[4787],standalone,[edit])
if [(r['id'],r['raw_hex']) for r in message_table.parse(fixed)['messages']]!=[(r['id'],r['raw_hex']) for r in message_table.parse(standalone)['messages']]:raise ValueError('new copies differ')
changed={154:replace_slot_part.replace(records[154],21,fixed),4787:standalone};rep={}
for n,raw in changed.items():
 packed,_=pack_v3a.pack(raw,R/'build/lha-repro/lha-8192',R/'build/lha-repro/lha-tracer');(O/f'{n}.bin').write_bytes(raw);(O/f'{n}.v3a').write_bytes(packed);rep[n]=(packed,raw)
result=replace_fpk_entries.replace_many(archive,rep,O/'IMAGE-fixed.BIN');(O/'archive-check.json').write_text(json.dumps(result,indent=2)+'\n');print('fixed bird family; archive verification:',result,flush=True)
