#!/usr/bin/env python3
"""Rebuild user PNG textures from Japanese originals using untouched CLUTs.

Inputs are mapped by the existing export manifest. Existing non-target textures,
FPK slots and the 154 message tables are preserved. Before every target PNG is
applied its entire wZIM blob is reset from the original Japanese archive.
"""
import argparse,collections,csv,hashlib,json,struct,zipfile
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import fpk,v3a,wzim,pack_v3a,replace_fpk_entries

ROOT=Path(__file__).resolve().parent.parent
SOURCE_ARCHIVE=ROOT/'extracted/IMAGE.BIN'
CURRENT_ARCHIVE=ROOT/'build/bird-quiz-fixed-v1/IMAGE-fixed.BIN'
INPUT_ZIP=ROOT/'hanhua_final_191_latest.zip'
MANIFEST=ROOT/'assets/confirmed_textures/source_catalog.json'
FONT=ROOT/'fonts/NotoSansSC-wght500.ttf'
ENCODER=ROOT/'build/lha-repro/lha-8192';TRACER=ROOT/'build/lha-repro/lha-tracer'
ORIG_HASH='19b54d85caef2bbd8e78ec05b9263a280d0b75f3ca9feaaf6325f51dc22fa764'
CURRENT_HASH='df4a9b0293f93b07851b7bcd7a063e5402417f98a86c59f8691c9ea34f8aa776'
ZIP_HASH='c38ede7e5e44eec6fa7d4ce08ec4d69d32ae9766297b73232b1c0eed9fc5e889'

def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_slots(path,slots):
 result={}
 with path.open('rb') as f:
  idx=fpk.read_index(f)
  for slot in slots:
   e=idx['entries'][slot]
   if not e['stored_size']:raise ValueError(f'missing slot {slot}')
   f.seek(e['offset']);result[slot]=v3a.decompress(f.read(e['stored_size']))
   if len(result[slot])!=e['unpacked_size']:raise ValueError(f'bad size {slot}')
 return result

def locations(data):
 out={};offsets=wzim.outer_offsets(data)
 for outer,start in enumerate(offsets):
  end=offsets[outer+1] if outer+1<len(offsets) else len(data)
  if data[start:start+4]==b'wZIM':out[(outer,0)]=(start,end);continue
  if end-start<8:continue
  n=struct.unpack_from('<I',data,start)[0]
  if not 0<n<2000 or start+8+4*n>end:continue
  inner=[struct.unpack_from('<I',data,start+8+4*i)[0] for i in range(n)]
  for i,off in enumerate(inner):
   a=start+off;b=start+inner[i+1] if i+1<n else end
   if a+4<=end and data[a:a+4]==b'wZIM':
    if not (start<=a<b<=end):raise ValueError('invalid inner span')
    out[(outer,i)]=(a,b)
 for o,i,b in wzim.blobs(data):
  a,z=out[(o,i)]
  if data[a:z]!=b:raise ValueError('blob positions mismatch')
 return out

def decode_blob(blob):
 if blob[:4]!=b'wZIM' or len(blob)<0x160:raise ValueError('invalid texture')
 w,h=struct.unpack_from('<II',blob,0x120);n=struct.unpack_from('<I',blob,0x34)[0]
 if not w*h or n*8%(w*h):raise ValueError('invalid texture geometry')
 bits=n*8//(w*h)
 if bits not in (4,8):raise ValueError('unsupported texture bit depth')
 if struct.unpack_from('<II',blob,0x160+n+0x80)!=((8,2) if bits==4 else (16,16)):raise ValueError('unexpected CLUT geometry')
 pal_at=0x160+n+0xc0;size=64 if bits==4 else 1024;pal=blob[pal_at:pal_at+size]
 if len(pal)!=size:raise ValueError('truncated CLUT')
 pal_rgba=np.frombuffer(pal,dtype=np.uint8).reshape(-1,4).astype(np.int16)
 if bits==8:
  ids=np.arange(256,dtype=np.uint16);ids=(ids&0xE7)|((ids&8)<<1)|((ids&16)>>1);pal_rgba=pal_rgba[ids]
 pal_rgba[:,3]=np.minimum(255,pal_rgba[:,3]*2);pal_rgba=pal_rgba.astype(np.uint8)
 raw=np.frombuffer(blob[0x160:0x160+n],dtype=np.uint8)
 if len(raw)!=n:raise ValueError('truncated pixel data')
 if bits==4:
  indices=np.empty(n*2,dtype=np.uint8);indices[0::2]=raw&15;indices[1::2]=raw>>4
 else:indices=raw.copy()
 return {'width':w,'height':h,'bits':bits,'pixel_bytes':n,'palette':pal_rgba,'index':indices.reshape(h,w).copy(),'clut_offset':pal_at,'clut_size':size}

