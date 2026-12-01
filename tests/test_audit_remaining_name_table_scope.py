import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_remaining_name_table_scope as audit


class RemainingScopeTests(unittest.TestCase):
    def test_location_and_spell_require_matching_baseline(self):
        entry = {'domain': 'internal', 'source': '地点', 'category': '地名', 'status': '名册依据',
                 'translations': ['地点'], 'evidence': ['ec:0001']}
        now = [{'id': 'ec:0001', 'source': '地点'}]
        old = [{'id': 'ec:0001', 'source': '地点'}]
        self.assertEqual(audit.audit([entry], set(), now, old)[0]['decision'], '保留')
        old[0]['source'] = '别处'
        self.assertEqual(audit.audit([entry], set(), now, old)[0]['decision'], '待核对')
        old[0]['source'] = '地点'
        entry['category'] = '未知'
        self.assertEqual(audit.audit([entry], set(), now, old)[0]['decision'], '待核对')
        self.assertEqual(audit.audit([entry], {'地点'}, now, old), [])


if __name__ == '__main__':
    unittest.main()
