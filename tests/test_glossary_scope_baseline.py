import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import verify_glossary_scope_baseline as scope


class ScopeBaselineTests(unittest.TestCase):
    def test_current_registries_contain_no_new_term_identity(self):
        baseline = json.loads(scope.BASELINE.read_text(encoding='utf-8'))
        self.assertEqual(scope.added_terms(baseline, scope.current_sources()), {'internal': [], 'atlas': []})

    def test_reads_empty_translation_entries_and_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'glossary.json'
            path.write_text(json.dumps({'entries': [{'source': '未译', 'translations': []}]}), encoding='utf-8')
            self.assertEqual(scope.glossary_sources(path), ['未译'])
            path.write_text(json.dumps({'entries': [{'source': '未译'}, {'source': '未译'}]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                scope.glossary_sources(path)

    def test_allows_removals_and_rejects_new_terms_per_domain(self):
        baseline = {'domains': {'internal': {'sources': ['人物', '旧词']}, 'atlas': {'sources': ['怪物']}}}
        registry = {'internal': {'人物': ['人名']}, 'atlas': {'怪物': ['怪物名']}}
        self.assertEqual(scope.added_terms(baseline, registry), {'internal': [], 'atlas': []})
        registry['internal']['新词'] = ['新词']
        registry['atlas']['人物'] = ['人名']
        self.assertEqual(scope.added_terms(baseline, registry), {'internal': ['新词'], 'atlas': ['人物']})
        bad = copy.deepcopy(baseline)
        bad['domains']['internal']['sources'].append('人物')
        with self.assertRaises(ValueError):
            scope.added_terms(bad, registry)


if __name__ == '__main__':
    unittest.main()
