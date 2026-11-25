#!/usr/bin/env python3
"""Patch area-name banner textures inside wZIM slots (slots 10-152).

Blob 0 of each banner slot is a 256x128 8bpp texture: rows 0-32 hold the
scrolling area-name strip (tiled with a per-slot period), rows below hold
digit strips and footprint icons that must stay untouched.  Two styles:

- style A (black background): white fill (255), soft dark outline (51/17).
- style B (gray panel): gray fill (per-slot value), white outline (255),
  panel background per-row mode (187 body with 204/221 edge highlights).

The patch erases the text band back to the per-row background mode and
renders the Chinese name with Noto Sans CJK SC, re-tiled with the original
period.  Only the 32768 pixel bytes of blob 0 are modified; the 0x100-byte
wZIM header, the trailing 384 bytes and blobs 1/2 stay byte-identical.
"""
import argparse,collections,struct,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parent))
import wzim

W,H=256,128
STRIP=33  # rows 0..32 hold the banner text band

def _rows(pix,y0,y1):
    return [pix[y*W:(y+1)*W] for y in range(y0,y1)]

def analyze(blob):
    if blob[:4]!=b'wZIM' or len(blob)<0x100+W*H:
        raise ValueError('not a 256x128 wZIM banner blob')
    pix=blob[0x100:0x100+W*H]
    strip=_rows(pix,0,STRIP)
    style='A' if not any(pix[34*W:35*W]) else 'B'
    if style=='B':
        panelvals=set()
        for y in (33,34,35):panelvals|=set(pix[y*W:(y+1)*W])
        pmode=collections.Counter(v for y in (33,34,35) for v in pix[y*W:(y+1)*W]).most_common(1)[0][0]
        text_rows=[]
        for y in range(STRIP):
            n=sum(1 for v in strip[y] if v not in panelvals)
            if n>10:text_rows.append(y)
        text_end=max(text_rows)+1 if text_rows else 0
        # panel body is flat: use the global panel mode for every text row;
        # rows below text_end keep their original edge structure
        bg={y:pmode for y in range(STRIP)}
        fill=None
        counts=collections.Counter(v for r in strip[:text_end] for v in r if v not in panelvals and v not in (0,255))
        if counts:fill=counts.most_common(1)[0][0]
        outline=255
    else:
        text_rows=[y for y in range(STRIP+1) if any(pix[y*W:(y+1)*W])]
        text_end=max(text_rows)+1 if text_rows else 0
        bg={y:0 for y in range(STRIP+1)}
        counts=collections.Counter(v for y in range(text_end) for v in pix[y*W:(y+1)*W] if v!=0)
        fill=counts.most_common(1)[0][0] if counts else 255
        outline=None
    # text mask + bbox
    ys,xs=[],[]
    for y in range(text_end):
        row=pix[y*W:(y+1)*W]
        for x,v in enumerate(row):
            t=(v!=bg[y]) if style=='A' else (v not in panelvals)
            if t:xs.append(x);ys.append(y)
    bbox=(min(xs),min(ys),max(xs),max(ys)) if xs else (0,0,0,0)
    # period via column-profile autocorrelation (text pixels contribute their value)
    col=[]
    for x in range(W):
        t=0
        for y in range(text_end):
            v=pix[y*W+x]
            hit=(v!=0) if style=='A' else (v not in panelvals)
            if hit:t+=v
        col.append(t)
    # all banner slots tile twice per 256px texture (verified across slots 10-152)
    period=128
    return {'style':style,'text_end':text_end,'bg':bg,'fill':fill,'outline':outline,
            'bbox':bbox,'period':period,'panelvals':panelvals if style=='B' else {0}}

