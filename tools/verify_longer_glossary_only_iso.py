#!/usr/bin/env python3
"""Build in isolation with a longer name and verify actual message resources."""
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
import font_glyph,inspect_font,message_table,rasterize_glyph,term_tokens,tokenize_terminology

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
 global REPORT
 parser=argparse.ArgumentParser();parser.add_argument('--name',default='莫利力');parser.add_argument('--require-new-glyph');parser.add_argument('--report',type=Path,default=REPORT);args=parser.parse_args();test_name=args.name;REPORT=args.report
 if not test_name or test_name=='莫力':raise ValueError('test name must differ from original')
 if args.require_new_glyph and (len(args.require_new_glyph)!=1 or args.require_new_glyph not in test_name):raise ValueError('required glyph must occur in test name')
 if OUTPUT.exists():raise SystemExit(f'output already exists: {OUTPUT}')
 inputs=tokenize_terminology.paths();before={str(p.relative_to(ROOT)):sha(p) for p in inputs}
 formal=term_tokens.load_registry();changed_registry=term_tokens.load_registry();changed_registry['atlas']['モリー']=[test_name]
 expected_rows=0
 for p in inputs:
  for row in json.loads(p.read_text(encoding='utf-8')):
   t=row.get('translation')
   if not isinstance(t,str):continue
   old=term_tokens.expand(t,formal);new=term_tokens.expand(t,changed_registry)
   if old!=new:
    if new!=old.replace('莫力',test_name):raise ValueError(f'unexpected expanded change: {p}')
    expected_rows+=1
 if not expected_rows:raise ValueError('no changes propagated')
 with tempfile.TemporaryDirectory(prefix='yangus-longer-glossary-') as temp:
  scratch=Path(temp);shutil.copytree(ROOT/'tools',scratch/'tools',ignore=shutil.ignore_patterns('__pycache__'));shutil.copytree(ROOT/'translation',scratch/'translation');(scratch/'assets').symlink_to(ROOT/'assets',target_is_directory=True);(scratch/'fonts').symlink_to(ROOT/'fonts',target_is_directory=True)
  atlas=scratch/'translation/glossary_monster_atlas.json';data=json.loads(atlas.read_text(encoding='utf-8'));entry=next(e for e in data['entries'] if e['source']=='モリー');assert entry['translation']=='莫力';entry['translation']=test_name;atlas.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  for name,digest in before.items():
   if sha(scratch/name)!=digest:raise ValueError('copied text changed: '+name)
  log=scratch/'build-output.log'
  with log.open('w') as out:
   result=subprocess.run([sys.executable,str(scratch/'tools/build_confirmed.py'),str(ORIGINAL),str(OUTPUT),'--lha',str(ROOT/'build/lha-repro/lha-8192'),'--tracer',str(ROOT/'build/lha-repro/lha-tracer')],cwd=scratch,stdout=out,stderr=subprocess.STDOUT)
  if result.returncode:
   print(log.read_text(encoding='utf-8')[-12000:],file=sys.stderr)
   raise RuntimeError(f'isolated build failed: {result.returncode}')
  actual_changes={};unexpected=[];checked_records={}
  def compare(label,olddata,newdata):
   old={e['id']:e for e in message_table.parse(olddata)['messages']};new={e['id']:e for e in message_table.parse(newdata)['messages']}
   if old.keys()!=new.keys():raise ValueError(f'record ids changed: {label}')
   checked_records[str(label)]=len(old)
   for ident,record in old.items():
    oldraw=bytes.fromhex(record['raw_hex']);newraw=bytes.fromhex(new[ident]['raw_hex'])
    predicted=replace_name_in_record(oldraw,'莫力',test_name)
    if predicted!=newraw:unexpected.append([label,ident])
    if oldraw!=newraw:actual_changes.setdefault(str(label),[]).append(ident)
  for slot in range(4742,4789):
   compare(str(slot),(BASE/f'{slot}-translated.bin').read_bytes(),(OUTPUT/f'{slot}-translated.bin').read_bytes())
  old154=(BASE/'154-translated.bin').read_bytes();new154=(OUTPUT/'154-translated.bin').read_bytes()
  for part in (20,21,22):
   a,b=message_table.locate(old154,part);c,d=message_table.locate(new154,part)
   compare(f'154:{part}',old154[a:b],new154[c:d])
  if not actual_changes or unexpected:raise ValueError(f'unexpected changed records: {unexpected[:10]}')
  glyph_check=None
  if args.require_new_glyph:
   char=args.require_new_glyph;oldfont=(BASE/'font.bin').read_bytes();newfont=(OUTPUT/'font.bin').read_bytes();oldkeys={e['key'] for e in inspect_font.inspect(oldfont,0)['entries']}
   if ord(char) in oldkeys:raise ValueError('required glyph already in baseline font')
   info=font_glyph.glyph_info(newfont,0,ord(char));pixels=font_glyph.decode(newfont,info);expected=rasterize_glyph.rasterize(str(ROOT/'fonts/NotoSansSC-wght500.ttf'),char,info['width'])
   if pixels!=expected:raise ValueError('new font glyph does not match configured font')
   glyph_check={'character':char,'baseline_absent':True,'built_font_present':True,'matches_configured_font':True,'width':info['width'],'pixels_sha256':hashlib.sha256(pixels).hexdigest()}
  subtitle_report=scratch/'subtitle.json'
  subprocess.run([sys.executable,str(scratch/'tools/verify_built_mov.py'),str(ORIGINAL),str(OUTPUT/'core-menu-research.iso'),str(subtitle_report),'--manifest',str(scratch/'translation/mov_scripts/manifest.json')],cwd=scratch,check=True,stdout=subprocess.DEVNULL)
  for name,digest in before.items():
   if sha(ROOT/name)!=digest or sha(scratch/name)!=digest:raise ValueError('structured text changed: '+name)
  iso=OUTPUT/'core-menu-research.iso';baseline=BASE/'core-menu-research.iso'
  if sha(iso)==sha(baseline):raise ValueError('ISO did not change')
  report={'method':'复制工具和构建输入，仅修改临时图鉴中莫力的译名；标准构建，核查所有登记文本展开差异、4742至4788共47个独立消息资源及154内三份对应消息表的每个记录字节，并回读字幕。每条记录按UTF-8和带长度的UTF-16BE计算预期替换后逐字节比对。','limitations':'逐记录检查消息文本资源，不证明消息表外其他资源逐字节不变；未测试游戏画面和其他术语。正式词库和文本未更改。','test_name':test_name,'input_count':len(before),'input_sha256':before,'changed_expanded_rows':expected_rows,'checked_record_count':sum(checked_records.values()),'checked_resources':checked_records,'changed_resource_records':sum(map(len,actual_changes.values())),'changed_resources':{k:len(v) for k,v in actual_changes.items()},'unexpected_records':unexpected,'base_iso_sha256':sha(baseline),'test_iso_sha256':sha(iso),'glyph_verification':glyph_check,'subtitle_verification':json.loads(subtitle_report.read_text(encoding='utf-8'))}
  REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('verified changed rows',expected_rows,'resource records',report['changed_resource_records'],flush=True)
 shutil.rmtree(OUTPUT)
if __name__=='__main__':main()
