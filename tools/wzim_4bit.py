#!/usr/bin/env python3
"""Read and write linear low-nibble-first 4-bit wZIM pixel planes.

This only handles the experimentally verified 512x128 area-name family.
It deliberately does not infer that every byte in a plane can be edited:
runtime safety of generated textures remains under investigation.
"""
from pathlib import Path

WIDTH = 512
HEIGHT = 128
# The first 0x160 bytes contain wZIM metadata and PS2 GIF transfer commands.
# Overwriting bytes 0x100..0x15f corrupts the transfer and can hang the game.
PLANE_OFFSET = 0x160
PLANE_BYTES = WIDTH * HEIGHT // 2


def decode(blob):
    if blob[:4] != b'wZIM' or len(blob) < PLANE_OFFSET + PLANE_BYTES:
        raise ValueError('not a complete area-name wZIM image')
    pixels = blob[PLANE_OFFSET:PLANE_OFFSET + PLANE_BYTES]
    return bytes(n for byte in pixels for n in (byte & 15, byte >> 4))


def encode(blob, pixels):
    decode(blob)  # Validate the input envelope before modifying it.
    if len(pixels) != WIDTH * HEIGHT or any(value > 15 for value in pixels):
        raise ValueError('expected a 512x128 plane of 4-bit values')
    packed = bytes(pixels[i] | (pixels[i + 1] << 4)
                   for i in range(0, len(pixels), 2))
    out = bytearray(blob)
    out[PLANE_OFFSET:PLANE_OFFSET + PLANE_BYTES] = packed
    return bytes(out)


def preview(blob, output):
    from PIL import Image
    image = Image.frombytes('L', (WIDTH, HEIGHT), bytes(v * 17 for v in decode(blob)))
    image.save(Path(output))
