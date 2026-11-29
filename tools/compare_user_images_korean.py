#!/usr/bin/env python3
"""Compare user PNG pixel changes against JP/KR/current/baseline color texture changes."""
import collections,hashlib,json,struct
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from PIL import Image
import fpk,v3a,wzim
ROOT=Path(__file__).resolve().parent.parent
ZIP=ROOT/'hanhua_final_191_latest.zip';PACK=ROOT/'图片汉化编辑包/文字图片分图_不含单独小图标/分图索引.json'
SCAN=Path('/tmp/yangus-scan');BASE=ROOT/'build/full-repro-v43/IMAGE-translated.BIN';LATEST=ROOT/'build/bird-quiz-fixed-v1/IMAGE-fixed.BIN';OUT=ROOT/'reports/user191_korean_black_overlap.json'
THRESHOLD=5

def decode(b):
 w,h=struct.unpack_from('<II',b,0x120);n=struct.unpack_from('<I',b,0x34)[0]
 if not w*h or n*8%(w*h):raise ValueError('bad plane')
 bits=n*8//(w*h)
 if bits not in (4,8):raise ValueError(f'unsupported {bits}')
 pal=b[0x160+n+0xc0:0x160+n+0xc0+(64 if bits==4 else 1024)]
 if len(pal)!=(64 if bits==4 else 1024):raise ValueError('short palette')
 cols=np.frombuffer(pal,dtype=np.uint8).reshape(-1,4).astype(np.int16)
 if bits==8:
  ids=np.arange(256);ids=(ids&~24)|((ids&8)<<1)|((ids&16)>>1);cols=cols[ids]
 cols[:,3]=np.minimum(255,cols[:,3]*2)
 data=np.frombuffer(b[0x160:0x160+n],dtype=np.uint8)
 if bits==4:
  ids=np.empty(n*2,dtype=np.uint8);ids[0::2]=data&15;ids[1::2]=data>>4
 else:ids=data
 return cols[ids].reshape(h,w,4).astype(np.uint8)

