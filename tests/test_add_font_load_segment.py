import hashlib,struct,sys,unittest
from unittest.mock import patch
sys.path.insert(0,'tools');sys.path.insert(0,'tests')
import add_font_load_segment as segment,expand_font
from test_font_glyph import sample

def elf_fixture():
 b=bytearray(segment.FONT_OFFSET+len(sample()))
 b[:6]=b'\x7fELF\x01\x01';struct.pack_into('<I',b,28,52);struct.pack_into('<HH',b,42,32,3)
 struct.pack_into('<8I',b,52,0x70000000,0,0,0,0,0,0,4)
 struct.pack_into('<8I',b,84,1,0x1000,0x100000,0x100000,0x1000,0x1000,5,4096)
 struct.pack_into('<8I',b,116,1,0x2000,0x200000,0x200000,0x1000,0x2000,6,4096)
 b[0x75fd8:0x75fdc]=bytes.fromhex('3f00053c');b[0x75fe4:0x75fe8]=bytes.fromhex('40eea524')
 b[segment.FONT_OFFSET:]=sample();return bytes(b)
class SegmentTests(unittest.TestCase):
 def test_inject_with_static_nonoverlap(self):
  elf=elf_fixture();font=expand_font.expand(sample(),[(0x6361,bytes(1024)),(0x8fd9,bytes([1])*1024)])
  with patch.object(segment,'SOURCE',hashlib.sha256(elf).hexdigest()):
   out,off=segment.build(elf,font,0x01800000)
   self.assertEqual(out[off:],font);self.assertEqual(struct.unpack_from('<H',out,44)[0],4)
   self.assertEqual(struct.unpack_from('<8I',out,148),(1,off,0x01800000,0x01800000,len(font),len(font),6,4096))
   self.assertEqual(out[0x75fd8:0x75fdc],bytes.fromhex('8001053c'))
   self.assertEqual(out[segment.FONT_OFFSET:len(elf)],elf[segment.FONT_OFFSET:])
 def test_glyph_changes_require_flag(self):
  elf=elf_fixture()
  changed=bytearray(sample());changed[40]^=1
  with patch.object(segment,'SOURCE',hashlib.sha256(elf).hexdigest()):
   with self.assertRaises(ValueError):segment.build(elf,bytes(changed),0x01800000)
   out,off=segment.build(elf,bytes(changed),0x01800000,allow_glyph_changes=True)
   self.assertEqual(out[off:],bytes(changed))
 def test_reject_overlap_and_alignment(self):
  elf=elf_fixture()
  with patch.object(segment,'SOURCE',hashlib.sha256(elf).hexdigest()):
   for addr in (0x100000,0x1800001,0x2000000):
    with self.assertRaises(ValueError):segment.build(elf,sample(),addr)
if __name__=='__main__':unittest.main()
