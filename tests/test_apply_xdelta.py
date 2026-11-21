import hashlib,subprocess,sys,tempfile,unittest
from pathlib import Path
class ApplyTests(unittest.TestCase):
 def test_hash_gate_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);src=base/'src';patch=base/'patch';out=base/'out';exe=base/'decoder'
   src.write_bytes(b'original');patch.write_bytes(b'patch')
   exe.write_text('#!/bin/sh\ncp "$3" "$5"\n');exe.chmod(0o755)
   h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
   args=[sys.executable,'tools/apply_xdelta.py',str(src),str(patch),str(out),'--xdelta',str(exe),'--source-sha256',h(src),'--patch-sha256',h(patch),'--target-sha256',h(src)]
   bad=args.copy();bad[bad.index('--source-sha256')+1]='0'*64
   self.assertNotEqual(subprocess.run(bad,capture_output=True).returncode,0);self.assertFalse(out.exists())
   self.assertEqual(subprocess.run(args,capture_output=True).returncode,0);self.assertEqual(out.read_bytes(),src.read_bytes())
   self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0);self.assertEqual(out.read_bytes(),src.read_bytes())
if __name__=='__main__':unittest.main()
