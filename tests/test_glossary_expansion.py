import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import term_tokens
import verify_glossary_expansion


class GlossaryExpansionTests(unittest.TestCase):
    def test_all_current_variants_expand(self):
        self.assertEqual(verify_glossary_expansion.expansion_errors(term_tokens.load_registry()), [])

    def test_detects_unused_broken_reference_and_cycle(self):
        registry = {'internal': {'unused': ['{{term:internal:missing}}'],
                                 'first': ['{{term:internal:second}}'],
                                 'second': ['{{term:internal:first}}'],
                                 'ok': ['字面']}, 'atlas': {}}
        errors = verify_glossary_expansion.expansion_errors(registry)
        self.assertEqual({entry['source'] for entry in errors}, {'unused', 'first', 'second'})
        self.assertTrue(any('unknown terminology reference' in e['error'] for e in errors))
        self.assertTrue(any('cyclic terminology reference' in e['error'] for e in errors))


if __name__ == '__main__':
    unittest.main()
