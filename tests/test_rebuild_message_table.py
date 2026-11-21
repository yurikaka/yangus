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
    def test_length_limit(self):
        data,_=sample();edit={'id':'81:0000','span':0,'source':'あ。','translation':'字'*256}
        with self.assertRaises(ValueError):r.rebuild(data,[edit])
if __name__=='__main__':unittest.main()
