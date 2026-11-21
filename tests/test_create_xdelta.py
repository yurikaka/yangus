import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,'tools')
import create_xdelta
class DeltaTests(unittest.TestCase):
 def test_compare_lengths_and_content(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'b';a.write_bytes(b'abc');b.write_bytes(b'abc')
   self.assertTrue(create_xdelta.compare(a,b))
   b.write_bytes(b'abd');self.assertFalse(create_xdelta.compare(a,b))
   b.write_bytes(b'abc\x00');self.assertFalse(create_xdelta.compare(a,b))
if __name__=='__main__':unittest.main()
