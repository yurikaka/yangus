#!/usr/bin/env python3
"""Experimental indexed title overlays preserving original palettes and GIF data."""
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import wzim

ROOT = Path(__file__).resolve().parents[1]
OFFSET = 0x160


def patch_blob(blob, spec, font_path):
    if blob[:4] != b'wZIM':
        raise ValueError('invalid title texture')
    width, height = struct.unpack_from('<II', blob, 0x120)
    size, = struct.unpack_from('<I', blob, 0x34)
    bits = spec.get('bits', 8)
    if bits not in (4, 8) or size * (8 // bits) != width * height or len(blob) < OFFSET + size:
        raise ValueError('unsupported title texture')
    source = blob[OFFSET:OFFSET + size]
    pixels = bytearray(source if bits == 8 else (v for byte in source for v in (byte & 15, byte >> 4)))
    for rect in spec['clear']:
        x0, y0, x1, y1 = rect
        if not (0 <= x0 <= x1 < width and 0 <= y0 <= y1 < height):
            raise ValueError('title clear box out of bounds')
        for y in range(y0, y1 + 1):
            pixels[y * width + x0:y * width + x1 + 1] = bytes([spec['transparent']]) * (x1 - x0 + 1)
    for entry in spec['text']:
        x0, y0, x1, y1 = entry['box']
        if not any(a <= x0 <= x1 <= c and b <= y0 <= y1 <= d for a,b,c,d in spec['clear']):
            raise ValueError('text box is not inside cleared area')
        face = ImageFont.truetype(str(font_path), max(8, y1 - y0 - 5))
        bbox = face.getbbox(entry['translation'])
        ink = Image.new('L', (bbox[2] - bbox[0] + 6, bbox[3] - bbox[1] + 6))
        ImageDraw.Draw(ink).text((3 - bbox[0], 3 - bbox[1]), entry['translation'], font=face, fill=255)
        ratio = min(1, (x1 - x0 - 1) / ink.width, (y1 - y0 - 1) / ink.height)
        if ratio < 1:
            ink = ink.resize((max(1, int(ink.width * ratio)), max(1, int(ink.height * ratio))), Image.Resampling.LANCZOS)
        ink = ink.point(lambda v: 255 if v >= 128 else 0)
        outline = ink.filter(ImageFilter.MaxFilter(5))
        x = x0 + (x1 - x0 + 1 - ink.width)//2
        y = y0 + (y1 - y0 + 1 - ink.height)//2
        for dy in range(ink.height):
            for dx in range(ink.width):
                pos = (y + dy) * width + x + dx
                if ink.getpixel((dx, dy)):
                    pixels[pos] = spec['white'] if entry.get('ink') == 'white' else spec['black']
                elif outline.getpixel((dx, dy)):
                    pixels[pos] = spec['black'] if entry.get('ink') == 'white' else spec['white']
    out = bytearray(blob)
    packed = pixels if bits == 8 else bytes(pixels[i] | pixels[i+1] << 4 for i in range(0, len(pixels), 2))
    out[OFFSET:OFFSET + size] = packed
    return bytes(out)


def patch_slot(data, specs, font_path):
    original = bytes(data); result = bytearray(data); found = set()
    for outer, inner, blob in wzim.blobs(original):
        if str(outer) not in specs:
            continue
        if inner or outer in found:
            raise ValueError('unexpected title texture layout')
        at = original.find(blob)
        if at < 0 or original.find(blob, at + 1) != -1:
            raise ValueError('ambiguous title texture')
        result[at:at + len(blob)] = patch_blob(blob, specs[str(outer)], font_path)
        found.add(outer)
    if found != {int(n) for n in specs}:
        raise ValueError('missing title textures')
    return bytes(result)


if __name__ == '__main__':
    import argparse, json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path); p.add_argument('output', type=Path); p.add_argument('--slot', required=True)
    p.add_argument('--manifest', type=Path, default=ROOT/'translation/title_image_labels.json')
    p.add_argument('--font', type=Path, default=ROOT/'fonts/NotoSansSC-wght500.ttf')
    a = p.parse_args()
    data = patch_slot(a.source.read_bytes(), json.loads(a.manifest.read_text())[a.slot], a.font)
    with a.output.open('xb') as f:
        f.write(data)
