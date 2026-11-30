import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import build_atlas_glossary as atlas
class AtlasPriorityTests(unittest.TestCase):
 def test_priorities_and_untranslated_dqm4(self):
  snapshot={'sources':{'DQM4':{'entries':[{'ja':'怪物甲','zh':'四代','has_chinese':True},{'ja':'怪物乙','zh':'English','has_chinese':False},{'ja':'カンダタ','zh':'错误','has_chinese':True}]},'DQM3':{'entries':[{'ja':'怪物甲','zh':'三代'},{'ja':'怪物乙','zh':'三代乙'}]},'DQTACT':{'entries':[{'ja':'怪物甲','zh':'战术'},{'ja':'怪物乙','zh':'战术乙'},{'ja':'怪物丙','zh':'战术丙'}]}},'prior_decisions':[],'existing_external_exceptions':[]}
  entries={e['source']:e for e in atlas.build(snapshot,[],{'entries':[]})['entries']}
  self.assertEqual(entries['怪物甲']['translation'],'四代')
  self.assertEqual(entries['怪物乙']['translation'],'三代乙')
  self.assertEqual(entries['怪物丙']['translation'],'战术丙')
  self.assertEqual(entries['カンダタ']['translation'],'犍陀多')
 def test_conflicting_highest_source_does_not_fall_back(self):
  snap={'sources':{'DQM4':{'entries':[{'ja':'怪物甲','zh':'一','has_chinese':True},{'ja':'怪物甲','zh':'二','has_chinese':True}]},'DQM3':{'entries':[{'ja':'怪物甲','zh':'三代'}]}},'prior_decisions':[],'existing_external_exceptions':[]}
  result=atlas.build(snap,[],{'entries':[]})
  self.assertNotIn('怪物甲',[e['source'] for e in result['entries']])
  self.assertEqual(result['ambiguous'][0]['atlas'],'DQM4')
 def test_prior_external_name_overrides_dqtact(self):
  snapshot={'sources':{'DQTACT':{'entries':[{'ja':'怪物甲','zh':'玩家名称'}]}},'prior_decisions':[],'existing_external_exceptions':[{'ja':'怪物甲','current':'已有外部名称'}]}
  entries={e['source']:e for e in atlas.build(snapshot,[],{'entries':[]})['entries']}
  self.assertEqual(entries['怪物甲']['translation'],'已有外部名称')
if __name__=='__main__':unittest.main()
