#!/usr/bin/env python3
"""Find untranslated term literals whose Japanese differs only in kana width/script."""
import collections,hashlib,json,unicodedata
from pathlib import Path
import audit_overlapping_literal_terms,term_tokens,tokenize_terminology

ROOT=Path(__file__).resolve().parent.parent
OUTPUT=ROOT/'reports/术语假名异体候选扫描.json'
def normalize(text):
 text=unicodedata.normalize('NFKC',text)
 return ''.join(chr(ord(c)-0x60) if '\u30a1'<=c<='\u30f6' else c for c in text)
def has_variant(source,key):
 # A record may contain both the exact spelling and a normalized equivalent.
 # Counting overlapping normalized occurrences avoids suppressing the latter.
 normalized=normalize(source);target=normalize(key);count=0;start=0
 while True:
  start=normalized.find(target,start)
  if start<0:break
  count+=1;start+=1
 return count>source.count(key)
def matching_normalized_keys(source,trie):
 return audit_overlapping_literal_terms.find_keys(normalize(source),trie)
def main():
 registry=term_tokens.load_registry();terms=collections.defaultdict(list)
 for domain,items in registry.items():
  for source,values in items.items():
   if domain=='internal' and source in registry['atlas']:continue
   normalized=normalize(source)
   if len(normalized)<3 or not any('\u3041'<=c<='\u3096' for c in normalized):continue
   for index,value in enumerate(values):
    zh=term_tokens.expand(value,registry)
    if len(zh)>=2 or (domain=='atlas' and len(zh)==1):terms[normalized].append((domain,source,index,zh))
 trie=audit_overlapping_literal_terms.build_trie(terms)
 candidates=[];hashes={}
 for path in tokenize_terminology.paths():
  raw=path.read_bytes();hashes[str(path.relative_to(ROOT))]=hashlib.sha256(raw).hexdigest();groups=collections.defaultdict(list)
  for index,e in enumerate(json.loads(raw)):
   if isinstance(e.get('source'),str) and isinstance(e.get('translation'),str):groups[e.get('id',f'#{index}')].append((index,e))
  for ident,group in groups.items():
   source=''.join(e['source'].strip() for _,e in group)
   literal=''.join(term_tokens.MARKER.sub('',e['translation']) for _,e in group)
   if not literal:continue
   for normalized_match in sorted(matching_normalized_keys(source,trie)):
    for domain,key,index,zh in terms[normalized_match]:
     if not has_variant(source,key) or zh not in literal:continue
     candidates.append({'path':str(path.relative_to(ROOT)),'id':ident,'source':source,'normalized_match':normalized_match,'term':key,'domain':domain,'variant':index,'literal':zh,'positions':[i for i,_ in group]})
 result={'method':'同记录原文NFKC规范化并转换片假名为平假名，匹配已收录名称；比较规范化出现次数和原样出现次数，列出有异体且中文译名字面仍存在的候选。','limitations':'自动候选不能证明同一名称、语义或位置；不同词可能同形、可能为普通词，仍需逐项核查；未收录名称不在范围内。译名变体及跨标记字面内容等文本片段处理可能漏报。','input_sha256':hashes,'glossary_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (term_tokens.ATLAS,term_tokens.INTERNAL)},'candidates':candidates}
 OUTPUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('candidates',len(candidates))
if __name__=='__main__':main()
