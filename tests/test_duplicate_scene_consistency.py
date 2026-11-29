"""Protect confirmed duplicate scene records from mistranslation drift."""
import json
import unittest
from pathlib import Path


class DuplicateSceneTest(unittest.TestCase):
    def test_confirmed_duplicate_records_keep_same_translation(self):
        root = Path(__file__).resolve().parents[1] / 'translation/shared_scenes'
        pairs = [(4746, '83:0162', 4742, '83:0504'),
                 (4746, '83:0164', 4742, '83:0506'),
                 (4768, '83:0081', 4745, '83:0021'),
                 (4768, '83:0105', 4745, '83:0045'),
                 (4752, '83:0004', 4742, '83:0502'),
                 (4753, '83:0195', 4742, '83:0502'),
                 (4757, '83:0014', 4742, '83:0502'),
                 (4752, '83:0006', 4742, '83:0504'),
                 (4752, '83:0008', 4742, '83:0506'),
                 (4753, '83:0197', 4742, '83:0504'),
                 (4753, '83:0199', 4742, '83:0506'),
                 (4757, '83:0016', 4742, '83:0504'),
                 (4757, '83:0018', 4742, '83:0506'),
                 (4773, '83:0158', 4773, '83:0161'),
                 (4742, '83:0724', 4742, '83:0169'),
                 (4742, '83:0869', 4742, '83:0169')]
        cache = {}
        def spans(slot, record):
            if slot not in cache:
                cache[slot] = json.loads((root / f'slot-{slot}.json').read_text(encoding='utf-8'))
            return sorted((e['span'], e['source'], e['translation']) for e in cache[slot]
                          if e['id'] == record and 'span' in e)
        for left_slot, left_id, right_slot, right_id in pairs:
            with self.subTest(record=f'{left_slot}:{left_id}'):
                left = spans(left_slot, left_id); right = spans(right_slot, right_id)
                self.assertTrue(left)
                self.assertEqual(left, right)


if __name__ == '__main__':
    unittest.main()
