import collections,copy,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import audit_glossary_scope,audit_cross_span_proper_names,verify_compound_name_reviews,tokenize_terminology,audit_kana_variants,audit_texture_glossary,audit_overlapping_literal_terms,audit_monster_family_fragments,audit_source_names_different_translation,summarize_source_name_reviews,verify_name_table_review_snapshot,term_tokens,patch_mov_subtitles,rebuild_message_table,message_table,verify_longer_glossary_only_iso,verify_term_conversion_equivalence
from test_message_table import sample

def registry_before_minions_cleanup(registry):
 old=copy.deepcopy(registry)
 report=json.loads((ROOT/'reports/犍陀多普通手下称呼退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_weapons_cleanup(registry):
 old=registry_before_minions_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通武器与器具退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_spell_items_cleanup(registry):
 old=registry_before_weapons_cleanup(registry)
 report=json.loads((ROOT/'reports/咒文技能与普通道具组合退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_scrolls_cleanup(registry):
 old=registry_before_spell_items_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通卷轴法杖退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_item_states_cleanup(registry):
 old=registry_before_scrolls_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通道具状态描述退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_story_items_cleanup(registry):
 old=registry_before_item_states_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通剧情物品与类别退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_effects_cleanup(registry):
 old=registry_before_story_items_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通道具效果退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_accessories_cleanup(registry):
 old=registry_before_effects_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通饰品效果退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_herbs_cleanup(registry):
 old=registry_before_accessories_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通药草及容器退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_seals_cleanup(registry):
 old=registry_before_herbs_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通印记描述退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_traps_cleanup(registry):
 old=registry_before_seals_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通材料及陷阱退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_equipment_cleanup(registry):
 old=registry_before_traps_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通装备及器具退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 return old

def registry_before_objects_cleanup(registry):
 old=registry_before_equipment_cleanup(registry)
 report=json.loads((ROOT/'reports/名称表中普通食品及器具退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['atlas_changes']:old['atlas'][e['source']]=[e['before']]
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_tension_cleanup(registry):
 old=registry_before_objects_cleanup(registry)
 report=json.loads((ROOT/'reports/普通斗志状态及描述称号退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_mechanics_cleanup(registry):
 old=registry_before_tension_cleanup(registry)
 report=json.loads((ROOT/'reports/普通机制状态及身份退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_functions_cleanup(registry):
 old=registry_before_mechanics_cleanup(registry)
 report=json.loads((ROOT/'reports/普通功能类别与操作退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_groups_cleanup(registry):
 old=registry_before_functions_cleanup(registry)
 report=json.loads((ROOT/'reports/普通群体与剧情描述退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_honorific_cleanup(registry):
 old=registry_before_groups_cleanup(registry)
 report=json.loads((ROOT/'reports/普通敬称群体称呼与复活描述退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_material_cleanup(registry):
 old=registry_before_honorific_cleanup(registry)
 report=json.loads((ROOT/'reports/普通材料与部件名称退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_family_root_cleanup(registry):
 old=registry_before_material_cleanup(registry)
 report=json.loads((ROOT/'reports/怪物系别普通词根退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_stair_cleanup(registry):
 old=registry_before_family_root_cleanup(registry)
 report=json.loads((ROOT/'reports/普通楼梯说明移出与怪物异体合并.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_heading_cleanup(registry):
 old=registry_before_stair_cleanup(registry)
 report=json.loads((ROOT/'reports/普通说明标题与人名称谓退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

def registry_before_system_cleanup(registry):
 old=registry_before_heading_cleanup(registry)
 report=json.loads((ROOT/'reports/普通系统机制与物体退出术语管理.json').read_text(encoding='utf-8'))
 for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
 for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
 return old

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
 def test_glossary_scope_evidence_requires_matching_name_table_or_preset(self):
  item={'source':'薬草','category':'道具'}
  self.assertEqual(audit_glossary_scope.classify_internal(item,{'薬草':{'00:0001'}},{}),('名册依据',['00:0001']))
  self.assertEqual(audit_glossary_scope.classify_internal(item,{'薬草':{'15:0001'}},{}),('名册依据',['15:0001']))
  self.assertEqual(audit_glossary_scope.classify_internal(item,{'薬草':{'83:0001'}},{}),('待人工核对',[]))
  nick={'source':'怪物预设昵称:7d:0069','category':'怪物预设昵称'}
  self.assertEqual(audit_glossary_scope.classify_internal(nick,{}, {'7d:0069':[{'translation':'普通文本'}]}),('待人工核对',[]))
  marker='{{term:internal:怪物预设昵称:7d:0069}}'
  self.assertEqual(audit_glossary_scope.classify_internal(nick,{}, {'7d:0069':[{'translation':marker}]}),('名册依据',['7d:0069']))
 def test_manual_glossary_scope_review_expires_when_evidence_changes(self):
  entry={'source':'人名','category':'人名','translations':['名字']}
  marker='{{term:internal:人名}}'
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);path=root/'rows.json';row={'id':'1','source':'人名来了','translation':marker+'来了'}
   path.write_text(json.dumps([row],ensure_ascii=False),encoding='utf-8')
   evidence={'path':'rows.json','id':'1','entries':[0],'source':row['source'],'tagged':row['translation']}
   review={'source':'人名','category':'人名','translations':['名字'],'decision':'保留','reason':'人物名','evidence':evidence}
   self.assertTrue(audit_glossary_scope.manual_is_current(entry,review,root))
   review['evidence']['path']=str(path)
   self.assertFalse(audit_glossary_scope.manual_is_current(entry,review,root))
   review['evidence']['path']='rows.json'
   row['translation']='别人来了';path.write_text(json.dumps([row],ensure_ascii=False),encoding='utf-8')
   self.assertFalse(audit_glossary_scope.manual_is_current(entry,review,root))
 def test_glossary_location_review_requires_current_banner_record(self):
  entry={'source':'地点','category':'地名','translations':['地名']}
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'translation').mkdir();path=root/'translation/banners.json'
   row={'source':'地点','translation':'地名'};path.write_text(json.dumps({'1':row},ensure_ascii=False),encoding='utf-8')
   evidence={'kind':'banner','path':'translation/banners.json','key':'1',**row}
   review={'source':'地点','category':'地名','translations':['地名'],'decision':'保留','reason':'本作地点','evidence':evidence}
   self.assertTrue(audit_glossary_scope.manual_is_current(entry,review,root))
   row['source']='另一地点';path.write_text(json.dumps({'1':row},ensure_ascii=False),encoding='utf-8')
   self.assertFalse(audit_glossary_scope.manual_is_current(entry,review,root))
 def test_glossary_atlas_alias_requires_current_entry_and_reference(self):
  entry={'source':'怪物','category':'怪物名称','translations':['{{term:atlas:怪物}}']}
  atlas={'source':'怪物','translation':'怪物名','basis':'DQM4'}
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'translation').mkdir();path=root/'translation/glossary_monster_atlas.json'
   path.write_text(json.dumps({'entries':[atlas]},ensure_ascii=False),encoding='utf-8')
   review={'source':'怪物','category':'怪物名称','translations':entry['translations'],'decision':'保留','reason':'怪物名','evidence':{'kind':'atlas_alias','path':'translation/glossary_monster_atlas.json','atlas_entry':dict(atlas)}}
   self.assertTrue(audit_glossary_scope.manual_is_current(entry,review,root))
   atlas['translation']='改变';path.write_text(json.dumps({'entries':[atlas]},ensure_ascii=False),encoding='utf-8')
   self.assertFalse(audit_glossary_scope.manual_is_current(entry,review,root))
 def test_glossary_scope_review_follows_existing_name_dependency(self):
  entry={'source':'地点','category':'地名','translations':['地名']}
  registry={'atlas':{},'internal':{'地点':['地名'],'地点地方':['{{term:internal:地点}}地区']}}
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);path=root/'rows.json';row={'source':'地点地方','translation':'{{term:internal:地点地方}}'}
   path.write_text(json.dumps([row],ensure_ascii=False),encoding='utf-8')
   evidence={'kind':'text_dependency','path':'rows.json','id':None,'entries':[0],'source':row['source'],'tagged':row['translation']}
   review={'source':'地点','category':'地名','translations':['地名'],'decision':'保留','reason':'地名依赖','evidence':evidence}
   with patch.object(audit_glossary_scope.term_tokens,'load_registry',return_value=registry):
    self.assertTrue(audit_glossary_scope.manual_is_current(entry,review,root))
    registry['internal']['地点地方']=['地区']
    self.assertFalse(audit_glossary_scope.manual_is_current(entry,review,root))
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
 def test_dragon_literal_and_named_dragon_are_distinct(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  self.assertIn('龙中之龙',term_tokens.expand(rows[7633]['translation'],registry))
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
 def test_blizzard_staff_follows_existing_ability_without_changing_output(self):
  registry=term_tokens.load_registry()
  change=json.loads((ROOT/'reports/刺骨暴风雪之杖引用既有技能.json').read_text(encoding='utf-8'))
  self.assertEqual(registry['internal'][change['source']][0],change['after'])
  self.assertEqual(term_tokens.expand(change['after'],registry),change['before'])
  registry['internal'][change['skill']]=['新技能']
  self.assertEqual(term_tokens.expand('{{term:internal:こごえる吹雪の杖}}',registry),'新技能之杖')
 def test_breath_staff_follows_context_variant(self):
  registry=term_tokens.load_registry()
  staff='{{term:internal:こおりのいき|1}}之杖'
  self.assertEqual(term_tokens.expand(staff,registry),'寒冰气息之杖')
  registry['internal']['こおりのいき'][1]='新冰息'
  self.assertEqual(term_tokens.expand(staff,registry),'新冰息之杖')
 def test_generic_magic_water_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('魔法の水',registry['internal'])
 def test_ability_description_variant_follows_glossary(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='ef:0085' and 'あやしいおどり' in e.get('source',''))
  self.assertEqual(term_tokens.expand(row['translation'],registry),'用诡异的舞蹈，')
  registry['internal']['あやしいおどり'][1]='神秘舞蹈'
  self.assertEqual(term_tokens.expand(row['translation'],registry),'用神秘舞蹈，')
 def test_ordinary_ritual_description_is_not_a_term(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('復活の儀',registry['internal'])
  self.assertEqual(term_tokens.expand('复活的仪式',registry),'复活的仪式')
 def test_scorching_description_follows_ability_variant(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='ef:0033' and 'しゃくねつのほのお' in e.get('source',''))
  self.assertEqual(term_tokens.expand(row['translation'],registry),'吐出灼热的火焰，')
  registry['internal']['しゃくねつ'][1]='新的火焰'
  self.assertEqual(term_tokens.expand(row['translation'],registry),'吐出新的火焰，')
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
 def test_plain_poison_is_literal(self):
  registry=term_tokens.load_registry();self.assertNotIn('毒',registry['internal'])
  rows=json.loads((ROOT/'translation/battle_messages_draft.json').read_text(encoding='utf-8'))
  row=next(e for e in rows if e.get('id')=='81:0554' and e.get('span')==1)
  self.assertEqual(term_tokens.expand(row['translation'],registry),'解除了中毒状态。')
 def test_ability_description_split_follows_replacement(self):
  registry=term_tokens.load_registry()
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  spans=[e for e in rows if e.get('id')=='ef:0081' and e.get('span') in (0,1)]
  self.assertEqual(''.join(term_tokens.expand(e['translation'],registry) for e in spans),'用冷场的故事木偶剧，')
  registry['internal']['冷めるストーリー']=['新剧情']
  self.assertEqual(''.join(term_tokens.expand(e['translation'],registry) for e in spans),'用新剧情木偶剧，')
 def test_locked_diary_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('カギ日記',registry['internal'])
 def test_common_menu_commands_are_literal(self):
  registry=term_tokens.load_registry()
  report=json.loads((ROOT/'reports/普通菜单动作退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue(all(key not in registry['internal'] for key in report['removed']))
  for change in report['changes']:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   for marker in term_tokens.MARKER.finditer(row['translation']):
    self.assertFalse(marker.group(1)=='internal' and marker.group(2) in report['removed'])
 def test_partner_tactic_menu_and_dialogue_follow_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['ガンガンいこうぜ']=['新战术']
  for name in ('menu_settings_draft.json',):
   rows=json.loads((ROOT/'translation'/name).read_text(encoding='utf-8'))
   hits=[e['translation'] for e in rows if '{{term:internal:ガンガンいこうぜ}}' in e.get('translation','')]
   self.assertTrue(hits)
   self.assertTrue(all('新战术' in term_tokens.expand(t,registry) for t in hits))
 def test_tension_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('テンション',registry['internal'])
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
 def test_antidote_herb_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertTrue({'どくけしそう','毒消し草'}.isdisjoint(registry['internal']))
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
  self.assertEqual(term_tokens.expand('{{term:internal:メラ}}之杖',registry),'新火球之杖')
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
 def test_contextual_item_and_subtitle_bindings_follow_terms(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/道具类别及字幕异体补充绑定.json').read_text(encoding='utf-8'))['changes']
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   # The dialogue can also contain unrelated markers; select the new one.
   marker=next(m for m in term_tokens.MARKER.finditer(change['after']) if m.group(0) not in change['before'])
   key=marker.group(2);before=term_tokens.expand(row['translation'],registry)
   if key not in registry['internal']:continue
   saved=registry['internal'][key];registry['internal'][key]=['新术语']
   self.assertIn('新术语',term_tokens.expand(row['translation'],registry))
   self.assertNotEqual(before,term_tokens.expand(row['translation'],registry))
   registry['internal'][key]=saved
 def test_mystery_pants_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('不思議なパンツ',registry['internal'])
 def test_role_followup_updates_from_full_term(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/角色称谓漏绑补充.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),3)
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   marker=next(m for m in term_tokens.MARKER.finditer(change['after']) if m.group(0) not in change['before'])
   key,index=marker.group(2),int(marker.group(3) or 0)
   if key not in registry['internal']:continue
   previous=registry['internal'][key][index]
   registry['internal'][key][index]='更新的完整称谓'
   self.assertIn('更新的完整称谓',term_tokens.expand(row['translation'],registry))
   registry['internal'][key][index]=previous
 def test_generic_breeding_label_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('おくりもの配合',registry['internal'])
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
 def test_registration_badge_is_literal(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('とうろくバッジ',registry['internal'])
 def test_stone_and_baby_terms_update_reviewed_text(self):
  registry=term_tokens.load_registry()
  self.assertEqual(term_tokens.expand('{{term:internal:リレミトストーン}}',registry),'里雷米特石')
  registry['internal']['リレミト']=['新咒文']
  self.assertEqual(term_tokens.expand('{{term:internal:リレミトストーン}}',registry),'新咒文石')
  names={'リレミトストーン':'新设施','とうろくバッジ':'新徽章'}
  for key,value in names.items():registry['internal'][key]=[value]
  changes=json.loads((ROOT/'reports/里雷米特石与宝贝称呼术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),32)
  files={}
  for change in changes:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   row=files[path][change['entry']]
   key=next((k for k in names if '{{term:internal:'+k+'}}' in row['translation']),None)
   if key:self.assertIn(names[key],term_tokens.expand(row['translation'],registry))
 def test_compound_static_names_are_independently_configurable(self):
  registry=term_tokens.load_registry()
  registry['atlas']['ヤンガス']=['新杨格斯']
  self.assertEqual(term_tokens.expand('{{term:internal:ヤンガスハウス}}',registry),'新杨格斯之家')
  keys=('ヤンガスハウス','モンスターマスター')
  for key in keys:registry['internal'][key]=['独立新名称']
  changes=json.loads((ROOT/'reports/杨格斯之家等完整称谓术语绑定.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),5)
  for change in changes:
   row=json.loads((ROOT/change['path']).read_text(encoding='utf-8'))[change['entry']]
   if any('{{term:internal:'+key+'}}' in row['translation'] for key in keys):
    self.assertIn('独立新名称',term_tokens.expand(row['translation'],registry))
 def test_tension_states_are_literal(self):
  registry=term_tokens.load_registry()
  self.assertTrue({'ハイテンション','スーパーハイテンション'}.isdisjoint(registry['internal']))
 def test_common_states_removed_without_changing_output_or_names(self):
  registry=term_tokens.load_registry();prior=registry_before_system_cleanup(registry)
  generic=json.loads((ROOT/'reports/通用类别菜单及匿名标签退出术语管理.json').read_text(encoding='utf-8'))
  for e in generic['removed_entries']:prior['internal'][e['source']]=e['translations']
  for e in generic['glossary_changes']:prior['internal'][e['source']][e['variant']]=e['before']
  poison=json.loads((ROOT/'reports/普通毒字退出术语管理.json').read_text(encoding='utf-8'))['removed_entry']
  prior['internal'][poison['source']]=poison['translations'];old=copy.deepcopy(prior)
  report=json.loads((ROOT/'reports/普通战斗状态退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
  for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  registry['internal']['レミーラ']=['新咒文']
  affected=[e for e in report['changes'] if 'レミーラ状態' in e['before']]
  self.assertTrue(affected)
  self.assertTrue(all('新咒文' in term_tokens.expand(e['after'],registry) for e in affected))
 def test_raw_utf8_edits_remain_supported(self):
  data,_=sample();edit={'id':'83:0000','offset':0,'source_hex':'58','translation':'X'}
  self.assertEqual(rebuild_message_table.rebuild(data,[edit]),data)
  edit['translation']='新毒';rebuilt=rebuild_message_table.rebuild(data,[edit])
  record=next(e for e in message_table.parse(rebuilt)['messages'] if e['id']=='83:0000')
  self.assertEqual(bytes.fromhex(record['raw_hex']),'新毒\n'.encode('utf-8'))
 def test_generic_categories_removed_preserving_names_and_text(self):
  registry=term_tokens.load_registry();prior=registry_before_system_cleanup(registry)
  roles=json.loads((ROOT/'reports/普通称谓职业及参数退出术语管理.json').read_text(encoding='utf-8'))
  for e in roles['removed_entries']:prior['internal'][e['source']]=e['translations']
  for e in roles['glossary_changes']:prior['internal'][e['source']][e['variant']]=e['before']
  old=copy.deepcopy(prior)
  report=json.loads((ROOT/'reports/通用类别菜单及匿名标签退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
  for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  registry['internal']['倉庫']=['储藏室']
  self.assertEqual(term_tokens.expand('{{term:internal:倉庫のカギ}}',registry),'储藏室钥匙')
 def test_generic_roles_removed_preserving_proper_names(self):
  registry=term_tokens.load_registry();prior=registry_before_system_cleanup(registry);old=copy.deepcopy(prior)
  report=json.loads((ROOT/'reports/普通称谓职业及参数退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['removed_entries']:old['internal'][e['source']]=e['translations']
  for e in report['glossary_changes']:old['internal'][e['source']][e['variant']]=e['before']
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  names=[e['after'] for e in report['changes'] if '{{term:internal:マギー}}' in e['after']]
  self.assertTrue(names);registry['internal']['マギー']=['新麦基']
  self.assertTrue(all('新麦基' in term_tokens.expand(t,registry) for t in names))
 def test_generic_system_words_removed_preserving_names_and_text(self):
  registry=term_tokens.load_registry();prior=registry_before_heading_cleanup(registry);old=registry_before_system_cleanup(registry)
  report=json.loads((ROOT/'reports/普通系统机制与物体退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  registry['atlas']['モリー']=['新莫力']
  self.assertEqual(term_tokens.expand('{{term:internal:スーパーモリー合体}}',registry),'超级新莫力合体')
 def test_common_headings_and_titles_removed_preserving_names(self):
  current=term_tokens.load_registry();registry=registry_before_mechanics_cleanup(current);old=registry_before_heading_cleanup(current)
  report=json.loads((ROOT/'reports/普通说明标题与人名称谓退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  names=[e['after'] for e in report['changes'] if '{{term:internal:カーペー}}' in e['after']]
  self.assertTrue(names);registry['internal']['カーペー']=['新卡培']
  self.assertTrue(all('新卡培' in term_tokens.expand(t,registry) for t in names))
 def test_generic_stairs_removed_and_monster_alias_tracks_base(self):
  registry=term_tokens.load_registry();prior=registry_before_family_root_cleanup(registry);old=registry_before_stair_cleanup(registry)
  report=json.loads((ROOT/'reports/普通楼梯说明移出与怪物异体合并.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],prior))
  registry['internal']['マージリンリン']=['新怪物名']
  self.assertEqual(term_tokens.expand('{{term:internal:まーじりんりん}}',registry),'新怪物名')
  names=[e['after'] for e in report['changes'] if '{{term:atlas:ゲルダ}}' in e['after']]
  self.assertTrue(names);prior['atlas']['ゲルダ']=['新歌尔达']
  self.assertTrue(all('新歌尔达' in term_tokens.expand(t,prior) for t in names))
 def test_generic_family_roots_removed_and_full_names_retained(self):
  registry=term_tokens.load_registry();old=registry_before_family_root_cleanup(registry)
  report=json.loads((ROOT/'reports/怪物系别普通词根退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  registry['internal']['ドラゴン系']=['新龙系']
  self.assertEqual(term_tokens.expand('{{term:internal:ドラゴン系}}',registry),'新龙系')
 def test_common_materials_removed_with_named_item_intact(self):
  current=term_tokens.load_registry();registry=registry_before_traps_cleanup(current);old=registry_before_material_cleanup(current)
  report=json.loads((ROOT/'reports/普通材料与部件名称退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  registry['atlas']['ゲルダ']=['新歌尔达']
  self.assertEqual(term_tokens.expand('{{term:internal:ゲルダのピアス}}',registry),'新歌尔达的耳环')
 def test_kandata_minion_description_preserves_character_reference(self):
  registry=term_tokens.load_registry();old=registry_before_minions_cleanup(registry)
  report=json.loads((ROOT/'reports/犍陀多普通手下称呼退出术语管理.json').read_text(encoding='utf-8'))
  self.assertNotIn('カンダタ子分',registry['internal'])
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  rows=[e['after'] for e in report['changes'] if '{{term:atlas:カンダタ}}' in e['after']]
  self.assertTrue(rows);registry['atlas']['カンダタ']=['新犍陀多']
  self.assertTrue(all('新犍陀多' in term_tokens.expand(t,registry) for t in rows))
 def test_generic_weapon_names_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_weapons_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通武器与器具退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  self.assertIn('グリンガムのムチ',registry['internal'])
 def test_spell_item_compositions_keep_nested_spell_and_output(self):
  registry=term_tokens.load_registry();old=registry_before_spell_items_cleanup(registry)
  report=json.loads((ROOT/'reports/咒文技能与普通道具组合退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  for e in report['removed_entries']:
   self.assertTrue(any('{{term:' in v for v in e['translations']))
  rows=[e['after'] for e in report['changes'] if '{{term:internal:リレミト}}' in e['after']]
  self.assertTrue(rows);registry['internal']['リレミト']=['新咒文']
  self.assertTrue(all('新咒文' in term_tokens.expand(t,registry) for t in rows))
 def test_generic_scrolls_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_scrolls_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通卷轴法杖退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  self.assertIn('フバーハの印',registry['internal'])
 def test_generic_item_states_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_item_states_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通道具状态描述退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
 def test_generic_story_items_removed_and_monster_names_kept(self):
  registry=term_tokens.load_registry();old=registry_before_story_items_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通剧情物品与类别退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']} - {'フバーハの印'}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  rows=[e['after'] for e in report['changes'] if '{{term:atlas:スライム}}' in e['after']]
  self.assertTrue(rows);registry['atlas']['スライム']=['新史莱姆']
  self.assertTrue(all('新史莱姆' in term_tokens.expand(t,registry) for t in rows))
 def test_generic_item_effects_removed_and_skill_kept(self):
  registry=term_tokens.load_registry();old=registry_before_effects_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通道具效果退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  rows=[e['after'] for e in report['changes'] if '{{term:internal:ぶんれつ}}' in e['after']]
  self.assertTrue(rows);registry['internal']['ぶんれつ']=['新技能']
  self.assertTrue(all('新技能' in term_tokens.expand(t,registry) for t in rows))
 def test_generic_accessory_descriptions_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_accessories_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通饰品效果退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  self.assertIn('インパス',registry['internal'])
 def test_generic_herb_descriptions_removed_and_location_kept(self):
  registry=term_tokens.load_registry();old=registry_before_herbs_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通药草及容器退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  rows=[e['after'] for e in report['changes'] if '{{term:internal:倉庫}}' in e['after']]
  self.assertTrue(rows);registry['internal']['倉庫']=['新仓库']
  self.assertTrue(all('新仓库' in term_tokens.expand(t,registry) for t in rows))
 def test_existing_fubaha_spell_seal_is_restored(self):
  registry=term_tokens.load_registry()
  report=json.loads((ROOT/'reports/恢复既有福巴哈印记专名.json').read_text(encoding='utf-8'))
  self.assertEqual(term_tokens.expand('{{term:internal:フバーハの印}}',registry),'福巴哈之印')
  self.assertNotIn('フバーハ',registry['internal'])
  for c in report['changes']:
   row=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))[c['entry']]
   self.assertEqual(row['translation'],c['after'])
   self.assertEqual(term_tokens.expand(c['after'],registry),c['before'])
 def test_generic_seal_descriptions_removed_and_monster_name_kept(self):
  registry=term_tokens.load_registry();old=registry_before_seals_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通印记描述退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']} - {'フバーハの印'}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  rows=[e['after'] for e in report['changes'] if '{{term:atlas:スライム}}' in e['after']]
  self.assertTrue(rows);registry['atlas']['スライム']=['新史莱姆']
  self.assertTrue(all('新史莱姆' in term_tokens.expand(t,registry) for t in rows))
 def test_generic_materials_and_traps_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_traps_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通材料及陷阱退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
 def test_generic_equipment_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_equipment_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通装备及器具退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
 def test_generic_inventory_names_removed_without_output_changes(self):
  registry=term_tokens.load_registry();old=registry_before_objects_cleanup(registry)
  report=json.loads((ROOT/'reports/名称表中普通食品及器具退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['atlas_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  self.assertIn('ゲルダの焼き立てパン',registry['internal'])
 def test_tension_descriptions_removed_and_dungeon_name_kept(self):
  registry=term_tokens.load_registry();old=registry_before_tension_cleanup(registry)
  report=json.loads((ROOT/'reports/普通斗志状态及描述称号退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  entries=[e['after'] for e in report['changes'] if '{{term:internal:不思議のダンジョン}}' in e['after']]
  self.assertTrue(entries);registry['internal']['不思議のダンジョン']=['新迷宫名']
  self.assertTrue(all('新迷宫名' in term_tokens.expand(t,registry) for t in entries))
 def test_generic_mechanics_removed_without_changing_output(self):
  registry=term_tokens.load_registry();old=registry_before_mechanics_cleanup(registry)
  report=json.loads((ROOT/'reports/普通机制状态及身份退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
 def test_generic_functions_removed_without_changing_output(self):
  registry=term_tokens.load_registry();old=registry_before_functions_cleanup(registry)
  report=json.loads((ROOT/'reports/普通功能类别与操作退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
 def test_generic_group_descriptions_removed_without_changing_output(self):
  current=term_tokens.load_registry();registry=registry_before_traps_cleanup(current);old=registry_before_groups_cleanup(current)
  report=json.loads((ROOT/'reports/普通群体与剧情描述退出术语管理.json').read_text(encoding='utf-8'))
  self.assertTrue({e['source'] for e in report['removed_entries']}.isdisjoint(registry['internal']))
  for e in report['glossary_changes']+report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  self.assertIn('ヤングライオン団',registry['internal'])
 def test_generic_honorifics_removed_and_names_remain_dynamic(self):
  current=term_tokens.load_registry();registry=registry_before_story_items_cleanup(current);old=registry_before_honorific_cleanup(current)
  report=json.loads((ROOT/'reports/普通敬称群体称呼与复活描述退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertTrue(removed.isdisjoint(registry['internal']))
  for e in report['glossary_changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  for e in report['changes']:
   self.assertEqual(term_tokens.expand(e['before'],old),term_tokens.expand(e['after'],registry))
  registry['atlas']['ヤンガス']=['新杨格斯']
  self.assertIn('新杨格斯',term_tokens.expand('{{term:internal:ヤンガスたちのいえ}}',registry))
  names=[e['after'] for e in report['changes'] if '{{term:atlas:カンダタ}}' in e['after']]
  self.assertTrue(names);registry['atlas']['カンダタ']=['新犍陀多']
  self.assertTrue(all('新犍陀多' in term_tokens.expand(t,registry) for t in names))
 def test_specific_compounds_follow_component_and_allow_override(self):
  registry=term_tokens.load_registry()
  changes=json.loads((ROOT/'reports/高级草魔石大型地雷术语依赖.json').read_text(encoding='utf-8'))['changes']
  self.assertEqual(len(changes),3)
  for change in changes:
   base=change['base'];name=change['source']
   if base not in registry['internal'] or name not in registry['internal']:continue
   previous=registry['internal'][base]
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
   base=c['base'];name=c['source']
   if base not in registry['internal'] or name not in registry['internal']:continue
   previous=registry['internal'][base]
   registry['internal'][base]=['新基础词']
   self.assertIn('新基础词',term_tokens.expand('{{term:internal:'+name+'}}',registry))
   registry['internal'][base]=previous
   existing=registry['internal'][name];registry['internal'][name]=['独立完整名']
   self.assertEqual(term_tokens.expand('{{term:internal:'+name+'}}',registry),'独立完整名')
   registry['internal'][name]=existing
 def test_named_monster_families_remain_independent(self):
  registry=term_tokens.load_registry();registry['atlas']['スライム']=['新怪物名']
  self.assertEqual(term_tokens.expand('{{term:internal:スライム系}}',registry),'史莱姆系')
  registry['internal']['スライム系']=['新系别']
  self.assertEqual(term_tokens.expand('{{term:internal:スライム系}}',registry),'新系别')
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  for ident,value in [('ed:0005','虫'),('ed:0008','水')]:
   row=next(e for e in rows if e.get('id')==ident)
   self.assertEqual(row['translation'],value)
 def test_random_unidentified_appearance_labels_are_literal(self):
  registry=term_tokens.load_registry()
  report=json.loads((ROOT/'reports/未鉴定随机外观普通名称退出术语管理.json').read_text(encoding='utf-8'))
  removed={e['source'] for e in report['removed_entries']}
  self.assertEqual(len(removed),406)
  self.assertTrue(removed.isdisjoint(registry['internal']))
  rows=json.loads((ROOT/'translation/part21_full_draft.json').read_text(encoding='utf-8'))
  for change in report['changes']:
   for marker in term_tokens.MARKER.finditer(rows[change['entry']]['translation']):
    self.assertFalse(marker.group(1)=='internal' and marker.group(2) in removed)
 def test_topic_titles_update_full_names_and_components(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('戦闘勝利',registry['internal'])
  report=json.loads((ROOT/'reports/心得曲目完整标题术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),18)
  files={}
  for c in report['changes']:
   if c['path'] not in files:files[c['path']]=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))
   key=c['terms'][0]
   if key not in registry['internal']:continue
   previous=registry['internal'][key];registry['internal'][key]=['新标题']
   self.assertIn('新标题',term_tokens.expand(files[c['path']][c['entry']]['translation'],registry));registry['internal'][key]=previous
 def test_item_state_variants_propagate_and_exhaustion_is_literal(self):
  registry=term_tokens.load_registry();registry['internal']['未識別']=['新鉴定状态']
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
   if key not in registry['internal']:continue
   previous=registry['internal'][key];registry['internal'][key]=['更新译名']*len(previous)
   self.assertIn('更新译名',term_tokens.expand(files[c['path']][c['entry']]['translation'],registry));registry['internal'][key]=previous
 def test_dungeon_terms_preserve_context_and_compound_dependencies(self):
  registry=term_tokens.load_registry()
  self.assertNotIn('クリスタルの階段',registry['internal'])
  registry['internal']['睡眠のワナ']=['新睡眠陷阱']
  self.assertEqual(term_tokens.expand('{{term:internal:睡眠のワナ}}',registry),'新睡眠陷阱')
  report=json.loads((ROOT/'reports/迷宫地形及操作术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),206);self.assertEqual(len(report['pending_context']),19)
  files={}
  for change in report['changes']:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   for binding in change['bindings']:
    key=binding['term']
    if key in {'ダッシュ','スピード回復'}:
     self.assertNotIn(key,registry['internal'])
     continue
    if key not in registry['internal']:continue
    previous=registry['internal'][key]
    registry['internal'][key]=['新术语']*len(previous)
    self.assertIn('新术语',term_tokens.expand(files[path][change['entry']]['translation'],registry))
    registry['internal'][key]=previous
 def test_map_system_terms_and_components_follow_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['合体の指輪']=['新戒指']
  self.assertEqual(term_tokens.expand('{{term:internal:合体の指輪}}',registry),'新戒指')
  registry['atlas']['モリー']=['新莫力']
  self.assertEqual(term_tokens.expand('{{term:internal:スーパーモリー合体}}',registry),'超级新莫力合体')
  registry['internal']['地下牢'][0]='新地下牢'
  self.assertIn('新地下牢',term_tokens.expand('{{term:internal:ポタの大樹の地下牢}}',registry))
  report=json.loads((ROOT/'reports/心得场景机制与地点术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),214)
  files={}
  for change in report['changes']:
   path=change['path']
   if path not in files:files[path]=json.loads((ROOT/path).read_text(encoding='utf-8'))
   for binding in change['bindings']:
    key=binding['term']
    if key not in registry['internal']:continue
    if key not in registry['internal']:continue
    previous=registry['internal'][key]
    registry['internal'][key]=['新术语']*len(previous)
    self.assertIn('新术语',term_tokens.expand(files[path][change['entry']]['translation'],registry))
    registry['internal'][key]=previous
 def test_facility_names_and_compounds_follow_glossary(self):
  registry=term_tokens.load_registry();registry['internal']['倉庫']=['新仓库']
  self.assertEqual(term_tokens.expand('{{term:internal:倉庫のカギ}}',registry),'新仓库钥匙')
  registry['internal']['トルネコ']=['新店主']
  self.assertEqual(term_tokens.expand('{{term:internal:トルネコの店|0}}',registry),'新店主的店')
  self.assertEqual(term_tokens.expand('{{term:internal:トルネコの店|1}}',registry),'新店主店')
  report=json.loads((ROOT/'reports/设施与重要物品名称术语绑定.json').read_text(encoding='utf-8'))
  self.assertEqual(len(report['changes']),356)
  files={}
  for c in report['changes']:
   if c['path'] not in files:files[c['path']]=json.loads((ROOT/c['path']).read_text(encoding='utf-8'))
   key=c['source_term']
   if key not in registry['internal']:continue
   previous=registry['internal'][key]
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
