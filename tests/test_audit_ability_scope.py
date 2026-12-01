import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_ability_scope


class AbilityScopeTests(unittest.TestCase):
    def test_ability_must_match_unique_ability_table_and_baseline(self):
        entries = [{'source': '技', 'category': '技能', 'translations': ['技能']}]
        current = [{'id': 'ee:0001', 'source': '技', 'translation': '技能'}]
        baseline = [{'id': 'ee:0001', 'source': '技', 'translation': '技能'}]
        self.assertEqual(audit_ability_scope.audit(entries, current, baseline)[0]['decision'], '保留')
        baseline[0]['source'] = '別技'
        self.assertEqual(audit_ability_scope.audit(entries, current, baseline)[0]['decision'], '待核对')
        baseline[0]['source'] = '技'
        current.append(dict(current[0]))
        self.assertTrue(audit_ability_scope.audit(entries, current, baseline)[0]['issues'])
        current[:] = [{'id': '80:0001', 'source': '技'}]
        self.assertTrue(audit_ability_scope.audit(entries, current, baseline)[0]['issues'])


if __name__ == '__main__':
    unittest.main()
