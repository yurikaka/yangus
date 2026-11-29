import sys
import unittest
sys.path.insert(0,'tools')
sys.path.insert(0,'tests')
import message_table as m
import rebuild_message_table as r
from test_message_table import sample

class RebuildTests(unittest.TestCase):
    def test_noop_is_identical_with_trailing_data(self):
        data,_=sample();data+=b'\0\0\x91'
        self.assertEqual(r.rebuild(data,[]),data)
    def test_edit_updates_pointers_and_keeps_opaque_data(self):
        data,records=sample()
        out=r.rebuild(data,[{'id':'81:0000','span':0,'source':'あ。','translation':'你好。'}])
        parsed=m.parse(out);changed=bytes.fromhex(parsed['messages'][0]['raw_hex'])
        self.assertEqual(changed[:6],records[0][:6]);self.assertEqual(changed[-1:],records[0][-1:])
        self.assertEqual(parsed['messages'][0]['candidate_text'][0]['text'],'你好。')
        self.assertEqual([bytes.fromhex(x['raw_hex']) for x in parsed['messages'][1:]],records[1:])
        self.assertEqual(len(out),len(data)+2)
    def test_stale_or_duplicate_edits_rejected(self):
        data,_=sample();edit={'id':'81:0000','span':0,'source':'あ。','translation':'你好。'}
        with self.assertRaises(ValueError):r.rebuild(data,[dict(edit,source='错')])
        with self.assertRaises(ValueError):r.rebuild(data,[edit,edit])

    def test_raw_edit_splices_bytes_and_updates_pointers(self):
        data,records=sample()
        out=r.rebuild(data,[{'id':'81:0000','offset':2,'source_hex':'00000000','translation':'は'}])
        parsed=m.parse(out);changed=bytes.fromhex(parsed['messages'][0]['raw_hex'])
        self.assertEqual(changed,records[0][:2]+'は'.encode('utf-8')+records[0][6:])
        self.assertEqual([bytes.fromhex(x['raw_hex']) for x in parsed['messages'][1:]],records[1:])
        self.assertEqual(len(out),len(data)-1)
    def test_raw_edit_combined_with_span_edit(self):
        data,records=sample()
        edits=[{'id':'81:0000','span':0,'source':'あ。','translation':'你好。'},
               {'id':'81:0000','offset':0,'source_hex':'4011','translation':''}]
        out=r.rebuild(data,edits);parsed=m.parse(out);changed=bytes.fromhex(parsed['messages'][0]['raw_hex'])
        self.assertEqual(changed[:4],records[0][2:6])
        self.assertEqual(parsed['messages'][0]['candidate_text'][0]['text'],'你好。')
    def test_prefix_text_preserves_dynamic_command(self):
        data,records=sample()
        edit={'id':'81:0000','offset':0,'source_hex':'4011',
              'translation':'捡起了','suffix_hex':'4011'}
        out=r.rebuild(data,[edit]);changed=bytes.fromhex(m.parse(out)['messages'][0]['raw_hex'])
        self.assertEqual(changed,'捡起了'.encode('utf-8')+records[0])
        import check_translation
        check_translation.check(data,out,[edit])
        with self.assertRaises(ValueError):r.rebuild(data,[dict(edit,suffix_hex='4012')])
    def test_raw_edit_rejects_bad_input(self):
        data,_=sample()
        with self.assertRaises(ValueError):r.rebuild(data,[{'id':'81:0000','offset':2,'source_hex':'1111','translation':'x'}])
        with self.assertRaises(ValueError):r.rebuild(data,[{'id':'81:0000','offset':4,'source_hex':'0000ffff','translation':'x'}])
        with self.assertRaises(ValueError):r.rebuild(data,[{'id':'81:0000','offset':0,'source_hex':'','translation':'x'}])
        with self.assertRaises(ValueError):r.rebuild(data,[{'id':'81:0000','offset':200,'source_hex':'4011','translation':'x'}])
        with self.assertRaises(ValueError):r.rebuild(data,[{'id':'81:9999','offset':0,'source_hex':'4011','translation':'x'}])
        with self.assertRaises(ValueError):r.rebuild(data,[{'id':'81:0000','offset':0,'source_hex':'4011','translation':'x'},{'id':'81:0000','offset':1,'source_hex':'1100','translation':'y'}])
    def test_length_limit(self):
        data,_=sample();edit={'id':'81:0000','span':0,'source':'あ。','translation':'字'*256}
        with self.assertRaises(ValueError):r.rebuild(data,[edit])
if __name__=='__main__':unittest.main()
