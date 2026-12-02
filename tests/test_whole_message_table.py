import hashlib
import json
import tempfile
import struct
import sys
import unittest

sys.path.insert(0, 'tools')
sys.path.insert(0, 'tests')
import message_table
import rebuild_message_table
import whole_message_table
from test_message_table import sample


class WholeMessageTests(unittest.TestCase):
    def test_migration_matches_legacy_for_mixed_encodings(self):
        data, _ = sample()
        edits = [
            {'id': '81:0000', 'span': 0, 'source': 'あ。', 'translation': '你好。'},
            {'id': '81:0000', 'offset': 0, 'source_hex': '4011',
             'translation': '捡起了', 'suffix_hex': '4011'},
        ]
        nodes = whole_message_table.migrate(data, edits)
        self.assertEqual(whole_message_table.rebuild(data, nodes, {}),
                         rebuild_message_table.rebuild(data, edits))

    def test_reorder_refs_and_insert_bytes(self):
        data, _ = sample()
        raw = bytes.fromhex(message_table.parse(data)['messages'][0]['raw_hex'])
        entry = {'id': '81:0000', 'source_sha256': hashlib.sha256(raw).hexdigest(),
                 'translation': [{'ref': [2, 6]}, {'text': '前', 'encoding': 'utf8'},
                                 {'ref': [0, 2]}, {'hex': '4000', 'meaning': '换行'},
                                 {'text': '后', 'encoding': 'utf16be_segment'},
                                 {'ref': [len(raw)-1, len(raw)]}]}
        out = whole_message_table.rebuild(data, [entry], {})
        actual = bytes.fromhex(message_table.parse(out)['messages'][0]['raw_hex'])
        self.assertEqual(actual, raw[2:6] + '前'.encode() + raw[:2] + bytes.fromhex('4000')
                         + b'\xff\xff\x01' + '后'.encode('utf-16-be') + b'\x0a')

    def test_reorder_two_complete_variables_and_insert_newline(self):
        raw = bytes.fromhex('402000000000402100000000ffff0130020a')
        head = bytearray(28)
        struct.pack_into('<III', head, 0, 1, 1, len(raw))
        struct.pack_into('<III', head, 12, 0x81, 1, 24)
        struct.pack_into('<I', head, 24, 28)
        data = bytes(head) + raw
        entry = {'id': '81:0000', 'source_sha256': hashlib.sha256(raw).hexdigest(),
                 'translation': [{'ref': [6, 12], 'meaning': '变量 B'},
                                 {'text': '先于', 'encoding': 'utf8'},
                                 {'ref': [0, 6], 'meaning': '变量 A'},
                                 {'hex': '4000', 'meaning': '换行'},
                                 {'text': '。', 'encoding': 'utf16be_segment'},
                                 {'ref': [len(raw)-1, len(raw)]}]}
        result = whole_message_table.rebuild(data, [entry], {})
        actual = bytes.fromhex(message_table.parse(result)['messages'][0]['raw_hex'])
        self.assertEqual(actual, raw[6:12] + '先于'.encode() + raw[:6] + bytes.fromhex('4000ffff0130020a'))

    def test_bad_hash_overlap_and_missing_terminator_fail(self):
        data, _ = sample()
        raw = bytes.fromhex(message_table.parse(data)['messages'][0]['raw_hex'])
        e = {'id': '81:0000', 'source_sha256': hashlib.sha256(raw).hexdigest(),
             'translation': [{'ref': [0, 3]}, {'ref': [2, len(raw)]}]}
        with self.assertRaises(ValueError):
            whole_message_table.rebuild(data, [e], {})
        e['translation'] = [{'text': '中文', 'encoding': 'utf8'}]
        with self.assertRaises(ValueError):
            whole_message_table.rebuild(data, [e], {})
        e['source_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            whole_message_table.rebuild(data, [e], {})

    def test_reorder_preserves_glyph_identity_and_new_text_is_collected(self):
        data, _ = sample()
        old = [{'id': '81:0000', 'span': 0, 'source': 'あ。', 'translation': '原文'},
               {'id': '81:0000', 'offset': 0, 'source_hex': '4011', 'translation': '前', 'suffix_hex': '4011'}]
        records = whole_message_table.migrate(data, old)
        text_nodes = [n for n in records[0]['translation'] if 'text' in n]
        for i, node in enumerate(text_nodes):
            node['glyph_id'] = f't{i}'
        old_order = [['81:0000', text_nodes[1]['glyph_id']], ['81:0000', text_nodes[0]['glyph_id']]]
        records[0]['translation'].reverse()
        records[0]['translation'].append({'text': '新增', 'encoding': 'utf8'})
        with tempfile.NamedTemporaryFile(mode='w+', encoding='utf-8') as f:
            json.dump({'format': 'whole-message-v1', 'records': records, 'glyph_order': old_order}, f)
            f.flush()
            _, glyphs = whole_message_table.load_document(f.name, {})
        self.assertEqual(glyphs, ['原文', '前', '新增'])

    def test_source_description_is_complete_and_checked(self):
        data, _ = sample()
        records = whole_message_table.migrate(data, [{'id': '81:0000', 'span': 0, 'source': 'あ。', 'translation': '中文'}])
        records[0]['source'][0]['ref'][0] = 1
        with self.assertRaises(ValueError):
            whole_message_table.rebuild(data, records, {})

    def test_known_controls_and_icons_annotated_without_changing_bytes(self):
        raw = bytes.fromhex('401100000000ce91d0a040004004400940010a')
        refs = whole_message_table.describe_source(raw, [])
        self.assertEqual(b''.join(raw[a:b] for a, b in (n['ref'] for n in refs)), raw)
        meanings = [n.get('meaning', '') for n in refs]
        self.assertTrue(any('武器图标' in text for text in meanings))
        self.assertTrue(any('铭文标记' in text for text in meanings))
        self.assertIn('换行', meanings)
        self.assertEqual(sum('高亮开始' in text for text in meanings), 2)
        self.assertIn('高亮结束', meanings)


if __name__ == '__main__':
    unittest.main()
