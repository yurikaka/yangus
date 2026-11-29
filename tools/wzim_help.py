#!/usr/bin/env python3
"""Patch known 4-bit help labels while preserving button icons and GIF data."""
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import wzim

ROOT = Path(__file__).resolve().parents[1]
OFFSET = 0x160


def patch_blob(blob, labels, font_path):
    if blob[:4] != b'wZIM':
        raise ValueError('invalid wZIM')
    width, height = struct.unpack_from('<II', blob, 0x120)
    length = struct.unpack_from('<I', blob, 0x34)[0]
    if width * height != length * 2 or len(blob) < OFFSET + length:
        raise ValueError('not a supported 4-bit texture')
    source = blob[OFFSET:OFFSET + length]
    pixels = bytes(q * 17 for z in source for q in (z & 15, z >> 4))
    image = Image.frombytes('L', (width, height), pixels)
    draw = ImageDraw.Draw(image)
    for e in labels:
        x0, y0, x1, y1 = e['box']
        if not (0 <= x0 < x1 < width and 0 <= y0 < y1 < height):
            raise ValueError('label outside texture')
        bg = e.get('background', 11)
        if not 0 <= bg <= 15:
            raise ValueError('invalid background')
        face = ImageFont.truetype(str(font_path), y1 - y0 - 3)
        text = e['translation']
        bbox = face.getbbox(text)
        ink = Image.new('L', (bbox[2] - bbox[0] + 4, bbox[3] - bbox[1] + 4))
        ImageDraw.Draw(ink).text((2 - bbox[0], 2 - bbox[1]), text, font=face, fill=255)
        ratio = min(1, (x1 - x0 - 3) / ink.width, (y1 - y0 - 3) / ink.height)
        if ratio < 1:
            ink = ink.resize((max(1, int(ink.width * ratio)), max(1, int(ink.height * ratio))), Image.Resampling.LANCZOS)
        draw.rectangle((x0, y0, x1, y1), fill=bg * 17)
        image.paste(17, (x0 + (x1 - x0 + 1 - ink.width)//2,
                         y0 + (y1 - y0 + 1 - ink.height)//2), ink)
    values = bytes((v * 15 + 127) // 255 for v in image.tobytes())
    packed = bytes(values[i] | values[i + 1] << 4 for i in range(0, len(values), 2))
    out = bytearray(blob)
    out[OFFSET:OFFSET + length] = packed
    return bytes(out)


def patch_slot(data, labels, font_path):
    original = bytes(data)
    out = bytearray(data)
    by_image = {e['image'] for e in labels}
    found = set()
    for outer, inner, blob in wzim.blobs(original):
        if outer not in by_image:
            continue
        if inner or outer in found:
            raise ValueError('unexpected help image layout')
        offset = original.find(blob)
        if offset < 0 or original.find(blob, offset + 1) != -1:
            raise ValueError('ambiguous help image')
        out[offset:offset + len(blob)] = patch_blob(blob, [e for e in labels if e['image'] == outer], font_path)
        found.add(outer)
    if found != by_image:
        raise ValueError('missing help image')
    return bytes(out)


if __name__ == '__main__':
    import argparse, json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path); p.add_argument('output', type=Path)
    p.add_argument('--labels', type=Path, default=ROOT/'translation/help_image_labels.json')
    p.add_argument('--font', type=Path, default=ROOT/'fonts/NotoSansSC-wght500.ttf')
    a = p.parse_args()
    result = patch_slot(a.source.read_bytes(), json.loads(a.labels.read_text()), a.font)
    with a.output.open('xb') as f:
        f.write(result)
