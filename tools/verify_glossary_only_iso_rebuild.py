#!/usr/bin/env python3
"""Build in isolation after changing only one atlas value; verify actual messages."""
import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
import message_table,tokenize_terminology
ROOT=Path(__file__).resolve().parent.parent
ORIGINAL=ROOT/'local/Dragon Quest - Shounen Yangus to Fushigi no Dungeon (Japan, Asia).iso'
BASE=ROOT/'build/confirmed-terms-v4';OUT=ROOT/'build/confirmed-glossary-only-probe'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 if OUT.exists():raise SystemExit(f'probe output already exists: {OUT}')
 files=tokenize_terminology.paths();before={str(p.relative_to(ROOT)):sha(p) for p in files};atlas=ROOT/'translation/glossary_monster_atlas.json';atlas_before=sha(atlas)
 with tempfile.TemporaryDirectory(prefix='yangus-glossary-probe-') as tmp:
  scratch=Path(tmp);shutil.copytree(ROOT/'tools',scratch/'tools',ignore=shutil.ignore_patterns('__pycache__'));shutil.copytree(ROOT/'translation',scratch/'translation');(scratch/'assets').symlink_to(ROOT/'assets',target_is_directory=True);(scratch/'fonts').symlink_to(ROOT/'fonts',target_is_directory=True)
  copy=scratch/'translation/glossary_monster_atlas.json';d=json.loads(copy.read_text(encoding='utf-8'));entry=next(e for e in d['entries'] if e['source']=='モリー');assert entry['translation']=='莫力';entry['translation']='莫尔';copy.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  for p,h in before.items():
   if sha(scratch/p)!=h:raise ValueError('structured text changed in isolated copy: '+p)
  cmd=[sys.executable,str(scratch/'tools/build_confirmed.py'),str(ORIGINAL),str(OUT),'--lha',str(ROOT/'build/lha-repro/lha-8192'),'--tracer',str(ROOT/'build/lha-repro/lha-tracer')]
  subprocess.run(cmd,cwd=scratch,check=True)
  changed={};unexpected=[]
  for slot in range(4742,4789):
   old={x['id']:bytes.fromhex(x['raw_hex']) for x in message_table.parse((BASE/f'{slot}-translated.bin').read_bytes())['messages']};new={x['id']:bytes.fromhex(x['raw_hex']) for x in message_table.parse((OUT/f'{slot}-translated.bin').read_bytes())['messages']}
   if old.keys()!=new.keys():raise ValueError(f'record ids changed: {slot}')
   ids=[]
   for ident,oldraw in old.items():
    if oldraw==new[ident]:continue
    predicted=oldraw.replace('莫力'.encode('utf-16-be'),'莫尔'.encode('utf-16-be')).replace('莫力'.encode('utf-8'),'莫尔'.encode('utf-8'))
    if predicted!=new[ident]:unexpected.append([slot,ident])
    ids.append(ident)
   if ids:changed[str(slot)]=ids
  if not changed or unexpected:raise ValueError(f'expected name-only record changes; unexpected={unexpected[:10]}')
  target=OUT/'core-menu-research.iso';baseiso=BASE/'core-menu-research.iso';assert sha(target)!=sha(baseiso)
  for p,h in before.items():
   if sha(ROOT/p)!=h or sha(scratch/p)!=h:raise ValueError('structured text mutated: '+p)
  if sha(atlas)!=atlas_before:raise ValueError('real atlas mutated')
  mov_out=ROOT/'reports/术语库单独修改隔离构建字幕验证.json'
  if mov_out.exists():raise ValueError('subtitle report already exists')
  subprocess.run([sys.executable,str(scratch/'tools/verify_built_mov.py'),str(ORIGINAL),str(target),str(mov_out),'--manifest',str(scratch/'translation/mov_scripts/manifest.json')],cwd=scratch,check=True)
  log=json.loads((OUT/'build-log.json').read_text(encoding='utf-8'));assert log['monster_atlas_glossary']['sha256']==sha(copy)
  output={'方法':'复制结构化输入与工具到隔离目录，仅将复制词库中モリー的莫力改为莫尔，标准构建后逐记录比较，保留同长度以核实只有该名字的字节变化。','测试译名':'莫尔（仅隔离验证，非项目译名）','实际词库未修改':sha(atlas)==atlas_before,'结构化文本输入未修改':True,'输入文件数':len(before),'原词库SHA256':atlas_before,'临时词库SHA256':sha(copy),'基线ISO_SHA256':sha(baseiso),'测试ISO_SHA256':sha(target),'测试ISO不同':sha(target)!=sha(baseiso),'变化资源记录数':sum(map(len,changed.values())),'变化资源':changed,'意外字节变化':unexpected,'字幕验证':'reports/术语库单独修改隔离构建字幕验证.json','限制':'该实建仅测试莫力同长度更名，不证明其他词或不同长度改名不会超出版面；图片像素不参与此文本实验。临时构建产物在验证后删除。'}
  (ROOT/'reports/术语库单独修改隔离构建验证.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  (ROOT/'reports/术语库单独修改隔离构建日志.json').write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  print('verified changed records',output['变化资源记录数'],flush=True)
 shutil.rmtree(OUT)
if __name__=='__main__':main()
