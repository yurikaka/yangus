"""Protect the item-discovery messages from duplicating their verb."""
import json
import unittest
from collections import defaultdict
from pathlib import Path
from term_test_helpers import historic

ROOT = Path(__file__).resolve().parents[1]


class PickupRepetitionTest(unittest.TestCase):
    def test_reviewed_pickups_keep_one_verb_and_original_icon(self):
        reports = (
            ('reports/拾取提示重复动词跨资源修正.json', '找到了', 576),
            ('reports/拾取提示重复发现跨资源修正.json', '发现了', 828),
        )
        cache = {}
        for report, verb, expected_count in reports:
            changes = json.loads((ROOT / report).read_text(encoding='utf-8'))['changes']
            self.assertEqual(len(changes), expected_count)
            seen = set()
            for change in changes:
                path = change['构建源']
                key = (path, change['编号'], change['片段'])
                self.assertNotIn(key, seen)
                seen.add(key)
                if path not in cache:
                    grouped = defaultdict(list)
                    for index, row in enumerate(json.loads((ROOT / path).read_text(encoding='utf-8'))):
                        grouped[row['id']].append({**row, 'translation': historic(ROOT / path, index, row)})
                    cache[path] = grouped
                rows = cache[path][change['编号']]
                spans = [r for r in rows if r.get('span') == change['片段']]
                self.assertEqual(len(spans), 1, key)
                name = spans[0]['translation']
                self.assertTrue(name, key)
                self.assertFalse(name.startswith(('发现了', '找到了')), key)
                prefixes = [r for r in rows if r.get('offset') == 0 and
                            r.get('translation', '').startswith(verb)]
                self.assertEqual(len(prefixes), 1, key)
                prefix = prefixes[0]
                icon = bytes.fromhex(prefix['source_hex'])
                self.assertEqual(len(icon), 2, key)
                self.assertEqual(prefix['translation'].encode('utf-8'),
                                 verb.encode('utf-8') + icon, key)
                self.assertEqual(change['修改后'], verb + '[图标/金额]' + name, key)


if __name__ == '__main__':
    unittest.main()
