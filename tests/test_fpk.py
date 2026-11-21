import importlib.util
import os
import struct
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('fpk', 'tools/fpk.py')
fpk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fpk)

def archive(entries):
    base=0x800; size=0x2000; b=bytearray(size)
    b[:4]=b'fpk\0'
    struct.pack_into('<5I',b,8,len(entries),2048,128,128,16*len(entries))
    struct.pack_into('<2I',b,40,base,size-base)
    for i,(offset,stored,raw) in enumerate(entries):
        struct.pack_into('<4I',b,0x80+16*i,0,offset,stored,raw)
        if stored: struct.pack_into('<4sIII',b,base+offset,b'\0V3a',1,raw,stored)
    return b

class TestFpk(unittest.TestCase):
    def scan(self,data):
        with tempfile.TemporaryFile() as f:
            f.write(data);f.seek(0);return fpk.read_index(f)
    def test_reordered_entries(self):
        x=self.scan(archive([(2048,16,20),(0,16,30),(0,0,0)]))
        self.assertEqual([v['relative_offset'] for v in x['entries']],[2048,0,0])
    def test_overlap_rejected(self):
        data=archive([(0,2064,20),(2048,16,30)])
        with self.assertRaisesRegex(ValueError,'overlapping'):self.scan(data)
    def test_wrong_header_size_rejected(self):
        data=archive([(0,16,20)])
        struct.pack_into('<I',data,0x800+8,21)
        with self.assertRaisesRegex(ValueError,'V3a header'):self.scan(data)

if __name__=='__main__':unittest.main()
