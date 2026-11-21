import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import reuse_exact_records


def record(ident, raw, text):
    return {'id': ident, 'raw_hex': raw, 'candidate_text': [{'text': text}]}


class ReuseExactRecordsTest(unittest.TestCase):
    def test_requires_whole_record_match(self):
        source = [record('a', '0102', '同文')]
        target = [record('b', '0102', '同文'), record('c', '0103', '同文')]
        edits = [{'id': 'a', 'span': 0, 'source': '同文', 'translation': '译文'}]
        with patch.object(reuse_exact_records.message_table, 'parse',
                          side_effect=[{'messages': source}, {'messages': target}]):
            result, conflicts = reuse_exact_records.reuse(b'a', b'b', edits)
        self.assertEqual([e['id'] for e in result], ['b'])
        self.assertEqual(conflicts, [])

    def test_conflicting_translations_are_skipped(self):
        source = [record('a', '0102', '同文'), record('b', '0102', '同文')]
        target = [record('c', '0102', '同文')]
        edits = [{'id': k, 'span': 0, 'source': '同文', 'translation': v}
                 for k, v in [('a', '甲'), ('b', '乙')]]
        with patch.object(reuse_exact_records.message_table, 'parse',
                          side_effect=[{'messages': source}, {'messages': target}]):
            result, conflicts = reuse_exact_records.reuse(b'a', b'b', edits)
        self.assertEqual(result, [])
        self.assertEqual(conflicts, ['c'])


if __name__ == '__main__':
    unittest.main()
