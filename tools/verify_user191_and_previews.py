#!/usr/bin/env python3
"""Independently verify output vs original palettes and each user input PNG."""
import collections,csv,json,zipfile,hashlib
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import build_user191_original_palette as b

R=b.ROOT;OUT=R/'build/hanhua191-original-palette-v2';metadata=json.loads((OUT/'构建与颜色报告.json').read_text(encoding='utf-8'))
manifest={e['filename']:e for e in json.loads(b.MANIFEST.read_text(encoding='utf-8'))['entries']}
slots=sorted({e['slot'] for e in metadata['entries']});original=b.read_slots(b.SOURCE_ARCHIVE,slots);output=b.read_slots(OUT/'IMAGE-191.BIN',slots+[154]);current=b.read_slots(b.CURRENT_ARCHIVE,slots+[154])
origloc={s:b.locations(original[s]) for s in slots};outloc={s:b.locations(output[s]) for s in slots};groups=collections.defaultdict(list)
with zipfile.ZipFile(b.INPUT_ZIP) as z:
 for e in metadata['entries']:
  m=manifest[e['filename']]
  with Image.open(BytesIO(z.read(e['filename']))) as im:arr=np.asarray(im.convert('RGBA')).copy()
  groups[(e['slot'],e['outer'],e['inner'])].append((e,arr))
 font=ImageFont.truetype(str(b.FONT),16);pixels=0
 for key,edits in sorted(groups.items()):
  s,o,i=key;oa,oz=origloc[s][(o,i)];na,nz=outloc[s][(o,i)];orig=original[s][oa:oz];new=output[s][na:nz];m=b.decode_blob(orig);n=b.decode_blob(new);size=m['pixel_bytes']
  if orig[:0x160]!=new[:0x160] or orig[0x160+size:]!=new[0x160+size:]:raise ValueError('original commands or CLUT changed '+str(key))
  cover=np.zeros((m['height'],m['width']),dtype=bool)
  for e,src in edits:
   x0,y0,x1,y1=e['box_inclusive'];box=np.s_[y0:y1+1,x0:x1+1];cover[box]=True
   expected,rgba,err,_,_=b.quantize(src,m['palette'],m['index'][box])
   if not np.array_equal(expected,n['index'][box]):raise ValueError('PNG roundtrip mismatch '+e['id'])
   actual=n['palette'][n['index'][box]]
   if not np.array_equal(actual,rgba):raise ValueError('decoded PNG mismatch '+e['id'])
   b.comparison(src,actual,e['id'],OUT/e['comparison'],font);pixels+=src.shape[0]*src.shape[1]
  if not np.array_equal(m['index'][~cover],n['index'][~cover]):raise ValueError('non-covered original pixel changed '+str(key))
 for s in slots:
  for key,(a,z) in outloc[s].items():
   if (s,*key) not in groups:
    c,d=b.locations(current[s])[key]
    if output[s][a:z]!=current[s][c:d]:raise ValueError('other texture changed '+str((s,key)))
 for part,s in ((2,2),(3,4),(4,5)):
  import struct
  a,z=struct.unpack_from('<II',output[154],8+part*4)
  if output[154][a:z]!=output[s]:raise ValueError('embedded mismatch')
 # Both Start prompts remain restored.
 orig9=b.decode_blob(original[9][slice(*origloc[9][(0,0)])]);new9=b.decode_blob(output[9][slice(*outloc[9][(0,0)])])
 if not np.array_equal(orig9['index'][165:211,50:461],new9['index'][165:211,50:461]):raise ValueError('slot9 start button changed')
 a,z=origloc[153][(1,0)];c,d=outloc[153][(1,0)]
 if original[153][a:z]!=output[153][c:d]:raise ValueError('slot153 start button changed')
 print('verified PNGs',len(metadata['entries']),'textures',len(groups),'pixels',pixels,'palettes and commands exactly original; mirrors matched; start restored',flush=True)
# One overview image, plus exact per-image previews.
entries=metadata['entries'];cols=3;cellw=520;cellh=155;rows=(len(entries)+cols-1)//cols
canvas=Image.new('RGB',(cellw*cols,rows*cellh),'white');draw=ImageDraw.Draw(canvas);small=ImageFont.truetype(str(b.FONT),14)
for i,e in enumerate(entries):
 x=(i%cols)*cellw;y=(i//cols)*cellh
 with Image.open(OUT/e['comparison']) as im:
  image=im.convert('RGB');image.thumbnail((cellw-8,cellh-24),Image.Resampling.LANCZOS);canvas.paste(image,(x,y+20))
 draw.text((x+3,y+1),e['id'],font=small,fill='black')
canvas.save(OUT/'颜色对比图/191张色彩对比总览.png',optimize=True)
print('overview saved',flush=True)
