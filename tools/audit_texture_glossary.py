#!/usr/bin/env python3
"""Compare exact texture-manifest source names with the current glossary."""
import argparse,hashlib,json
from pathlib import Path
import term_tokens

ROOT=Path(__file__).resolve().parent.parent
MANIFEST=ROOT/'assets/confirmed_textures/manifest.json'
def audit(entries,registry):
 result={'matched':[],'different':[],'unmatched':[]}
 for entry in entries:
  source=entry.get('source');translation=entry.get('translation');ident=entry.get('id')
  if not isinstance(source,str) or not isinstance(translation,str):
   result['unmatched'].append({'id':ident,'source':source,'translation':translation,'reason':'缺少原文或译文'});continue
  domain='atlas' if source in registry['atlas'] else 'internal'
  values=registry[domain].get(source)
  if not values:
   result['unmatched'].append({'id':ident,'source':source,'translation':translation,'reason':'原文没有完全相同的词库键'});continue
  options=list(dict.fromkeys(term_tokens.expand(value,registry) for value in values))
  item={'id':ident,'source':source,'translation':translation,'domain':domain,'glossary_translations':options}
  result['matched' if translation in options else 'different'].append(item)
 return result
def main():
 p=argparse.ArgumentParser();p.add_argument('--atlas',type=Path,default=term_tokens.ATLAS);p.add_argument('--internal',type=Path,default=term_tokens.INTERNAL);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 registry=term_tokens.load_registry(a.atlas,a.internal);raw=MANIFEST.read_bytes();data=json.loads(raw);result=audit(data['entries'],registry)
 result={'method':'对已确认纹理清单的原文与术语库日文键做完全匹配，递归展开所有译法后比较清单文字。','limitations':'只比较清单文字，不读取图片像素；不同原文、组合文字、部分名称和未匹配项不在检查范围内。图片使用独立的原调色板索引输入，更新词库不会自动重绘图片。','manifest_sha256':hashlib.sha256(raw).hexdigest(),'glossary_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (a.atlas,a.internal)},'counts':{k:len(v) for k,v in result.items()},**result}
 a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(result['counts'])
if __name__=='__main__':main()
