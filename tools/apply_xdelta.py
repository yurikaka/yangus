#!/usr/bin/env python3
"""Apply a pinned xdelta patch to a new ISO with full-file SHA-256 checks."""
import argparse,hashlib,os,subprocess,tempfile
from pathlib import Path

def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('patch',type=Path);p.add_argument('output',type=Path);p.add_argument('--xdelta',type=Path,required=True);p.add_argument('--source-sha256',required=True);p.add_argument('--patch-sha256',required=True);p.add_argument('--target-sha256',required=True);a=p.parse_args()
 source=a.source.resolve();patch=a.patch.resolve();out=a.output.absolute();exe=a.xdelta.resolve()
 if out.exists() or out.is_symlink():raise ValueError('output already exists')
 if digest(source)!=a.source_sha256.lower():raise ValueError('source SHA-256 mismatch')
 if digest(patch)!=a.patch_sha256.lower():raise ValueError('patch SHA-256 mismatch')
 with tempfile.TemporaryDirectory(prefix='.yangus-xdelta-',dir=out.parent) as tmp:
  candidate=Path(tmp)/'candidate.iso'
  run=subprocess.run([str(exe),'-d','-s',str(source),str(patch),str(candidate)],capture_output=True,text=True)
  if run.returncode:raise RuntimeError('xdelta failed: '+run.stderr.strip())
  if digest(candidate)!=a.target_sha256.lower():raise ValueError('reconstructed target SHA-256 mismatch')
  # Atomic, no-overwrite publication within the same filesystem.
  os.link(candidate,out)
 print('verified output SHA-256',a.target_sha256.lower())
if __name__=='__main__':main()
