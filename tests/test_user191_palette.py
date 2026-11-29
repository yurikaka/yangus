import sys,unittest
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import build_user191_original_palette as build

class FixedPaletteQuantizationTest(unittest.TestCase):
    def test_uses_only_existing_palette_and_preserves_transparent_ties(self):
        palette=np.array([[0,0,0,0],[219,219,219,0],[255,255,255,254],[10,80,200,128]],dtype=np.uint8)
        source=np.array([[[219,219,219,0],[250,250,250,255],[10,80,200,128],[1,2,3,0]]],dtype=np.uint8)
        original_indices=np.array([[1,0,0,1]],dtype=np.uint8)
        index,decoded,_,_,_=build.quantize(source,palette,original_indices)
        self.assertTrue(np.array_equal(index,[[1,2,3,1]]))
        self.assertTrue(np.array_equal(decoded,palette[index]))
        self.assertTrue(np.array_equal(palette,np.array([[0,0,0,0],[219,219,219,0],[255,255,255,254],[10,80,200,128]],dtype=np.uint8)))

if __name__=='__main__':unittest.main()