def quantize(png,palette,original_indices):
 # Compare appearance against black AND white backgrounds; transparent RGB is ignored.
 flat=png.reshape(-1,4);colors,inverse=np.unique(flat,axis=0,return_inverse=True)
 col=colors.astype(np.float32)/255.0;pc=palette.astype(np.float32)/255.0
 alpha=col[:,3:4];pre=col[:,:3]*alpha;cw=np.concatenate((pre,pre+1-alpha),axis=1)
 pa=pc[:,3:4];pp=pc[:,:3]*pa;pw=np.concatenate((pp,pp+1-pa),axis=1)
 best=np.empty(len(colors),np.uint8);bestdist=np.empty(len(colors),np.float32)
 for start in range(0,len(colors),512):
  ds=cw[start:start+512,None,:]-pw[None,:,:];dist=np.einsum('ijk,ijk->ij',ds,ds);pick=np.argmin(dist,axis=1)
  best[start:start+len(pick)]=pick;bestdist[start:start+len(pick)]=dist[np.arange(len(pick)),pick]
 selected=best[inverse];old=original_indices.reshape(-1)
 # If equally good preserve the original index, including equivalent transparent colors.
 olddist=np.sum((cw[inverse]-pw[old])**2,axis=1)
 keep=olddist<=bestdist[inverse]+1e-8;selected[keep]=old[keep]
 target=palette[selected].reshape(png.shape)
 error=np.sqrt(np.sum((cw[inverse]-pw[selected])**2,axis=1)/6.0)*255
 return selected.reshape(original_indices.shape),target,error,colors,inverse

