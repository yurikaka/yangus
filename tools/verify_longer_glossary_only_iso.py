#!/usr/bin/env python3
"""Build in isolation with a longer name and verify actual message resources."""
import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
import message_table,term_tokens,tokenize_terminology

ROOT=Path(__file__).resolve().parent.parent
ORIGINAL=ROOT/'local/Dragon Quest - Shounen Yangus to Fushigi no Dungeon (Japan, Asia).iso'
BASE=ROOT/'build/confirmed-terms-v18'
OUTPUT=ROOT/'build/glossary-longer-probe'
REPORT=ROOT/'reports/术语库单独修改不等长隔离构建验证.json'
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def replace_name_in_record(raw,old,new):
 """Replace UTF-8 opaque text and length-prefixed UTF-16BE candidate spans."""
 spans=message_table.candidate_text(raw);result=bytearray();offset=0
 for span in spans:
  start=span['record_offset'];end=start+3+2*span['utf16_code_units']
  result.extend(raw[offset:start].replace(old.encode('utf-8'),new.encode('utf-8')))
  text=span['text'].replace(old,new);encoded=text.encode('utf-16-be');units=len(encoded)//2
  if units>255:raise ValueError('updated candidate span exceeds byte length')
  result.extend(b'\xff\xff'+bytes([units])+encoded);offset=end
 result.extend(raw[offset:].replace(old.encode('utf-8'),new.encode('utf-8')))
 return bytes(result)
def main():
 if OUTPUT.exists():raise SystemExit(f'output already exists: {OUTPUT}')
 inputs=tokenize_terminology.paths();before={str(p.relative_to(ROOT)):sha(p) for p in inputs}
 formal=term_tokens.load_registry();changed_registry=term_tokens.load_registry();changed_registry['atlas']['モリー']=['莫利力']
 expected_rows=0
 for p in inputs:
  for row in json.loads(p.read_text(encoding='utf-8')):
   t=row.get('translation')
   if not isinstance(t,str):continue
   old=term_tokens.expand(t,formal);new=term_tokens.expand(t,changed_registry)
   if old!=new:
    if new!=old.replace('莫力','莫利力'):raise ValueError(f'unexpected expanded change: {p}')
    expected_rows+=1
 if not expected_rows:raise ValueError('no changes propagated')
 with tempfile.TemporaryDirectory(prefix='yangus-longer-glossary-') as temp:
  scratch=Path(temp);shutil.copytree(ROOT/'tools',scratch/'tools',ignore=shutil.ignore_patterns('__pycache__'));shutil.copytree(ROOT/'translation',scratch/'translation');(scratch/'assets').symlink_to(ROOT/'assets',target_is_directory=True);(scratch/'fonts').symlink_to(ROOT/'fonts',target_is_directory=True)
  atlas=scratch/'translation/glossary_monster_atlas.json';data=json.loads(atlas.read_text(encoding='utf-8'));entry=next(e for e in data['entries'] if e['source']=='モリー');assert entry['translation']=='莫力';entry['translation']='莫利力';atlas.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  for name,digest in before.items():
   if sha(scratch/name)!=digest:raise ValueError('copied text changed: '+name)
  log=scratch/'build-output.log'
  with log.open('w') as out:
   result=subprocess.run([sys.executable,str(scratch/'tools/build_confirmed.py'),str(ORIGINAL),str(OUTPUT),'--lha',str(ROOT/'build/lha-repro/lha-8192'),'--tracer',str(ROOT/'build/lha-repro/lha-tracer')],cwd=scratch,stdout=out,stderr=subprocess.STDOUT)
  if result.returncode:
   print(log.read_text(encoding='utf-8')[-12000:],file=sys.stderr)
   raise RuntimeError(f'isolated build failed: {result.returncode}')
  actual_changes={};unexpected=[]
  for slot in range(4742,4789):
   old={e['id']:e for e in message_table.parse((BASE/f'{slot}-translated.bin').read_bytes())['messages']};new={e['id']:e for e in message_table.parse((OUTPUT/f'{slot}-translated.bin').read_bytes())['messages']}
   if old.keys()!=new.keys():raise ValueError(f'record ids changed: {slot}')
   for ident,record in old.items():
    if record['raw_hex']==new[ident]['raw_hex']:continue
    oldraw=bytes.fromhex(record['raw_hex']);newraw=bytes.fromhex(new[ident]['raw_hex'])
    if replace_name_in_record(oldraw,'莫力','莫利力')!=newraw:unexpected.append([slot,ident])
    actual_changes.setdefault(str(slot),[]).append(ident)
  if not actual_changes or unexpected:raise ValueError(f'unexpected changed records: {unexpected[:10]}')
  subtitle_report=scratch/'subtitle.json'
  subprocess.run([sys.executable,str(scratch/'tools/verify_built_mov.py'),str(ORIGINAL),str(OUTPUT/'core-menu-research.iso'),str(subtitle_report),'--manifest',str(scratch/'translation/mov_scripts/manifest.json')],cwd=scratch,check=True,stdout=subprocess.DEVNULL)
  for name,digest in before.items():
   if sha(ROOT/name)!=digest or sha(scratch/name)!=digest:raise ValueError('structured text changed: '+name)
  iso=OUTPUT/'core-menu-research.iso';baseline=BASE/'core-menu-research.iso'
  if sha(iso)==sha(baseline):raise ValueError('ISO did not change')
  report={'method':'复制工具和构建输入，仅将临时图鉴中莫力改为三字测试名莫利力；标准构建，核查所有登记文本的展开差异、47个场景消息资源的每个记录字节及字幕回读。对于变化记录，按原消息中的UTF-8文本和带长度的UTF-16BE文本重建预期替换，再逐字节比对。','limitations':'逐字节检查覆盖47个场景消息资源，不覆盖其他消息资源；未测试游戏画面和其他术语。正式词库和文本未更改。','test_name':'莫利力','input_count':len(before),'input_sha256':before,'changed_expanded_rows':expected_rows,'changed_scene_records':sum(map(len,actual_changes.values())),'changed_scene_slots':{k:len(v) for k,v in actual_changes.items()},'unexpected_records':unexpected,'base_iso_sha256':sha(baseline),'test_iso_sha256':sha(iso),'subtitle_verification':json.loads(subtitle_report.read_text(encoding='utf-8'))}
  REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('verified changed rows',expected_rows,'scene records',report['changed_scene_records'],flush=True)
 shutil.rmtree(OUTPUT)
if __name__=='__main__':main()
