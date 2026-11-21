#!/usr/bin/env python3
"""Experimentally pack V3a using external LHa encoder and block-tracing decoder.

Requires a local LHa decoder instrumented to emit exactly 'LHA_BLOCK <count>'
on stderr when reading each LH5 block. Does not guarantee game compatibility.
"""
import argparse,hashlib,os,re,struct,subprocess,tempfile
from pathlib import Path
import v3a

def pack(data,encoder,tracer):
    if not data:raise ValueError('empty input unsupported')
    with tempfile.TemporaryDirectory(prefix='yangus-lh5-') as work:
        path=Path(work);(path/'input.bin').write_bytes(data)
        run=subprocess.run([os.path.abspath(encoder),'a0q','archive.lzh','input.bin'],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        blob=(path/'archive.lzh').read_bytes()
        if len(blob)<24 or blob[2:7]!=b'-lh5-' or blob[20]!=0:raise ValueError('encoder did not produce level-0 LH5 archive')
        headlen=blob[0]+2
        if headlen<24 or headlen>len(blob) or sum(blob[2:headlen])%256!=blob[1]:raise ValueError('invalid LHA header')
        packed,unpacked=struct.unpack_from('<II',blob,7)
        if unpacked!=len(data) or headlen+packed>len(blob):raise ValueError('archive size mismatch')
        name_len=blob[21];crc_offset=22+name_len
        if crc_offset+2>headlen or struct.unpack_from('<H',blob,crc_offset)[0]!=v3a.crc16(data):raise ValueError('archive CRC mismatch')
        trace=subprocess.run([os.path.abspath(tracer),'tq','archive.lzh'],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        lines=trace.stderr.decode('ascii').splitlines()
        if not lines or any(not re.fullmatch(r'LHA_BLOCK [1-9][0-9]*',line) for line in lines):raise ValueError('missing or invalid LH5 block trace')
        out=b'\0V3a'+struct.pack('<III',len(lines),len(data),packed+16)+blob[headlen:headlen+packed]
        if v3a.decompress(out)!=data:raise ValueError('independent LH5 decode did not round-trip')
        return out,len(lines)

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('--lha',required=True);p.add_argument('--tracer',required=True);a=p.parse_args()
    with open(a.input,'rb') as f:data=f.read()
    result,blocks=pack(data,a.lha,a.tracer)
    with open(a.output,'xb') as f:f.write(result)
    with open(a.output,'rb') as f:
        if f.read()!=result:raise ValueError('output readback failed')
    print('packed %d bytes into %d bytes in %d LH5 blocks; sha256 %s' %(len(data),len(result),blocks,hashlib.sha256(result).hexdigest()))
if __name__=='__main__':main()
