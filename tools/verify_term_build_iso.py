#!/usr/bin/env python3
"""Check the confirmed term build inputs and bytewise equivalence to r327."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BUILD=ROOT/'build/confirmed-terms-v4';BASE=ROOT/'build/yangus-r327-test.iso';RESULT=BUILD/'core-menu-research.iso'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 log=json.loads((BUILD/'build-log.json').read_text(encoding='utf-8'));paths={'translation/opening_events_draft.json':log['opening_sha256'],'translation/menu_settings_draft.json':log['menu_sha256'],'translation/battle_messages_draft.json':log['battle_sha256'],'translation/part21_full_draft.json':log['items_sha256']}
 manifest=json.loads((ROOT/'translation/shared_scenes/manifest_with_prison.json').read_text(encoding='utf-8'));extra={tuple(x['slots']):x['sha256'] for x in log['extra_edits']};assert len(extra)==len(manifest)
 for e in manifest:paths['translation/shared_scenes/'+e['edits']]=extra[tuple(e['slots'])]
 movpath=ROOT/'translation/mov_scripts/manifest.json';mov=json.loads(movpath.read_text(encoding='utf-8'));movhash={e['script']:e['sha256'] for e in log['mov_scripts']};assert set(mov)==set(movhash)
 for name,rel in mov.items():paths[str((movpath.parent/rel).resolve().relative_to(ROOT))]=movhash[name]
 bad=[p for p,expected in paths.items() if sha(ROOT/p)!=expected];assert not bad,bad
 assert sha(ROOT/'translation/glossary_internal.json')==log['internal_glossary']['sha256']
 assert sha(ROOT/'translation/glossary_monster_atlas.json')==log['monster_atlas_glossary']['sha256']
 baseline=sha(BASE);result=sha(RESULT);assert result==baseline==log['output_iso_sha256']
 subprocess.run(['cmp',str(BASE),str(RESULT)],check=True)
 out={'baseline':'build/yangus-r327-test.iso','output':'build/yangus-terms-v4.iso','baseline_sha256':baseline,'output_sha256':result,'bytewise_cmp_equal':True,'verified_text_input_count':len(paths),'verified_subtitle_scripts':len(mov),'atlas_sha256':log['monster_atlas_glossary']['sha256'],'internal_sha256':log['internal_glossary']['sha256'],'known_glossary_conflicts':log['internal_glossary']['known_conflicts'],'limitations':'证明当前术语库下ISO逐字节一致及构建日志输入哈希一致；不证明未来更改术语的语义、版面或全部文本中没有未识别名称。'}
 (ROOT/'reports/术语标记ISO构建输入与逐字节验证.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
