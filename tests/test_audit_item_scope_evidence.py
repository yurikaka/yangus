import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_item_scope_evidence


class ItemScopeEvidenceTests(unittest.TestCase):
    def test_records_source_and_nested_evidence_without_deciding_scope(self):
        glossary = {'entries': [{'source': '咒文之杖', 'category': '道具',
                                 'translations': ['{{term:internal:咒文}}之杖']},
                                {'source': '人', 'category': '人名', 'translations': ['人']}]}
        rows = [['item', '咒文之杖', 'staff', '', '', 'not-found', ''],
                ['item', '咒文之杖', 'staff', '中文', '', 'verified', 'https://example.test']]
        registry = {'internal': {'咒文': ['咒文']}, 'atlas': {}}
        result = audit_item_scope_evidence.audit(glossary, rows, registry)
        self.assertEqual(len(result), 1)
        self.assertEqual([r['status'] for r in result[0]['references']], ['not-found', 'verified'])
        self.assertEqual(result[0]['scope_decision'], '待逐项判断')
        self.assertTrue(result[0]['nested_terms'][0]['valid'])
        decision = {k: result[0][k] for k in ('source', 'translations', 'references', 'nested_terms')}
        decision.update(decision='保留', reason='具名道具')
        reviewed = audit_item_scope_evidence.audit(glossary, rows, registry, [decision])[0]
        self.assertEqual(reviewed['scope_decision'], '人工确认保留')
        pending = dict(decision, decision='待核实', reason='缺少系列出处')
        pending_result = audit_item_scope_evidence.audit(glossary, rows, registry, [pending])[0]
        self.assertEqual(pending_result['scope_decision'], '待逐项判断')
        self.assertEqual(pending_result['reason'], '缺少系列出处')
        self.assertFalse(pending_result['decision_stale'])
        changed = [list(row) for row in rows]
        changed[0][5] = 'changed'
        stale = audit_item_scope_evidence.audit(glossary, changed, registry, [decision])[0]
        self.assertTrue(stale['decision_stale'])
        self.assertEqual(stale['scope_decision'], '待逐项判断')
        with self.assertRaises(ValueError):
            audit_item_scope_evidence.audit(glossary, rows, registry, [decision, decision])
        registry['internal'].clear()
        self.assertFalse(audit_item_scope_evidence.audit(glossary, rows, registry)[0]['nested_terms'][0]['valid'])


if __name__ == '__main__':
    unittest.main()
