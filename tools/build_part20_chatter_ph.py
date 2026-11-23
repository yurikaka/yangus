#!/usr/bin/env python3
"""Append the 8c: group placeholder records (368: 46 names x 8 trust
categories, marked メッセージ予定) to translation/battle_messages_draft.json.

Names reuse the roster (80:) translations from translation/part21_full_draft.json;
category labels map to 雄性/雌性 x 不信任/信任/忠诚/升级; the placeholder
body メッセージ予定 is rendered 消息占位.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import message_table
from build_battle_messages_draft import assert_no_japanese

CATEGORIES = {
    'オス不信': '雄性·不信任', 'オス信用': '雄性·信任',
    'オス忠誠': '雄性·忠诚', 'オスレベルアップ': '雄性·升级',
    'メス不信': '雌性·不信任', 'メス信用': '雌性·信任',
    'メス忠誠': '雌性·忠诚', 'メスレベルアップ': '雌性·升级',
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--table', type=Path, default=Path('build/part21-rest-v1/4767.bin'))
    p.add_argument('--roster', type=Path, default=Path('translation/part21_full_draft.json'))
    p.add_argument('--base', type=Path, default=Path('translation/battle_messages_draft.json'))
    p.add_argument('--output', type=Path, default=Path('translation/battle_messages_draft.json'))
    a = p.parse_args()
    roster_edits = json.loads(a.roster.read_text(encoding='utf-8'))
    names = {e['source']: e['translation'] for e in roster_edits if e['id'].startswith('80:') and 'span' in e}
    parsed = message_table.parse(a.table.read_bytes())
    ph = [m for m in parsed['messages'] if m['id'].startswith('8c:')
          and any('メッセージ予定' in s['text'] for s in m['candidate_text'])]
    base = json.loads(a.base.read_text(encoding='utf-8'))
    done = {e['id'] for e in base}
    todo = [m for m in ph if m['id'] not in done]
    out = list(base)
    for m in todo:
        spans = [s['text'] for s in m['candidate_text']]
        if len(spans) != 3:
            raise SystemExit('unexpected placeholder shape at %s: %r' % (m['id'], spans))
        name, category, body = spans
        if body != 'メッセージ予定':
            raise SystemExit('unexpected placeholder body at %s: %r' % (m['id'], body))
        if name not in names or category not in CATEGORIES:
            raise SystemExit('unknown placeholder term at %s: %r %r' % (m['id'], name, category))
        translations = [names[name], CATEGORIES[category], '消息占位']
        for i, (source, translation) in enumerate(zip(spans, translations)):
            assert_no_japanese(translation, m['id'])
            out.append({'id': m['id'], 'span': i, 'source': source, 'translation': translation})
    a.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('base %d + new %d = %d entries' % (len(base), len(out) - len(base), len(out)))


if __name__ == '__main__':
    main()
