import sys
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import wzim_4bit
import wzim_picture_book


class PictureBookTests(unittest.TestCase):
    def test_labels_change_only_their_rectangles(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 32768 + 64))
        blob[0x100:0x160] = bytes(range(96))
        blob[0x160:] = bytes([0xee]) * (len(blob) - 0x160)
        labels = [e for e in json.loads((ROOT / 'translation/picture_book_labels.json').read_text()) if e.get('image', 4) == 4]
        result = wzim_picture_book.patch_labels(bytes(blob), labels, ROOT / 'fonts/NotoSansSC-wght500.ttf')
        self.assertEqual(result[:0x160], blob[:0x160])
        before = wzim_4bit.decode(blob)
        after = wzim_4bit.decode(result)
        for pos, (a, b) in enumerate(zip(before, after)):
            if a == b:
                continue
            x, y = pos % 512, pos // 512
            self.assertTrue(any(e['box'][0] <= x % 256 <= e['box'][2] and
                                e['box'][1] <= y <= e['box'][3] for e in labels))

    def test_names_preserve_transfer_commands_and_last_two_rows(self):
        blob = bytearray(b'wZIM' + bytes(0x160 - 4 + 32768 + 64))
        blob[0x100:0x160] = bytes(range(96))
        blob[0x160:] = bytes([0xee]) * (len(blob) - 0x160)
        patched = wzim_picture_book.patch_blob(bytes(blob), ['测试'] * 6,
                                               ROOT / 'fonts/NotoSansSC-wght500.ttf', 14)
        self.assertEqual(patched[:0x160], blob[:0x160])
        self.assertEqual(patched[0x160 + 126 * 256:], blob[0x160 + 126 * 256:])
        pixels = wzim_4bit.decode(patched)
        for row in range(6):
            left = bytes(pixels[y * 512 + x] for y in range(row * 21, row * 21 + 21) for x in range(256))
            right = bytes(pixels[y * 512 + x] for y in range(row * 21, row * 21 + 21) for x in range(256, 512))
            self.assertEqual(left, right)
            self.assertIn(0, left)


if __name__ == '__main__':
    unittest.main()
