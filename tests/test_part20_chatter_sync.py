"""Keep the historical chatter generators aligned with the maintained draft."""
import ast
import json
import re
import unittest
from collections import defaultdict
from pathlib import Path
from term_test_helpers import historic

ROOT = Path(__file__).resolve().parents[1]


class ChatterGeneratorSyncTest(unittest.TestCase):
    def test_literal_translations_match_build_input(self):
        records = defaultdict(dict)
        draft = json.loads((ROOT / 'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
        for index, entry in enumerate(draft):
            if 'span' in entry:
                records[entry['id']][entry['span']] = historic(ROOT / 'translation/battle_messages_draft.json', index, entry)
        paths = sorted((ROOT / 'tools').glob('build_part20_chatter_b[1-8].py'))
        self.assertEqual(len(paths), 8)
        paths.extend([ROOT / 'tools/build_battle_messages_draft.py',
                      ROOT / 'tools/build_part20_torneko_draft.py',
                      ROOT / 'tools/build_part20_sys_draft.py'])
        checked = 0
        for path in paths:
            for node in ast.walk(ast.parse(path.read_bytes())):
                if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id != 't' or not node.args:
                    continue
                try:
                    values = [ast.literal_eval(arg) for arg in node.args]
                except (ValueError, TypeError):
                    continue
                if not all(isinstance(value, str) for value in values) or values[0] not in records:
                    continue
                expected = records[values[0]]
                self.assertEqual(sorted(expected), list(range(len(values) - 1)), (path.name, values[0]))
                self.assertEqual(values[1:], [expected[i] for i in range(len(values) - 1)], (path.name, values[0]))
                checked += 1
        self.assertGreater(checked, 4700)


class SceneGeneratorSyncTest(unittest.TestCase):
    def test_literal_translations_match_build_input(self):
        paths = sorted((ROOT / 'tools').glob('build_scene*_draft.py'))
        checked = 0
        for path in paths:
            match = re.search(r'build_scene(\d{4})', path.name)
            if not match:
                continue
            draft_path = ROOT / 'translation/shared_scenes' / f'slot-{match.group(1)}.json'
            if not draft_path.exists():
                continue
            records = defaultdict(dict)
            for index, entry in enumerate(json.loads(draft_path.read_text(encoding='utf-8'))):
                if 'span' in entry:
                    records[entry['id']][entry['span']] = historic(draft_path, index, entry)
            for node in ast.walk(ast.parse(path.read_bytes())):
                if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id != 't' or not node.args:
                    continue
                try:
                    values = [ast.literal_eval(arg) for arg in node.args]
                except (ValueError, TypeError):
                    continue
                if not all(isinstance(value, str) for value in values) or values[0] not in records:
                    continue
                expected = records[values[0]]
                self.assertEqual(sorted(expected), list(range(len(values) - 1)), (path.name, values[0]))
                self.assertEqual(values[1:], [expected[i] for i in range(len(values) - 1)], (path.name, values[0]))
                checked += 1
        self.assertGreater(checked, 2500)


class ElderGeneratorSyncTest(unittest.TestCase):
    def test_literal_translations_match_scene_inputs(self):
        path = ROOT / 'tools/build_scene_elder_rest_draft.py'
        cache = {}
        checked = 0
        for node in ast.walk(ast.parse(path.read_bytes())):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id != 't' or not node.args:
                continue
            try:
                values = [ast.literal_eval(arg) for arg in node.args]
            except (ValueError, TypeError):
                continue
            if not all(isinstance(value, str) for value in values) or values[0].count(':') != 2:
                continue
            slot, group, index = values[0].split(':')
            if slot not in cache:
                records = defaultdict(dict)
                draft = ROOT / 'translation/shared_scenes' / f'slot-{slot}.json'
                if draft.exists():
                    for index, entry in enumerate(json.loads(draft.read_text(encoding='utf-8'))):
                        if 'span' in entry:
                            records[entry['id']][entry['span']] = historic(draft, index, entry)
                cache[slot] = records
            expected = cache[slot].get(f'{group}:{index}')
            if expected is None:
                continue
            self.assertEqual(sorted(expected), list(range(len(values) - 1)), values[0])
            self.assertEqual(values[1:], [expected[i] for i in range(len(values) - 1)], values[0])
            checked += 1
        self.assertGreater(checked, 200)


if __name__ == '__main__':
    unittest.main()
