#!/usr/bin/env python3
"""Patch the two Japanese status labels in the 8-bit HUD texture."""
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
    length, = struct.unpack_from('<I', blob, 0x34)
    if (width, height) != (256, 256) or length != width * height or len(blob) < OFFSET + length:
        raise ValueError('unsupported HUD texture layout')
    image = Image.frombytes('L', (width, height), blob[OFFSET:OFFSET + length])
    draw = ImageDraw.Draw(image)
    for entry in labels:
        x0, y0, x1, y1 = entry['box']
        if not (0 <= x0 < x1 < width and 0 <= y0 < y1 < height):
            raise ValueError('invalid HUD label bounds')
        face = ImageFont.truetype(str(font_path), y1 - y0 - 2)
        box = face.getbbox(entry['translation'])
        mask = Image.new('L', (box[2] - box[0] + 4, box[3] - box[1] + 4))
        ImageDraw.Draw(mask).text((2 - box[0], 2 - box[1]), entry['translation'], font=face, fill=255)
        ratio = min(1, (x1 - x0 - 1) / mask.width, (y1 - y0 - 1) / mask.height)
        if ratio < 1:
            mask = mask.resize((max(1, int(mask.width * ratio)), max(1, int(mask.height * ratio))), Image.Resampling.LANCZOS)
        draw.rectangle((x0, y0, x1, y1), fill=0)
        image.paste(255, (x0 + (x1 - x0 + 1 - mask.width)//2,
                          y0 + (y1 - y0 + 1 - mask.height)//2), mask)
    out = bytearray(blob)
    out[OFFSET:OFFSET + length] = image.tobytes()
    return bytes(out)


def patch_slot(data, labels, font_path):
    original = bytes(data)
    blobs = list(wzim.blobs(original))
    if len(blobs) != 1 or blobs[0][:2] != (0, 0):
        raise ValueError('unexpected HUD container')
    blob = blobs[0][2]
    at = original.find(blob)
    if at < 0 or original.find(blob, at + 1) != -1:
        raise ValueError('ambiguous HUD image')
    return original[:at] + patch_blob(blob, labels, font_path) + original[at + len(blob):]


if __name__ == '__main__':
    import argparse, json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path); parser.add_argument('output', type=Path)
    parser.add_argument('--labels', type=Path, default=ROOT/'translation/hud_image_labels.json')
    parser.add_argument('--font', type=Path, default=ROOT/'fonts/NotoSansSC-wght500.ttf')
    args = parser.parse_args()
    result = patch_slot(args.source.read_bytes(), json.loads(args.labels.read_text()), args.font)
    with args.output.open('xb') as f:
        f.write(result)
