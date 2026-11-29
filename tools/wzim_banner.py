#!/usr/bin/env python3
"""Replace area-name text in 512x128, 4-bit wZIM banner textures.

Preserve the GIF transfer commands, palette, other images and rows below the
name. The image repeats at a 256-pixel interval. Runtime tests of all areas
and hardware are still required.
"""
import argparse
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont
import wzim
import wzim_4bit

WIDTH, HEIGHT = 512, 128
TEXT_ROWS = 33
PERIOD = 256


def analyze(blob):
    pixels = wzim_4bit.decode(blob)
    # Row 34 has no name ink. Black style has a transparent black backdrop;
    # the other family has a grey panel, typically palette index 11 or 12.
    bg = Counter(pixels[34 * WIDTH:35 * WIDTH]).most_common(1)[0][0]
    return {'style': 'A' if bg == 0 else 'B', 'background': bg,
            'width': WIDTH, 'height': HEIGHT, 'period': PERIOD,
            'pixel_offset': wzim_4bit.PLANE_OFFSET}


def patch(blob, text, font_path):
    if not text:
        raise ValueError('banner text must not be empty')
    info = analyze(blob)
    original = wzim_4bit.decode(blob)
    # Render the entire name within the original 33-pixel name strip.
    face = ImageFont.truetype(str(font_path), 27)
    box = face.getbbox(text)
    ink = Image.new('L', (box[2] - box[0] + 8, box[3] - box[1] + 8), 0)
    ImageDraw.Draw(ink).text((4 - box[0], 4 - box[1]), text, font=face, fill=255)
    if ink.width > PERIOD - 8:
        ink = ink.resize((PERIOD - 8, ink.height), Image.Resampling.LANCZOS)
    if ink.height > TEXT_ROWS:
        ink = ink.resize((ink.width, TEXT_ROWS), Image.Resampling.LANCZOS)
    img = Image.frombytes('L', (WIDTH, HEIGHT), bytes(value * 17 for value in original))
    bg = 0 if info['style'] == 'A' else info['background'] * 17
    ImageDraw.Draw(img).rectangle((0, 0, WIDTH - 1, TEXT_ROWS - 1), fill=bg)
    outline = ink.filter(ImageFilter.MaxFilter(5))
    for dx in range(-PERIOD, WIDTH + PERIOD, PERIOD):
        pos = (dx + (PERIOD - ink.width) // 2, (TEXT_ROWS - ink.height) // 2)
        if info['style'] == 'A':
            img.paste(51, pos, outline)
            img.paste(255, pos, ink)
        else:
            img.paste(255, pos, outline)
            img.paste(0, pos, ink)
    pixels = bytes((v * 15 + 127) // 255 for v in img.tobytes())
    if pixels[TEXT_ROWS * WIDTH:] != original[TEXT_ROWS * WIDTH:]:
        raise ValueError('modified pixels below the name strip')
    result = wzim_4bit.encode(blob, pixels)
    if result[:wzim_4bit.PLANE_OFFSET] != blob[:wzim_4bit.PLANE_OFFSET]:
        raise ValueError('modified texture transfer commands')
    return result


def preview(blob, out_png, scale=2):
    img = Image.frombytes('L', (WIDTH, HEIGHT),
                          bytes(v * 17 for v in wzim_4bit.decode(blob)))
    img.resize((WIDTH * scale, HEIGHT * scale), Image.Resampling.NEAREST).save(out_png)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('analyze'); a.add_argument('slot', type=Path)
    r = sub.add_parser('preview'); r.add_argument('slot', type=Path); r.add_argument('text'); r.add_argument('font', type=Path); r.add_argument('out', type=Path)
    q = sub.add_parser('patch'); q.add_argument('slot', type=Path); q.add_argument('text'); q.add_argument('font', type=Path); q.add_argument('out', type=Path)
    args = parser.parse_args()
    data = args.slot.read_bytes()
    blobs = list(wzim.blobs(data))
    if not blobs:
        raise ValueError('no wZIM blobs')
    blob = blobs[0][2]
    if args.cmd == 'analyze':
        import json
        print(json.dumps(analyze(blob), ensure_ascii=False, indent=2))
        return
    translated = patch(blob, args.text, args.font)
    if args.cmd == 'preview':
        preview(translated, args.out)
    else:
        index = data.find(blob)
        if index < 0 or data.find(blob, index + 1) != -1:
            raise ValueError('first blob must be uniquely located')
        args.out.write_bytes(data[:index] + translated + data[index + len(blob):])


if __name__ == '__main__':
    main()
