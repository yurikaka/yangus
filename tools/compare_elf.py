#!/usr/bin/env python3
"""Report changed ELF32 MIPS file-backed sections and executable words."""
import argparse,collections,hashlib,json,struct
try:
 from capstone import Cs,CS_ARCH_MIPS,CS_MODE_MIPS32,CS_MODE_LITTLE_ENDIAN
except ImportError:
 Cs=None

def sections(data):
 if len(data)<52 or data[:6]!=b'\x7fELF\x01\x01' or struct.unpack_from('<H',data,18)[0]!=8:raise ValueError('expected 32-bit little-endian MIPS ELF')
 shoff=struct.unpack_from('<I',data,32)[0];entsize,n,idx=struct.unpack_from('<HHH',data,46)
 if entsize<40 or n==0 or idx>=n or shoff+n*entsize>len(data):raise ValueError('invalid section table')
 rows=[struct.unpack_from('<10I',data,shoff+i*entsize) for i in range(n)];name=rows[idx];names=data[name[4]:name[4]+name[5]];out=[]
 for x in rows:
  if x[0]>=len(names):raise ValueError('invalid section name')
  end=names.find(b'\0',x[0]);name=names[x[0]:end].decode('ascii',errors='replace')
  if x[1]!=8 and x[4]+x[5]>len(data):raise ValueError('section out of bounds')
  out.append({'name':name,'type':x[1],'flags':x[2],'address':x[3],'offset':x[4],'size':x[5]})
 return out

def main():
 p=argparse.ArgumentParser();p.add_argument('original');p.add_argument('patched');a=p.parse_args()
 with open(a.original,'rb') as f:orig=f.read()
 with open(a.patched,'rb') as f:patched=f.read()
 if len(orig)!=len(patched):raise ValueError('different ELF lengths')
 secs=sections(orig)
 if secs!=sections(patched):raise ValueError('section layouts differ')
 dis=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32|CS_MODE_LITTLE_ENDIAN) if Cs else None
 def ins(data,off,addr):
  if not dis:return None
  i=list(dis.disasm(data[off:off+4],addr));return (i[0].mnemonic+' '+i[0].op_str) if i else None
 out=[]
 for s in secs:
  if s['type']==8 or not s['size']:continue
  start,end=s['offset'],s['offset']+s['size']; changed=[i for i in range(start,end) if orig[i]!=patched[i]]
  if not changed:continue
  r={'name':s['name'],'offset':start,'address':s['address'],'size':s['size'],'changed_bytes':len(changed)}
  if s['flags']&4:
   r['changed_words']=[]
   for off in sorted(set(i&~3 for i in changed)):
    addr=s['address']+off-start
    r['changed_words'].append({'file_offset':off,'address':addr,'original_hex':orig[off:off+4].hex(),'patched_hex':patched[off:off+4].hex(),'original_mips32':ins(orig,off,addr),'patched_mips32':ins(patched,off,addr)})
  else:
   clusters=[];first=last=changed[0];count=1
   for off in changed[1:]:
    if off-last>512:clusters.append({'start':first,'end_exclusive':last+1,'changed_bytes':count});first=off;count=0
    last=off;count+=1
   clusters.append({'start':first,'end_exclusive':last+1,'changed_bytes':count});r['clusters_gap_512']=clusters
  out.append(r)
 print(json.dumps({'original_sha256':hashlib.sha256(orig).hexdigest(),'patched_sha256':hashlib.sha256(patched).hexdigest(),'sections':out,'warning':'MIPS32 disassembly may omit PS2 R5900 instructions; no semantic classification is assumed.'},indent=2))
if __name__=='__main__':main()
