#!/usr/bin/env python3
"""Patch the identified 32x32 status text icons, retaining their palettes."""
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import wzim

ROOT = Path(__file__).resolve().parents[1]
OFFSET = 0x160


def patch_blob(blob, entry, font_path):
    if blob[:4] != b'wZIM' or struct.unpack_from('<II', blob, 0x120) != (32, 32) or struct.unpack_from('<I', blob, 0x34)[0] != 512:
        raise ValueError('unsupported status icon')
    face = ImageFont.truetype(str(font_path), 17)
    box = face.getbbox(entry['translation'])
    ink = Image.new('L', (box[2]-box[0]+4, box[3]-box[1]+4))
    ImageDraw.Draw(ink).text((2-box[0], 2-box[1]), entry['translation'], font=face, fill=255)
    ratio = min(1, 30/ink.width, 30/ink.height)
    if ratio < 1:
        ink = ink.resize((max(1, int(ink.width*ratio)), max(1, int(ink.height*ratio))), Image.Resampling.LANCZOS)
    mask = ink.point(lambda x: 255 if x >= 128 else 0)
    outline = mask.filter(ImageFilter.MaxFilter(3))
    result = bytearray([entry['transparent']] * 1024)
    ox = (32 - ink.width)//2; oy = (32 - ink.height)//2
    for y in range(ink.height):
        for x in range(ink.width):
            pos = (oy + y)*32 + ox + x
            if mask.getpixel((x,y)): result[pos] = entry['ink']
            elif outline.getpixel((x,y)): result[pos] = entry['outline']
    packed = bytes(result[i] | result[i+1] << 4 for i in range(0,1024,2))
    out = bytearray(blob); out[OFFSET:OFFSET+512] = packed
    return bytes(out)


def patch_slot(data, labels, font_path):
    source = bytes(data); result = bytearray(source); found = set()
    for outer, inner, blob in wzim.blobs(source):
        entries = [e for e in labels if e['image'] == outer]
        if not entries: continue
        if inner or len(entries) != 1 or outer in found: raise ValueError('unexpected status icon layout')
        offset = source.find(blob)
        if offset < 0 or source.find(blob, offset+1) != -1: raise ValueError('ambiguous status icon')
        result[offset:offset+len(blob)] = patch_blob(blob, entries[0], font_path)
        found.add(outer)
    if found != {e['image'] for e in labels}: raise ValueError('missing icon')
    return bytes(result)


if __name__ == '__main__':
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--labels',type=Path,default=ROOT/'translation/status_icon_labels.json');p.add_argument('--font',type=Path,default=ROOT/'fonts/NotoSansSC-wght500.ttf');a=p.parse_args()
    with a.output.open('xb') as f:f.write(patch_slot(a.source.read_bytes(),json.loads(a.labels.read_text()),a.font))
