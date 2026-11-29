import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import wzim_help


class HelpImageTests(unittest.TestCase):
    def test_only_labels_change_and_gif_commands_are_preserved(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 32768 + 128))
        blob[0x100:0x160] = bytes(range(96))
        struct.pack_into('<II', blob, 0x120, 256, 256)
        struct.pack_into('<I', blob, 0x34, 32768)
        blob[0x160:0x160 + 32768] = bytes([0xbb]) * 32768
        labels = [x for x in json.loads((ROOT / 'translation/help_image_labels.json').read_text()) if x['image'] == 2]
        out = wzim_help.patch_blob(bytes(blob), labels, ROOT/'fonts/NotoSansSC-wght500.ttf')
        self.assertEqual(out[:0x160], blob[:0x160])
        self.assertEqual(out[0x160 + 32768:], blob[0x160 + 32768:])
        for i in range(256 * 256):
            a = (blob[0x160 + i // 2] >> (4 * (i % 2))) & 15
            b = (out[0x160 + i // 2] >> (4 * (i % 2))) & 15
            if a != b:
                x, y = i % 256, i // 256
                self.assertTrue(any(e['box'][0] <= x <= e['box'][2] and e['box'][1] <= y <= e['box'][3] for e in labels))


if __name__ == '__main__':
    unittest.main()
