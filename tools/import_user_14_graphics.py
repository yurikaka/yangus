#!/usr/bin/env python3
"""Apply 14 user PNGs to v43 texture slots, preserving container and command bytes."""
import json,struct,sys,hashlib
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from PIL import Image
import wzim,pack_v3a,v3a,fpk

ROOT=Path(__file__).resolve().parent.parent;BASE=ROOT/'build/full-repro-v43';OUT=ROOT/'build/user14-graphics-v2'
OUT.mkdir(exist_ok=False)
source_meta=json.loads((ROOT/'图片汉化编辑包/文字图片分图_不含单独小图标/分图索引.json').read_text(encoding='utf-8'))['entries']
coords={e['filename']:e for e in source_meta}
# Corrected 256-wide exports used by the user's banner and atlas images.
corrected=json.loads((ROOT/'图片汉化编辑包/日文原版_256解码分图/分图坐标映射.json').read_text(encoding='utf-8'))['entries']
coords.update({e['filename']:e for e in corrected})
inputs=defaultdict(list)
with ZipFile(ROOT/'hanhua_14_original_filenames.zip') as z:
 for f in z.infolist():
  if f.is_dir():continue
  name=Path(f.filename).name
  if name!=f.filename or name not in coords:raise ValueError(f'unmapped image {name}')
  e=coords[name];a,b,c,d=e['box_inclusive'];img=Image.open(BytesIO(z.read(f))).convert('RGBA')
  if img.size!=(c-a+1,d-b+1):raise ValueError(f'unexpected size {name} {img.size}')
  inputs[(e['slot'],e.get('image',e.get('outer',0)))].append((e,img,name))
if sum(map(len,inputs.values()))!=14:raise ValueError('expected 14 inputs')

def palette(b,bits,size):
 at=0x160+size+0xc0;n=16 if bits==4 else 256
 raw=b[at:at+n*4]
 if len(raw)!=n*4:raise ValueError('incomplete palette')
 result=[]
 for i in range(n):
  j=i if bits==4 else ((i&~24)|((i&8)<<1)|((i&16)>>1))
  r,g,bl,a=raw[j*4:j*4+4];result.append((r,g,bl,min(255,a*2)))
 return np.array(result,dtype=np.uint8),at

def read_plane(b):
 w,h=struct.unpack_from('<II',b,0x120);size=struct.unpack_from('<I',b,0x34)[0];bits=8*size//(w*h)
 if bits not in (4,8) or bits*w*h!=size*8:raise ValueError('unexpected image layout')
 raw=b[0x160:0x160+size];p,at=palette(b,bits,size)
 if bits==8:idx=np.frombuffer(raw,dtype=np.uint8)
 else:
  v=np.frombuffer(raw,dtype=np.uint8);idx=np.empty(len(v)*2,dtype=np.uint8);idx[0::2]=v&15;idx[1::2]=v>>4
 return w,h,bits,size,at,idx.copy(),p

def repack(b, patches):
 w,h,bits,size,at,idx,origpal=read_plane(b)
 plane=idx.reshape(h,w).copy(); palettef=origpal.astype(np.float32)/255.0
 # Compare colors as seen over black and white: this accounts for transparency
 # without penalizing hidden RGB values in fully transparent pixels.
 alpha=palettef[:,3:4]; black=palettef[:,:3]*alpha
 samples=np.concatenate((black,black+(1-alpha)),axis=1)
 losses=[]
 for e,png,name in patches:
  a,y,c,d=e['box_inclusive'];rgba=np.asarray(png,dtype=np.uint8); pix=rgba.reshape(-1,4).astype(np.float32)/255.0
  pa=pix[:,3:4]; premul=pix[:,:3]*pa; wanted=np.concatenate((premul,premul+(1-pa)),axis=1)
  matches=np.empty(len(pix),dtype=np.uint8);distance=np.empty(len(pix),dtype=np.float32)
  for start in range(0,len(pix),1024):
   batch=wanted[start:start+1024]; diff=batch[:,None,:]-samples[None,:,:]
   err=np.einsum('ijk,ijk->ij',diff,diff);pick=np.argmin(err,axis=1)
   matches[start:start+len(batch)]=pick;distance[start:start+len(batch)]=np.sqrt(err[np.arange(len(batch)),pick]/6)
  plane[y:d+1,a:c+1]=matches.reshape(d-y+1,c-a+1)
  losses.append({'file':name,'mean_composite_error_0_255':round(float(distance.mean()*255),2),'max_composite_error_0_255':round(float(distance.max()*255),2)})
 flat=plane.reshape(-1)
 packed=flat.tobytes() if bits==8 else bytes(flat[0::2]|(flat[1::2]<<4))
 result=bytearray(b);result[0x160:0x160+size]=packed
 if result[:0x160]!=b[:0x160] or result[0x160+size:]!=b[0x160+size:]:raise ValueError('header, commands or palette changed')
 return bytes(result),{'bits':bits,'palette_preserved':True,'size':[w,h],'images':losses}

