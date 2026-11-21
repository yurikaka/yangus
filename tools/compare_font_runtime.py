#!/usr/bin/env python3
"""Compare original and expanded font mappings before/after PCSX2 startup."""
import argparse,hashlib,json
import inspect_font

def main():
 p=argparse.ArgumentParser();p.add_argument('original');p.add_argument('original_memory');p.add_argument('expanded');p.add_argument('expanded_memory');a=p.parse_args()
 paths=[a.original,a.original_memory,a.expanded,a.expanded_memory];data=[];infos=[]
 for path in paths:
  with open(path,'rb') as f:b=f.read()
  info=inspect_font.inspect(b,0)
  if info['size']!=len(b):raise ValueError('unexpected font length')
  data.append(b);infos.append(info)
 maps=[{x['key']:x['value'] for x in info['entries']} for info in infos];old,old_mem,new,new_mem=maps
 if old.keys()!=old_mem.keys() or new.keys()!=new_mem.keys() or not old.keys()<=new.keys():raise ValueError('unexpected key changes')
 common=old.keys()&new.keys();old_changes={k for k in old if old[k]!=old_mem[k]};new_changes={k for k in new if new[k]!=new_mem[k]}
 conflicts=[k for k in common if old_mem[k]!=new_mem[k] and old[k]==new[k]]
 def before_fref_same(i,j):
  end=infos[i]['fref_offset'];return data[i][:end]==data[j][:end]
 out={'file_sha256':[hashlib.sha256(b).hexdigest() for b in data],'original_mapping_count':len(old),'expanded_mapping_count':len(new),'original_runtime_changed_keys':len(old_changes),'expanded_runtime_changed_keys':len(new_changes),'shared_changed_keys':len(old_changes&new_changes),'original_image_unchanged':before_fref_same(0,1),'expanded_image_unchanged':before_fref_same(2,3),'runtime_value_mismatch_count_for_same_stored_value':len(conflicts),'runtime_mismatch_keys':[hex(k) for k in sorted(conflicts)[:32]],'added_keys':{hex(k):{'stored_value':new[k],'runtime_value':new_mem[k]} for k in sorted(new.keys()-old.keys())},'warning':'Snapshot comparison during opening; not proof of later game or hardware behavior.'}
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
