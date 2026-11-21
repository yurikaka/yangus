#!/usr/bin/env python3
"""Diagnostic LH5 prefix extraction, including the decoder failure status.

This does not verify the decompressed bytes and is not a successful decode if
libarchive reports an error. Never use its output for rebuilding the game.
"""
import argparse,ctypes,hashlib,json,struct
import v3a

def read_prefix(data):
 if len(data)<16 or data[:4]!=b'\0V3a':raise ValueError('not V3a')
 size,stored=struct.unpack_from('<II',data,8)
 if stored!=len(data) or size>64*1024*1024:raise ValueError('invalid sizes')
 payload=data[16:];body=b'-lh5-'+struct.pack('<III',len(payload),size,0)+bytes([0x20,0,1])+b'x'+bytes(2)
 blob=bytes([len(body),sum(body)&255])+body+payload+b'\0';src=ctypes.create_string_buffer(blob);lib=v3a.setup();ar=lib.archive_read_new()
 if not ar:raise RuntimeError('archive allocation failed')
 def err():return (lib.archive_error_string(ar) or b'').decode(errors='replace')
 try:
  if lib.archive_read_support_filter_all(ar)<0 or lib.archive_read_support_format_lha(ar)<0 or lib.archive_read_open_memory(ar,src,len(blob))<0:raise ValueError(err())
  entry=ctypes.c_void_p()
  if lib.archive_read_next_header(ar,ctypes.byref(entry))!=0:raise ValueError(err())
  result=bytearray();buf=ctypes.create_string_buffer(65536)
  while len(result)<size:
   n=lib.archive_read_data(ar,buf,min(len(buf),size-len(result)))
   if n<=0:return bytes(result),{'declared_size':size,'returned_size':len(result),'status':n,'error':err(),'complete':False}
   result.extend(buf.raw[:n])
  n=lib.archive_read_data(ar,buf,1)
  # The synthetic CRC is not the game's; CRC error is expected, not verification.
  return bytes(result),{'declared_size':size,'returned_size':len(result),'status':n,'error':err(),'complete':False,'note':'full length reached; synthetic CRC is not source verification'}
 finally:lib.archive_read_free(ar)

def main():
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('report');a=p.parse_args()
 with open(a.input,'rb') as f:data=f.read()
 result,report=read_prefix(data);report.update(input_sha256=hashlib.sha256(data).hexdigest(),prefix_sha256=hashlib.sha256(result).hexdigest(),warning='Unverified diagnostic prefix; not usable as a complete resource')
 with open(a.output,'xb') as f:f.write(result)
 with open(a.report,'x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
