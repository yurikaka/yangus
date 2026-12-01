import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_nickname_scope


class NicknameScopeTests(unittest.TestCase):
    def test_requires_matching_baseline_name_and_direct_reference(self):
        entry = {'source': '怪物预设昵称:7e:0001', 'category': '怪物预设昵称', 'translations': ['小名']}
        current = [{'id': '7e:0001', 'source': 'ニック', 'translation': '{{term:internal:怪物预设昵称:7e:0001}}'}]
        old = [{'id': '7e:0001', 'source': 'ニック', 'translation': '小名'}]
        self.assertEqual(audit_nickname_scope.audit([entry], current, old)[0]['decision'], '保留')
        old[0]['source'] = '別名'
        self.assertEqual(audit_nickname_scope.audit([entry], current, old)[0]['decision'], '待核对')
        old[0]['source'] = 'ニック'
        current[0]['translation'] = '小名'
        self.assertEqual(audit_nickname_scope.audit([entry], current, old)[0]['decision'], '待核对')
        current.append(dict(current[0]))
        self.assertTrue(audit_nickname_scope.audit([entry], current, old)[0]['issues'])


if __name__ == '__main__':
    unittest.main()
