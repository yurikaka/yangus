import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import wzim_title


class TitleImageTests(unittest.TestCase):
    def test_four_bit_title_preserves_other_pixels(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 2048 + 64))
        struct.pack_into('<II', blob, 0x120, 64, 64)
        struct.pack_into('<I', blob, 0x34, 2048)
        spec = {'bits':4, 'clear': [[4, 4, 59, 29]], 'transparent':0, 'black':8, 'white':15,
                'text':[{'box':[5, 5, 58, 28], 'translation':'开始', 'ink':'white'}]}
        result = wzim_title.patch_blob(bytes(blob), spec, ROOT/'fonts/NotoSansSC-wght500.ttf')
        self.assertEqual(result[:0x160], blob[:0x160])
        self.assertEqual(result[0x160+2048:], blob[0x160+2048:])
        for i in range(64*64):
            old = (blob[0x160+i//2] >> (4*(i%2))) & 15
            new = (result[0x160+i//2] >> (4*(i%2))) & 15
            if old != new:
                self.assertTrue(4 <= i%64 <= 59 and 4 <= i//64 <= 29)

    def test_only_specified_area_changes(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 65536 + 1024))
        blob[0x100:0x160] = bytes(range(96))
        struct.pack_into('<II', blob, 0x120, 256, 256)
        struct.pack_into('<I', blob, 0x34, 65536)
        spec = {'clear': [[10, 10, 200, 50]], 'transparent': 254,
                'black': 3, 'white': 255,
                'text': [{'box': [11, 11, 199, 49], 'translation': '少年杨格斯'}]}
        out = wzim_title.patch_blob(bytes(blob), spec, ROOT/'fonts/NotoSansSC-wght500.ttf')
        self.assertEqual(out[:0x160], blob[:0x160])
        self.assertEqual(out[0x160 + 65536:], blob[0x160 + 65536:])
        self.assertNotEqual(out, bytes(blob))
        for i, (old, new) in enumerate(zip(blob[0x160:0x160 + 65536], out[0x160:0x160 + 65536])):
            if old != new:
                self.assertTrue(10 <= i % 256 <= 200 and 10 <= i // 256 <= 50)


if __name__ == '__main__':
    unittest.main()