def premul(a):
 a=a.astype(np.int32);alpha=a[:,:,3:4];return np.concatenate(((a[:,:,:3]*alpha+127)//255,alpha),axis=2)
def diff(a,b):
 if a.shape!=b.shape:raise ValueError(f'dimension mismatch {a.shape} {b.shape}')
 return np.max(np.abs(premul(a)-premul(b)),axis=2)>THRESHOLD

def read_archive(p,slots):
 out={}
 with p.open('rb') as f:
  inv=fpk.read_index(f)
  for n in slots:
   e=inv['entries'][n]
   if not e['stored_size']:raise ValueError(f'missing {p}: slot {n}')
   f.seek(e['offset']);out[n]=v3a.decompress(f.read(e['stored_size']))
 return out

def allblobs(data):return {(o,i):b for o,i,b in wzim.blobs(data)}
slots=[2,4,5,9,*[n for n in range(10,154) if n!=16],4732,4737]
baseline=read_archive(BASE,slots);latest=read_archive(LATEST,slots)
byname={e['filename']:e for e in json.loads(PACK.read_text(encoding='utf-8'))['entries']}
with ZipFile(ZIP) as z:
 names=[i.filename for i in z.infolist() if not i.is_dir()]
 if len(names)!=191 or len(set(names))!=191:raise ValueError('expected 191 unique images')
 images={}
 for name in names:
  if name not in byname:raise ValueError(f'unknown file {name}')
  e=byname[name];a,b,c,d=e['box_inclusive'];arr=np.array(Image.open(BytesIO(z.read(name))).convert('RGBA'))
  if arr.shape[:2]!=(d-b+1,c-a+1):raise ValueError(f'size mismatch {name}')
  images[name]=arr
result=[];assets=[];problems=[]
for slot in slots:
 try:
  originals=allblobs((SCAN/'jp'/f'{slot}.bin').read_bytes());korean=allblobs((SCAN/'kr'/f'{slot}.bin').read_bytes());bl=allblobs(baseline[slot]);now=allblobs(latest[slot])
  if not (originals.keys()==korean.keys()==bl.keys()==now.keys()):raise ValueError('blob index mismatch')
  for (outer,inner),jb in originals.items():
   jp=decode(jb);kr=decode(korean[(outer,inner)]);old=decode(bl[(outer,inner)]);cur=decode(now[(outer,inner)])
   kdiff=diff(jp,kr);bdiff=diff(jp,old);cdiff=diff(jp,cur)
   names_here=[name for name in names if byname[name]['slot']==slot and byname[name]['outer']==outer and byname[name]['inner']==inner]
   coverage=np.zeros(jp.shape[:2],dtype=bool)
   for name in names_here:
    e=byname[name];x0,y0,x1,y1=e['box_inclusive'];region=np.s_[y0:y1+1,x0:x1+1]
    delta=diff(jp[region],images[name]); coverage[region]|=delta
    kd=kdiff[region];bd=bdiff[region];cd=cdiff[region]
    result.append({'filename':name,'slot':slot,'outer':outer,'inner':inner,'box_inclusive':e['box_inclusive'],
      'user_changed_pixels':int(delta.sum()),'kr_changed_in_box':int(kd.sum()),'user_vs_kr_shared_changed':int((delta&kd).sum()),
      'black_changed_in_box':int(bd.sum()),'user_vs_black_shared_changed':int((delta&bd).sum()),
      'latest_changed_in_box':int(cd.sum()),'user_vs_latest_shared_changed':int((delta&cd).sum())})
   assets.append({'slot':slot,'outer':outer,'inner':inner,'size':[jp.shape[1],jp.shape[0]],
      'kr_changed_pixels':int(kdiff.sum()),'black_changed_pixels':int(bdiff.sum()),'latest_changed_pixels':int(cdiff.sum()),
      'zip_files':names_here,'zip_vs_kr_shared_changed':int((coverage&kdiff).sum()),
      'zip_vs_black_shared_changed':int((coverage&bdiff).sum()),'kr_changed_outside_zip_edit':int((kdiff&~coverage).sum())})
 except Exception as exc:problems.append({'slot':slot,'error':repr(exc)})
print('processed files',len(result),'assets',len(assets),'problems',problems,flush=True)
if len(result)!=191 or problems:raise ValueError('incomplete comparison')
summary=collections.Counter()
for x in result:
 key=x['filename'].split('_')[0];cat='地名' if key.startswith('地名') else '图鉴' if key.startswith('图鉴') else '帮助' if key.startswith('帮助') else '标题' if key.startswith('标题') else '界面'
 for flag,field in [('zip_changed','user_changed_pixels'),('kr_changed_in_box','kr_changed_in_box'),('overlap_kr','user_vs_kr_shared_changed'),('black_changed_in_box','black_changed_in_box'),('overlap_black','user_vs_black_shared_changed'),('overlap_current','user_vs_latest_shared_changed')]:
  if x[field]>0:summary[(cat,flag)]+=1
changed=[a for a in assets if a['kr_changed_pixels']]
asset_counts={'all_assets':len(assets),'kr_changed_assets':len(changed),'kr_changed_assets_with_zip_file':sum(bool(a['zip_files']) for a in changed),
 'kr_changed_assets_with_zip_pixel_overlap':sum(a['zip_vs_kr_shared_changed']>0 for a in changed),
 'kr_changed_assets_without_zip_file':sum(not a['zip_files'] for a in changed)}
with ZIP.open('rb') as f:zhash=hashlib.file_digest(f,'sha256').hexdigest()
res={'zip_sha256':zhash,'zip_images':len(names),'threshold_rgba_0_255':THRESHOLD,'summary':{f'{a}:{b}':v for (a,b),v in sorted(summary.items())},'asset_counts':asset_counts,
 'baseline':'build/full-repro-v43/IMAGE-translated.BIN (pre-user14 black-text build)', 'latest':'build/bird-quiz-fixed-v1/IMAGE-fixed.BIN (includes 14 user images)',
 'limitations':['Difference is thresholded premultiplied RGBA pixel comparison in decoded texture space; not semantic equivalence or in-game UV validation.',
 'Slot 154 embedded duplicate copies excluded to avoid double-counting; identify and update those separately.',
 'Image data in edited rectangle may include preexisting neighboring art, background, alpha, or imported user image changes.',
 'Per-pixel spatial overlap does not prove same words were translated, nor that unmatched changes are text.'],
 'files':result,'assets':assets}
OUT.write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'summary':res['summary'],'asset_counts':asset_counts,'zip_sha256':zhash},ensure_ascii=False,indent=2))
