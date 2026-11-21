import struct,sys,unittest
sys.path.insert(0,'tools')
import font_glyph

def sample():
 width=16;record=b'_f'+struct.pack('<HIII',16+width*16,16,16,width)+bytes((i*37)%256 for i in range(width*16))
 img=b'fimg'+struct.pack('<I',8+len(record))+record
 ref=b'fref'+struct.pack('<I',24)+struct.pack('<IIII',65,0x80,66,0x82)
 return b'font'+struct.pack('<I',16+len(img)+len(ref))+img+ref+b'_i\x08\x00\x00\x02\x20\x00'
class GlyphTests(unittest.TestCase):
 def test_roundtrip_and_partner_preservation(self):
  src=sample();a=font_glyph.glyph_info(src,0,65);b=font_glyph.glyph_info(src,0,66)
  original=font_glyph.decode(src,a);partner=font_glyph.decode(src,b)
  self.assertEqual(font_glyph.replace(src,a,original),src)
  changed=font_glyph.replace(src,a,bytes([3])*len(original))
  self.assertEqual(font_glyph.decode(changed,a),bytes([3])*len(original))
  self.assertEqual(font_glyph.decode(changed,b),partner)
  self.assertEqual(changed[:a['record_offset']+16],src[:a['record_offset']+16])
 def test_invalid_values(self):
  src=sample();info=font_glyph.glyph_info(src,0,65)
  with self.assertRaises(ValueError):font_glyph.replace(src,info,bytes([4])*512)
  with self.assertRaises(ValueError):font_glyph.glyph_info(src,0,67)
if __name__=='__main__':unittest.main()
