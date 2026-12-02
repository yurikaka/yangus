#!/usr/bin/env python3
"""Build a research ISO with opening draft and two synchronized menu tables."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from fontTools.ttLib import TTFont
import term_tokens
import build_opening as base,check_translation,expand_font,font_glyph,inspect_font,message_table,pack_v3a,rasterize_glyph,rebuild_message_table,replace_slot_part,replace_fpk_entries,wzim,wzim_banner,wzim_picture_book,wzim_help,wzim_hud,wzim_title,wzim_icons
ROOT=base.ROOT

def require_matching_records(left,right):
 a=message_table.parse(left)['messages'];b=message_table.parse(right)['messages']
 if [(x['id'],x['raw_hex']) for x in a]!=[(x['id'],x['raw_hex']) for x in b]:raise ValueError('menu copies differ')
 return len(a)

def main(whole=False):
 p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('outdir',type=Path);p.add_argument('--lha',type=Path,required=True);p.add_argument('--tracer',type=Path,required=True);p.add_argument('--font',type=Path,default=ROOT/'fonts/NotoSansSC-wght500.ttf');p.add_argument('--opening',type=Path,default=ROOT/'translation/opening_draft.json');p.add_argument('--menu',type=Path,default=ROOT/'translation/menu_draft.json');p.add_argument('--items',type=Path);p.add_argument('--battle',type=Path);p.add_argument('--extra-manifest',type=Path,help='JSON array of {slots: [integer, ...], edits: path relative to manifest}');p.add_argument('--mov00',type=Path,help='MOV00 prologue subtitle draft JSON');p.add_argument('--mov-manifest',type=Path,help='JSON object mapping subtitle script name to draft JSON path');p.add_argument('--banners',type=Path,help='JSON object mapping area-banner slot id to {source, translation}');p.add_argument('--picture-book',type=Path,help='JSON dungeon-name atlas translations');p.add_argument('--picture-book-labels',type=Path,help='JSON picture-book label translations (requires --picture-book)');p.add_argument('--help-labels',type=Path,help='JSON help image label translations');p.add_argument('--hud-labels',type=Path,help='JSON HUD image label translations');p.add_argument('--title-labels',type=Path,help='JSON title image translations');p.add_argument('--status-icons',type=Path,help='JSON status icon translations');p.add_argument('--user-images',type=Path,help='structured texture input directory');p.add_argument('--user-image-manifest',type=Path,default=ROOT/'assets/confirmed_textures/manifest.json');a=p.parse_args()
 registry=term_tokens.load_registry()
 if whole:
  if a.opening == ROOT/'translation/opening_draft.json':a.opening=ROOT/'translation_whole/opening_events_draft.json'
  if a.menu == ROOT/'translation/menu_draft.json':a.menu=ROOT/'translation_whole/menu_settings_draft.json'
 glyph_orders={}
 if whole:
  import whole_message_table
 def load_edits(path):
  if not whole:return term_tokens.expand_entries(json.loads(path.read_text(encoding='utf-8')),registry)
  records,glyphs=whole_message_table.load_document(path,registry);glyph_orders[id(records)]=glyphs
  return records
 def rebuild_table(table,edits):
  return whole_message_table.rebuild(table,edits,registry) if whole else rebuild_message_table.rebuild(table,edits)
 def check_table(before,after,edits):
  return whole_message_table.check(before,after,edits,registry) if whole else check_translation.check(before,after,edits)
 iso=a.iso.resolve();out=a.outdir.resolve();font=a.font.resolve();lha=a.lha.resolve();tracer=a.tracer.resolve();opening=a.opening.resolve();menu=a.menu.resolve()
 if base.sha(iso)!=base.ISO_HASH or base.sha(font)!=base.FONT_HASH:raise ValueError('unexpected original ISO or font hash')
 out.mkdir(parents=True,exist_ok=False);scripts=ROOT/'tools';logs=[]
 def call(*args):
  try:result=base.run(args)
  except subprocess.CalledProcessError as exc:
   if exc.stdout:print(exc.stdout,file=sys.stderr)
   if exc.stderr:print(exc.stderr,file=sys.stderr)
   raise
  logs.append({'command':[str(x) for x in args],'stdout':result});return result
 arc=out/'original.BIN';elf=out/'original.elf'
 call(scripts/'iso9660.py',iso,'extract','/IMAGE.BIN;1',arc);call(scripts/'iso9660.py',iso,'extract','/SLPM_663.63;1',elf)
 if base.sha(arc)!=base.ARCHIVE_HASH or base.sha(elf)!=base.ELF_HASH:raise ValueError('extracted source hashes mismatch')
 slots=(154,4748)+((4767,) if a.battle else ())+((4787,) if a.items else ())+(4788,)
 if a.picture_book_labels and not a.picture_book:raise ValueError('--picture-book-labels requires --picture-book')
 if a.picture_book:slots+=(5,)
 if a.help_labels:slots+=(2,)
 if a.hud_labels:slots+=(4,)
 if a.title_labels:slots+=(9,153)
 if a.status_icons:slots+=(4732,)
 banner_map={}
 if a.banners:
  banner_path=a.banners.resolve();banner_map=json.loads(banner_path.read_text(encoding='utf-8'))
  if not isinstance(banner_map,dict) or not banner_map:raise ValueError('empty banner map')
  banner_slots=tuple(sorted(int(k) for k in banner_map))
  if any(n in slots for n in banner_slots):raise ValueError('banner slot collides with message slot')
  slots+=banner_slots
 extras=[]
 if a.extra_manifest:
  manifest_path=a.extra_manifest.resolve();spec=json.loads(manifest_path.read_text(encoding='utf-8'))
  if not isinstance(spec,list) or not spec:raise ValueError('extra manifest must be a nonempty array')
  seen=set(slots)
  for entry in spec:
   if not isinstance(entry,dict) or set(entry)!={'slots','edits'} or not isinstance(entry['slots'],list) or not entry['slots'] or not isinstance(entry['edits'],str):raise ValueError('invalid extra manifest entry')
   if any(type(n)!=int or n<=0 or n in seen for n in entry['slots']) or len(set(entry['slots']))!=len(entry['slots']):raise ValueError('duplicate or invalid extra slot')
   seen.update(entry['slots']);edits_path=(manifest_path.parent/entry['edits']).resolve()
   extra_edits=load_edits(edits_path)
   if not isinstance(extra_edits,list) or not extra_edits:raise ValueError('empty extra edits')
   extras.append((entry['slots'],edits_path,extra_edits));slots+=tuple(entry['slots'])
 for n in slots:
  print(f'Extracting slot {n}',flush=True)
  call(scripts/'fpk.py',arc,'extract',n,out/f'{n}.v3a');call(scripts/'v3a.py',out/f'{n}.v3a',out/f'{n}.bin')
 slot=(out/'154.bin').read_bytes();a0,b0=message_table.locate(slot,22);table=slot[a0:b0];standalone=(out/'4788.bin').read_bytes()
 require_matching_records(table,standalone)
 menu_edits=load_edits(menu);opening_edits=load_edits(opening)
 if not menu_edits or not opening_edits:raise ValueError('empty edits')
 rawopening=(out/'4748.bin').read_bytes()
 if hashlib.sha256(rawopening).hexdigest()!=base.TABLE_HASH:raise ValueError('unexpected opening table')
 newopening=rebuild_table(rawopening,opening_edits)
 new_embedded=rebuild_table(table,menu_edits);new_standalone=rebuild_table(standalone,menu_edits)
 checks={'opening':check_table(rawopening,newopening,opening_edits),'embedded_menu':check_table(table,new_embedded,menu_edits),'standalone_menu':check_table(standalone,new_standalone,menu_edits)}
 require_matching_records(new_embedded,new_standalone)
 newslot=replace_slot_part.replace(slot,22,new_embedded);changed={4748:newopening,4788:new_standalone};item_edits=[]
 if a.items:
  item_edits=load_edits(a.items)
  if not item_edits:raise ValueError('empty item edits')
  start,end=message_table.locate(slot,21);item_table=slot[start:end];item_standalone=(out/'4787.bin').read_bytes()
  require_matching_records(item_table,item_standalone)
  new_items=rebuild_table(item_table,item_edits);new_items_copy=rebuild_table(item_standalone,item_edits)
  checks['embedded_items']=check_table(item_table,new_items,item_edits);checks['standalone_items']=check_table(item_standalone,new_items_copy,item_edits)
  require_matching_records(new_items,new_items_copy)
  newslot=replace_slot_part.replace(newslot,21,new_items);changed[4787]=new_items_copy
 battle_edits=[]
 if a.battle:
  battle_edits=load_edits(a.battle)
  if not battle_edits:raise ValueError('empty battle edits')
  start,end=message_table.locate(slot,20);battle_table=slot[start:end];battle_standalone=(out/'4767.bin').read_bytes()
  require_matching_records(battle_table,battle_standalone)
  new_battle=rebuild_table(battle_table,battle_edits);new_battle_copy=rebuild_table(battle_standalone,battle_edits)
  checks['embedded_battle']=check_table(battle_table,new_battle,battle_edits);checks['standalone_battle']=check_table(battle_standalone,new_battle_copy,battle_edits)
  require_matching_records(new_battle,new_battle_copy)
  newslot=replace_slot_part.replace(newslot,20,new_battle);changed[4767]=new_battle_copy
 if a.picture_book:
  import struct
  book=(out/'5.bin').read_bytes();begin,end=struct.unpack_from('<II',newslot,8+4*4)
  if newslot[begin:end]!=book:raise ValueError('slot 5 and embedded picture-book copies differ')
  bookmap=json.loads(a.picture_book.read_text(encoding='utf-8'))
  labels=json.loads(a.picture_book_labels.read_text(encoding='utf-8')) if a.picture_book_labels else None
  patched=wzim_picture_book.patch_slot(book,bookmap,font,labels)
  if len(patched)!=len(book):raise ValueError('picture-book size changed')
  newslot=newslot[:begin]+patched+newslot[end:];changed[5]=patched
  checks['picture_book']={'names':sum(len(v) for v in bookmap.values()),'copies':2}
 if a.help_labels:
  import struct
  help_src=(out/'2.bin').read_bytes();begin,end=struct.unpack_from('<II',newslot,8+2*4)
  if newslot[begin:end]!=help_src:raise ValueError('slot 2 and embedded help copies differ')
  labels=json.loads(a.help_labels.read_text(encoding='utf-8'))
  patched=wzim_help.patch_slot(help_src,labels,font)
  if len(patched)!=len(help_src):raise ValueError('help image size changed')
  newslot=newslot[:begin]+patched+newslot[end:];changed[2]=patched
  checks['help_images']={'labels':len(labels),'copies':2}
 if a.hud_labels:
  import struct
  hud_src=(out/'4.bin').read_bytes();begin,end=struct.unpack_from('<II',newslot,8+3*4)
  if newslot[begin:end]!=hud_src:raise ValueError('slot 4 and embedded HUD copies differ')
  labels=json.loads(a.hud_labels.read_text(encoding='utf-8'))
  patched=wzim_hud.patch_slot(hud_src,labels,font)
  if len(patched)!=len(hud_src):raise ValueError('HUD image size changed')
  newslot=newslot[:begin]+patched+newslot[end:];changed[4]=patched
  checks['hud_images']={'labels':len(labels),'copies':2}
 if a.title_labels:
  titlemap=json.loads(a.title_labels.read_text(encoding='utf-8'))
  if set(titlemap)!={'9','153'}:raise ValueError('invalid title slots')
  for n in (9,153):
   changed[n]=wzim_title.patch_slot((out/f'{n}.bin').read_bytes(),titlemap[str(n)],font)
   checks[f'title_{n}']={'images':len(titlemap[str(n)])}
 if a.status_icons:
  import struct
  icon_src=(out/'4732.bin').read_bytes();begin,end=struct.unpack_from('<II',newslot,8+9*4)
  if newslot[begin:end]!=icon_src:raise ValueError('slot 4732 and embedded icon copies differ')
  labels=json.loads(a.status_icons.read_text(encoding='utf-8'))
  patched=wzim_icons.patch_slot(icon_src,labels,font)
  if len(patched)!=len(icon_src):raise ValueError('status icon size changed')
  newslot=newslot[:begin]+patched+newslot[end:];changed[4732]=patched
  checks['status_icons']={'labels':len(labels),'copies':2}
 changed[154]=newslot
 for extra_slots,edits_path,extra_edits in extras:
  first=(out/f'{extra_slots[0]}.bin').read_bytes();new_first=None
  for n in extra_slots:
   source=(out/f'{n}.bin').read_bytes();require_matching_records(first,source)
   translated=rebuild_table(source,extra_edits)
   checks[f'extra_{n}']=check_table(source,translated,extra_edits)
   if new_first is None:new_first=translated
   else:require_matching_records(new_first,translated)
   changed[n]=translated
 if banner_map:
  for n in banner_slots:
   raw=(out/f'{n}.bin').read_bytes();blobs=list(wzim.blobs(raw))
   if not blobs:raise ValueError(f'no wZIM blob in banner slot {n}')
   blob=blobs[0][2];patched=wzim_banner.patch(blob,banner_map[str(n)]['translation'],str(font))
   at=raw.find(blob)
   if at<0:raise ValueError(f'banner blob not located in slot {n}')
   changed[n]=raw[:at]+patched+raw[at+len(blob):]
   checks[f'banner_{n}']={'slot':n,'translation':banner_map[str(n)]['translation'],'blob_bytes':len(blob)}
 originalelf=elf.read_bytes();fi=inspect_font.inspect(originalelf,0x2efe40);font0=originalelf[0x2efe40:0x2efe40+fi['size']];existing={x['key'] for x in fi['entries']};mov_specs=[]
 if a.mov00:mov_specs.append(('mov00_prologue',a.mov00.resolve()))
 if a.mov_manifest:
  mp=a.mov_manifest.resolve();mov_map=json.loads(mp.read_text(encoding='utf-8'))
  if not isinstance(mov_map,dict) or not mov_map:raise ValueError('mov manifest must be a nonempty object')
  for name,rel in mov_map.items():
   if name=='mov00_prologue' and a.mov00:continue
   mov_specs.append((name,(mp.parent/rel).resolve()))
 mov_edits=[]
 for name,path in mov_specs:
  entries=term_tokens.expand_entries(json.loads(path.read_text(encoding='utf-8')),registry)
  if not entries or any(set(e)!={'start_frame','duration','source','translation'} for e in entries):raise ValueError('invalid mov draft: '+name)
  mov_edits.append((name,path,entries))
 mov00_glyph_edits=[{**e,'translation':e['translation'].replace('\t','')} for _,_,entries in mov_edits for e in entries]
 if whole:
  groups=[opening_edits,menu_edits,item_edits,battle_edits]+[entries for _,_,entries in extras]
  edits=[{'translation':s} for group in groups if group for s in glyph_orders[id(group)]]+mov00_glyph_edits
 else:edits=opening_edits+menu_edits+item_edits+battle_edits+[e for _,_,entries in extras for e in entries]+mov00_glyph_edits
 def is_cjk(c):
  code=ord(c);return 0x3400<=code<=0x4dbf or 0x4e00<=code<=0x9fff or 0xf900<=code<=0xfaff
 allchars=list(dict.fromkeys(c for e in edits for c in e['translation']))
 # Replace every existing CJK ideograph, including characters occurring only
 # in unchanged records, so all text uses the configured Chinese typeface.
 replace_chars=[chr(code) for code in sorted(existing) if is_cjk(chr(code))]
 chars=[c for c in allchars if ord(c) not in existing]
 if len(chars)%2:
  with TTFont(str(font),lazy=True) as face:cmap=face.getBestCmap()
  for code in range(0x4e00,0xa000):
   if code in cmap and code not in existing and chr(code) not in chars:chars.append(chr(code));break
  else:raise ValueError('no padding character')
 fontdata=expand_font.expand(font0,[(ord(c),rasterize_glyph.rasterize(str(font),c)) for c in chars])
 for c in replace_chars:
  gi=font_glyph.glyph_info(fontdata,0,ord(c))
  if gi['width']!=32:raise ValueError('unexpected glyph width for '+repr(c))
  fontdata=font_glyph.replace(fontdata,gi,rasterize_glyph.rasterize(str(font),c))
 # In-place replacement must not touch any glyph outside the replace set:
 # verify every other original key decodes to identical pixels.
 replace_set={ord(c) for c in replace_chars}
 for e in fi['entries']:
  if e['key'] in replace_set:continue
  try:
   before=font_glyph.decode(font0,font_glyph.glyph_info(font0,0,e['key']))
   after=font_glyph.decode(fontdata,font_glyph.glyph_info(fontdata,0,e['key']))
  except ValueError:
   continue
  if before!=after:raise ValueError('glyph outside replace set changed: %#x'%e['key'])
 (out/'font.bin').write_bytes(fontdata)
 keys={x['key'] for x in inspect_font.inspect(fontdata,0)['entries']}
 if any(ord(c) not in keys for e in edits for c in e['translation']):raise ValueError('missing glyph')
 blocks={};replacements={}
 for n in slots:
  print(f'Packing slot {n}',flush=True)
  raw=out/f'{n}-translated.bin';v3=out/f'{n}-translated.v3a';raw.write_bytes(changed[n]);packed,count=pack_v3a.pack(changed[n],str(lha),str(tracer));v3.write_bytes(packed);blocks[str(n)]=count
  replacements[n]=(packed,changed[n])
 current=out/'IMAGE-translated.BIN'
 archive_checks=replace_fpk_entries.replace_many(arc,replacements,current)
 if a.user_images:
  image_out=out/'user-images'
  call(scripts/'build_user191_original_palette.py','--source-archive',arc,'--base-archive',current,'--images',a.user_images.resolve(),'--manifest',a.user_image_manifest.resolve(),'--font',font,'--lha',lha,'--tracer',tracer,'--output',image_out)
  current=image_out/'IMAGE-191.BIN'
  checks['user_images']={'count':json.loads((image_out/'构建与颜色报告.json').read_text(encoding='utf-8'))['image_count'],'report':str(image_out/'构建与颜色报告.json'),'archive_checks':json.loads((image_out/'archive-check.json').read_text(encoding='utf-8'))}
 call(scripts/'add_font_load_segment.py',elf,out/'font.bin',out/'translated.elf','--load-address','0x01800000','--allow-glyph-changes')
 stage=out/'stage.iso';result=out/'core-menu-research.iso'
 call(scripts/'replace_iso_file.py',iso,'/IMAGE.BIN;1',current,stage)
 call(scripts/'relocate_iso_file.py',stage,'/SLPM_663.63;1',out/'translated.elf',result,'--source-sha256',base.sha(stage))
 for name,path,_entries in mov_edits:
  call(scripts/'patch_mov_subtitles.py',result,name,path)
 manifest={'source_iso_sha256':base.ISO_HASH,'opening_sha256':base.sha(opening),'menu_sha256':base.sha(menu),'font_sha256':base.FONT_HASH,'encoder_sha256':base.sha(lha),'tracer_sha256':base.sha(tracer),'added_glyphs':len(chars),'lh5_blocks':blocks,'checks':checks,'output_iso_sha256':base.sha(result),'commands':logs,'warning':'Research build; menu context, UI layouts, runtime memory and hardware compatibility unverified.'}
 manifest['archive_checks']=archive_checks
 if a.user_images:
  import prepare_confirmed_images
  _,image_files=prepare_confirmed_images.load(a.user_images)
  manifest['user_images_sha256']=prepare_confirmed_images.digest(image_files);manifest['user_image_manifest_sha256']=base.sha(a.user_image_manifest)
 if a.items:manifest['items_sha256']=base.sha(a.items)
 if a.battle:manifest['battle_sha256']=base.sha(a.battle)
 if a.extra_manifest:manifest['extra_manifest_sha256']=base.sha(a.extra_manifest);manifest['extra_edits']=[{'slots':ns,'sha256':base.sha(path)} for ns,path,_ in extras]
 if mov_edits:manifest['mov_scripts']=[{'script':name,'sha256':base.sha(path)} for name,path,_entries in mov_edits];manifest['output_iso_sha256']=base.sha(result)
 if banner_map:manifest['banners_sha256']=base.sha(a.banners);manifest['banner_slots']=len(banner_map)
 if a.picture_book:manifest['picture_book_sha256']=base.sha(a.picture_book)
 if a.picture_book_labels:manifest['picture_book_labels_sha256']=base.sha(a.picture_book_labels)
 if a.help_labels:manifest['help_labels_sha256']=base.sha(a.help_labels)
 if a.hud_labels:manifest['hud_labels_sha256']=base.sha(a.hud_labels)
 if a.title_labels:manifest['title_labels_sha256']=base.sha(a.title_labels)
 if a.status_icons:manifest['status_icons_sha256']=base.sha(a.status_icons)
 (out/'build-log.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in manifest.items() if k!='commands'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
