#!/usr/bin/env python3
"""Extract structurally validated standalone message tables from FPK slots."""
import argparse,hashlib,json,os
from pathlib import Path
import fpk,message_table,v3a
EXPECTED='19b54d85caef2bbd8e78ec05b9263a280d0b75f3ca9feaaf6325f51dc22fa764'

def main():
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('outdir');p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True);a=p.parse_args()
 out=Path(a.outdir);out.mkdir(parents=True,exist_ok=True);lib=v3a.setup();report={'source_sha256':EXPECTED,'start':a.start,'end':a.end,'tables':[],'rejected':[],'warning':'Structural recognition only; group/control semantics are unverified.'}
 with open(a.archive,'rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=EXPECTED:raise ValueError('unexpected archive')
  f.seek(0);inv=fpk.read_index(f)
  if not 0<=a.start<=a.end<=inv['entry_count']:raise ValueError('invalid range')
  for e in inv['entries'][a.start:a.end]:
   if not e['stored_size']:continue
   f.seek(e['offset']);compressed=f.read(e['stored_size'])
   try:
    raw=v3a.decompress(compressed,lib)
    parsed=message_table.parse(raw)
   except ValueError as exc:
    report['rejected'].append({'id':e['id'],'reason':str(exc)});continue
   for r in parsed['messages']:
    if bytes.fromhex(r['raw_hex'])!=raw[r['resource_offset']:r['resource_offset']+r['length']]:raise ValueError('record readback mismatch')
   digest=hashlib.sha256(raw).hexdigest();parsed.update(slot_id=e['id'],source_sha256=digest,control_codes='unparsed')
   path=out/('%04d.json'%e['id'])
   with path.open('x',encoding='utf-8') as o:json.dump(parsed,o,ensure_ascii=False,indent=2);o.write('\n')
   report['tables'].append({'id':e['id'],'sha256':digest,'messages':parsed['message_count'],'candidate_spans':sum(len(r['candidate_text']) for r in parsed['messages']),'groups':parsed['groups']})
 print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
