#!/usr/bin/env python3
"""Compare the whole-message build, legacy build and the produced ISO."""
import argparse
import hashlib
import json
from pathlib import Path

import fpk
import iso9660
import message_table
import rebuild_message_table
import term_tokens
import v3a
import whole_message_table

ROOT = Path(__file__).resolve().parent.parent


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def compare_files(left, right):
    a, b = hashlib.sha256(), hashlib.sha256()
    count = 0
    with left.open('rb') as x, right.open('rb') as y:
        while True:
            p, q = x.read(4*1024*1024), y.read(4*1024*1024)
            if p != q:
                raise ValueError(f'file bytes differ after {count} bytes')
            if not p:
                break
            count += len(p)
            a.update(p)
            b.update(q)
    return {'bytes': count, 'legacy_sha256': a.hexdigest(), 'whole_sha256': b.hexdigest()}


def verify(args):
    old_iso = args.legacy / 'core-menu-research.iso'
    new_iso = args.whole / 'core-menu-research.iso'
    iso_comparison = compare_files(old_iso, new_iso)
    archive = args.whole / 'user-images/IMAGE-191.BIN'
    archive_sha = digest(archive)
    with new_iso.open('rb') as f:
        matches = [e for e in iso9660.scan(f)['entries'] if e['path'] == '/IMAGE.BIN;1']
        if len(matches) != 1:
            raise ValueError('cannot uniquely locate ISO archive')
        e = matches[0]
        if archive.stat().st_size != e['size']:
            raise ValueError('archive size differs from ISO')
        f.seek(e['byte_offset'])
        h = hashlib.sha256()
        remaining = e['size']
        while remaining:
            block = f.read(min(4*1024*1024, remaining))
            if not block:
                raise ValueError('truncated ISO archive')
            h.update(block)
            remaining -= len(block)
        if h.hexdigest() != archive_sha:
            raise ValueError('ISO archive differs from readback source')
    registry = term_tokens.load_registry()
    mov_old = ROOT/'translation/mov_scripts/manifest.json'
    mov_new = ROOT/'translation_whole/mov_scripts/manifest.json'
    old_manifest = json.loads(mov_old.read_text(encoding='utf-8'))
    new_manifest = json.loads(mov_new.read_text(encoding='utf-8'))
    if old_manifest != new_manifest:
        raise ValueError('subtitle manifests differ')
    for name, rel in old_manifest.items():
        if (mov_old.parent/rel).read_bytes() != (mov_new.parent/rel).read_bytes():
            raise ValueError(f'subtitle input differs: {name}')
    specs = json.loads((ROOT/'translation_whole/shared_scenes/manifest_with_prison.json').read_text())
    plan = [('opening_events_draft.json', [4748]), ('menu_settings_draft.json', [4788]),
            ('part21_full_draft.json', [4787]), ('battle_messages_draft.json', [4767])]
    plan += [('shared_scenes/' + x['edits'], x['slots']) for x in specs]
    checks = []
    with archive.open('rb') as f:
        index = fpk.read_index(f)['entries']
        for name, slots in plan:
            old_path = ROOT/'translation'/name
            new_path = ROOT/'translation_whole'/name
            old_edits = json.loads(old_path.read_text(encoding='utf-8'))
            whole_edits, glyphs = whole_message_table.load_document(new_path, registry)
            expected_glyphs = [term_tokens.expand(e['translation'], registry) for e in old_edits]
            if glyphs != expected_glyphs:
                raise ValueError(f'glyph order differs: {name}')
            for slot in slots:
                source = (args.legacy/f'{slot}.bin').read_bytes()
                old = rebuild_message_table.rebuild(source, term_tokens.expand_entries(old_edits, registry))
                new = whole_message_table.rebuild(source, whole_edits, registry)
                if old != new or new != (args.whole/f'{slot}-translated.bin').read_bytes():
                    raise ValueError(f'compiled messages differ: {name} slot {slot}')
                entry = index[slot]
                f.seek(entry['offset'])
                actual = v3a.decompress(f.read(entry['stored_size']))
                if actual != new:
                    raise ValueError(f'ISO archive messages differ: slot {slot}')
                checks.append({'slot': slot, 'input': str(new_path.relative_to(ROOT)),
                               'input_sha256': digest(new_path), 'source_sha256': hashlib.sha256(source).hexdigest(),
                               'output_sha256': hashlib.sha256(new).hexdigest()})
        f.seek(index[154]['offset'])
        embedded = v3a.decompress(f.read(index[154]['stored_size']))
    for part, slot in ((20, 4767), (21, 4787), (22, 4788)):
        a, b = message_table.locate(embedded, part)
        expected = (args.whole/f'{slot}-translated.bin').read_bytes()
        inner, standalone = message_table.parse(embedded[a:b]), message_table.parse(expected)
        if (inner['groups'] != standalone['groups'] or
                [(r['id'], r['raw_hex']) for r in inner['messages']] !=
                [(r['id'], r['raw_hex']) for r in standalone['messages']]):
            raise ValueError(f'embedded message table differs: part {part}')
    return {'iso': iso_comparison, 'iso_archive_sha256': archive_sha,
            'input_count': len(plan), 'slot_count': len(checks), 'slots': checks,
            'embedded_parts': [20, 21, 22], 'subtitle_inputs_identical': len(old_manifest),
            'font_first_use': 'identical across all message inputs',
            'limitation': 'Byte identity and ISO readback do not prove runtime display.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--legacy', type=Path, required=True)
    p.add_argument('--whole', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    result = verify(args)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'slots'}, ensure_ascii=False))
