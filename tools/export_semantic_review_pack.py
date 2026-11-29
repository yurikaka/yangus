#!/usr/bin/env python3
"""Build a traceable JP/CN semantic-review pack from the current ISO assets."""
import collections,csv,hashlib,json,os,shutil,sys,zipfile
from io import BytesIO
from pathlib import Path
from PIL import Image
import fpk,v3a,message_table,iso9660,patch_mov_subtitles
R=Path(__file__).resolve().parent.parent
OUT=R/'中日汉化语义审查包';OUT.mkdir(exist_ok=False)
for d in ('文本对照','视频字幕','纹理对照/日文原图','纹理对照/中文图片','术语','审计依据'):(OUT/d).mkdir(parents=True)
A=R/'build/bird-quiz-fixed-v1/IMAGE-fixed.BIN';ISO=R/'build/bird-quiz-fixed-v1/yangus-bird-fixed.iso';JP=Path('/tmp/yangus-scan/jp');KR=Path('/tmp/yangus-scan/kr')

def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load_slots(path,slots):
 out={}
 with path.open('rb') as f:
  idx=fpk.read_index(f)
  for n in slots:
   e=idx['entries'][n];f.seek(e['offset']);out[n]=v3a.decompress(f.read(e['stored_size']))
   if len(out[n])!=e['unpacked_size']:raise ValueError(f'bad slot {n}')
 return out

def split_record(r):
 raw=bytes.fromhex(r['raw_hex']);res=[];pos=0
 for span in r['candidate_text']:
  start=span['record_offset'];end=start+3+2*span['utf16_code_units']
  if pos<start:
   b=raw[pos:start];res.append({'type':'opaque_gap','offset':pos,'hex':b.hex(),'utf8_preview_unverified':b.decode('utf-8',errors='backslashreplace')})
  res.append({'type':'utf16be_text','offset':start,'text':span['text']});pos=end
 if pos<len(raw):
  b=raw[pos:];res.append({'type':'opaque_gap','offset':pos,'hex':b.hex(),'utf8_preview_unverified':b.decode('utf-8',errors='backslashreplace')})
 return res

def review_cells(r):
 seg=split_record(r);return ([s['text'] for s in seg if s['type']=='utf16be_text'],[s['utf8_preview_unverified'] for s in seg if s['type']=='opaque_gap'])
