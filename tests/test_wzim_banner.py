import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import wzim_4bit
import wzim_banner


class BannerTextureTests(unittest.TestCase):
    def test_nibbles_roundtrip_and_transfer_command_preserved(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 32768 + 64))
        blob[0x100:0x160] = bytes(range(96))
        blob[0x160:0x164] = b'\x10\x32\x54\x76'
        pixels = wzim_4bit.decode(blob)
        self.assertEqual(pixels[:8], bytes(range(8)))
        self.assertEqual(wzim_4bit.encode(blob, pixels), bytes(blob))
        modified = bytearray(pixels)
        modified[:2] = bytes([15, 2])
        result = wzim_4bit.encode(blob, modified)
        self.assertEqual(result[:0x160], bytes(blob[:0x160]))
        self.assertEqual(result[0x160], 0x2f)

    def test_banner_patch_preserves_commands_and_other_rows(self):
        font = ROOT / 'fonts/NotoSansSC-wght500.ttf'
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 32768 + 64))
        blob[0x100:0x160] = bytes(range(96))
        blob[0x160 + 33 * 256:] = bytes([0x55]) * (len(blob) - 0x160 - 33 * 256)
        original = bytes(blob)
        translated = wzim_banner.patch(original, '测试地名', font)
        self.assertEqual(translated[:0x160], original[:0x160])
        self.assertEqual(translated[0x160 + 33 * 256:], original[0x160 + 33 * 256:])
        self.assertNotEqual(translated, original)


if __name__ == '__main__':
    unittest.main()
