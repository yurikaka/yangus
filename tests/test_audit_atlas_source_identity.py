import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_atlas_source_identity as audit


class AtlasIdentityTests(unittest.TestCase):
    def test_exact_japanese_chinese_and_identity_required(self):
        atlas = [{'source': '怪物', 'basis': 'DQM4', 'references': {'DQM4': [{'zh': '怪兽', 'url': 'u'}]}}]
        sources = {'DQM4': [{'ja': '怪物', 'zh': '怪兽', 'url': 'u', 'has_chinese': True}]}
        self.assertEqual(audit.audit(atlas, sources)[0]['status'], '来源日文及中文记录匹配')
        sources['DQM4'][0]['has_chinese'] = False
        self.assertEqual(audit.audit(atlas, sources)[0]['status'], '来源待核对')
        sources['DQM4'][0].update(has_chinese=True, ja='别的')
        self.assertEqual(audit.audit(atlas, sources)[0]['status'], '来源待核对')
        atlas[0]['basis'] = '用户明确指定'
        self.assertEqual(audit.audit(atlas, sources)[0]['status'], '其他依据待核对')
        sources['DQM4'][0]['ja'] = '怪物'
        result = audit.audit(atlas, sources)[0]
        self.assertEqual(result['status'], '其他依据待核对')
        self.assertEqual(result['corroborating_name_sources'], ['DQM4'])

    def test_dqm3_compares_number(self):
        atlas = [{'source': '怪物', 'basis': 'DQM3', 'references': {'DQM3': [{'zh': '怪兽', 'number': 1}]}}]
        sources = {'DQM3': [{'ja': '怪物', 'zh': '怪兽', 'number': 2}]}
        self.assertEqual(audit.audit(atlas, sources)[0]['status'], '来源待核对')
        sources['DQM3'][0]['number'] = 1
        self.assertEqual(audit.audit(atlas, sources)[0]['status'], '来源日文及中文记录匹配')


if __name__ == '__main__':
    unittest.main()
