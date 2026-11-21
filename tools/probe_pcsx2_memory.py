#!/usr/bin/env python3
"""Launch isolated PCSX2 and observe a specific EE RAM region read-only.

Linux/PCSX2-specific diagnostic: assumes shared memory file offsets correspond
to EE addresses; this is checked against a known ELF code signature. Do not
use this to make claims about real PS2 memory or later game states.
"""
import argparse,hashlib,json,os,signal,subprocess,time
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('executable');p.add_argument('datapath');p.add_argument('iso');p.add_argument('elf');p.add_argument('font');p.add_argument('report');p.add_argument('--seconds',type=float,default=12);p.add_argument('--address',type=lambda x:int(x,0),default=0x01e00000);p.add_argument('--detail',action='store_true');p.add_argument('--capture',help='write final observed memory bytes to a new local file');a=p.parse_args()
 if not 1<=a.seconds<=120:raise ValueError('seconds must be 1..120')
 elf=Path(a.elf).read_bytes();font=Path(a.font).read_bytes();signature=elf[0x75fd0:0x76000];expected=hashlib.sha256(font).hexdigest()
 if len(signature)!=48 or not font.startswith(b'font'):raise ValueError('bad probe input')
 env=os.environ.copy();env['QT_QPA_PLATFORM']='xcb';proc=subprocess.Popen([os.path.abspath(a.executable),'-datapath',os.path.abspath(a.datapath),'-batch','-fastboot',os.path.abspath(a.iso)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 start=time.monotonic();samples=[];fd=None;block=None
 try:
  while time.monotonic()-start<a.seconds and proc.poll() is None:
   if fd is None:
    try:
     for entry in os.listdir('/proc/%d/fd'%proc.pid):
      path='/proc/%d/fd/%s'%(proc.pid,entry)
      try:
       target=os.readlink(path)
       if target.startswith('/dev/shm/pcsx2_'):
        fd=os.open(path,os.O_RDONLY);break
      except OSError:pass
    except FileNotFoundError:break
   if fd is not None:
    try:
     code=os.pread(fd,len(signature),0x174fd0);block=os.pread(fd,len(font),a.address)
     sample={'elapsed_seconds':round(time.monotonic()-start,3),'code_signature_matches':code==signature,'font_header_matches':block[:32]==font[:32],'full_font_sha256_matches':hashlib.sha256(block).hexdigest()==expected}
     if a.detail and not sample['full_font_sha256_matches'] and sample['code_signature_matches']:
      changes=[i for i,(x,y) in enumerate(zip(block,font)) if x!=y]
      sample.update(changed_bytes=len(changes),first_changed=changes[0] if changes else None,last_changed=changes[-1] if changes else None)
     samples.append(sample)
    except OSError as exc:samples.append({'elapsed_seconds':round(time.monotonic()-start,3),'read_error':str(exc)})
   time.sleep(0.25)
 finally:
  if fd is not None:os.close(fd)
  if proc.poll() is None:
   proc.send_signal(signal.SIGINT)
   try:proc.wait(timeout=8)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
 if a.capture and block is not None:
  with open(a.capture,'xb') as f:f.write(block)
 report={'iso':os.path.basename(a.iso),'ee_address':a.address,'expected_font_sha256':expected,'samples':samples,'exit_code':proc.returncode,'warning':'Read-only PCSX2 startup observation; absence at sampled times does not establish why the segment is missing.'}
 with open(a.report,'x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps({'samples':len(samples),'code_matches':sum(x.get('code_signature_matches',False) for x in samples),'font_matches':sum(x.get('full_font_sha256_matches',False) for x in samples),'exit_code':proc.returncode},indent=2))
if __name__=='__main__':main()
