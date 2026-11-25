#!/usr/bin/env python3
"""Reproducibly build the opening-dialogue research ISO from the original disc.

This is not a complete translation or a release build. External LHa encoder and
block-tracing decoder are required; see reports/v3a_recompression.md.
"""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
import iso9660,inspect_font,rasterize_glyph,rebuild_message_table,expand_font,pack_v3a
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parent.parent
ISO_HASH='e2d02ccd0ea70c8ed91cd6ea05f142139e51b7f70db06cd15d0fbd4f8fa9464d'
ELF_HASH='9e3fb22cf3fc67a36f565d9295331473a5b1a94710daec286bd470da649d0829'
ARCHIVE_HASH='19b54d85caef2bbd8e78ec05b9263a280d0b75f3ca9feaaf6325f51dc22fa764'
TABLE_HASH='03b9fa60da4f30a2a6d56fc98884002552985b1d392b32dace8105e97e3625ff'
FONT_HASH='56121560131141c9975e0ff54aa600732367e411667342222bf6bf37a21bf2be'  # NotoSansSC-wght500.ttf (variable instance, wght=500; final font choice)
def sha(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(args):
 return subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True,text=True,capture_output=True).stdout

def main():
 p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('outdir',type=Path);p.add_argument('--lha',type=Path,required=True);p.add_argument('--tracer',type=Path,required=True);p.add_argument('--font',type=Path,default=ROOT/'fonts/NotoSansSC-wght500.ttf');p.add_argument('--translation',type=Path,default=ROOT/'translation/opening_draft.json');a=p.parse_args()
 iso=a.iso.resolve();out=a.outdir.resolve();font=a.font.resolve();encoder=a.lha.resolve();tracer=a.tracer.resolve()
 if sha(iso)!=ISO_HASH or sha(font)!=FONT_HASH:raise ValueError('unexpected original ISO or font hash')
 out.mkdir(parents=True,exist_ok=False)
 logs=[]
 def call(*args):
  result=run(args);logs.append({'command':[str(x) for x in args],'stdout':result});return result
 scripts=ROOT/'tools';archive=out/'IMAGE.BIN';elf=out/'original.elf';v3=out/'4748.v3a';raw=out/'4748.bin'
 call(scripts/'iso9660.py',iso,'extract','/IMAGE.BIN;1',archive)
 call(scripts/'iso9660.py',iso,'extract','/SLPM_663.63;1',elf)
 if sha(archive)!=ARCHIVE_HASH or sha(elf)!=ELF_HASH:raise ValueError('unexpected extracted resource hash')
 call(scripts/'fpk.py',archive,'extract',4748,v3);call(scripts/'v3a.py',v3,raw)
 if sha(raw)!=TABLE_HASH:raise ValueError('unexpected message table hash')
 edits=json.loads(a.translation.read_text(encoding='utf-8'))
 if not isinstance(edits,list) or not edits:raise ValueError('translation must be a nonempty edit array')
 source=raw.read_bytes();changed=rebuild_message_table.rebuild(source,edits);(out/'4748-translated.bin').write_bytes(changed)
 origelf=elf.read_bytes();info=inspect_font.inspect(origelf,0x2efe40);font0=origelf[0x2efe40:0x2efe40+info['size']];existing={x['key'] for x in info['entries']}
 chars=list(dict.fromkeys(c for e in edits for c in e['translation'] if ord(c) not in existing))
 if len(chars)%2:
  # Reuse an existing glyph as the companion is not supported by this format.
  with TTFont(str(font),lazy=True) as face:cmap=face.getBestCmap()
  for codepoint in range(0x4e00,0xa000):
   c=chr(codepoint)
   if codepoint in cmap and codepoint not in existing and c not in chars:chars.append(c);break
  else:raise ValueError('no available padding glyph')
 additions=[(ord(c),rasterize_glyph.rasterize(str(font),c)) for c in chars]
 expanded=expand_font.expand(font0,additions);(out/'font.bin').write_bytes(expanded)
 keys={x['key'] for x in inspect_font.inspect(expanded,0)['entries']}
 if any(ord(c) not in keys for e in edits for c in e['translation']):raise ValueError('font missing translated characters')
 packed,blocks=pack_v3a.pack(changed,str(encoder),str(tracer));(out/'4748-translated.v3a').write_bytes(packed)
 call(scripts/'replace_fpk_entry.py',archive,4748,out/'4748-translated.v3a',out/'4748-translated.bin',out/'IMAGE-translated.BIN')
 call(scripts/'add_font_load_segment.py',elf,out/'font.bin',out/'translated.elf','--load-address','0x01800000')
 stage=out/'stage.iso';result=out/'opening-research.iso'
 call(scripts/'replace_iso_file.py',iso,'/IMAGE.BIN;1',out/'IMAGE-translated.BIN',stage)
 call(scripts/'relocate_iso_file.py',stage,'/SLPM_663.63;1',out/'translated.elf',result,'--source-sha256',sha(stage))
 manifest={'source_iso_sha256':ISO_HASH,'translation_sha256':sha(a.translation),'font_sha256':FONT_HASH,'encoder_sha256':sha(encoder),'tracer_sha256':sha(tracer),'message_count':len({e['id'] for e in edits}),'translated_spans':len(edits),'added_glyphs':len(chars),'lh5_blocks':blocks,'output_iso_sha256':sha(result),'commands':logs,'warning':'Research build, incomplete translation, dynamic memory and hardware compatibility unverified.'}
 (out/'build-log.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in manifest.items() if k!='commands'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
