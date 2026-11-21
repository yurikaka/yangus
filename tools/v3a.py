#!/usr/bin/env python3
"""Decode Yangus V3a payloads using libarchive's LH5 decoder.

V3a contains no observed checksum. A temporary LHA wrapper uses a synthesized
CRC; a second pass checks decoder completion against that CRC, not authenticity.
"""
import argparse, ctypes, ctypes.util, hashlib, struct

def crc16(data):
    crc=0
    for byte in data:
        crc ^= byte
        for _ in range(8): crc=(crc>>1)^ (0xA001 if crc&1 else 0)
    return crc

def setup():
    name=ctypes.util.find_library('archive')
    if not name: raise RuntimeError('libarchive not found')
    lib=ctypes.CDLL(name)
    funcs=[('archive_read_new',ctypes.c_void_p,[]),('archive_read_support_filter_all',ctypes.c_int,[ctypes.c_void_p]),('archive_read_support_format_lha',ctypes.c_int,[ctypes.c_void_p]),('archive_read_open_memory',ctypes.c_int,[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t]),('archive_read_next_header',ctypes.c_int,[ctypes.c_void_p,ctypes.POINTER(ctypes.c_void_p)]),('archive_read_data',ctypes.c_ssize_t,[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t]),('archive_error_string',ctypes.c_char_p,[ctypes.c_void_p]),('archive_read_free',ctypes.c_int,[ctypes.c_void_p])]
    for fn,ret,args in funcs:
        func=getattr(lib,fn);func.restype=ret;func.argtypes=args
    return lib

def decode_lha(lib,payload,size,checksum=None):
    name=b'x';body=b'-lh5-'+struct.pack('<III',len(payload),size,0)+bytes([0x20,0,len(name)])+name+struct.pack('<H',checksum or 0)
    blob=bytes([len(body),sum(body)&255])+body+payload+b'\0';src=ctypes.create_string_buffer(blob);ar=lib.archive_read_new()
    if not ar: raise RuntimeError('archive_read_new failed')
    def error():return (lib.archive_error_string(ar) or b'unknown libarchive error').decode(errors='replace')
    try:
        if lib.archive_read_support_filter_all(ar)<0 or lib.archive_read_support_format_lha(ar)<0 or lib.archive_read_open_memory(ar,src,len(blob))<0:raise ValueError(error())
        entry=ctypes.c_void_p()
        if lib.archive_read_next_header(ar,ctypes.byref(entry))!=0:raise ValueError(error())
        out=bytearray();buf=ctypes.create_string_buffer(65536)
        while len(out)<size:
            n=lib.archive_read_data(ar,buf,min(len(buf),size-len(out)))
            if n<=0: raise ValueError('short or invalid LH5 data: '+error())
            out.extend(buf.raw[:n])
        n=lib.archive_read_data(ar,buf,1)
        if checksum is None:
            if n<0 and 'CRC' not in error():raise ValueError(error())
        elif n!=0:raise ValueError('LH5 verification failed: '+error())
        return bytes(out)
    finally:lib.archive_read_free(ar)

def decompress(data,lib=None,max_output=64*1024*1024):
    if len(data)<16 or data[:4]!=b'\0V3a':raise ValueError('invalid V3a magic/header')
    raw,stored=struct.unpack_from('<II',data,8)
    if stored!=len(data) or raw>max_output:raise ValueError('invalid V3a size')
    payload=data[16:]
    if len(payload)==raw:return payload
    lib=lib or setup();result=decode_lha(lib,payload,raw); check=decode_lha(lib,payload,raw,crc16(result))
    if result!=check:raise ValueError('nondeterministic decoder result')
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args()
    with open(a.input,'rb') as f:data=decompress(f.read())
    with open(a.output,'xb') as f:f.write(data)
    with open(a.output,'rb') as f:
        if hashlib.file_digest(f,'sha256').digest()!=hashlib.sha256(data).digest():raise ValueError('output verification failed')
    print('decoded %d bytes sha256 %s' % (len(data),hashlib.sha256(data).hexdigest()))
if __name__=='__main__':main()
