import sys,unittest
sys.path.insert(0,'tools');sys.path.insert(0,'tests')
import expand_font,font_glyph,inspect_font
from test_font_glyph import sample
class ExpandTests(unittest.TestCase):
 def test_expand_preserves_old_glyphs(self):
  src=sample();pixels0=font_glyph.decode(src,font_glyph.glyph_info(src,0,65));pixels1=font_glyph.decode(src,font_glyph.glyph_info(src,0,66))
  additions=[(0x6361,bytes([2])*1024),(0x8fd9,bytes([1])*1024)]
  out=expand_font.expand(src,additions)
  self.assertEqual(len(out)-len(src),544)
  self.assertEqual(font_glyph.decode(out,font_glyph.glyph_info(out,0,65)),pixels0)
  self.assertEqual(font_glyph.decode(out,font_glyph.glyph_info(out,0,66)),pixels1)
  for key,pixels in additions:self.assertEqual(font_glyph.decode(out,font_glyph.glyph_info(out,0,key)),pixels)
  self.assertEqual(inspect_font.inspect(out,0)['entry_count'],4)
 def test_noop_and_invalid(self):
  src=sample();self.assertEqual(expand_font.expand(src,[]),src)
  with self.assertRaises(ValueError):expand_font.expand(src,[(67,bytes(1024))])
  with self.assertRaises(ValueError):expand_font.expand(src,[(65,bytes(1024)),(67,bytes(1024))])
if __name__=='__main__':unittest.main()
