import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_character_monster_scope


class CharacterMonsterScopeTests(unittest.TestCase):
    def test_requires_original_name_and_reference(self):
        entries = [{'source': '怪物', 'category': '怪物', 'translations': ['怪兽']}]
        row = {'id': '80:0001', 'source': '怪物', 'translation': '{{term:internal:怪物}}'}
        original = {'id': '80:0001', 'source': '怪物', 'translation': '怪兽'}
        registry = {'internal': {'怪物': ['怪兽']}, 'atlas': {}}
        self.assertEqual(audit_character_monster_scope.audit(entries, [row], [original], registry)[0]['status'], '名称表身份匹配')
        decision = {'source': '怪物', 'category': '怪物', 'translations': ['怪兽'], 'ids': ['80:0001'],
                    'decision': '保留', 'reason': 'DQ怪物', 'evidence': {'url': 'https://example.test', 'sha256': 'abc'}}
        reviewed = audit_character_monster_scope.audit(entries, [row], [original], registry, [decision])[0]
        self.assertEqual(reviewed['scope_decision'], '已核对保留')
        entries[0]['translations'] = ['变动']
        stale = audit_character_monster_scope.audit(entries, [row], [original], registry, [decision])[0]
        self.assertTrue(stale['scope_review_stale'])
        entries[0]['translations'] = ['怪兽']
        original['source'] = '其他'
        self.assertEqual(audit_character_monster_scope.audit(entries, [row], [original], registry)[0]['status'], '待核对')
        original['source'] = '怪物'
        registry = {'internal': {'怪物': ['{{term:atlas:怪物}}']}, 'atlas': {'怪物': ['怪兽']}}
        row['translation'] = '{{term:atlas:怪物}}'
        self.assertEqual(audit_character_monster_scope.audit(entries, [row], [original], registry)[0]['status'], '名称表身份匹配')
        row['translation'] = '怪兽'
        self.assertEqual(audit_character_monster_scope.audit(entries, [row], [original], registry)[0]['status'], '待核对')


if __name__ == '__main__':
    unittest.main()
