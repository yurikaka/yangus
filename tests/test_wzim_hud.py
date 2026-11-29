import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import wzim_hud


class HudTests(unittest.TestCase):
    def test_only_selected_pixels_change(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 65536 + 64))
        blob[0x100:0x160] = bytes(range(96))
        struct.pack_into('<II', blob, 0x120, 256, 256)
        struct.pack_into('<I', blob, 0x34, 65536)
        labels = json.loads((ROOT/'translation/hud_image_labels.json').read_text())
        out = wzim_hud.patch_blob(bytes(blob), labels, ROOT/'fonts/NotoSansSC-wght500.ttf')
        self.assertEqual(out[:0x160], blob[:0x160])
        self.assertEqual(out[0x160 + 65536:], blob[0x160 + 65536:])
        for pos, (before, after) in enumerate(zip(blob[0x160:0x160 + 65536], out[0x160:0x160 + 65536])):
            if before != after:
                x, y = pos % 256, pos // 256
                self.assertTrue(any(e['box'][0] <= x <= e['box'][2] and e['box'][1] <= y <= e['box'][3] for e in labels))


if __name__ == '__main__':
    unittest.main()
