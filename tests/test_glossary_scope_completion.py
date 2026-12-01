import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import verify_glossary_scope_completion as scope


class CompletionCoverageTests(unittest.TestCase):
    def test_complete_coverage_and_pending_or_missing_review(self):
        ledger = [{'domain': 'internal', 'source': '名', 'status': '名册依据'},
                  {'domain': 'atlas', 'source': '怪', 'status': '图鉴或用户依据'}]
        reports = {'atlas': {'entries': [{'source': '怪', 'status': '来源日文及中文记录匹配'}]},
                   'nicknames': {'entries': []}, 'abilities': {'entries': []},
                   'roster': {'entries': [{'source': '名', 'scope_decision': '已核对保留', 'issues': []}]},
                   'items': {'entries': []}, 'remaining_roster': {'entries': []},
                   'removed': {'counts': {'baseline_uncovered': 0}, 'entries': []}}
        sources = {'internal': ['名'], 'atlas': ['怪']}
        result = scope.check(ledger, reports, sources)
        self.assertEqual(result['covered'], 2)
        self.assertEqual(result['failures'], [])
        pending = copy.deepcopy(reports)
        pending['roster']['entries'][0]['scope_decision'] = '范围待判断'
        self.assertTrue(scope.check(ledger, pending, sources)['failures'])
        missing = copy.deepcopy(reports)
        missing['atlas']['entries'] = []
        self.assertTrue(scope.check(ledger, missing, sources)['failures'])
        stale = copy.deepcopy(reports)
        stale['removed']['counts']['baseline_uncovered'] = 1
        self.assertTrue(scope.check(ledger, stale, sources)['failures'])


if __name__ == '__main__':
    unittest.main()
