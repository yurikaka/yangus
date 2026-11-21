import importlib.util
import struct
import unittest
spec=importlib.util.spec_from_file_location('message_table','tools/message_table.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def sample():
    values=[b'\x40\x11\0\0\0\0\xff\xff\x02\x30\x42\x30\x02\x0a',b'\xff\xff\x01\x30\x44\x0a',b'X\x0a',b'Y\x0a']
    first=12+4*12+4*4; p=first;h=bytearray(first)
    struct.pack_into('<III',h,0,1,4,sum(map(len,values)))
    for i,v in enumerate(values):
        struct.pack_into('<III',h,12+i*12,0x81+i,1,60+i*4)
        struct.pack_into('<I',h,60+i*4,p);p+=len(v)
    return h+b''.join(values),values
class MessageTableTests(unittest.TestCase):
    def test_extract_and_preserve(self):
        data,records=sample();parsed=m.parse(data)
        self.assertEqual([bytes.fromhex(x['raw_hex']) for x in parsed['messages']],records)
        self.assertEqual(parsed['messages'][0]['candidate_text'][0]['text'],'あ。')
    def test_bad_pointer_rejected(self):
        data,_=sample();data=bytearray(data);struct.pack_into('<I',data,64,len(data)+10)
        with self.assertRaises(ValueError):m.parse(data)
    def test_bad_text_length_rejected(self):
        with self.assertRaises(ValueError):m.candidate_text(b'\xff\xff\x02\x30\x42')
if __name__=='__main__':unittest.main()
