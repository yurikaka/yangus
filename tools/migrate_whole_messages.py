#!/usr/bin/env python3
"""Create independent whole-record translation files and check legacy parity."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import message_table
import rebuild_message_table
import term_tokens
import whole_message_table

ROOT = Path(__file__).resolve().parent.parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def migrate_one(table, path, target, registry):
    edits = json.loads(path.read_text(encoding='utf-8'))
    records = whole_message_table.migrate(table, edits)
    if path.name == 'battle_messages_draft.json':
        pickup = next(record for record in records if record['id'] == '81:0000')
        for section in ('source', 'translation'):
            node = next(node for node in pickup[section] if node.get('ref') == [6, 12])
            node['meaning'] = '道具名称变量（依据捡取语境；具体运行调用待验证）'
            node['evidence'] = 'reports/message_format.md'
    old = rebuild_message_table.rebuild(table, term_tokens.expand_entries(edits, registry))
    new = whole_message_table.rebuild(table, records, registry)
    if old != new:
        raise ValueError(f'byte difference after migration: {path}')
    # Preserve the exact first-use order used by the existing font builder.
    # Node references are stable even if records are grouped by message.
    indices = collections.defaultdict(collections.deque)
    for record in records:
        for index, node in enumerate(record['translation']):
            if 'text' in node:
                node['glyph_id'] = f't{index}'
                indices[(record['id'], node['text'], node['encoding'])].append(node['glyph_id'])
    order = []
    for edit in edits:
        encoding = 'utf16be_segment' if 'span' in edit else 'utf8'
        key = (edit['id'], edit['translation'], encoding)
        order.append([edit['id'], indices[key].popleft()])
    output = {'format': 'whole-message-v1', 'source_table_sha256': sha(table),
              'legacy_input_sha256': sha(path.read_bytes()), 'records': records,
              'glyph_order': order}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return {'legacy': str(path.relative_to(ROOT)), 'whole': str(target.relative_to(ROOT)),
            'records': len(records), 'sha256': sha(new)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True,
                        help='directory with original decompressed slot-N.bin files as N.bin')
    parser.add_argument('--output', type=Path, default=ROOT / 'translation_whole')
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists():
        raise ValueError('output already exists')
    registry = term_tokens.load_registry()
    plan = [('opening_events_draft.json', 4748), ('menu_settings_draft.json', 4788),
            ('part21_full_draft.json', 4787), ('battle_messages_draft.json', 4767)]
    manifest = ROOT / 'translation/shared_scenes/manifest_with_prison.json'
    specs = json.loads(manifest.read_text(encoding='utf-8'))
    for spec in specs:
        plan.append(('shared_scenes/' + spec['edits'], spec['slots'][0]))
    summaries = []
    for name, slot in plan:
        src = ROOT / 'translation' / name
        table = (args.sources / f'{slot}.bin').read_bytes()
        summaries.append(migrate_one(table, src, out / name, registry))
        print(name, flush=True)
    # Retain the slot mapping, with paths relative to the new manifest.
    target_manifest = out / 'shared_scenes/manifest_with_prison.json'
    target_manifest.write_text(json.dumps(specs, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # Subtitle documents already use complete timed lines, so preserve their
    # format and bytes while giving the new builder independent input files.
    mov_manifest = ROOT / 'translation/mov_scripts/manifest.json'
    mov = json.loads(mov_manifest.read_text(encoding='utf-8'))
    mov_target = out / 'mov_scripts/manifest.json'
    mov_target.parent.mkdir(parents=True, exist_ok=True)
    mov_target.write_bytes(mov_manifest.read_bytes())
    for rel in mov.values():
        source = (mov_manifest.parent / rel).resolve()
        target = (mov_target.parent / rel).resolve()
        if not target.is_relative_to(out):
            raise ValueError('subtitle path escapes output')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    (out / 'migration-report.json').write_text(json.dumps(summaries, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'verified {len(summaries)} whole-message inputs')


if __name__ == '__main__':
    main()
