import collections,copy,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import audit_cross_span_proper_names,verify_compound_name_reviews,tokenize_terminology,audit_kana_variants,audit_texture_glossary,audit_overlapping_literal_terms,audit_monster_family_fragments,audit_source_names_different_translation,summarize_source_name_reviews,verify_name_table_review_snapshot,term_tokens,patch_mov_subtitles,rebuild_message_table,message_table,verify_longer_glossary_only_iso,verify_term_conversion_equivalence
from test_message_table import sample

class TermTokenTests(unittest.TestCase):
 def test_compound_review_detects_new_and_changed_candidates(self):
  internal={'entries':[{'source':'甲乙','translations':['甲乙']}]}; candidate={'source':'甲乙','variant':0,'after':'{{term:internal:甲}}乙'}
  review={'entries':[{'source':'甲乙','variant':0,'current':'甲乙','proposed':candidate['after'],'decision':'不绑定','reason':'不同名称'}]}
  with patch.object(verify_compound_name_reviews.bind_compound_glossary_terms,'bind',return_value=(internal,[candidate])):
   self.assertFalse(any(verify_compound_name_reviews.verify(internal,{},review).values()))
   self.assertEqual(verify_compound_name_reviews.verify(internal,{}, {'entries':[]})['unreviewed'],[('甲乙',0)])
   internal['entries'][0]['translations'][0]='新甲乙'
   self.assertEqual(verify_compound_name_reviews.verify(internal,{},review)['stale'],[('甲乙',0)])
 def test_cross_span_name_scan_handles_space_and_marker_boundaries(self):
  words={'杨':['杨格斯','杨格']}
  self.assertEqual(audit_cross_span_proper_names.split_matches('你好杨　','　格斯',words),['杨格斯','杨格'])
  self.assertEqual(audit_cross_span_proper_names.split_matches('杨{{term:atlas:スライム}}','格斯',words),[])
  self.assertEqual(audit_cross_span_proper_names.split_matches('杨','{{term:atlas:スライム}}格斯',words),[])
 def test_name_table_review_detects_changed_or_unreviewed_record(self):
  record={'id':'ec:0001','status':'字面待审','translation':'旧'}
  review={'entries':[{'id':'ec:0001','snapshot':dict(record)}]}
  self.assertFalse(any(verify_name_table_review_snapshot.verify({'entries':[record]},review).values()))
  record['translation']='新'
  self.assertEqual(verify_name_table_review_snapshot.verify({'entries':[record]},review)['stale'],['ec:0001'])
  self.assertEqual(verify_name_table_review_snapshot.verify({'entries':[record]},{'entries':[]})['unreviewed'],['ec:0001'])
 def test_source_candidate_review_expires_when_translation_changes(self):
  row={'path':'x','id':'1','source_term':'名前','entries':[0],'domain':'internal','source':'名前','translation':'你','tagged':'你'}
  review={**row,'decision':'不绑定','reason':'代词'}
  args=({'candidates':[row]},{'decisions':[review]},{'候选':[]})
  self.assertEqual(summarize_source_name_reviews.summarize(*args)[0]['decision'],'不绑定')
  row['translation']='名字'
  self.assertEqual(summarize_source_name_reviews.summarize(*args)[0]['decision'],'未判断')
 def test_source_name_scan_tracks_recursive_variants_and_styling(self):
  registry={'atlas':{'人物':['姓名']},'internal':{'称呼':['{{term:atlas:人物}}之友','{{term:atlas:人物@dots}}']}}
  deps=audit_source_names_different_translation.dependencies('{{term:internal:称呼|1}}',registry)
  self.assertEqual(deps,{('atlas','人物'),('internal','称呼')})
  registry['atlas']['人物']=['{{term:internal:称呼|1}}']
  with self.assertRaises(ValueError):audit_source_names_different_translation.dependencies('{{term:internal:称呼|1}}',registry)
 def test_source_name_scan_does_not_hide_candidates_for_common_single_character_variant(self):
  self.assertFalse(audit_source_names_different_translation.has_substantial_variant('我有点累了',['疲劳','累']))
  self.assertTrue(audit_source_names_different_translation.has_substantial_variant('消除了疲劳',['疲劳','累']))
 def test_family_scan_joins_spans_and_ignores_japanese_spacing(self):
  source=audit_monster_family_fragments.joined_source([{'source':'スラ'}, {'source':'イム　'}, {'source':'系の'}])
  self.assertIn('スライム系',source)
 def test_single_character_atlas_names_are_audited(self):
  self.assertTrue(audit_overlapping_literal_terms.eligible_translation('atlas','龙'))
  self.assertFalse(audit_overlapping_literal_terms.eligible_translation('internal','龙'))
  self.assertTrue(audit_overlapping_literal_terms.eligible_translation('internal','龙族'))
 def test_overlapping_source_terms_are_all_found(self):
  trie=audit_overlapping_literal_terms.build_trie(['マヒ','マヒのたね','たね'])
  self.assertEqual(audit_overlapping_literal_terms.find_keys('マヒのたねを使う',trie),{'マヒ','マヒのたね','たね'})
 def test_favorite_food_context_follows_its_glossary_variant(self):
  registry=term_tokens.load_registry(); registry['internal']['好物'][2]='爱食'
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  self.assertIn('爱食草类道具',term_tokens.expand(rows[11748]['translation'],registry))
 def test_all_sliced_term_references_follow_short_and_long_updates(self):
  registry=term_tokens.load_registry(); groups=collections.defaultdict(list)
  for path in tokenize_terminology.paths():
   for row in json.loads(path.read_text(encoding='utf-8')):
    for m in term_tokens.MARKER.finditer(row.get('translation','')):
     domain,key,index,start,end,style=m.groups()
     if start is not None:
      self.assertIsNone(style)
      groups[(str(path),row.get('id'),domain,key,index)].append((int(start),int(end) if end else None,m.group()))
  self.assertTrue(groups)
  for (_,_,domain,key,index),parts in groups.items():
   parts.sort(key=lambda p:p[0]); self.assertEqual(parts[0][0],0)
   self.assertIsNone(parts[-1][1])
   for left,right in zip(parts,parts[1:]):self.assertEqual(left[1],right[0])
   for replacement in ('新','更新后的新名称'):
    changed=copy.deepcopy(registry); n=int(index) if index is not None else 0
    changed[domain][key][n]=replacement
    self.assertEqual(''.join(term_tokens.expand(p[2],changed) for p in parts),replacement)
 def test_dragon_category_repetition_follows_glossary(self):
  registry=term_tokens.load_registry(); registry['internal']['怪物系别:ドラゴン']=['飞龙']
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  self.assertIn('飞龙中之飞龙',term_tokens.expand(rows[7633]['translation'],registry))
  self.assertIn('飞龙族',term_tokens.expand(rows[11699]['translation'],registry))
  registry['atlas']['ドラゴン']=['飞龙']
  self.assertIn('一条飞龙',term_tokens.expand(rows[11592]['translation'],registry))
 def test_location_variant_references_follow_glossary(self):
  registry=term_tokens.load_registry()
  for path,index,key,new in [('translation/shared_scenes/slot-4742.json',1665,'村長の家','村长住处'),('translation/mov_scripts/mov01_12.json',25,'盗賊アジト','盗贼巢穴')]:
   registry['internal'][key]=[new]
   row=json.loads((ROOT/path).read_text(encoding='utf-8'))[index]
   self.assertIn(new,term_tokens.expand(row['translation'],registry))
 def test_monster_variant_names_follow_base_terms(self):
  registry=term_tokens.load_registry()
  registry['internal']['リンリン']=['测试铃']
  registry['internal']['テンツク']=['测试蛞蝓']
  for key,expected in [('マージリンリン','法师测试铃'),('ラストテンツク','终极测试蛞蝓'),('スーパーテンツク','超级测试蛞蝓')]:
   self.assertEqual(term_tokens.expand('{{term:internal:'+key+'}}',registry),expected)
 def test_paralysis_effect_follows_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['マヒ']=['新状态']
  rows=json.loads((ROOT/'translation/shared_scenes/slot-4750.json').read_text(encoding='utf-8'))
  for i in (796,835):self.assertIn('新状态',term_tokens.expand(rows[i]['translation'],registry))
 def test_kana_variant_scan_detects_overlapping_normalized_names(self):
  trie=audit_overlapping_literal_terms.build_trie(['かげ','かげのきし'])
  found=audit_kana_variants.matching_normalized_keys('カゲノキシ',trie)
  self.assertEqual(found,{'かげ','かげのきし'})
 def test_kana_variant_normalization_preserves_identity(self):
  self.assertEqual(audit_kana_variants.normalize('ｶｵをアラウ'),audit_kana_variants.normalize('かおをあらう'))
  self.assertNotEqual(audit_kana_variants.normalize('ホイミ'),audit_kana_variants.normalize('ベホイミ'))
  self.assertTrue(audit_kana_variants.has_variant('ホイミとほいみ','ホイミ'))
  self.assertFalse(audit_kana_variants.has_variant('ホイミとホイミ','ホイミ'))
 def test_texture_metadata_audit_detects_glossary_only_update(self):
  registry={'atlas':{'人物':['旧名']},'internal':{'人物の家':['{{term:atlas:人物}}的家']}}
  entries=[{'id':'1','source':'人物の家','translation':'旧名的家'}, {'id':'2','source':'未知','translation':'未知'}]
  self.assertEqual(len(audit_texture_glossary.audit(entries,registry)['matched']),1)
  registry['atlas']['人物']=['新名']
  result=audit_texture_glossary.audit(entries,registry)
  self.assertEqual(result['different'][0]['glossary_translations'],['新名的家'])
  self.assertEqual(len(result['unmatched']),1)
 def test_longer_name_record_replacement_updates_utf16_length(self):
  text='莫力与莫力';encoded=text.encode('utf-16-be')
  original='莫力'.encode('utf-8')+b'\x01\xff\xff'+bytes([len(encoded)//2])+encoded+b'\x0a'
  actual=verify_longer_glossary_only_iso.replace_name_in_record(original,'莫力','莫利力')
  changed='莫利力与莫利力'.encode('utf-16-be')
  self.assertEqual(actual,'莫利力'.encode('utf-8')+b'\x01\xff\xff'+bytes([len(changed)//2])+changed+b'\x0a')
 def setUp(self):self.registry={'atlas':{'スライム':['史莱姆']},'internal':{'鍛冶屋':['铁匠','铁匠铺']}}
 def test_glossary_update_changes_all_uses(self):
  text='{{term:atlas:スライム}}和{{term:atlas:スライム}}'
  self.assertEqual(term_tokens.expand(text,self.registry),'史莱姆和史莱姆')
  self.registry['atlas']['スライム']=['黏液怪']
  self.assertEqual(term_tokens.expand(text,self.registry),'黏液怪和黏液怪')
 def test_dotted_name_follows_glossary_for_different_lengths(self):
  registry=term_tokens.load_registry()
  marker='{{term:atlas:ヤンガス@dots}}'
  self.assertEqual(term_tokens.expand(marker,registry),'杨·格·斯')
  registry['atlas']['ヤンガス']=['新姓名长']
  self.assertEqual(term_tokens.expand(marker,registry),'新·姓·名·长')
  registry['atlas']['ヤンガス']=['杨']
  self.assertEqual(term_tokens.expand(marker,registry),'杨')
  with self.assertRaises(ValueError):term_tokens.expand('{{term:atlas:ヤンガス@unknown}}',registry)
 def test_dungeon_context_variants_remain_in_glossary(self):
  registry=term_tokens.load_registry()
  texts=['{{term:internal:おそろしの大水道|0}}','{{term:internal:おそろしの大水道|1}}']
  self.assertEqual([term_tokens.expand(t,registry) for t in texts],['恐怖大水道','恐怖的大水道'])
  registry['internal']['おそろしの大水道']=['新水道','新的水道']
  self.assertEqual([term_tokens.expand(t,registry) for t in texts],['新水道','新的水道'])
 def test_breath_staff_follows_context_variant(self):
  registry=term_tokens.load_registry()
  staff='{{term:internal:こおりのいきの杖}}'
  self.assertEqual(term_tokens.expand(staff,registry),'寒冰气息之杖')
  registry['internal']['こおりのいき'][1]='新冰息'
  self.assertEqual(term_tokens.expand(staff,registry),'新冰息之杖')
 def test_magic_water_context_variant_updates_from_glossary(self):
  registry=term_tokens.load_registry();marker='{{term:internal:魔法の水|1}}'
  self.assertEqual(term_tokens.expand(marker,registry),'魔法水')
  registry['internal']['魔法の水'][1]='新魔水'
  self.assertEqual(term_tokens.expand(marker,registry),'新魔水')
 def test_ability_description_variant_follows_glossary(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='ef:0085' and 'あやしいおどり' in e.get('source',''))
  self.assertEqual(term_tokens.expand(row['translation'],registry),'用诡异的舞蹈，')
  registry['internal']['あやしいおどり'][1]='神秘舞蹈'
  self.assertEqual(term_tokens.expand(row['translation'],registry),'用神秘舞蹈，')
 def test_weapon_shop_daughter_variants_follow_shared_shop_term(self):
  registry=term_tokens.load_registry()
  variants=['{{term:internal:武器屋の娘|0}}','{{term:internal:武器屋の娘|1}}']
  self.assertEqual([term_tokens.expand(t,registry) for t in variants],['武器店老板的女儿','武器店的女儿'])
  registry['internal']['武器屋'][0]='兵器铺'
  self.assertEqual([term_tokens.expand(t,registry) for t in variants],['兵器铺老板的女儿','兵器铺的女儿'])
 def test_maggie_son_variant_follows_maggie(self):
  registry=term_tokens.load_registry();marker='{{term:internal:魔法屋の息子|2}}'
  self.assertEqual(term_tokens.expand(marker,registry),'麦基的儿子')
  registry['internal']['マギー']=['新名字']
  self.assertEqual(term_tokens.expand(marker,registry),'新名字的儿子')
 def test_ritual_context_variant_updates_from_glossary(self):
  registry=term_tokens.load_registry();marker='{{term:internal:復活の儀|1}}'
  self.assertEqual(term_tokens.expand(marker,registry),'复活的仪式')
  registry['internal']['復活の儀'][1]='新的仪式'
  self.assertEqual(term_tokens.expand(marker,registry),'新的仪式')
 def test_merchant_title_variants_follow_name_and_own_glossary_entry(self):
  registry=term_tokens.load_registry();marker='{{term:internal:道具屋キュリオ|1}}'
  self.assertEqual(term_tokens.expand(marker,registry),'道具商库里奥')
  registry['internal']['キュリオ']=['新名']
  self.assertEqual(term_tokens.expand(marker,registry),'道具商新名')
  registry['internal']['道具屋キュリオ'][1]='店主新名'
  self.assertEqual(term_tokens.expand(marker,registry),'店主新名')
 def test_scorching_description_follows_ability_variant(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='ef:0033' and 'しゃくねつのほのお' in e.get('source',''))
  self.assertEqual(term_tokens.expand(row['translation'],registry),'吐出灼热的火焰，')
  registry['internal']['しゃくねつ'][1]='新的火焰'
  self.assertEqual(term_tokens.expand(row['translation'],registry),'吐出新的火焰，')
 def test_fatigue_and_fear_system_text_follow_verb_variants(self):
  registry=term_tokens.load_registry()
  for marker, original, replacement in [('{{term:internal:つかれ|1}}','累','疲惫'),('{{term:internal:おびえ|1}}','害怕','畏惧')]:
   self.assertEqual(term_tokens.expand(marker,registry),original)
   key='つかれ' if original=='累' else 'おびえ'
   registry['internal'][key][1]=replacement
   self.assertEqual(term_tokens.expand(marker,registry),replacement)
 def test_favorite_context_follows_base_and_complete_term(self):
  registry=term_tokens.load_registry();marker='{{term:internal:大好物|1}}'
  self.assertEqual(term_tokens.expand(marker,registry),'最喜欢')
  registry['internal']['好物'][0]='喜爱'
  self.assertEqual(term_tokens.expand(marker,registry),'最喜爱')
  registry['internal']['大好物'][1]='最中意'
  self.assertEqual(term_tokens.expand(marker,registry),'最中意')
 def test_favorite_noun_variant_is_editable(self):
  registry=term_tokens.load_registry();marker='{{term:internal:好物|1}}'
  self.assertEqual(term_tokens.expand(marker,registry),'好物')
  registry['internal']['好物'][1]='喜爱之物'
  self.assertEqual(term_tokens.expand(marker,registry),'喜爱之物')
 def test_merge_mode_description_follows_mode_name(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='eb:0025' and '{{term:internal:融合}}时' in e.get('translation',''))
  self.assertIn('融合时',term_tokens.expand(row['translation'],registry))
  registry['internal']['融合']=['新名称']
  self.assertIn('新名称时',term_tokens.expand(row['translation'],registry))
 def test_ride_description_follows_verb_variant(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='eb:0024' and e.get('span')==1)
  self.assertIn('骑在',term_tokens.expand(row['translation'],registry))
  registry['internal']['乗る'][1]='坐'
  self.assertIn('坐在',term_tokens.expand(row['translation'],registry))
 def test_cross_span_ability_description_follows_glossary(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='ef:0091' and e.get('span')==1)
  self.assertEqual(term_tokens.expand(row['translation'],registry),'眼瞳瞪视')
  registry['internal']['にらみつけ']=['凝视']
  self.assertEqual(term_tokens.expand(row['translation'],registry),'眼瞳凝视')
 def test_whip_description_follows_full_ability(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='ef:0092' and e.get('span')==0)
  self.assertEqual(term_tokens.expand(row['translation'],registry),'用麻痹之鞭攻击，')
  registry['internal']['しびれムチ']=['电鞭']
  self.assertEqual(term_tokens.expand(row['translation'],registry),'用电鞭攻击，')
 def test_poison_recovery_follows_base_status(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='81:0554' and e.get('span')==1)
  self.assertEqual(term_tokens.expand(row['translation'],registry),'解除了中毒状态。')
  registry['internal']['毒']=['剧毒']
  self.assertEqual(term_tokens.expand(row['translation'],registry),'解除了中剧毒状态。')
 def test_partner_poison_dialogue_follows_status_term(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='8c:2210' and '{{term:internal:毒状態|1}}' in e.get('translation',''))
  self.assertIn('中毒',term_tokens.expand(row['translation'],registry))
  registry['internal']['毒状態'][1]='新状态'
  self.assertIn('新状态',term_tokens.expand(row['translation'],registry))
 def test_ability_description_split_follows_replacement(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  spans=[e for e in rows if e.get('id')=='ef:0081' and e.get('span') in (0,1)]
  self.assertEqual(''.join(term_tokens.expand(e['translation'],registry) for e in spans),'用冷场的故事木偶剧，')
  registry['internal']['冷めるストーリー']=['新剧情']
  self.assertEqual(''.join(term_tokens.expand(e['translation'],registry) for e in spans),'用新剧情木偶剧，')
 def test_locked_diary_key_descriptions_follow_single_glossary_entry(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  targets=[e for e in rows if e.get('id') in ('79:0024','79:0025','79:0026') and '{{term:internal:カギ日記}}' in e.get('translation','')]
  self.assertEqual(len(targets),3)
  registry['internal']['カギ日記']=['新日记']
  self.assertTrue(all('新日记' in term_tokens.expand(e['translation'],registry) for e in targets))
 def test_basic_breeding_is_independently_editable_and_recursive(self):
  registry=term_tokens.load_registry();marker='{{term:internal:基本配合}}'
  self.assertEqual(term_tokens.expand(marker,registry),'基本配合')
  registry['internal']['配合'][0]='结合'
  self.assertEqual(term_tokens.expand(marker,registry),'基本结合')
  registry['internal']['基本配合']=['新栏目']
  self.assertEqual(term_tokens.expand(marker,registry),'新栏目')
 def test_ability_category_kanji_alias_follows_kana_term(self):
  registry=term_tokens.load_registry()
  for kana,kanji,expected in [('とくぎ','特技','特技'),('とくせい','特性','特性')]:
   marker='{{term:internal:'+kanji+'}}'
   self.assertEqual(term_tokens.expand(marker,registry),expected)
   registry['internal'][kana]=['新分类']
   self.assertEqual(term_tokens.expand(marker,registry),'新分类')
 def test_shop_and_guide_names_follow_glossary(self):
  registry=term_tokens.load_registry()
  for key,old in [('ぼうけんのこころえ','冒险心得'),('売れすじ商品','畅销商品')]:
   marker='{{term:internal:'+key+'}}'
   self.assertEqual(term_tokens.expand(marker,registry),old)
   registry['internal'][key]=['新名称']
   self.assertEqual(term_tokens.expand(marker,registry),'新名称')
 def test_warehouse_command_variants_follow_shared_location(self):
  registry=term_tokens.load_registry()
  markers=['{{term:internal:そうこからうる|0}}','{{term:internal:そうこからうる|1}}']
  self.assertEqual([term_tokens.expand(t,registry) for t in markers],['出售仓库物品','从仓库出售'])
  registry['internal']['倉庫']=['储藏室']
  self.assertEqual([term_tokens.expand(t,registry) for t in markers],['出售储藏室物品','从储藏室出售'])
  registry['internal']['そうこからうる'][0]='卖出'
  self.assertEqual(term_tokens.expand(markers[0],registry),'卖出')
 def test_shop_command_variants_are_independently_editable(self):
  registry=term_tokens.load_registry()
  markers=['{{term:internal:うりにきた|0}}','{{term:internal:うりにきた|1}}']
  self.assertEqual([term_tokens.expand(t,registry) for t in markers],['出售','来卖东西'])
  registry['internal']['うりにきた']=['售出','我要卖东西']
  self.assertEqual([term_tokens.expand(t,registry) for t in markers],['售出','我要卖东西'])
 def test_partner_tactic_menu_and_dialogue_follow_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['そこでまってて']=['待在原处']
  for name in ('menu_settings_draft.json','battle_messages_draft.json'):
   rows=json.loads((ROOT/'translation'/name).read_text(encoding='utf-8'))
   hits=[e['translation'] for e in rows if '{{term:internal:そこでまってて}}' in e.get('translation','')]
   self.assertTrue(hits)
   self.assertTrue(all('待在原处' in term_tokens.expand(t,registry) for t in hits))
 def test_explanation_menu_and_help_follow_same_term(self):
  registry=term_tokens.load_registry();registry['internal']['せつめい']=['介绍']
  for path in (ROOT/'translation/menu_settings_draft.json',ROOT/'translation/shared_scenes/slot-4742.json'):
   rows=json.loads(path.read_text(encoding='utf-8'))
   hits=[e['translation'] for e in rows if '{{term:internal:せつめい}}' in e.get('translation','')]
   self.assertTrue(hits)
   self.assertTrue(all('介绍' in term_tokens.expand(t,registry) for t in hits))
 def test_tension_tutorial_follows_tension_variant(self):
  registry=term_tokens.load_registry();marker='{{term:internal:テンション|1}}'
  self.assertEqual(term_tokens.expand(marker,registry),'蓄力')
  registry['internal']['テンション'][1]='积蓄斗志'
  self.assertEqual(term_tokens.expand(marker,registry),'积蓄斗志')
 def test_breeding_recipe_variant_follows_glossary(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='8c:0022' and '{{term:internal:配合|1}}' in e.get('translation',''))
  self.assertIn('配上',term_tokens.expand(row['translation'],registry))
  registry['internal']['配合'][1]='融合上'
  self.assertIn('融合上',term_tokens.expand(row['translation'],registry))
 def test_mysterious_pitcher_is_independent_from_tree_pitcher(self):
  registry=term_tokens.load_registry();marker='{{term:internal:不思議の水差し}}'
  self.assertEqual(term_tokens.expand(marker,registry),'不可思议的水壶')
  registry['internal']['大樹の水差し']=['新大树水壶']
  self.assertEqual(term_tokens.expand(marker,registry),'不可思议的水壶')
  registry['internal']['不思議の水差し']=['新名称']
  self.assertEqual(term_tokens.expand(marker,registry),'新名称')
 def test_glossary_update_rebuilds_message_without_editing_input(self):
  source,_=sample()
  tagged=[{'id':'81:0000','span':0,'source':'あ。','translation':'{{term:atlas:スライム}}。'}]
  before=rebuild_message_table.rebuild(source,term_tokens.expand_entries(tagged,self.registry))
  self.registry['atlas']['スライム']=['黏液怪']
  after=rebuild_message_table.rebuild(source,term_tokens.expand_entries(tagged,self.registry))
  self.assertNotEqual(before,after)
  self.assertEqual(message_table.parse(after)['messages'][0]['candidate_text'][0]['text'],'黏液怪。')
  self.assertEqual(tagged[0]['translation'],'{{term:atlas:スライム}}。')
 def test_context_variant_must_be_explicit(self):
  with self.assertRaises(ValueError):term_tokens.expand('{{term:internal:鍛冶屋}}',self.registry)
  self.assertEqual(term_tokens.expand('{{term:internal:鍛冶屋|1}}',self.registry),'铁匠铺')
 def test_unknown_and_malformed_fail_closed(self):
  for s in ('{{term:atlas:不存在}}','{{term:atlas:スライム','{{term:internal:鍛冶屋|9}}'):
   with self.subTest(s=s),self.assertRaises(ValueError):term_tokens.expand(s,self.registry)
 def test_composite_follows_base_term_and_cycles_fail(self):
  self.registry['internal']['スライムの壷']=['{{term:atlas:スライム}}之壶']
  text='{{term:internal:スライムの壷}}'
  self.assertEqual(term_tokens.expand(text,self.registry),'史莱姆之壶')
  self.registry['atlas']['スライム']=['黏液怪']
  self.assertEqual(term_tokens.expand(text,self.registry),'黏液怪之壶')
  self.registry['atlas']['スライム']=[text]
  with self.assertRaises(ValueError):term_tokens.expand(text,self.registry)
 def test_actual_morrie_pot_remains_an_independent_composite_entry(self):
  registry=term_tokens.load_registry()
  self.assertIn('モリーの壷',registry['internal'])
  marker='{{term:internal:モリーの壷}}'
  self.assertEqual(term_tokens.expand(marker,registry),'莫力之壶')
  registry['atlas']['モリー']=['新名字']
  self.assertEqual(term_tokens.expand(marker,registry),'新名字之壶')
 def test_real_compound_binding_can_be_updated_independently(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  text=rows[379]['translation']
  self.assertEqual(text,'{{term:internal:メタルキングの盾}}')
  self.assertEqual(term_tokens.expand(text,registry),'金属史莱姆王盾')
  registry['atlas']['メタルキング']=['金属王']
  self.assertEqual(term_tokens.expand(text,registry),'金属王盾')
  registry['internal']['メタルキングの盾']=['王者之盾']
  self.assertEqual(term_tokens.expand(text,registry),'王者之盾')
 def test_antidote_kana_alias_tracks_canonical_name(self):
  registry=term_tokens.load_registry()
  marker='{{term:internal:どくけしそう}}'
  self.assertEqual(term_tokens.expand(marker,registry),'解毒草')
  registry['internal']['毒消し草']=['解毒药草']
  self.assertEqual(term_tokens.expand(marker,registry),'解毒药草')
 def test_item_names_and_composites_follow_glossary_updates(self):
  registry=term_tokens.load_registry()
  item='{{term:internal:ゲルダの焼き立てパン}}'
  self.assertEqual(term_tokens.expand(item,registry),'歌尔达的现烤面包')
  registry['atlas']['ゲルダ']=['新名字']
  self.assertEqual(term_tokens.expand(item,registry),'新名字的现烤面包')
  registry['internal']['ゲルダの焼き立てパン']=['特制面包']
  self.assertEqual(term_tokens.expand(item,registry),'特制面包')
 def test_character_name_update_propagates_without_text_edit(self):
  registry=term_tokens.load_registry()
  text='{{term:internal:トルネコ}}来了。'
  self.assertEqual(term_tokens.expand(text,registry),'特鲁尼克来了。')
  registry['internal']['トルネコ']=['新名字']
  self.assertEqual(term_tokens.expand(text,registry),'新名字来了。')
  self.assertEqual(text,'{{term:internal:トルネコ}}来了。')
 def test_distinct_mandra_names_remain_independent(self):
  registry=term_tokens.load_registry()
  marker='{{term:internal:マンドラゴラ}}'
  original=term_tokens.expand(marker,registry)
  registry['atlas']['マンドラ']=['新名称']
  self.assertEqual(term_tokens.expand(marker,registry),original)
  registry['internal']['マンドラゴラ']=['另一名称']
  self.assertEqual(term_tokens.expand(marker,registry),'另一名称')
 def test_distinct_atlas_names_do_not_follow_accidental_substrings(self):
  registry=term_tokens.load_registry()
  for whole,part in [('ジャミラス','ジャミ'),('マカロン','カロン'),('デュランダル','デュラン')]:
   marker='{{term:atlas:'+whole+'}}';before=term_tokens.expand(marker,registry)
   registry['atlas'][part]=['不相关的新名字']
   self.assertEqual(term_tokens.expand(marker,registry),before)
 def test_duplicate_internal_keys_follow_atlas_translation(self):
  registry=term_tokens.load_registry()
  duplicates=set(registry['atlas']) & set(registry['internal'])
  self.assertTrue(duplicates)
  for key in duplicates:
   with self.subTest(key=key):
    self.assertEqual(registry['internal'][key],['{{term:atlas:'+key+'}}'])
    registry['atlas'][key]=['测试译名']
    self.assertEqual(term_tokens.expand('{{term:internal:'+key+'}}',registry),'测试译名')
 def test_conflicting_duplicate_dictionary_entries_fail(self):
  with tempfile.TemporaryDirectory() as directory:
   atlas=Path(directory)/'atlas.json';internal=Path(directory)/'internal.json'
   atlas.write_text(json.dumps({'entries':[{'source':'同名','translation':'甲'}]}))
   internal.write_text(json.dumps({'entries':[{'source':'同名','translations':['乙']}]}))
   with self.assertRaisesRegex(ValueError,'duplicate terminology'):
    term_tokens.load_registry(atlas,internal)
 def test_spell_tiers_and_distinct_monsters_are_independent(self):
  registry=term_tokens.load_registry()
  spell='{{term:internal:ベホイミ}}';monster='{{term:atlas:ベホイミスライム}}'
  original_spell=term_tokens.expand(spell,registry);original_monster=term_tokens.expand(monster,registry)
  registry['internal']['ホイミ']=['新治疗术']
  registry['atlas']['ホイミスライム']=['新怪物名']
  self.assertEqual(term_tokens.expand(spell,registry),original_spell)
  self.assertEqual(term_tokens.expand(monster,registry),original_monster)
  registry['internal']['メラ']=['新火球']
  self.assertEqual(term_tokens.expand('{{term:internal:メラの杖}}',registry),'新火球之杖')
  self.assertEqual(term_tokens.expand('{{term:internal:メラミ}}',registry),'美拉米')
 def test_character_name_does_not_follow_spell_name(self):
  registry=term_tokens.load_registry();marker='{{term:atlas:ホイミン}}'
  before=term_tokens.expand(marker,registry)
  registry['internal']['ホイミ']=['新咒文']
  self.assertEqual(term_tokens.expand(marker,registry),before)
 def test_system_name_can_follow_or_override_its_component(self):
  registry=term_tokens.load_registry();marker='{{term:internal:カンダタのマスク}}'
  self.assertEqual(term_tokens.expand(marker,registry),'犍陀多的面具')
  registry['atlas']['カンダタ']=['新名字']
  self.assertEqual(term_tokens.expand(marker,registry),'新名字的面具')
  registry['internal']['カンダタのマスク']=['特殊面具']
  self.assertEqual(term_tokens.expand(marker,registry),'特殊面具')
 def test_food_and_dish_can_be_edited_independently(self):
  registry=term_tokens.load_registry();marker='{{term:internal:ポッタ菜のソテー}}'
  self.assertEqual(term_tokens.expand(marker,registry),'黄油炒波塔菜')
  registry['internal']['ポッタ菜']=['新菜名']
  self.assertEqual(term_tokens.expand(marker,registry),'黄油炒新菜名')
  registry['internal']['ポッタ菜のソテー']=['特别料理']
  self.assertEqual(term_tokens.expand(marker,registry),'特别料理')
 def test_morrie_move_has_independent_recursive_terms(self):
  registry=term_tokens.load_registry();marker='{{term:internal:モリー・フラッシュ・スペシャル}}'
  self.assertEqual(term_tokens.expand(marker,registry),'莫力·闪光·特别版')
  registry['atlas']['モリー']=['新名']
  self.assertEqual(term_tokens.expand(marker,registry),'新名·闪光·特别版')
  registry['internal']['モリー・フラッシュ']=['基础招式']
  self.assertEqual(term_tokens.expand(marker,registry),'基础招式·特别版')
  registry['internal']['モリー・フラッシュ・スペシャル']=['特别招式']
  self.assertEqual(term_tokens.expand(marker,registry),'特别招式')
 def test_game_title_can_be_overridden_and_follows_component_names(self):
  registry=term_tokens.load_registry();marker='{{term:internal:少年ヤンガスと不思議のダンジョン}}'
  self.assertEqual(term_tokens.expand(marker,registry),'少年杨格斯与不可思议的迷宫')
  registry['atlas']['ヤンガス']=['新名字']
  self.assertEqual(term_tokens.expand(marker,registry),'少年新名字与不可思议的迷宫')
  registry['internal']['少年ヤンガスと不思議のダンジョン']=['新作品名']
  self.assertEqual(term_tokens.expand(marker,registry),'新作品名')
 def test_default_nicknames_are_contextual_not_player_input(self):
  registry=term_tokens.load_registry()
  first='{{term:internal:怪物预设昵称:7d:0096}}';second='{{term:internal:怪物预设昵称:7e:0264}}'
  self.assertEqual(term_tokens.expand(first,registry),'奇奇')
  self.assertEqual(term_tokens.expand(second,registry),'小多拉')
  registry['internal']['怪物预设昵称:7d:0096']=['新昵称']
  self.assertEqual(term_tokens.expand(first,registry),'新昵称')
  self.assertEqual(term_tokens.expand(second,registry),'小多拉')
 def test_character_role_title_and_default_entries_share_identity(self):
  registry=term_tokens.load_registry();full='{{term:internal:モンスターじいさん}}';preset='{{term:internal:怪物预设昵称:7d:0152}}'
  self.assertEqual(term_tokens.expand(full,registry),term_tokens.expand(preset,registry))
  registry['internal']['モンスターじいさん']=['怪物爷爷']
  self.assertEqual(term_tokens.expand(preset,registry),'怪物爷爷')
  self.assertEqual(term_tokens.expand('{{term:internal:怪物预设昵称:7e:0154}}',registry),'怪物爷爷')
 def test_role_title_updates_every_reviewed_dialogue_and_subtitle(self):
  registry=term_tokens.load_registry();root=ROOT
  changes=json.loads((root/'reports/角色完整称谓对白字幕补充绑定.json').read_text(encoding='utf-8'))['changes']
  before={key:term_tokens.expand('{{term:internal:'+key+'}}',registry) for key in ('村長シュロ','大工のカーペー')}
  registry['internal']['村長シュロ']=['新村长称谓'];registry['internal']['大工のカーペー']=['新木匠称谓']
  counts={'村長シュロ':0,'大工のカーペー':0}
  for change in changes:
   row=json.loads((root/change['path']).read_text(encoding='utf-8'))[change['entry']]
   marker=next(key for key in counts if '{{term:internal:'+key+'}}' in row['translation'])
   result=term_tokens.expand(row['translation'],registry)
   self.assertIn(registry['internal'][marker][0],result)
   self.assertNotIn(before[marker],result)
   counts[marker]+=1
  self.assertEqual(sum(counts.values()),46)
  self.assertTrue(all(counts.values()))
 def test_contextual_item_and_subtitle_bindings_follow_terms(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/道具类别及字幕异体补充绑定.json').read_text(encoding='utf-8'))['changes']
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   # The dialogue can also contain unrelated markers; select the new one.
   marker=next(m for m in term_tokens.MARKER.finditer(change['after']) if m.group(0) not in change['before'])
   key=marker.group(2);before=term_tokens.expand(row['translation'],registry)
   saved=registry['internal'][key];registry['internal'][key]=['新术语']
   self.assertIn('新术语',term_tokens.expand(row['translation'],registry))
   self.assertNotEqual(before,term_tokens.expand(row['translation'],registry))
   registry['internal'][key]=saved
 def test_mystery_pants_keeps_contextual_variants(self):
  registry=term_tokens.load_registry()
  self.assertEqual(term_tokens.expand('{{term:internal:不思議なパンツ|0}}',registry),'不可思议的内裤')
  self.assertEqual(term_tokens.expand('{{term:internal:不思議なパンツ|1}}',registry),'不可思议的裤子')
  registry['internal']['不思議なパンツ']=['新译一','新译二']
  self.assertEqual(term_tokens.expand('{{term:internal:不思議なパンツ|1}}',registry),'新译二')
 def test_family_title_preserves_variants_and_nested_names(self):
  registry=term_tokens.load_registry();first='{{term:internal:魔法屋の息子|0}}';second='{{term:internal:魔法屋の息子|1}}'
  self.assertEqual(term_tokens.expand(first,registry),'魔法店老板的儿子')
  self.assertEqual(term_tokens.expand(second,registry),'魔法店的儿子')
  registry['internal']['魔法屋'][0]='新商店'
  self.assertEqual(term_tokens.expand(first,registry),'新商店老板的儿子')
  registry['internal']['魔法屋の息子'][0]='角色新称谓'
  self.assertEqual(term_tokens.expand(first,registry),'角色新称谓')
 def test_prison_guard_variants_follow_glossary(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/牢番对白术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),7)
  registry['internal']['牢番']=['新狱卒','新看守','新牢头']
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   marker=next(m for m in term_tokens.MARKER.finditer(row['translation']) if m.group(2)=='牢番')
   self.assertIn(registry['internal']['牢番'][int(marker.group(3))],term_tokens.expand(row['translation'],registry))
 def test_role_followup_updates_from_full_term(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/角色称谓漏绑补充.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),3)
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   marker=next(m for m in term_tokens.MARKER.finditer(change['after']) if m.group(0) not in change['before'])
   key,index=marker.group(2),int(marker.group(3) or 0)
   previous=registry['internal'][key][index]
   registry['internal'][key][index]='更新的完整称谓'
   self.assertIn('更新的完整称谓',term_tokens.expand(row['translation'],registry))
   registry['internal'][key][index]=previous
 def test_gift_breeding_complete_term_and_components(self):
  registry=term_tokens.load_registry();marker='{{term:internal:おくりもの配合}}'
  self.assertEqual(term_tokens.expand(marker,registry),'赠礼配合')
  registry['internal']['配合']=['新配合']
  self.assertEqual(term_tokens.expand(marker,registry),'赠礼新配合')
  registry['internal']['おくりもの配合']=['功能新名称']
  changes=json.loads((ROOT/'reports/完整赠礼配合与重复类别术语绑定.json').read_text(encoding='utf-8'))['changes']
  bound=[c for c in changes if marker in c['after']]
  self.assertEqual(len(bound),5)
  for c in bound:
   row=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))[c['entry']]
   self.assertIn('功能新名称',term_tokens.expand(row['translation'],registry))
 def test_ruins_name_updates_all_bound_text_and_compounds(self):
  registry=term_tokens.load_registry()
  marker='{{term:internal:カンダタ遺跡}}'
  self.assertEqual(term_tokens.expand(marker,registry),'犍陀多遗迹')
  registry['internal']['カンダタ遺跡']=['新遗迹']
  for key in ('カンダタ遺跡 昼の間','カンダタ遺跡 夜の間','カンダタ遺跡・昼の間','カンダタ遺跡・夜の間'):
   self.assertIn('新遗迹',term_tokens.expand('{{term:internal:'+key+'}}',registry))
  changes=json.loads((ROOT/'reports/遗迹与试炼之门等完整地名绑定.json').read_text(encoding='utf-8'))['changes']
  ruins=[c for c in changes if marker in c['after']]
  self.assertGreater(len(ruins),50)
  for c in ruins:
   row=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))[c['entry']]
   self.assertIn('新遗迹',term_tokens.expand(row['translation'],registry))
 def test_palmido_variants_follow_base_name(self):
  registry=term_tokens.load_registry();registry['internal']['パルミド']=['新地名']
  self.assertEqual(term_tokens.expand('{{term:internal:パルミド地方|0}}',registry),'新地名地区')
  self.assertEqual(term_tokens.expand('{{term:internal:パルミド地方|1}}',registry),'新地名的地区')
 def test_registration_badge_updates_all_bound_occurrences(self):
  registry=term_tokens.load_registry();registry['internal']['とうろくバッジ']=['新徽章']
  changes=json.loads((ROOT/'reports/登记徽章系统术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),187)
  files={}
  for change in changes:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   row=files[path][change['entry']]
   self.assertIn('新徽章',term_tokens.expand(row['translation'],registry))
 def test_kid_address_variants_update_all_bound_occurrences(self):
  registry=term_tokens.load_registry();registry['internal']['キッド']=['新称呼甲','新称呼乙']
  report=json.loads((ROOT/'reports/莫力称呼キッド术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),911)
  self.assertEqual(len(report['not_bound']),99)
  files={}
  for change in report['changes']:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   row=files[path][change['entry']]
   variant=1 if '{{term:internal:キッド|1}}' in row['translation'] else 0
   self.assertIn(registry['internal']['キッド'][variant],term_tokens.expand(row['translation'],registry))
 def test_stone_and_baby_terms_update_reviewed_text(self):
  registry=term_tokens.load_registry()
  self.assertEqual(term_tokens.expand('{{term:internal:リレミトストーン}}',registry),'里雷米特石')
  registry['internal']['リレミト']=['新咒文']
  self.assertEqual(term_tokens.expand('{{term:internal:リレミトストーン}}',registry),'新咒文石')
  names={'リレミトストーン':'新设施','ベイビー':'新称呼','とうろくバッジ':'新徽章'}
  for key,value in names.items():registry['internal'][key]=[value]
  changes=json.loads((ROOT/'reports/里雷米特石与宝贝称呼术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),32)
  files={}
  for change in changes:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   row=files[path][change['entry']]
   key=next(k for k in names if '{{term:internal:'+k+'}}' in row['translation'])
   self.assertIn(names[key],term_tokens.expand(row['translation'],registry))
 def test_compound_static_names_are_independently_configurable(self):
  registry=term_tokens.load_registry()
  registry['atlas']['ヤンガス']=['新杨格斯']
  self.assertEqual(term_tokens.expand('{{term:internal:ヤンガスハウス}}',registry),'新杨格斯之家')
  keys=('ヤンガスハウス','ミスターキュリオ','モンスターマスター')
  for key in keys:registry['internal'][key]=['独立新名称']
  changes=json.loads((ROOT/'reports/杨格斯之家等完整称谓术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),5)
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   self.assertIn('独立新名称',term_tokens.expand(row['translation'],registry))
 def test_tension_state_variants_follow_base_and_can_be_overridden(self):
  registry=term_tokens.load_registry()
  registry['internal']['テンション']=['新斗志']
  self.assertEqual(term_tokens.expand('{{term:internal:ハイテンション|0}}',registry),'高新斗志')
  self.assertEqual(term_tokens.expand('{{term:internal:スーパーハイテンション|1}}',registry),'超级新斗志高昂')
  registry['internal']['ハイテンション']=['状态甲','状态乙']
  registry['internal']['スーパーハイテンション']=['状态丙','状态丁']
  changes=json.loads((ROOT/'reports/斗志状态完整术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),4)
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   marker=next(m for m in term_tokens.MARKER.finditer(row['translation']) if m.group(2) in ('ハイテンション','スーパーハイテンション'))
   self.assertIn(registry['internal'][marker.group(2)][int(marker.group(3))],term_tokens.expand(row['translation'],registry))
 def test_game_state_names_propagate_and_preserve_compounds(self):
  registry=term_tokens.load_registry()
  registry['internal']['混乱状態']=['新混乱']
  self.assertEqual(term_tokens.expand('{{term:internal:大混乱状態|0}}',registry),'大新混乱')
  registry['internal']['レミーラ']=['新咒文']
  self.assertEqual(term_tokens.expand('{{term:internal:レミーラの巻物}}',registry),'新咒文卷轴')
  self.assertEqual(term_tokens.expand('{{term:internal:レミーラ状態}}',registry),'新咒文状态')
  changes=json.loads((ROOT/'reports/游戏状态完整名称术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),58)
  files={}
  for change in changes:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   key=change['source_term'];previous=registry['internal'][key];registry['internal'][key]=['新状态名称']
   self.assertIn('新状态名称',term_tokens.expand(files[path][change['entry']]['translation'],registry))
   registry['internal'][key]=previous
 def test_state_variants_and_split_fragments_follow_updated_glossary(self):
  registry=term_tokens.load_registry()
  self.assertEqual(term_tokens.expand('{{term:internal:目つぶし状態}}',registry),'目盲状态')
  registry['internal']['めつぶし状態']=['新的目盲']
  self.assertEqual(term_tokens.expand('{{term:internal:目つぶし状態}}',registry),'新的目盲')
  changes=json.loads((ROOT/'reports/状态译法及异体术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),56)
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  registry['internal']['防御力ダウン状態'][1]='新防御下降'
  for first,second in ((4189,4190),(4297,4298)):
   merged=term_tokens.expand(rows[first]['translation'],registry)+term_tokens.expand(rows[second]['translation'],registry)
   self.assertIn('新防御下降',merged)
  registry['internal']['防御力アップ状態'][1]='防升'
  merged=term_tokens.expand(rows[4292]['translation'],registry)+term_tokens.expand(rows[4293]['translation'],registry)
  self.assertIn('防升',merged)
 def test_great_confusion_contextual_short_name_follows_variant(self):
  registry=term_tokens.load_registry();registry['internal']['大混乱状態'][1]='新简称'
  row=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))[3727]
  self.assertIn('新简称的伙伴',term_tokens.expand(row['translation'],registry))
 def test_status_label_updates_full_name_and_raw_edit(self):
  registry=term_tokens.load_registry();registry['internal']['睡眠']=['新睡眠']
  self.assertEqual(term_tokens.expand('{{term:internal:睡眠状態|0}}',registry),'新睡眠状态')
  registry['internal']['毒']=['新毒']
  self.assertEqual(term_tokens.expand('{{term:internal:毒状態|0}}',registry),'中新毒状态')
  data,_=sample();edit={'id':'83:0000','offset':0,'source_hex':'58','translation':'X'}
  self.assertEqual(rebuild_message_table.rebuild(data,[edit]),data)
  edit['translation']='新毒';rebuilt=rebuild_message_table.rebuild(data,[edit])
  record=next(e for e in message_table.parse(rebuilt)['messages'] if e['id']=='83:0000')
  self.assertEqual(bytes.fromhex(record['raw_hex']),'新毒\n'.encode('utf-8'))
 def test_condition_labels_and_contexts_update_from_glossary(self):
  registry=term_tokens.load_registry()
  registry['internal']['睡眠']=['新眠']
  self.assertEqual(term_tokens.expand('{{term:internal:睡眠状態|0}}',registry),'新眠状态')
  self.assertEqual(term_tokens.expand('{{term:internal:睡眠ガス}}',registry),'新眠气体')
  registry['internal']['倍速'][1]='新速度'
  rows=json.loads((ROOT/'translation/menu_settings_draft.json').read_text(encoding='utf-8'))
  self.assertIn('新速度',term_tokens.expand(rows[144]['translation'],registry))
  changes=json.loads((ROOT/'reports/条件名称表状态术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),21)
  contexts=json.loads((ROOT/'reports/条件短名称上下文术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(contexts),20)
 def test_specific_compounds_follow_component_and_allow_override(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/高级草魔石大型地雷术语依赖.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),3)
  for change in changes:
   base=change['base'];name=change['source'];previous=registry['internal'][base]
   registry['internal'][base]=['新基础词']
   self.assertIn('新基础词',term_tokens.expand('{{term:internal:'+name+'}}',registry))
   registry['internal'][base]=previous;previous=registry['internal'][name]
   registry['internal'][name]=['独立完整名']
   self.assertEqual(term_tokens.expand('{{term:internal:'+name+'}}',registry),'独立完整名')
   registry['internal'][name]=previous
 def test_reviewed_compounds_follow_component_and_allow_override(self):
  registry=term_tokens.load_registry()
  report=json.loads((ROOT/'reports/状态设施与面包组合术语依赖.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),23)
  for c in report['changes']:
   base=c['base'];name=c['source'];previous=registry['internal'][base]
   registry['internal'][base]=['新基础词']
   self.assertIn('新基础词',term_tokens.expand('{{term:internal:'+name+'}}',registry))
   registry['internal'][base]=previous
   existing=registry['internal'][name];registry['internal'][name]=['独立完整名']
   self.assertEqual(term_tokens.expand('{{term:internal:'+name+'}}',registry),'独立完整名')
   registry['internal'][name]=existing
 def test_merge_family_variants_follow_components_and_full_name(self):
  registry=term_tokens.load_registry();registry['internal']['乗る']=['新骑乘']
  self.assertEqual(term_tokens.expand('{{term:internal:乗る系|0}}',registry),'新骑乘系')
  self.assertEqual(term_tokens.expand('{{term:internal:乗る系|1}}',registry),'『新骑乘』系')
  changes=json.loads((ROOT/'reports/合体方式分组术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),11);files={}
  for change in changes:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   key=change['terms'][0];previous=registry['internal'][key];registry['internal'][key]=['新分组','新分组']
   self.assertIn('新分组',term_tokens.expand(files[path][change['entry']]['translation'],registry));registry['internal'][key]=previous
 def test_monster_family_labels_are_independent_of_monster_names(self):
  registry=term_tokens.load_registry();registry['atlas']['スライム']=['新怪物名']
  self.assertEqual(term_tokens.expand('{{term:internal:スライム系}}',registry),'史莱姆系')
  registry['internal']['怪物系别:スライム']=['新系别']
  self.assertEqual(term_tokens.expand('{{term:internal:スライム系}}',registry),'新系别系')
  report=json.loads((ROOT/'reports/怪物系别名称术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['identity_raw_additions']),2)
  registry['internal']['怪物系别:虫']=['虫族']
  item=next(e for e in report['identity_raw_additions'] if e['id']=='ed:0005')
  self.assertEqual(term_tokens.expand(item['translation'],registry),'虫族')
 def test_unidentified_names_are_independent_and_update_from_glossary(self):
  registry=term_tokens.load_registry();report=json.loads((ROOT/'reports/未鉴定名称表完整术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),400);self.assertEqual(len(report['skipped']),1)
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  for change in report['changes']:
   key=change['source'];previous=registry['internal'][key];registry['internal'][key]=['新未鉴定名称']
   self.assertEqual(term_tokens.expand(rows[change['entry']]['translation'],registry),'新未鉴定名称');registry['internal'][key]=previous
 def test_topic_titles_update_full_names_and_components(self):
  registry=term_tokens.load_registry();registry['internal']['戦闘']=['新战斗']
  self.assertEqual(term_tokens.expand('{{term:internal:戦闘勝利}}',registry),'新战斗胜利')
  report=json.loads((ROOT/'reports/心得曲目完整标题术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),18)
  files={}
  for c in report['changes']:
   if c['path'] not in files:files[c['path']]=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))
   key=c['terms'][0];previous=registry['internal'][key];registry['internal'][key]=['新标题']
   self.assertIn('新标题',term_tokens.expand(files[c['path']][c['entry']]['translation'],registry));registry['internal'][key]=previous
 def test_item_state_variants_propagate_and_exhaustion_is_literal(self):
  registry=term_tokens.load_registry();registry['internal']['未識別']=['新鉴定状态']
  self.assertEqual(term_tokens.expand('{{term:internal:未識別アイテム}}',registry),'新鉴定状态道具')
  report=json.loads((ROOT/'reports/道具状态与力尽术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),42);self.assertEqual(len(report['pending_context']),1)
  files={}
  for c in report['changes']:
   if c['path'] not in files:files[c['path']]=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))
   key=c['bindings'][0]['term']
   if key=='ちからつきる':
    self.assertNotIn(key,registry['internal'])
    self.assertNotIn('{{term:internal:ちからつきる',files[c['path']][c['entry']]['translation'])
    continue
   previous=registry['internal'][key];registry['internal'][key]=['更新译名']*len(previous)
   self.assertIn('更新译名',term_tokens.expand(files[c['path']][c['entry']]['translation'],registry));registry['internal'][key]=previous
 def test_dungeon_terms_preserve_context_and_compound_dependencies(self):
  registry=term_tokens.load_registry();registry['internal']['クリスタル']=['新反射体','新材质']
  self.assertEqual(term_tokens.expand('{{term:internal:クリスタルの階段}}',registry),'新材质楼梯')
  registry['internal']['ワナ']=['新陷阱']
  self.assertEqual(term_tokens.expand('{{term:internal:睡眠のワナ}}',registry),'睡眠新陷阱')
  self.assertEqual(term_tokens.expand('{{term:internal:ドクのワナ}}',registry),'中毒新陷阱')
  poison=json.loads((ROOT/'reports/毒陷阱描述术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(poison),19)
  for change in poison:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   self.assertIn('中毒新陷阱',term_tokens.expand(row['translation'],registry))
  report=json.loads((ROOT/'reports/迷宫地形及操作术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),206);self.assertEqual(len(report['pending_context']),19)
  files={}
  for change in report['changes']:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   for binding in change['bindings']:
    key=binding['term'];previous=registry['internal'][key]
    registry['internal'][key]=['新术语']*len(previous)
    self.assertIn('新术语',term_tokens.expand(files[path][change['entry']]['translation'],registry))
    registry['internal'][key]=previous
 def test_map_system_terms_and_components_follow_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['合体']=['新合体']
  self.assertEqual(term_tokens.expand('{{term:internal:がったい}}',registry),'新合体')
  self.assertEqual(term_tokens.expand('{{term:internal:合体の指輪}}',registry),'新合体之戒')
  self.assertEqual(term_tokens.expand('{{term:internal:スーパーモリー合体}}',registry),'超级莫力新合体')
  registry['internal']['地下牢'][0]='新地下牢'
  self.assertIn('新地下牢',term_tokens.expand('{{term:internal:ポタの大樹の地下牢}}',registry))
  report=json.loads((ROOT/'reports/心得场景机制与地点术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),214)
  files={}
  for change in report['changes']:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   for binding in change['bindings']:
    key=binding['term'];previous=registry['internal'][key]
    registry['internal'][key]=['新术语']*len(previous)
    self.assertIn('新术语',term_tokens.expand(files[path][change['entry']]['translation'],registry))
    registry['internal'][key]=previous
 def test_facility_names_and_compounds_follow_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['倉庫']=['新仓库']
  self.assertEqual(term_tokens.expand('{{term:internal:倉庫のカギ}}',registry),'新仓库钥匙')
  self.assertEqual(term_tokens.expand('{{term:internal:倉庫の壷}}',registry),'新仓库之壶')
  registry['internal']['トルネコ']=['新店主']
  self.assertEqual(term_tokens.expand('{{term:internal:トルネコの店|0}}',registry),'新店主的店')
  self.assertEqual(term_tokens.expand('{{term:internal:トルネコの店|1}}',registry),'新店主店')
  report=json.loads((ROOT/'reports/设施与重要物品名称术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),356)
  files={}
  for c in report['changes']:
   if c['path'] not in files:files[c['path']]=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))
   key=c['source_term'];previous=registry['internal'][key]
   registry['internal'][key]=['新设施']*len(previous)
   self.assertIn('新设施',term_tokens.expand(files[c['path']][c['entry']]['translation'],registry))
   registry['internal'][key]=previous
 def test_equivalence_only_allows_the_declared_identity_raw_edit(self):
  path='translation/part21_full_draft.json'
  extras=verify_term_conversion_equivalence.IDENTITY_RAW_ADDITIONS[path];extra=extras[0]
  self.assertTrue(verify_term_conversion_equivalence.equivalent_entries(path,[],extras))
  self.assertFalse(verify_term_conversion_equivalence.equivalent_entries(path,[],[{**extra,'translation':'新毒'},*extras[1:]]))
  self.assertFalse(verify_term_conversion_equivalence.equivalent_entries(path,[],[*extras,extra]))
  self.assertFalse(verify_term_conversion_equivalence.equivalent_entries(path,[{'id':'e9:0015'}],[{'id':'e9:0015'},*extras]))
 def test_split_term_can_span_game_text_fragments(self):
  self.registry['internal']['地下水道']=['诡异地下水道']
  first='{{term:internal:地下水道#0:2}}'; second='{{term:internal:地下水道#2:}}'
  self.assertEqual(term_tokens.expand(first,self.registry)+term_tokens.expand(second,self.registry),'诡异地下水道')
  self.registry['internal']['地下水道']=['可疑地下水道']
  self.assertEqual(term_tokens.expand(first,self.registry)+term_tokens.expand(second,self.registry),'可疑地下水道')
  self.registry['internal']['地下水道']=['短']
  self.assertEqual(term_tokens.expand(first,self.registry),'短')
  self.assertEqual(term_tokens.expand(second,self.registry),'')
  with self.assertRaises(ValueError):term_tokens.expand('{{term:internal:地下水道#2:1}}',self.registry)
 def test_subtitle_renders_expanded_term(self):
  with patch.object(term_tokens,'load_registry',return_value=self.registry):
   data=patch_mov_subtitles.render([{'start_frame':1,'duration':2,'translation':'{{term:atlas:スライム}}'}])
  self.assertEqual(data.decode(),'1\t2\t史莱姆')
if __name__=='__main__':unittest.main()
