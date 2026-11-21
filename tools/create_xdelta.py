#!/usr/bin/env python3
"""Create and independently verify a local VCDIFF research patch.

The caller pins source and target hashes. Output directory must be new. This
preserves source and target files; it does not certify redistribution rights or
whether a research build is ready to release.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path

def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def compare(a,b):
 with a.open('rb') as x,b.open('rb') as y:
  while True:
   left=x.read(4*1024*1024);right=y.read(4*1024*1024)
   if left!=right:return False
   if not left:return True

def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('target',type=Path);p.add_argument('outdir',type=Path);p.add_argument('--xdelta',type=Path,required=True);p.add_argument('--source-sha256',required=True);p.add_argument('--target-sha256',required=True);a=p.parse_args()
 source=a.source.resolve();target=a.target.resolve();exe=a.xdelta.resolve();out=a.outdir.resolve()
 sourcehash=digest(source);targethash=digest(target)
 if sourcehash!=a.source_sha256.lower() or targethash!=a.target_sha256.lower():raise ValueError('source or target SHA-256 does not match')
 if source.stat().st_size!=target.stat().st_size:raise ValueError('different ISO sizes are not supported by this research workflow')
 out.mkdir(parents=True,exist_ok=False);patch=out/'research.xdelta';decoded=out/'verification.iso'
 def invoke(args):
  run=subprocess.run([str(exe),*map(str,args)],capture_output=True,text=True)
  if run.returncode:raise RuntimeError('xdelta failed: '+run.stderr.strip())
  return run
 # -A omits application filename metadata; Adler32 remains enabled.
 invoke(['-9','-e','-A','-s',source,target,patch]);invoke(['-d','-s',source,patch,decoded])
 if digest(decoded)!=targethash or not compare(decoded,target):raise ValueError('reconstructed image differs from target')
 version_output=invoke(['-V']);version=(version_output.stdout or version_output.stderr).strip()
 manifest={'source_sha256':sourcehash,'target_sha256':targethash,'patch_sha256':digest(patch),'patch_size':patch.stat().st_size,'xdelta_sha256':digest(exe),'xdelta_version':version,'reconstructed_sha256':digest(decoded),'bytewise_target_match':True,'warning':'Research patch only: incomplete translation, hardware compatibility and redistribution contents unverified.'}
 (out/'verification.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
