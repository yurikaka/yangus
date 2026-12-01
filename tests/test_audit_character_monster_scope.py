import sys
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_character_monster_scope


class CharacterMonsterScopeTests(unittest.TestCase):
    def test_cached_source_requires_exact_japanese_and_matching_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            page = root / 'page.json'
            page.write_text(json.dumps({'title': 'Monster', 'wikitext': '|kanji=怪物\n'}, ensure_ascii=False), encoding='utf-8')
            evidence = {'url': 'https://example.test', 'sha256': hashlib.sha256(page.read_bytes()).hexdigest(),
                        'local_cache': 'page.json', 'page': 'Monster'}
            self.assertTrue(audit_character_monster_scope.evidence_current('怪物', evidence, root))
            self.assertFalse(audit_character_monster_scope.evidence_current('怪', evidence, root))
            page.write_text('{}', encoding='utf-8')
            self.assertFalse(audit_character_monster_scope.evidence_current('怪物', evidence, root))
            evidence['local_cache'] = '../outside.json'
            self.assertFalse(audit_character_monster_scope.evidence_current('怪物', evidence, root))

    def test_story_evidence_requires_current_text_and_exact_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'story.json'
            row = {'id': '1', 'source': '名前「こんにちは', 'translation': '{{term:internal:名前}}「你好'}
            path.write_text(json.dumps([row], ensure_ascii=False), encoding='utf-8')
            evidence = {'kind': 'story_text', 'path': 'story.json', 'entry': 0, 'id': '1',
                        'japanese': row['source'], 'tagged': row['translation'],
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
            self.assertTrue(audit_character_monster_scope.evidence_current('名前', evidence, root))
            self.assertFalse(audit_character_monster_scope.evidence_current('別名', evidence, root))
            row['translation'] = '姓名「你好'
            path.write_text(json.dumps([row], ensure_ascii=False), encoding='utf-8')
            self.assertFalse(audit_character_monster_scope.evidence_current('名前', evidence, root))

    def test_game_roster_extract_requires_exact_entry_and_source_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'extract.json'
            payload = {'source': 'https://example.test', 'sha256': 'abc',
                       'entries': [{'source': '怪物', 'excerpt': '前 怪物 后'}]}
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
            evidence = {'kind': 'game_roster_extract', 'url': 'https://example.test',
                        'sha256': 'abc', 'extract_path': 'extract.json'}
            self.assertTrue(audit_character_monster_scope.evidence_current('怪物', evidence, root))
            self.assertFalse(audit_character_monster_scope.evidence_current('怪', evidence, root))
            payload['sha256'] = 'changed'
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
            self.assertFalse(audit_character_monster_scope.evidence_current('怪物', evidence, root))

    def test_atlas_identity_requires_matching_hashed_source_review(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            atlas = root / 'atlas.json'
            atlas.write_text(json.dumps({'entries': [{'source': '怪物'}]}, ensure_ascii=False), encoding='utf-8')
            digest = hashlib.sha256(atlas.read_bytes()).hexdigest()
            identity = root / 'identity.json'
            identity.write_text(json.dumps({'input_sha256': {'atlas.json': digest}, 'entries': [
                {'source': '怪物', 'status': '其他依据待核对', 'corroborating_name_sources': ['DQM4']}
            ]}, ensure_ascii=False), encoding='utf-8')
            evidence = {'kind': 'atlas_identity', 'url': 'https://example.test', 'sha256': digest,
                        'atlas_path': 'atlas.json', 'identity_report': 'identity.json'}
            self.assertTrue(audit_character_monster_scope.evidence_current('怪物', evidence, root))
            self.assertFalse(audit_character_monster_scope.evidence_current('别的', evidence, root))
            atlas.write_text('{}', encoding='utf-8')
            self.assertFalse(audit_character_monster_scope.evidence_current('怪物', evidence, root))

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
