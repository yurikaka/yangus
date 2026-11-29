import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import wzim_icons


class StatusIconTests(unittest.TestCase):
    def test_status_replacement_only_touches_pixel_plane(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 512 + 288))
        blob[0x100:0x160] = bytes(range(96))
        struct.pack_into('<II', blob, 0x120, 32, 32)
        struct.pack_into('<I', blob, 0x34, 512)
        entry = {'translation':'疲劳', 'transparent':0, 'outline':0, 'ink':15}
        result = wzim_icons.patch_blob(bytes(blob), entry, ROOT/'fonts/NotoSansSC-wght500.ttf')
        self.assertEqual(result[:0x160], blob[:0x160])
        self.assertEqual(result[0x160+512:], blob[0x160+512:])
        self.assertNotEqual(result[0x160:0x160+512], blob[0x160:0x160+512])


if __name__ == '__main__':
    unittest.main()
