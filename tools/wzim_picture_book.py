#!/usr/bin/env python3
"""Patch the 18 dungeon names in slot 5's 4-bit texture atlas.

The source has two adjacent copies of each name.  Only images 1–3 are
handled; other atlas images contain symbols and text that need separate work.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import wzim
import wzim_4bit
import wzim_help

ROOT = Path(__file__).resolve().parents[1]


def patch_blob(blob, names, font_path, background):
    if len(names) != 6 or background not in (9, 14):
        raise ValueError('expected six names and a known atlas background')
    original = wzim_4bit.decode(blob)
    image = Image.frombytes('L', (512, 128), bytes(v * 17 for v in original))
    draw = ImageDraw.Draw(image)
    face = ImageFont.truetype(str(font_path), 17)
    for row, name in enumerate(names):
        y0 = row * 21
        draw.rectangle((0, y0, 511, y0 + 20), fill=background * 17)
        bbox = face.getbbox(name)
        ink = Image.new('L', (bbox[2] - bbox[0] + 4, bbox[3] - bbox[1] + 4))
        ImageDraw.Draw(ink).text((2 - bbox[0], 2 - bbox[1]), name, font=face, fill=255)
        if ink.width > 246 or ink.height > 20:
            ratio = min(246 / ink.width, 20 / ink.height)
            ink = ink.resize((max(1, int(ink.width * ratio)), max(1, int(ink.height * ratio))), Image.Resampling.LANCZOS)
        for x in (0, 256):
            image.paste(0, (x + 3, y0 + (21 - ink.height) // 2), ink)
    pixels = bytes((v * 15 + 127) // 255 for v in image.tobytes())
    if pixels[126 * 512:] != original[126 * 512:]:
        raise ValueError('changed rows below dungeon names')
    out = wzim_4bit.encode(blob, pixels)
    if out[:wzim_4bit.PLANE_OFFSET] != blob[:wzim_4bit.PLANE_OFFSET]:
        raise ValueError('changed texture transfer metadata')
    return out


def patch_labels(blob, labels, font_path):
    original = wzim_4bit.decode(blob)
    image = Image.frombytes('L', (512, 128), bytes(v * 17 for v in original))
    draw = ImageDraw.Draw(image)
    for entry in labels:
        x0, y0, x1, y1 = entry['box']
        if not (0 <= x0 < x1 < 256 and 0 <= y0 < y1 < 128):
            raise ValueError('invalid atlas label bounds')
        name = entry['translation']
        face = ImageFont.truetype(str(font_path), y1 - y0 - 1)
        bbox = face.getbbox(name)
        ink = Image.new('L', (bbox[2] - bbox[0] + 2, bbox[3] - bbox[1] + 2))
        ImageDraw.Draw(ink).text((1 - bbox[0], 1 - bbox[1]), name, font=face, fill=255)
        ratio = min(1, (x1 - x0 - 1) / ink.width, (y1 - y0 - 1) / ink.height)
        if ratio < 1:
            ink = ink.resize((max(1, int(ink.width * ratio)), max(1, int(ink.height * ratio))), Image.Resampling.LANCZOS)
        for dx in (0, 256):
            background = entry.get('background', 14)
            if not 0 <= background <= 15:
                raise ValueError('invalid atlas background')
            draw.rectangle((x0 + dx, y0, x1 + dx, y1), fill=background * 17)
            image.paste(0, (x0 + dx + (x1 - x0 + 1 - ink.width) // 2,
                            y0 + (y1 - y0 + 1 - ink.height) // 2), ink)
    result = wzim_4bit.encode(blob, bytes((v * 15 + 127) // 255 for v in image.tobytes()))
    if result[:wzim_4bit.PLANE_OFFSET] != blob[:wzim_4bit.PLANE_OFFSET]:
        raise ValueError('changed texture transfer metadata')
    return result


def patch_slot(data, manifest, font_path, labels=None):
    original = bytes(data)
    out = bytearray(original)
    found = set()
    label_images = {e.get('image', 4) for e in (labels or [])}
    if not label_images <= {4, 9}:
        raise ValueError('unsupported picture-book label image')
    for outer, inner, blob in wzim.blobs(original):
        if str(outer) not in manifest and outer not in label_images:
            continue
        if inner != 0 or outer in found:
            raise ValueError('unexpected atlas layout')
        offset = original.find(blob)
        if offset < 0 or original.find(blob, offset + 1) != -1:
            raise ValueError('ambiguous atlas image location')
        if outer == 4:
            result = patch_labels(blob, [e for e in labels if e.get('image', 4) == 4], font_path)
        elif outer == 9:
            result = wzim_help.patch_blob(blob, [e for e in labels if e.get('image', 4) == 9], font_path)
        else:
            result = patch_blob(blob, manifest[str(outer)], font_path, 14 if outer == 1 else 9)
        out[offset:offset + len(blob)] = result
        found.add(outer)
    if found != ({int(key) for key in manifest} | label_images):
        raise ValueError('atlas images missing')
    return bytes(out)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'translation/picture_book_dungeons.json')
    parser.add_argument('--font', type=Path, default=ROOT / 'fonts/NotoSansSC-wght500.ttf')
    parser.add_argument('--labels', type=Path)
    args = parser.parse_args()
    labels = json.loads(args.labels.read_text()) if args.labels else None
    output = patch_slot(args.source.read_bytes(), json.loads(args.manifest.read_text()), args.font, labels)
    with args.output.open('xb') as f:
        f.write(output)
