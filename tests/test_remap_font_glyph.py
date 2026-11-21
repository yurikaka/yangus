import sys,unittest
sys.path.insert(0,'tools');sys.path.insert(0,'tests')
import font_glyph,inspect_font,remap_font_glyph
from test_font_glyph import sample
class RemapTests(unittest.TestCase):
 def test_sorted_remap_preserves_pair(self):
  src=sample();original_partner=font_glyph.decode(src,font_glyph.glyph_info(src,0,66));pixels=bytes([2])*512
  out,partner=remap_font_glyph.remap(src,0,65,67,pixels)
  self.assertEqual(partner,66);self.assertEqual(len(out),len(src))
  self.assertEqual(font_glyph.decode(out,font_glyph.glyph_info(out,0,67)),pixels)
  self.assertEqual(font_glyph.decode(out,font_glyph.glyph_info(out,0,66)),original_partner)
  self.assertEqual([x['key'] for x in inspect_font.inspect(out,0)['entries']],[66,67])
 def test_reject_existing_target(self):
  with self.assertRaises(ValueError):remap_font_glyph.remap(sample(),0,65,66,bytes(512))
if __name__=='__main__':unittest.main()
