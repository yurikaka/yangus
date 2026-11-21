import io,struct,sys,unittest
sys.path.insert(0,'tools')
import relocate_iso_file as r

def directory():
 name=b'SLPM_663.63;1';n=33+len(name)+(1 if len(name)%2==0 else 0);b=bytearray(n);b[0]=n
 struct.pack_into('<I',b,2,123);struct.pack_into('>I',b,6,123)
 struct.pack_into('<I',b,10,456);struct.pack_into('>I',b,14,456)
 struct.pack_into('<H',b,28,1);struct.pack_into('>H',b,30,1);b[32]=len(name);b[33:33+len(name)]=name
 return bytes(b)
class RelocateTests(unittest.TestCase):
 def test_find_record(self):
  d=directory();pos,rec=r.root_record(io.BytesIO(d),{'root':{'extent':0,'size':len(d)}},'/SLPM_663.63;1')
  self.assertEqual(pos,0);self.assertEqual(rec['extent'],123);self.assertEqual(rec['size'],456)
  with self.assertRaises(ValueError):r.root_record(io.BytesIO(d),{'root':{'extent':0,'size':len(d)}},'/MISSING')
 def test_zero_range(self):
  f=io.BytesIO(b'\0'*10+b'X'+b'\0'*20)
  self.assertTrue(r.zero_region(f,0,10));self.assertFalse(r.zero_region(f,0,11));self.assertFalse(r.zero_region(f,0,32))
if __name__=='__main__':unittest.main()
