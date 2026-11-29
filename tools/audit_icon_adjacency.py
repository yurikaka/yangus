#!/usr/bin/env python3
"""List candidate text adjacent to a known item icon in source message tables.

Only the investigated CE 9A icon is recognized; the output is a review queue,
not proof that other icons or dynamic names are covered.
"""
import argparse
import json
from pathlib import Path
import message_table

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--code', action='append', default=[],
                        help='two-byte icon hex; may be specified more than once (default ce9a)')
    args = parser.parse_args()
    codes = {bytes.fromhex(c) for c in (args.code or ['ce9a'])}
    if any(len(c) != 2 for c in codes):
        raise ValueError('icon patterns must be two bytes')
    manifest = ROOT / 'translation/shared_scenes/manifest_with_prison.json'
    paths = {4748: ROOT / 'translation/opening_events_draft.json',
             4767: ROOT / 'translation/battle_messages_draft.json',
             4787: ROOT / 'translation/part21_full_draft.json',
             4788: ROOT / 'translation/menu_settings_draft.json'}
    for item in json.loads(manifest.read_text(encoding='utf-8')):
        for slot in item['slots']:
            paths[slot] = manifest.parent / item['edits']
    results = []
    for slot, path in sorted(paths.items()):
        table = ROOT / 'build/full-repro-v1' / f'{slot}.bin'
        if not table.exists():
            raise FileNotFoundError(table)
        edits = json.loads(path.read_text(encoding='utf-8'))
        translations = {(e['id'], e['span']): e['translation'] for e in edits if 'span' in e}
        for record in message_table.parse(table.read_bytes())['messages']:
            raw = bytes.fromhex(record['raw_hex'])
            spans = record['candidate_text']
            for offset in range(len(raw) - 1):
                if raw[offset:offset + 2] not in codes:
                    continue
                if any(s['record_offset'] <= offset < s['record_offset'] + 3 + s['utf16_code_units'] * 2 for s in spans):
                    continue
                following = next((i for i, s in enumerate(spans) if s['record_offset'] > offset), None)
                if following is None:
                    continue
                results.append({'slot': slot, 'id': record['id'], 'offset': offset,
                                'icon_hex': raw[offset:offset + 2].hex(),
                                'following_span': following,
                                'source': spans[following]['text'],
                                'translation': translations.get((record['id'], following)),
                                'previous_translation': translations.get((record['id'], following - 1))})
    print(json.dumps({'count': len(results), 'candidates': results,
                      'limitation': 'Only specified byte patterns outside text spans; all hits require review.'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
