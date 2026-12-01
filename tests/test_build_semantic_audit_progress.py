import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_semantic_audit_progress as audit


class SemanticAuditProgressTests(unittest.TestCase):
    def test_subtitle_evidence_checks_identity_and_text(self):
        baseline = [{'脚本': 'mov', '序号': 1, '开始帧': 7, '日文': '原文', '中文': '译文'}]
        evidence = [{'脚本': 'mov', '序号': 1, '当前帧': 7, '当前日文': '原文', '当前译文': '译文', '状态': '一致'}]
        self.assertEqual(audit.validate_subtitles(baseline, evidence), {'一致': 1})
        evidence[0]['当前译文'] = '变动'
        with self.assertRaises(ValueError):
            audit.validate_subtitles(baseline, evidence)
        evidence[0]['当前译文'] = '译文'
        with self.assertRaises(ValueError):
            audit.validate_subtitles(baseline, evidence + evidence)

    def test_disjoint_evidence_precedence_and_complete_assignment(self):
        index = {'位置': [
            {'资源': 1, '编号': 'a', '类别': '场景', '证据': {'shared': [1], 'shared_review_spans': [2]}},
            {'资源': 1, '编号': 'b', '类别': '场景', '证据': {'shared_review_spans': [2]}},
            {'资源': 2, '编号': 'c', '类别': '道具', '证据': {'item_scope': [1]}},
            {'资源': 2, '编号': 'd', '类别': '道具', '证据': {}},
        ]}
        queue = {'批次': [{'资源': 1, '工作队列': 'M02', '状态': '待', '位置': [{'编号': 'a'}, {'编号': 'b'}]},
                         {'资源': 2, '工作队列': 'M05', '状态': '待', '位置': [{'编号': 'c'}, {'编号': 'd'}]}]}
        result = audit.calculate(index, queue)
        self.assertEqual(result['按队列']['M02'], {'完整字节定位证据': 1, '仅片段匹配': 1})
        self.assertEqual(result['按队列']['M05'], {'仅历史范围': 1, '未映射证据': 1})
        queue['批次'][0]['位置'].append({'编号': 'a'})
        with self.assertRaises(ValueError):
            audit.calculate(index, queue)
        queue['批次'][0]['位置'].pop()
        index['位置'][0]['证据']['unknown'] = [1]
        with self.assertRaises(ValueError):
            audit.calculate(index, queue)


if __name__ == '__main__':
    unittest.main()
