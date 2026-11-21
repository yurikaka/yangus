import sys,unittest
sys.path.insert(0,'tools');sys.path.insert(0,'tests')
import build_core_menu as core,rebuild_message_table
from test_message_table import sample
class DuplicateMenuTests(unittest.TestCase):
 def test_copies_allow_different_trailing_padding(self):
  table,_=sample();self.assertEqual(core.require_matching_records(table,table+b'\0'*4),4)
 def test_changed_record_is_rejected(self):
  table,_=sample();edit={'id':'81:0000','span':0,'source':'あ。','translation':'你好。'}
  with self.assertRaises(ValueError):core.require_matching_records(table,rebuild_message_table.rebuild(table,[edit]))
if __name__=='__main__':unittest.main()
