#!/usr/bin/env python3
"""Verify existing ability-name entries against the game's original ability table."""
import collections
import hashlib
import json
import subprocess
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / 'translation/part21_full_draft.json'
OUTPUT = ROOT / 'reports/能力名称表术语范围逐项复核.json'
BASELINE = '218ae41140f4c47993712bbe8569814aecc6debd'
CATEGORIES = {'能力或咒文', '能力名', '技能'}


def audit(entries, current, baseline):
    names = collections.defaultdict(list)
    prior = collections.defaultdict(list)
    for row in current:
        if isinstance(row, dict) and str(row.get('id', '')).startswith('ee:'):
            names[row.get('source')].append(row)
    for row in baseline:
        if isinstance(row, dict) and isinstance(row.get('id'), str):
            prior[row['id']].append(row)
    result = []
    for entry in entries:
        if entry.get('category') not in CATEGORIES:
            continue
        source = entry['source']
        candidates = names[source]
        issues = []
        if len(candidates) != 1:
            issues.append('当前能力名称表中没有唯一的同名条目')
        elif len(prior[candidates[0]['id']]) != 1 or prior[candidates[0]['id']][0].get('source') != source:
            issues.append('能力编号的转换前原文不匹配')
        ident = candidates[0]['id'] if len(candidates) == 1 else None
        result.append({'source': source, 'category': entry['category'], 'translations': entry.get('translations', []),
                       'id': ident, 'decision': '保留' if not issues else '待核对',
                       'reason': '游戏能力名称表中的正式技能或能力名称；按用户要求保留技能名称。' if not issues else '',
                       'issues': issues})
    return result


def main():
    table_raw = TABLE.read_bytes()
    glossary_raw = term_tokens.INTERNAL.read_bytes()
    old_raw = subprocess.check_output(['git', 'show', BASELINE + ':translation/part21_full_draft.json'], cwd=ROOT)
    entries = audit(json.loads(glossary_raw)['entries'], json.loads(table_raw), json.loads(old_raw))
    issues = [e['source'] for e in entries if e['issues']]
    report = {'method': '逐项核对当前能力名称表与转换前能力编号原文，按游戏正式技能或能力名称保留。',
              'limitations': '核对名称身份，不证明译名准确；非该三类的咒文和剧情招式需另行核对。',
              'baseline_commit': BASELINE,
              'input_sha256': {'current_table': hashlib.sha256(table_raw).hexdigest(),
                               'baseline_table': hashlib.sha256(old_raw).hexdigest(),
                               'internal_glossary': hashlib.sha256(glossary_raw).hexdigest()},
              'counts': {'entries': len(entries), 'issues': len(issues)}, 'entries': entries}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['counts'], ensure_ascii=False))
    if issues:
        raise SystemExit('ability identity mismatch: ' + ', '.join(issues))


if __name__ == '__main__':
    main()
