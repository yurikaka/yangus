#!/usr/bin/env python3
"""Read-only, bounded PCSX2 EE memory search; never modifies emulator state."""
import argparse,hashlib,json,os

def main():
 p=argparse.ArgumentParser();p.add_argument('pid',type=int);p.add_argument('needle_file');p.add_argument('report');a=p.parse_args()
 with open(a.needle_file,'rb') as f:needle=f.read()
 if not 4<=len(needle)<=4096:raise ValueError('needle length must be 4..4096 bytes')
 fd=None
 for entry in os.listdir(f'/proc/{a.pid}/fd'):
  path=f'/proc/{a.pid}/fd/{entry}'
  try:
   if os.readlink(path).startswith(f'/dev/shm/pcsx2_{a.pid} '):fd=os.open(path,os.O_RDONLY);break
  except OSError:continue
 if fd is None:raise ValueError('PCSX2 shared-memory handle not found')
 try:data=os.pread(fd,32*1024*1024,0)
 finally:os.close(fd)
 if len(data)!=32*1024*1024:raise ValueError('short EE memory read')
 offsets=[];start=0
 while (i:=data.find(needle,start))>=0:offsets.append(i);start=i+1
 report={'needle_sha256':hashlib.sha256(needle).hexdigest(),'needle_length':len(needle),'memory_bytes_scanned':len(data),'offsets':offsets,'warning':'One point-in-time PCSX2 memory observation; byte matches do not prove text was rendered.'}
 with open(a.report,'x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
