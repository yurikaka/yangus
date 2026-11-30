"""Guard confirmed part 21 translations against stale generator defaults."""
import json
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from term_test_helpers import historic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_part21_rest_draft


class Part21GeneratorSyncTest(unittest.TestCase):
    def test_generated_candidates_match_maintained_draft(self):
        records = defaultdict(dict)
        for index, entry in enumerate(json.loads((ROOT / 'translation/part21_full_draft.json').read_text(encoding='utf-8'))):
            if 'span' in entry:
                records[entry['id']][entry['span']] = historic(ROOT / 'translation/part21_full_draft.json', index, entry)
        checked = 0
        for group, entries in build_part21_rest_draft.DATA.items():
            for index, generated in entries.items():
                mid = f'{group}:{index:04d}'
                if mid not in records:
                    continue
                values = [generated] if isinstance(generated, str) else generated
                expected = records[mid]
                self.assertEqual(sorted(expected), list(range(len(values))), mid)
                self.assertEqual(values, [expected[i] for i in range(len(values))], mid)
                checked += 1
        self.assertGreater(checked, 1000)


if __name__ == '__main__':
    unittest.main()
