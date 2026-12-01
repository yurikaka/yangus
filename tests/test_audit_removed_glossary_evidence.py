import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_removed_glossary_evidence as audit


class RemovedScopeEvidenceTests(unittest.TestCase):
    def test_matches_exact_sources_and_flags_restored_without_assuming_scope(self):
        reports = [('removal.json', {'removed_entries': [
            {'source': '甲', 'translations': ['一']}, {'source': '乙', 'translations': ['二']},
            {'source': '甲乙', 'translations': ['三']}]})]
        references = [['item', '甲', '', '', '', 'verified', 'https://example.test'],
                      ['item', '甲乙', '', '', '', 'not-found', '']]
        registry = {'internal': {'甲': ['一']}, 'atlas': {'乙': ['二']}}
        entries, scanned = audit.audit(reports, references, registry)
        self.assertEqual(len(scanned), 3)
        self.assertEqual([e['source'] for e in entries], ['甲', '乙'])
        self.assertTrue(entries[0]['currently_restored'])
        self.assertTrue(entries[1]['exact_atlas_match'])
        self.assertTrue(all(e['review_status'] == '待人工复核' for e in entries))
        snapshot = {k: v for k, v in entries[1].items() if k not in ('review_status', 'reason', 'decision_stale')}
        decision = {'snapshot': snapshot, 'decision': '维持移出', 'reason': '普通词'}
        reviewed, _ = audit.audit(reports, references, registry, [decision])
        self.assertEqual(reviewed[1]['review_status'], '人工确认维持移出')
        registry['internal']['乙'] = ['二']
        stale, _ = audit.audit(reports, references, registry, [decision])
        self.assertTrue(stale[1]['decision_stale'])
        self.assertEqual(stale[1]['review_status'], '待人工复核')
        with self.assertRaises(ValueError):
            audit.audit(reports, references, registry, [decision, decision])
        with self.assertRaises(ValueError):
            audit.audit(reports + reports, references, registry)
        special = [('a', {'removed': ['甲']}), ('b', {'removed_entry': {'source': '乙'}}),
                   ('reports/普通动作力尽退出术语管理.json', {'changes': []})]
        special_entries, seen = audit.audit(special, references, registry)
        self.assertEqual(set(seen), {'甲', '乙', 'ちからつきる'})
        self.assertEqual({e['source'] for e in special_entries}, {'甲', '乙'})


if __name__ == '__main__':
    unittest.main()
