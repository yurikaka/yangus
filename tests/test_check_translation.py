import sys,unittest
sys.path.insert(0,'tools');sys.path.insert(0,'tests')
import check_translation as c,rebuild_message_table as rebuild
from test_message_table import sample
class TranslationTests(unittest.TestCase):
 def test_valid_translation_and_preservation(self):
  source,_=sample();edits=[{'id':'81:0000','span':0,'source':'あ。','translation':'你好。'}]
  result=c.check(source,rebuild.rebuild(source,edits),edits)
  self.assertEqual(result['edited_spans'],1);self.assertEqual(result['estimated_width_warnings'],[])
 def test_control_change_rejected(self):
  source,_=sample();edits=[{'id':'81:0000','span':0,'source':'あ。','translation':'你好。'}];out=bytearray(rebuild.rebuild(source,edits));out[76]=0x41
  with self.assertRaises(ValueError):c.check(source,bytes(out),edits)
 def test_raw_edit_valid_and_accounted(self):
  source,_=sample();edits=[{'id':'81:0000','offset':2,'source_hex':'00000000','translation':'把'}]
  result=c.check(source,rebuild.rebuild(source,edits),edits)
  self.assertEqual(result['edited_raw_bytes'],1);self.assertEqual(result['edited_spans'],0)
 def test_unlisted_raw_change_rejected(self):
  source,_=sample();edits=[{'id':'81:0000','offset':2,'source_hex':'00000000','translation':'把'}]
  out=rebuild.rebuild(source,edits)
  with self.assertRaises(ValueError):c.check(source,out,[])
  with self.assertRaises(ValueError):c.check(source,out,[dict(edits[0],translation='的')])
 def test_missing_and_long(self):
  source,_=sample();edits=[{'id':'81:0000','span':0,'source':'あ。','translation':'字'*20}];out=rebuild.rebuild(source,edits)
  self.assertEqual(len(c.check(source,out,edits)['estimated_width_warnings']),1)
  with self.assertRaises(ValueError):c.check(source,source,edits)
if __name__=='__main__':unittest.main()
