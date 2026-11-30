import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import check_internal_glossary as audit
import build_confirmed


class InternalGlossaryTests(unittest.TestCase):
    def test_build_rejects_glossary_change_after_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            internal = Path(tmp) / 'internal.json'
            atlas = Path(tmp) / 'atlas.json'
            internal.write_text('internal v1', encoding='utf-8')
            atlas.write_text('atlas v1', encoding='utf-8')
            with patch.object(audit, 'GLOSSARY', internal), patch.object(audit, 'MONSTER_ATLAS', atlas):
                expected = build_confirmed.glossary_hashes()
                build_confirmed.require_glossaries_unchanged(expected)
                atlas.write_text('atlas v2', encoding='utf-8')
                with self.assertRaisesRegex(ValueError, '术语库在验证或构建期间发生变化'):
                    build_confirmed.require_glossaries_unchanged(expected)

    def test_disallowed_substring_in_preferred_name_is_not_a_conflict(self):
        self.assertFalse(audit.has_disallowed_occurrence('莫利力来了', '莫利', '莫利力'))
        self.assertTrue(audit.has_disallowed_occurrence('莫利力与莫利', '莫利', '莫利力'))
        self.assertTrue(audit.has_disallowed_occurrence('莫利来了', '莫利', '莫利力'))

    def test_atlas_mismatch_blocks_roster_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'translation').mkdir()
            atlas = root / 'atlas.json'
            atlas.write_text(json.dumps({'entries': [{'source': '怪物名', 'translation': '新译'}]}, ensure_ascii=False), encoding='utf-8')
            path = root / 'translation/part21_full_draft.json'
            path.write_text(json.dumps([
                {'id': '80:0001', 'source': '怪物名', 'translation': '旧译'},
                {'id': '7d:0001', 'source': '怪物名', 'translation': '昵称'},
            ], ensure_ascii=False), encoding='utf-8')
            with patch.object(audit, 'ROOT', root), patch.object(audit, 'MONSTER_ATLAS', atlas):
                issues = audit.check({'entries': []}, [path])
            self.assertEqual([(e['id'], e['preferred']) for e in issues], [('80:0001', ['新译'])])

    def test_picture_book_original_is_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'translation').mkdir()
            manifest = root / 'assets/confirmed_textures/source_catalog.json'
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps({'entries': [{'id': '图鉴5-1-1', 'source': '原迷宮'}]}, ensure_ascii=False), encoding='utf-8')
            path = root / 'translation/picture_book_dungeons.json'
            path.write_text(json.dumps({'1': ['旧译']}, ensure_ascii=False), encoding='utf-8')
            atlas = root / 'atlas.json'
            atlas.write_text('{"entries": []}', encoding='utf-8')
            glossary = {'entries': [{'source': '原迷宮', 'translations': ['新译'], 'disallowed_variants': ['旧译']}]}
            with patch.object(audit, 'ROOT', root), patch.object(audit, 'MONSTER_ATLAS', atlas):
                issues = audit.check(glossary, [path])
            self.assertEqual([(e['id'], e['found']) for e in issues], [('图鉴5-1-1', '旧译')])

    def test_title_original_is_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'translation').mkdir()
            manifest = root / 'assets/confirmed_textures/source_catalog.json'
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps({'entries': [{'id': '标题153-1-1', 'source': 'START'}]}), encoding='utf-8')
            path = root / 'translation/title_image_labels.json'
            path.write_text(json.dumps({'153': {'1': {'text': [{'translation': '旧译'}]}}}, ensure_ascii=False), encoding='utf-8')
            atlas = root / 'atlas.json'
            atlas.write_text('{"entries": []}', encoding='utf-8')
            glossary = {'entries': [{'source': 'START', 'translations': ['新译'], 'disallowed_variants': ['旧译']}]}
            with patch.object(audit, 'ROOT', root), patch.object(audit, 'MONSTER_ATLAS', atlas):
                issues = audit.check(glossary, [path])
            self.assertEqual([(e['id'], e['found']) for e in issues], [('标题153-1-1', '旧译')])

    def test_split_record_and_context(self):
        glossary = {'entries': [{'source': 'キュリオ', 'translations': ['库里奥'],
                                  'disallowed_variants': ['奇利欧']}]}
        with tempfile.TemporaryDirectory(dir=audit.ROOT) as tmp:
            path = Path(tmp) / 'edits.json'
            path.write_text(json.dumps([
                {'id': 'a', 'source': 'キュ', 'translation': '这里是奇利'},
                {'id': 'a', 'source': '　リオの帽子', 'translation': '　欧的帽子'},
                {'id': 'b', 'source': '別の人', 'translation': '奇利欧'},
                {'id': 'c', 'source': 'キュリオ', 'translation': '库里奥'},
            ], ensure_ascii=False), encoding='utf-8')
            issues = audit.check(glossary, [path])
            self.assertEqual([(e['id'], e['found']) for e in issues], [('a', '奇利欧')])

    def test_context_sensitive_variant_mapping(self):
        glossary = {'entries': [{'source': '鍛冶屋', 'translations': ['铁匠', '铁匠铺'],
                                 'variant_replacements': {'锻冶师': '铁匠', '锻冶店': '铁匠铺'}}]}
        with tempfile.TemporaryDirectory(dir=audit.ROOT) as tmp:
            path = Path(tmp) / 'edits.json'
            path.write_text(json.dumps([{'id': 'a', 'source': '鍛冶屋', 'translation': '锻冶店'}], ensure_ascii=False), encoding='utf-8')
            issues = audit.check(glossary, [path])
            self.assertEqual(issues[0]['preferred'], ['铁匠铺'])


if __name__ == '__main__':
    unittest.main()
