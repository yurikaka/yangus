#!/usr/bin/env python3
"""Cross-check preset nickname identities against the pre-token name table."""
import collections
import hashlib
import json
import subprocess
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / 'translation/part21_full_draft.json'
OUTPUT = ROOT / 'reports/怪物预设昵称范围逐项复核.json'
BASELINE = '218ae41140f4c47993712bbe8569814aecc6debd'


def audit(entries, current, baseline):
    def index(rows):
        result = collections.defaultdict(list)
        for row in rows:
            if isinstance(row, dict) and isinstance(row.get('id'), str):
                result[row['id']].append(row)
        return result
    now, old = index(current), index(baseline)
    result = []
    for entry in entries:
        if entry.get('category') != '怪物预设昵称':
            continue
        source = entry['source']
        ident = source.removeprefix('怪物预设昵称:')
        rows, prior = now[ident], old[ident]
        marker = '{{term:internal:' + source + '}}'
        reasons = []
        if not source.startswith('怪物预设昵称:') or not ident.startswith(('7d:', '7e:')):
            reasons.append('编号不属于已登记的预设昵称表')
        if len(rows) != 1 or len(prior) != 1:
            reasons.append('名称表编号不唯一或基线缺失')
        if len(rows) == 1 and len(prior) == 1:
            if not rows[0].get('source') or rows[0].get('source') != prior[0].get('source'):
                reasons.append('当前日文名称与转换前基线不一致')
            if rows[0].get('translation') != marker:
                reasons.append('当前名称表未直接引用该预设昵称词条')
        result.append({'source': source, 'id': ident,
                       'japanese_name': rows[0].get('source') if len(rows) == 1 else None,
                       'translations': entry.get('translations', []),
                       'decision': '保留' if not reasons else '待核对',
                       'reason': '游戏提供的怪物预设昵称；名称表编号与转换前日文一致，玩家输入不在此表述范围。' if not reasons else '',
                       'issues': reasons})
    return result


def main():
    table_raw = TABLE.read_bytes()
    glossary_raw = term_tokens.INTERNAL.read_bytes()
    old_raw = subprocess.check_output(['git', 'show', BASELINE + ':translation/part21_full_draft.json'], cwd=ROOT)
    entries = audit(json.loads(glossary_raw)['entries'], json.loads(table_raw), json.loads(old_raw))
    issues = [e['source'] for e in entries if e['issues']]
    report = {'method': '逐条按预设昵称表编号匹配转换前与当前日文名称和当前术语引用。',
              'limitations': '验证名称身份及来源，不验证中文译名是否恰当；不涉及玩家输入。',
              'baseline_commit': BASELINE,
              'input_sha256': {'current_table': hashlib.sha256(table_raw).hexdigest(),
                               'baseline_table': hashlib.sha256(old_raw).hexdigest(),
                               'internal_glossary': hashlib.sha256(glossary_raw).hexdigest()},
              'counts': {'entries': len(entries), 'issues': len(issues)}, 'entries': entries}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['counts'], ensure_ascii=False))
    if issues:
        raise SystemExit('preset nickname identity mismatch: ' + ', '.join(issues))


if __name__ == '__main__':
    main()
