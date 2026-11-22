import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import patch_mov_subtitles

DRAFT = json.loads(Path('translation/mov00_prologue_draft.json').read_text(encoding='utf-8'))


class RenderTest(unittest.TestCase):
    def test_render_round_trip_entries(self):
        script = patch_mov_subtitles.render(DRAFT)
        parts = script.decode('utf-8').split('\r\n')
        self.assertEqual(len(parts), len(DRAFT))
        first = parts[0].split('\t')
        self.assertEqual(first[0], '151')
        self.assertEqual(first[1], '98')
        self.assertEqual('\t'.join(first[2:]), DRAFT[0]['translation'])

    def test_draft_fits_original_region(self):
        script = patch_mov_subtitles.render(DRAFT)
        limit = patch_mov_subtitles.SCRIPTS['mov00_prologue']['length']
        self.assertLessEqual(len(script), limit)

    def test_timings_match_original_inventory(self):
        inventory = json.loads(Path('reports/mov_subtitle_scripts.json').read_text(encoding='utf-8'))
        prologue = inventory['MOV00JP.BIN'][0]['entries']
        self.assertEqual(len(prologue), len(DRAFT))
        for orig, edit in zip(prologue, DRAFT):
            self.assertEqual(orig['start_frame'], edit['start_frame'])
            self.assertEqual(orig['duration'], edit['duration'])
            self.assertEqual(orig['text'], edit['source'])


if __name__ == '__main__':
    unittest.main()

MANIFEST = json.loads(Path('translation/mov_scripts/manifest.json').read_text(encoding='utf-8'))


def script_source(key):
    if key == 'mov00_prologue':
        return 'MOV00JP.BIN', 0
    mov, idx = key.split('_')
    return f'{mov.upper()}JP.BIN', int(idx)


class AllDraftsTest(unittest.TestCase):
    def test_registry_and_manifest_cover_same_scripts(self):
        self.assertEqual(set(patch_mov_subtitles.SCRIPTS), set(MANIFEST))

    def test_all_drafts_match_inventory_and_fit(self):
        inventory = json.loads(Path('reports/mov_subtitle_scripts.json').read_text(encoding='utf-8'))
        total = 0
        for key, rel in MANIFEST.items():
            draft = json.loads((Path('translation/mov_scripts') / rel).resolve().read_text(encoding='utf-8'))
            mov, idx = script_source(key)
            entries = inventory[mov][idx]['entries']
            self.assertEqual(len(draft), len(entries), key)
            for orig, edit in zip(entries, draft):
                self.assertEqual(set(edit), {'start_frame', 'duration', 'source', 'translation'}, key)
                self.assertEqual(orig['start_frame'], edit['start_frame'], key)
                self.assertEqual(orig['duration'], edit['duration'], key)
                self.assertEqual(orig['text'], edit['source'], key)
                self.assertTrue(edit['translation'].strip(), key)
            rendered = patch_mov_subtitles.render(draft)
            self.assertLessEqual(len(rendered), patch_mov_subtitles.SCRIPTS[key]['length'], key)
            total += len(draft)
        self.assertEqual(total, 545)

