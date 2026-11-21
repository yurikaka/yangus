import struct,sys,unittest
sys.path.insert(0,'tools')
import inspect_font

def font():
 image=b'fimg'+struct.pack('<I',24)+b'_f'+struct.pack('<H',16)+bytes(12)
 ref=b'fref'+struct.pack('<I',24)+struct.pack('<IIII',0x20,0x80,0x4e00,0x1180)
 return b'font'+struct.pack('<I',16+len(image)+len(ref))+image+ref+b'_i\x08\x00\x00\x02\x20\x00'
class FontTests(unittest.TestCase):
 def test_structure(self):
  x=inspect_font.inspect(font(),0)
  self.assertEqual(x['entry_count'],2);self.assertEqual(x['ranges']['cjk_unified_ideographs'],1)
 def test_truncated(self):
  with self.assertRaises(ValueError):inspect_font.inspect(font()[:-1],0)
 def test_unsorted(self):
  b=bytearray(font());struct.pack_into('<I',b,len(b)-16,1)
  with self.assertRaises(ValueError):inspect_font.inspect(b,0)
if __name__=='__main__':unittest.main()
