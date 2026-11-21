import struct,sys,unittest
sys.path.insert(0,'tools');sys.path.insert(0,'tests')
import message_table as m
import rebuild_message_table as r
import replace_slot_part as replace
from test_message_table import sample

def slot_fixture():
    table,_=sample();table+=b'\0'*((-len(table))%64)
    header=bytearray(128);struct.pack_into('<II',header,0,23,128)
    offsets=[128]*21+[128+len(table),128+2*len(table)]
    struct.pack_into('<23I',header,8,*offsets)
    return bytes(header)+table*3

class SlotTests(unittest.TestCase):
    def test_noop(self):
        slot=slot_fixture()
        for part in (20,21,22):
            a,b=m.locate(slot,part);self.assertEqual(replace.replace(slot,part,slot[a:b]),slot)
    def test_growth_preserves_later_parts(self):
        slot=slot_fixture();a,b=m.locate(slot,20)
        replacement=r.rebuild(slot[a:b],[{'id':'81:0000','span':0,'source':'あ。','translation':'字'*70}])
        out=replace.replace(slot,20,replacement);s,e=m.locate(out,20)
        self.assertEqual(m.parse(out[s:e])['messages'][0]['candidate_text'][0]['text'],'字'*70)
        for part in (21,22):
            x,y=m.locate(slot,part);u,v=m.locate(out,part)
            self.assertEqual(slot[x:y],out[u:v]);self.assertGreater(u,x);self.assertEqual(u%64,0)
if __name__=='__main__':unittest.main()
