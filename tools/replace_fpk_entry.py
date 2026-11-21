#!/usr/bin/env python3
"""Replace one FPK entry only if it fits; output is a new research archive."""
import argparse,hashlib,json,os,shutil,struct
import fpk,v3a

def digest_region(f,offset,size):
    f.seek(offset);h=hashlib.sha256()
    while size:
        b=f.read(min(size,4*1024*1024))
        if not b:raise ValueError('truncated input')
        h.update(b);size-=len(b)
    return h.digest()

def main():
    p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('entry',type=int);p.add_argument('replacement');p.add_argument('expected_decoded');p.add_argument('output');a=p.parse_args()
    if os.path.exists(a.output) or os.path.realpath(a.archive)==os.path.realpath(a.output):raise ValueError('output must be new')
    with open(a.replacement,'rb') as f:replacement=f.read()
    with open(a.expected_decoded,'rb') as f:expected=f.read()
    if v3a.decompress(replacement)!=expected:raise ValueError('replacement decoding mismatch')
    with open(a.archive,'rb') as src:
        inv=fpk.read_index(src)
        if a.entry<0 or a.entry>=len(inv['entries']):raise ValueError('invalid entry')
        entry=inv['entries'][a.entry]
        if not entry['stored_size']:raise ValueError('empty entry cannot be replaced')
        following=[x['relative_offset'] for x in inv['entries'] if x['stored_size'] and x['relative_offset']>entry['relative_offset']]
        limit=min(following) if following else inv['size']-inv['data_offset']
        capacity=limit-entry['relative_offset']
        if len(replacement)>capacity:raise ValueError('replacement exceeds allocated space')
        rawsize=struct.unpack_from('<I',replacement,8)[0]
        hashes={x['id']:digest_region(src,x['offset'],x['stored_size']) for x in inv['entries'] if x['stored_size'] and x['id']!=a.entry}
        src.seek(0)
        with open(a.output,'xb') as dst:
            shutil.copyfileobj(src,dst,4*1024*1024)
            dst.seek(entry['offset']);dst.write(replacement)
            dst.seek(inv['table_offset']+a.entry*16+8);dst.write(struct.pack('<II',len(replacement),rawsize))
    with open(a.output,'rb') as out:
        rebuilt=fpk.read_index(out)
        for x in rebuilt['entries']:
            if x['id']!=a.entry and x!=inv['entries'][x['id']]:raise ValueError('unrelated index changed')
            if x['id'] in hashes and digest_region(out,x['offset'],x['stored_size'])!=hashes[x['id']]:raise ValueError('unrelated data changed')
        out.seek(entry['offset']);readback=out.read(len(replacement))
        if readback!=replacement or v3a.decompress(readback)!=expected:raise ValueError('replacement readback failed')
        out.seek(0);archive_hash=hashlib.file_digest(out,'sha256').hexdigest()
    print(json.dumps({'id':a.entry,'allocated_bytes':capacity,'replacement_bytes':len(replacement),'other_entries_verified':len(hashes),'output_sha256':archive_hash,'warning':'Research archive, game compatibility not established'},indent=2))
if __name__=='__main__':main()
