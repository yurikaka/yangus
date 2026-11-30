"""Resolve explicit build-time terminology references in structured text inputs.

These are source-level markers, never game opcodes. Unknown, ambiguous or
malformed references fail the build rather than leaking into game text.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ATLAS=ROOT/'translation/glossary_monster_atlas.json'
INTERNAL=ROOT/'translation/glossary_internal.json'
MARKER=re.compile(r'\{\{term:(atlas|internal):([^{}|#]+)(?:\|([0-9]+))?(?:#([0-9]+):([0-9]*))?\}\}')

def load_registry(atlas_path=ATLAS,internal_path=INTERNAL):
 result={}
 for domain,path in [('atlas',atlas_path),('internal',internal_path)]:
  entries=json.loads(Path(path).read_text(encoding='utf-8'))['entries'];terms={}
  for e in entries:
   key=e.get('source');values=[e.get('translation')] if domain=='atlas' else e.get('translations',[])
   if not isinstance(key,str) or not key or key in terms or any(not isinstance(v,str) or not v for v in values):raise ValueError(f'invalid {domain} term: {key!r}')
   if values:terms[key]=values
  result[domain]=terms
 for key in result['atlas'].keys() & result['internal'].keys():
  if result['internal'][key]!=['{{term:atlas:'+key+'}}']:
   raise ValueError(f'duplicate terminology must refer to atlas entry: {key}')
 return result

def expand(text,registry,_stack=()):
 if not isinstance(text,str):raise TypeError('translation must be a string')
 def replace(m):
  domain,key,index,start,end=m.groups()
  if key not in registry[domain]:raise ValueError(f'unknown terminology reference: {domain}:{key}')
  values=registry[domain][key]
  ref=(domain,key,index)
  if ref in _stack:raise ValueError(f'cyclic terminology reference: {domain}:{key}')
  if index is None:
   if len(values)!=1:raise ValueError(f'ambiguous terminology reference: {domain}:{key}')
   n=0
  else:n=int(index)
  if n>=len(values):raise ValueError(f'terminology variant out of range: {domain}:{key}|{n}')
  value=expand(values[n],registry,_stack+(ref,))
  if start is None:return value
  first=int(start);last=int(end) if end else None
  if last is not None and first>=last:raise ValueError(f'invalid term slice: {domain}:{key}#{start}:{end}')
  # A shortened name can leave a later fragment empty. Python's bounded
  # slices preserve the name exactly while retaining the original controls.
  return value[first:last]
 result=MARKER.sub(replace,text)
 if '{{term:' in result:raise ValueError('malformed or unresolved terminology reference')
 return result

def expand_entries(entries,registry):
 return [{**e,'translation':expand(e['translation'],registry)} if isinstance(e,dict) and 'translation' in e else e for e in entries]