def compact(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def part(data,n):a,b=message_table.locate(data,n);return data[a:b]
slots=list(range(4742,4789));built=load_slots(A,slots+[154]);tables=[]
for n in slots:tables.append((str(n),(JP/f'{n}.bin').read_bytes(),(KR/f'{n}.bin').read_bytes(),built[n]))
for i in (20,21,22):tables.append((f'154-{i}',part((JP/'154.bin').read_bytes(),i),part((KR/'154.bin').read_bytes(),i),part(built[154],i)))
stats=collections.Counter();table_stats=[]
for name,jp,kr,cn in tables:
 rows=[message_table.parse(x)['messages'] for x in (jp,kr,cn)]
 maps=[{x['id']:x for x in a} for a in rows]
 if any(list(maps[0])!=list(d) for d in maps[1:]):raise ValueError('IDs not aligned '+name)
 csvpath=OUT/f'文本对照/{name}.tsv';jsonpath=OUT/f'文本对照/{name}.jsonl';ct=collections.Counter()
 with csvpath.open('w',encoding='utf-8',newline='') as f,jsonpath.open('w',encoding='utf-8') as g:
  wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(['表','记录ID','韩版与日版字节不同','中文版与日版字节不同','日文UTF16片段','日文片段外UTF8候选','中文UTF16片段','中文片段外UTF8候选','韩文UTF16片段','韩文片段外UTF8候选','说明'])
  for ident in maps[0]:
   a,b,c=[v[ident] for v in maps];kd=a['raw_hex']!=b['raw_hex'];cd=a['raw_hex']!=c['raw_hex'];ct['all_records']+=1
   if not (kd or cd):continue
   ct['included']+=1;ct['kr_changed']+=kd;ct['cn_changed']+=cd;ct['kr_changed_cn_unchanged']+=kd and not cd
   fields=[review_cells(v) for v in (a,c,b)]
   note='中文记录相对日版完全相同；可能为同形、玩家输入、符号或遗漏，须审核' if kd and not cd else '按整条记录对齐；片段外候选可能含控制字节，切勿按字节差异直接判定语义'
   wr.writerow([name,ident,int(kd),int(cd),compact(fields[0][0]),compact(fields[0][1]),compact(fields[1][0]),compact(fields[1][1]),compact(fields[2][0]),compact(fields[2][1]),note])
   rec={'table':name,'id':ident,'korean_record_bytes_differ':kd,'chinese_record_bytes_differ':cd,
    'japanese':{'raw_hex':a['raw_hex'],'segments':split_record(a)},
    'chinese':{'raw_hex':c['raw_hex'],'segments':split_record(c)},
    'korean':{'raw_hex':b['raw_hex'],'segments':split_record(b)}}
   g.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')
 stats.update(ct);table_stats.append({'table':name,**dict(ct)})
 print('exported table',name,dict(ct),flush=True)
# Registered movie drafts have been checked against actual target ISO byte regions.
manifest_path=R/'translation/mov_scripts/manifest.json';movie_map=json.loads(manifest_path.read_text(encoding='utf-8'));count=0
with ISO.open('rb') as f, (OUT/'视频字幕/字幕逐条对照.tsv').open('w',encoding='utf-8',newline='') as output:
 idx={e['path']:e for e in iso9660.scan(f)['entries']};wr=csv.writer(output,delimiter='\t',lineterminator='\n');wr.writerow(['脚本','序号','起始帧','持续帧','日文','中文','验证'])
 for name,spec in patch_mov_subtitles.SCRIPTS.items():
  edit=json.loads((manifest_path.parent/movie_map[name]).resolve().read_text(encoding='utf-8'))
  f.seek(idx[spec['file']]['byte_offset']+spec['rel_offset']);actual=f.read(spec['length']);rendered=patch_mov_subtitles.render(edit)
  if actual!=rendered+bytes(spec['length']-len(rendered)):raise ValueError('subtitle differs from actual ISO '+name)
  for i,v in enumerate(edit):wr.writerow([name,i,v['start_frame'],v['duration'],v['source'],v['translation'],'当前 ISO 字节已核对']);count+=1
if count!=545:raise ValueError(f'unexpected subtitle count {count}')
# Paired 191 graphic crops: originals from frozen exported PNGs and user ZIP bytes.
source=R/'图片汉化编辑包/文字图片分图_不含单独小图标';index=json.loads((source/'分图索引.json').read_text(encoding='utf-8'))['entries'];mapping={e['filename']:e for e in index};pictures=[]
with zipfile.ZipFile(R/'hanhua_final_191_latest.zip') as z, (OUT/'纹理对照/191张纹理对照.tsv').open('w',encoding='utf-8',newline='') as out:
 wr=csv.writer(out,delimiter='\t',lineterminator='\n');wr.writerow(['ID','文件名（日文、中文）','资源槽','纹理外层','纹理内层','原纹理裁切范围（含端点）','日文原文','中文目标','日图SHA256','中图SHA256','提示'])
 for ent in z.infolist():
  if ent.is_dir():continue
  name=ent.filename
  if Path(name).name!=name or name not in mapping or not name.endswith('.png'):raise ValueError('unmapped file '+name)
  e=mapping[name];jp_data=(source/name).read_bytes();cn_data=z.read(ent)
  with Image.open(BytesIO(jp_data)) as j,Image.open(BytesIO(cn_data)) as c:
   a,b,x,y=e['box_inclusive']
   if j.size!=c.size or c.size!=(x-a+1,y-b+1):raise ValueError('bad image size '+name)
  (OUT/'纹理对照/日文原图'/name).write_bytes(jp_data);(OUT/'纹理对照/中文图片'/name).write_bytes(cn_data)
  jj=hashlib.sha256(jp_data).hexdigest();cc=hashlib.sha256(cn_data).hexdigest()
  parts=name.removesuffix('.png').split('_',2);source_text=parts[1] if len(parts)>1 else '';translation=parts[2] if len(parts)>2 else ''
  wr.writerow([e['id'],name,e['slot'],e['outer'],e['inner'],compact(e['box_inclusive']),source_text,translation,jj,cc,'裁切框尚未逐项核实；日图可能含邻行；中文图片尚未全部导入当前 ISO'])
  pictures.append({'filename':name,'id':e['id'],'slot':e['slot'],'outer':e['outer'],'inner':e['inner'],'box_inclusive':e['box_inclusive'],'source_label':source_text,'translation_label':translation,'jp_sha256':jj,'cn_sha256':cc})
if len(pictures)!=191:raise ValueError(f'unexpected graphic count {len(pictures)}')
(OUT/'纹理对照/坐标映射.json').write_text(json.dumps({'entries':pictures},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Preserve attribution and evidence; verified indicates a community-transcribed source, not guaranteed primary official proof.
gloss=R/'translation/glossary_official.tsv';shutil.copy2(gloss,OUT/'术语/全部术语及来源状态.tsv')
with gloss.open(encoding='utf-8',newline='') as f,(OUT/'术语/已核对来源术语.tsv').open('w',encoding='utf-8',newline='') as g:
 rd=csv.reader(f,delimiter='\t');wr=csv.writer(g,delimiter='\t',lineterminator='\n');header=next(rd);wr.writerow(header);nr=0
 for row in rd:
  if len(row)>5 and row[5] in ('verified','verified-alt-spelling') and row[3]:wr.writerow(row);nr+=1
# Project-specific place-name convention is recorded separately from externally sourced terminology.
banners=json.loads((R/'translation/banners.json').read_text(encoding='utf-8'))
with (OUT/'术语/项目地名映射_非官方依据.tsv').open('w',encoding='utf-8',newline='') as f:
 wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(['资源槽','日文','项目中文','来源说明'])
 for k,v in sorted(banners.items(),key=lambda x:int(x[0])):wr.writerow([k,v['source'],v['translation'],'项目现用译名，不代表已确认官方译名'])
shutil.copy2(R/'reports/terminology_sources.md',OUT/'术语/术语来源与可信度.md')
for name in ('korean_378_record_review.md','korean_changed_cn_changed_script_audit.md','user191_korean_black_overlap.md','built_message_audit.md'):
 shutil.copy2(R/'reports'/name,OUT/'审计依据'/name)
meta={'source_iso':'build/bird-quiz-fixed-v1/yangus-bird-fixed.iso','source_iso_sha256':sha(ISO),'source_archive_sha256':sha(A),'user_zip_sha256':sha(R/'hanhua_final_191_latest.zip'),
      'tables':table_stats,'counts':dict(stats),'subtitle_lines':count,'graphic_pairs':len(pictures),'verified_glossary_entries':nr,
      'notes':['all message records where JP differs from KR or CN; byte changes do not prove translation','records include duplicate slots','CN ZIP images are not all imported into the ISO','unparsed control/gaps preserved as hex; UTF-8 previews unverified']}
(OUT/'数据清单.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('DONE',json.dumps({'stats':dict(stats),'subtitles':count,'images':len(pictures),'verified_terms':nr},ensure_ascii=False),flush=True)