def rgba_hex(v):return '#'+''.join(f'{int(x):02X}' for x in v)
def checker(w,h,dark=False):
 yy,xx=np.indices((h,w));hi,lo=(104,64) if dark else (224,184);gray=np.where(((xx//8+yy//8)%2)==0,hi,lo).astype(np.uint8)
 out=np.empty((h,w,4),np.uint8);out[:,:,:3]=gray[:,:,None];out[:,:,3]=255
 return Image.fromarray(out,'RGBA')
def comparison(src,dst,ident,path,font):
 h,w=src.shape[:2];header=32;gap=16
 # Enlarge tiny text by integer nearest-neighbor scaling; never resample colors.
 scale=2 if w<160 or h<50 else 1
 panel=max(180,w*scale)
 visible=src[:,:,3]>96
 if visible.any():
  rgb=src[:,:,:3][visible].astype(np.float32);lum=rgb[:,0]*0.2126+rgb[:,1]*0.7152+rgb[:,2]*0.0722;dark=float(np.median(lum))>150
 else:dark=False
 board=checker(panel*2+gap,h*scale,dark=dark)
 a=Image.fromarray(src,'RGBA');b=Image.fromarray(dst,'RGBA')
 if scale!=1:
  a=a.resize((w*scale,h*scale),Image.Resampling.NEAREST);b=b.resize((w*scale,h*scale),Image.Resampling.NEAREST)
 board.alpha_composite(a,((panel-w*scale)//2,0));board.alpha_composite(b,(panel+gap+(panel-w*scale)//2,0))
 canvas=Image.new('RGB',(panel*2+gap,h*scale+header),'white');canvas.paste(board.convert('RGB'),(0,header));draw=ImageDraw.Draw(canvas)
 draw.text((2,3),f'{ident} 调整前',font=font,fill='black');draw.text((panel+gap+2,3),'原色板适配后',font=font,fill='black');canvas.save(path)

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'build/hanhua191-original-palette-v1');p.add_argument('--source-archive',type=Path,default=SOURCE_ARCHIVE);p.add_argument('--base-archive',type=Path,default=CURRENT_ARCHIVE);p.add_argument('--images',type=Path,default=INPUT_ZIP);p.add_argument('--manifest',type=Path,default=MANIFEST);p.add_argument('--font',type=Path,default=FONT);p.add_argument('--lha',type=Path,default=ENCODER);p.add_argument('--tracer',type=Path,default=TRACER);args=p.parse_args();out=args.output.resolve()
 source_archive=args.source_archive.resolve();current_archive=args.base_archive.resolve();images=args.images.resolve()
 if sha(source_archive)!=ORIG_HASH:raise ValueError(f'unexpected original archive hash {source_archive}')
 out.mkdir(parents=True,exist_ok=False);comparisons=out/'颜色对比图/逐张';comparisons.mkdir(parents=True)
 manifest=json.loads(args.manifest.read_text(encoding='utf-8'));entries=manifest['entries'];mapping={e['filename']:e for e in entries}
 if len(mapping)!=len(entries):raise ValueError('duplicate manifest filename')
 groups=collections.defaultdict(list);ids=set()
 with zipfile.ZipFile(images) as z:
  files=[i for i in z.infolist() if not i.is_dir()]
  expected=236 if manifest.get('source_archives') else 191
  if len(files)!=expected or len({i.filename for i in files})!=expected:raise ValueError(f'expected exactly {expected} unique PNGs')
  for f in files:
   name=f.filename
   if Path(name).name!=name or name not in mapping or not name.endswith('.png'):raise ValueError('unmapped filename '+name)
   e=mapping[name];a,b,c,d=e['box_inclusive']
   with Image.open(BytesIO(z.read(f))) as im:im.load();arr=np.asarray(im.convert('RGBA')).copy()
   if arr.shape!=(d-b+1,c-a+1,4):raise ValueError(f'bad dimensions {name} {arr.shape}')
   ident=e['id']
   if ident in ids:raise ValueError('duplicate ID '+ident)
   ids.add(ident);groups[(e['slot'],e['outer'],e['inner'])].append((e,name,arr))
 expected_textures=199 if expected==236 else 154
 if len(groups)!=expected_textures:raise ValueError(f'expected {expected_textures} target textures, got {len(groups)}')
 slots=sorted({k[0] for k in groups});before=read_slots(current_archive,slots+[154]);original=read_slots(source_archive,slots)
 origloc={s:locations(original[s]) for s in slots};curloc={s:locations(before[s]) for s in slots}
 per_slot={s:bytearray(before[s]) for s in slots};stats=[];modified={};tsv_path=out/'颜色调整明细.tsv';summary_csv=out/'颜色调整汇总.tsv'
 font=ImageFont.truetype(str(args.font),16)
 with tsv_path.open('w',encoding='utf-8',newline='') as detail,summary_csv.open('w',encoding='utf-8',newline='') as table:
  dw=csv.writer(detail,delimiter='\t',lineterminator='\n');sw=csv.writer(table,delimiter='\t',lineterminator='\n')
  dw.writerow(['图片ID','文件名','原RGBA','适配后RGBA','原色板索引','像素数','RGB或透明度字节有差异','完全透明时仅隐藏RGB变化'])
  sw.writerow(['图片ID','文件名','资源槽','纹理','色板数','像素数','RGBA字节变化像素','可见颜色/透明度变化像素(>1/255)','平均视觉误差(0-255)','最大视觉误差(0-255)','对比图'])
  for key,patches in sorted(groups.items()):
   slot,o,i=key
   if (o,i) not in origloc[slot] or (o,i) not in curloc[slot]:raise ValueError(f'missing texture {key}')
   oa,ob=origloc[slot][(o,i)];ca,cb=curloc[slot][(o,i)];blob=original[slot][oa:ob];current=before[slot][ca:cb]
   if len(blob)!=len(current):raise ValueError(f'texture size differs {key}')
   meta=decode_blob(blob);plane=meta['index'];covered=np.zeros(plane.shape,dtype=bool)
   for e,name,png in sorted(patches,key=lambda item:item[0]['id']):
    x0,y0,x1,y1=e['box_inclusive'];region=np.s_[y0:y1+1,x0:x1+1]
    if not(0<=x0<=x1<meta['width'] and 0<=y0<=y1<meta['height']):raise ValueError('box outside texture '+name)
    if covered[region].any():raise ValueError('overlapping image boxes '+name)
    covered[region]=True;chosen,target,error,colors,inverse=quantize(png,meta['palette'],plane[region])
    plane[region]=chosen
    ident=e['id'];preview_name=ident+'_调整前后.png';comparison(png,target,ident,comparisons/preview_name,font)
    change=np.any(png!=target,axis=2);visible=error.reshape(png.shape[:2])>1.0
    # Group each source RGBA + actual selected palette index; ties may preserve original index.
    rgba=png.reshape(-1,4).astype(np.uint64);packed=(rgba[:,0]<<24)|(rgba[:,1]<<16)|(rgba[:,2]<<8)|rgba[:,3]
    pairs=(packed<<8)|chosen.reshape(-1).astype(np.uint64);values,counts=np.unique(pairs,return_counts=True)
    for val,count in zip(values.tolist(),counts.tolist()):
     palidx=val&255;color=val>>8;source=np.array([(color>>24)&255,(color>>16)&255,(color>>8)&255,color&255],dtype=np.uint8);dest=meta['palette'][palidx]
     differs=bool(np.any(source!=dest));hidden=bool(source[3]==0 and dest[3]==0 and differs)
     dw.writerow([ident,name,rgba_hex(source),rgba_hex(dest),palidx,count,int(differs),int(hidden)])
    row={'id':ident,'filename':name,'slot':slot,'outer':o,'inner':i,'box_inclusive':e['box_inclusive'],'bits':meta['bits'],'pixel_count':int(png.shape[0]*png.shape[1]),
         'rgba_changed_pixels':int(change.sum()),'visible_changed_pixels':int(visible.sum()),'mean_composite_error':round(float(error.mean()),4),'max_composite_error':round(float(error.max()),4),'comparison':str(Path('颜色对比图/逐张')/preview_name)}
    sw.writerow([ident,name,slot,f'{o}-{i}',len(meta['palette']),row['pixel_count'],row['rgba_changed_pixels'],row['visible_changed_pixels'],row['mean_composite_error'],row['max_composite_error'],row['comparison']]);stats.append(row)
   indices=plane.reshape(-1);pixeldata=indices.tobytes() if meta['bits']==8 else bytes(indices[0::2]|(indices[1::2]<<4))
   new=bytearray(blob);n=meta['pixel_bytes'];new[0x160:0x160+n]=pixeldata
   # All bytes except pixel payload must equal the untouched original blob.
   if new[:0x160]!=blob[:0x160] or new[0x160+n:]!=blob[0x160+n:]:raise ValueError('metadata/CLUT changed')
   # Even inside the pixel plane, anything outside user rectangles must be original.
   result=decode_blob(new)
   if not np.array_equal(result['index'][~covered],meta['index'][~covered]):raise ValueError('unselected pixels changed')
   per_slot[slot][ca:cb]=new;modified[key]={'region_count':len(patches),'original_sha256':hashlib.sha256(blob).hexdigest(),'output_sha256':hashlib.sha256(new).hexdigest(),'bits':meta['bits'],'palette_equal_original':True,'outside_boxes_equal_original':True}
   print('texture',slot,o,i,'images',len(patches),flush=True)
 if len(stats)!=expected or len(modified)!=expected_textures:raise ValueError('not all images handled')
 # Untouched textures in targeted slots must match the current build byte-for-byte.
 changed={}
 for slot in slots:
  data=bytes(per_slot[slot]);after=locations(data)
  if after.keys()!=curloc[slot].keys():raise ValueError('texture table changed')
  for key,(a,b) in after.items():
   if (slot,*key) not in modified:
    c,d=curloc[slot][key]
    if data[a:b]!=before[slot][c:d]:raise ValueError(f'non-target texture changed {slot}:{key}')
  changed[slot]=data
 # Keep every edited texture shared with slot 154 in sync.
 mirrors=((2,2),(3,4),(4,5),(9,4732),(14,4737))
 container=before[154]
 for part,slot in mirrors:
  if slot not in changed:continue
  start,end=struct.unpack_from('<II',container,8+part*4)
  if container[start:end]!=before[slot] or end-start!=len(changed[slot]):raise ValueError(f'copy mismatch before slot {slot}')
  container=container[:start]+changed[slot]+container[end:]
 changed[154]=container
 for part,slot in mirrors:
  if slot not in changed:continue
  a,b=struct.unpack_from('<II',container,8+part*4)
  if container[a:b]!=changed[slot]:raise ValueError('mirror mismatch')
 # Preflight all compression before touching FPK output.
 rep={};compression={}
 with current_archive.open('rb') as f:inventory=fpk.read_index(f)
 for slot,data in sorted(changed.items()):
  packed,blocks=pack_v3a.pack(data,args.lha.resolve(),args.tracer.resolve());e=inventory['entries'][slot]
  following=[x['relative_offset'] for x in inventory['entries'] if x['stored_size'] and x['relative_offset']>e['relative_offset']]
  limit=min(following) if following else inventory['size']-inventory['data_offset'];capacity=limit-e['relative_offset']
  compression[slot]={'packed':len(packed),'capacity':capacity,'blocks':blocks};rep[slot]=(packed,data)
  (out/f'{slot}.bin').write_bytes(data);(out/f'{slot}.v3a').write_bytes(packed)
  print('packed slot',slot,len(packed),'capacity',capacity,flush=True)
 over={s:d for s,d in compression.items() if d['packed']>d['capacity']}
 metadata={'source_zip_sha256':sha(images),'source_archives':manifest.get('source_archives',{}),'source_archive_sha256':sha(source_archive),'base_archive_sha256':sha(current_archive),'manifest_sha256':sha(args.manifest),'image_count':len(stats),'texture_count':len(modified),'slot_count':len(changed),'entries':stats,
           'textures':[{'slot':k[0],'outer':k[1],'inner':k[2],**v} for k,v in sorted(modified.items())], 'compression':compression,'overflows':over,
           'limitations':['preview uses original palette and approximate PS2 alpha conversion; runtime blend and UV remain to be tested','per-color mapping can change displayed appearance where original palette lacks input color','untouched pixels in target textures are original JP, not previous black overlay']}
 (out/'构建与颜色报告.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 if over:
  print('OVERFLOW',json.dumps(over),flush=True);return 2
 result=replace_fpk_entries.replace_many(current_archive,rep,out/'IMAGE-191.BIN')
 (out/'archive-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (out/'颜色对比图/说明.md').write_text('''# 图片色板适配对比\n\n逐张文件左侧是用户 PNG，右侧是仅使用对应日版原始调色板适配后的结果；棋盘底色用于观察透明度。PNG 本身显示的颜色根据原始 RGBA 调色板和 PS2 alpha 近似换算生成，游戏内混合与 UV 尚须验证。\n\n上一层“颜色调整明细.tsv”逐文件列出每种输入 RGBA 到原色板 RGBA 的映射和像素数；“颜色调整汇总.tsv”提供逐图变化量、误差和对应的对比文件。\n''',encoding='utf-8')
 print('COMPLETE archive',json.dumps(result,ensure_ascii=False),'images',len(stats),'textures',len(modified),'slots',len(changed),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