def replace_blobs(slotdata, edits, slot):
 orig=slotdata;out=bytearray(orig);found=set();stats={}
 for outer,inner,b in wzim.blobs(orig):
  if inner or outer not in edits:continue
  pos=orig.find(b)
  if pos<0 or orig.find(b,pos+1)!=-1:raise ValueError(f'ambiguous texture {slot}:{outer}')
  replacement,st=repack(b,edits[outer]);out[pos:pos+len(b)]=replacement;found.add(outer);stats[str(outer)]=st
 if found!=set(edits):raise ValueError(f'missing texture {slot}: {set(edits)-found}')
 return bytes(out),stats

slots=defaultdict(dict)
for (s,o),es in inputs.items():slots[s][o]=es
changed={};statistics={}
for slot,edits in slots.items():
 data=(BASE/f'{slot}-translated.bin').read_bytes();changed[slot],statistics[str(slot)]=replace_blobs(data,edits,slot)
# Restore 153's PUSH START BUTTON texture in full. Other images remain untouched.
def blobof(data,outer):
 return next(b for o,i,b in wzim.blobs(data) if o==outer and i==0)
def replace_one(data,outer,new):
 old=blobof(data,outer);pos=data.find(old)
 if pos<0 or data.find(old,pos+1)!=-1 or len(old)!=len(new):raise ValueError('ambiguous restore')
 return data[:pos]+new+data[pos+len(old):]
changed[153]=replace_one(changed[153],1,blobof((BASE/'153.bin').read_bytes(),1))
# Restore 9's English prompt rectangle only; title and CLUT remain unchanged.
cur=(BASE/'9-translated.bin').read_bytes();b=blobof(cur,0);orig=blobof((BASE/'9.bin').read_bytes(),0);mut=bytearray(b);w,h=struct.unpack_from('<II',b,0x120)
if (w,h)!=(512,256):raise ValueError('slot9 size')
for y in range(165,211):
 start=0x160+y*w+50;end=0x160+y*w+461;mut[start:end]=orig[start:end]
changed[9]=replace_one(cur,0,bytes(mut))
# Mirror the top-level slot 5 resource into 154's image segment 4.
embedded=(BASE/'154-translated.bin').read_bytes();begin,end=struct.unpack_from('<II',embedded,8+4*4)
if embedded[begin:end]!=(BASE/'5-translated.bin').read_bytes() or end-begin!=len(changed[5]):raise ValueError('slot5 embedded mismatch')
changed[154]=embedded[:begin]+changed[5]+embedded[end:]
encoder=ROOT/'build/lha-repro/lha-8192';tracer=ROOT/'build/lha-repro/lha-tracer'
with (BASE/'IMAGE-translated.BIN').open('rb') as f:inv=fpk.read_index(f)
for n,data in changed.items():
 packed,blocks=pack_v3a.pack(data,encoder,tracer);entry=inv['entries'][n]
 following=[e['relative_offset'] for e in inv['entries'] if e['stored_size'] and e['relative_offset']>entry['relative_offset']]
 limit=min(following) if following else inv['size']-inv['data_offset'];capacity=limit-entry['relative_offset']
 if len(packed)>capacity:raise ValueError(f'slot {n} packed {len(packed)} > allocation {capacity}')
 (OUT/f'{n}.bin').write_bytes(data);(OUT/f'{n}.v3a').write_bytes(packed)
 statistics.setdefault(str(n),{})['compression']={'bytes':len(packed),'capacity':capacity,'blocks':blocks}
print(json.dumps({'input_images':sum(map(len,inputs.values())),'slots':sorted(changed),'stats':statistics},ensure_ascii=False,indent=2))
(OUT/'import-report.json').write_text(json.dumps({'input_images':sum(map(len,inputs.values())),'slots':sorted(changed),'stats':statistics},ensure_ascii=False,indent=2)+'\n')
