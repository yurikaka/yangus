#!/usr/bin/env python3
"""Read-only decoder for the game's wZIM image containers.

Container layout (shared by binary slots 2/4/5/9-153 and 4732/4737):

- outer table: u32 count N, u32 0x40, u32 0x40, then N u32 offsets.
  Each offset points at either a wZIM blob (slots 4732/4737) or an inner
  table (other slots) whose own u32 count M, u32 0x40, u32 0x40 header is
  followed by M u32 offsets to wZIM blobs; a trailing all-zero entry pads
  the inner table to the 2048-byte alignment.
- wZIM blob: 0x100-byte header starting with 'wZIM' followed by data.
  Observed header fields (little-endian u32):
    +0x04 0x64 (header size 0x100? constant)
    +0x28 width/height code: ((w_exp? <<16) | h_exp?) -- actually
      value 0xWH0H0W... see decode(): width = hi16, height = lo16 of the
      packed pair (hi16<<16|lo16); e.g. 0x10002 -> 2x1? No: the packed
      value decodes as (w_log2? ) -- we simply report the packed values;
      data length equals the pixel count implied by the block geometry,
      and for the large slots the rest after 0x100 holds 8bpp pixels plus
      a 1024-byte palette whose location varies (see reports/wzim_format.md).

This module only *locates and slices* blobs; pixel layout is per-family
and documented in reports/wzim_format.md.
"""
import struct

def outer_offsets(data):
    n, = struct.unpack_from('<I', data, 0)
    if not 0 < n < 500:
        raise ValueError('unexpected outer count %d' % n)
    h2, h3 = struct.unpack_from('<II', data, 4)
    if h2 != h3 or 8 + n * 4 > len(data):
        raise ValueError('unexpected outer header')
    return [struct.unpack_from('<I', data, 8 + i * 4)[0] for i in range(n)]

def blobs(data):
    """Yield (outer_index, inner_index, blob_bytes)."""
    offs = outer_offsets(data)
    for i, a in enumerate(offs):
        b = offs[i + 1] if i + 1 < len(offs) else len(data)
        seg = data[a:b]
        if seg[:4] == b'wZIM':
            yield i, 0, seg
            continue
        if len(seg) < 8:
            continue
        m, = struct.unpack_from('<I', seg, 0)
        if not 0 < m < 2000 or 8 + m * 4 > len(seg):
            continue
        oo = [struct.unpack_from('<I', seg, 8 + j * 4)[0] for j in range(m)]
        for j, x in enumerate(oo):
            y = oo[j + 1] if j + 1 < m else len(seg)
            if x + 4 <= len(seg) and seg[x:x + 4] == b'wZIM':
                yield i, j, seg[x:y]

def header(blob):
    if blob[:4] != b'wZIM' or len(blob) < 0x40:
        raise ValueError('not wZIM')
    f = struct.unpack_from('<13I', blob, 4)
    return {'consts': f[:8], 'size_code': f[8], 'area_code': f[9], 'data_len': f[11]}