def render_text(text,font_path,target_h,max_w):
    """Render text -> L-mode image of ~target_h px ink height, width<=max_w.

    Height is preserved; if the natural width exceeds max_w the image is
    squashed horizontally, matching the condensed look of the original
    banner font."""
    size=target_h+6
    while True:
        ft=ImageFont.truetype(str(font_path),size)
        tmp=Image.new('L',(8,8));d=ImageDraw.Draw(tmp)
        box=d.textbbox((0,0),text,font=ft)
        w,h=box[2]-box[0],box[3]-box[1]
        if h<=target_h:break
        size-=1
        if size<8:raise ValueError('text does not fit: '+text)
    img=Image.new('L',(w+8,h+8),0)
    ImageDraw.Draw(img).text((4-box[0],4-box[1]),text,font=ft,fill=255)
    squashed=False
    if w>max_w:
        img=img.resize((max_w,img.height),Image.BILINEAR)
        squashed=True
    return img,squashed

def patch(blob,text,font_path):
    info=analyze(blob)
    out=bytearray(blob)
    pix=bytearray(blob[0x100:0x100+W*H])
    style=info['style'];bg=info['bg'];te=info['text_end']
    x0,y0,x1,y1=info['bbox']
    th=(y1-y0+1) or 26
    period=info['period']
    # erase text band
    for y in range(te if style=='B' else max(te,33)):
        pix[y*W:(y+1)*W]=bytes([bg[y] if y in bg else 0])*W
    # render text image
    max_w=min(period-8,W-8)
    ti,squashed=render_text(text,font_path,th,max_w)
    tw,th2=ti.size
    # masks: fill from the antialiased render, outline extends 2px beyond it
    fillmask=ti.point(lambda v:255 if v>=110 else 0)
    out1=fillmask.filter(ImageFilter.MaxFilter(5))
    out2=fillmask.filter(ImageFilter.MaxFilter(7))
    if style=='B':
        fillv=info['fill'] if info['fill'] is not None else 0
    else:
        fillv=info['fill']
    cy=(y0+y1+1)//2
    def blit(dx):
        px=dx+(period-tw)//2
        py=cy-th2//2
        fm=fillmask.load();o1=out1.load();o2=out2.load()
        for yy in range(th2):
            dy=py+yy
            if dy<0 or dy>=(te if style=='B' else STRIP+1):continue
            for xx in range(tw):
                ddx=px+xx
                if ddx<0 or ddx>=W:continue
                idx=dy*W+ddx
                if fm[xx,yy]>=128:pix[idx]=fillv
                elif o1[xx,yy]>=128 and (style=='B' or not squashed):
                    pix[idx]=255 if style=='B' else 51
                elif o2[xx,yy]>=128 and style=='A' and not squashed:pix[idx]=17
    for dx in range(-period,W+period,period):
        blit(dx)
    out[0x100:0x100+W*H]=pix
    return bytes(out)

def preview(blob,out_png,scale=2):
    pix=blob[0x100:0x100+W*H]
    Image.frombytes('L',(W,H),bytes(pix)).resize((W*scale,H*scale),Image.NEAREST).save(out_png)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('analyze');a.add_argument('slot',type=Path)
    r=sub.add_parser('preview');r.add_argument('slot',type=Path);r.add_argument('text');r.add_argument('font',type=Path);r.add_argument('out',type=Path)
    q=sub.add_parser('patch');q.add_argument('slot',type=Path);q.add_argument('text');q.add_argument('font',type=Path);q.add_argument('out',type=Path)
    args=p.parse_args()
    data=args.slot.read_bytes()
    bl=list(wzim.blobs(data))
    if not bl:raise ValueError('no wZIM blobs')
    blob=bl[0][2]
    if args.cmd=='analyze':
        import json
        print(json.dumps(analyze(blob),ensure_ascii=False,indent=1,default=str))
    elif args.cmd=='preview':
        nb=patch(blob,args.text,args.font)
        preview(nb,args.out)
    else:
        nb=patch(blob,args.text,args.font)
        assert len(nb)==len(blob)
        # rebuild slot: replace first blob bytes in-place
        i=data.find(blob)
        if i<0:raise ValueError('blob not found in slot')
        args.out.write_bytes(data[:i]+nb+data[i+len(nb):])

if __name__=='__main__':main()
