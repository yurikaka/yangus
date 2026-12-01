#!/usr/bin/env python3
"""Review remaining name-table locations, spells, and spell-named seal."""
import collections
import hashlib
import json
import subprocess
from pathlib import Path
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / 'translation/part21_full_draft.json'
LEDGER = ROOT / 'reports/术语库筛选总清单.json'
REPORTS = [ROOT / 'reports/怪物预设昵称范围逐项复核.json',
           ROOT / 'reports/能力名称表术语范围逐项复核.json',
           ROOT / 'reports/角色怪物名称表范围身份复核.json',
           ROOT / 'reports/道具术语范围来源复核清单.json']
OUTPUT = ROOT / 'reports/地点咒文及咒文印记名称表复核.json'
BASELINE = '218ae41140f4c47993712bbe8569814aecc6debd'


def audit(ledger, covered, current, baseline):
    def index(rows):
        by_id = collections.defaultdict(list)
        for row in rows:
            if isinstance(row, dict) and isinstance(row.get('id'), str):
                by_id[row['id']].append(row)
        return by_id
    now, old = index(current), index(baseline)
    output = []
    for entry in ledger:
        if entry.get('domain') != 'internal' or entry.get('source') in covered or entry.get('status') != '名册依据':
            continue
        source, category = entry['source'], entry['category']
        if category in {'地名', '设施', '地点'}:
            reason = '本作地点或设施的名称表标签；按用户明确要求保留本作地点。'
        elif category == '咒文':
            reason = '本作能力名称表中的DQ咒文名；按用户要求保留系列技能与咒文。'
        elif source == 'フバーハの印' and category == '印记':
            reason = '包含DQ咒文フバーハ；没有单独咒文词条，保留已有完整名称。'
        else:
            reason = ''
        issues = []
        if not reason:
            issues.append('名称表类别没有经过本次范围判断')
        if not entry.get('evidence'):
            issues.append('缺少名称表编号')
        for ident in entry.get('evidence', []):
            if not any(row.get('source') == source for row in now[ident]):
                issues.append(f'{ident}: 当前原文不匹配')
            if not any(row.get('source') == source for row in old[ident]):
                issues.append(f'{ident}: 转换前原文不匹配')
        output.append({'source': source, 'category': category, 'translations': entry.get('translations', []),
                       'ids': entry.get('evidence', []), 'decision': '保留' if not issues else '待核对',
                       'reason': reason, 'issues': issues})
    return output


def main():
    paths = [LEDGER, TABLE, term_tokens.INTERNAL, *REPORTS]
    raw = {path: path.read_bytes() for path in paths}
    old = subprocess.check_output(['git', 'show', BASELINE + ':translation/part21_full_draft.json'], cwd=ROOT)
    covered = {entry['source'] for path in REPORTS for entry in json.loads(raw[path])['entries']}
    entries = audit(json.loads(raw[LEDGER])['entries'], covered, json.loads(raw[TABLE]), json.loads(old))
    issues = [e['source'] for e in entries if e['issues']]
    report = {'method': '对未由其他逐项审查覆盖的名称表条目逐类判断，并比较每个编号的当前及转换前日文。',
              'limitations': '地点按用户要求保留，咒文按用户要求保留技能；不验证译名准确性。其他人工审查及图鉴来源需分别核对。',
              'baseline_commit': BASELINE,
              'input_sha256': {**{str(path.relative_to(ROOT)): hashlib.sha256(value).hexdigest() for path, value in raw.items()},
                               'baseline_table': hashlib.sha256(old).hexdigest()},
              'counts': {'entries': len(entries), 'issues': len(issues)}, 'entries': entries}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['counts'], ensure_ascii=False))
    if issues:
        raise SystemExit('scope review needs attention: ' + ', '.join(issues))


if __name__ == '__main__':
    main()
