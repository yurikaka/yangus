#!/usr/bin/env python3
"""Build the project with all currently confirmed translation inputs."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import check_internal_glossary
import prepare_confirmed_images

ROOT = Path(__file__).resolve().parent.parent


def glossary_hashes():
    result = {}
    for label, path in (('internal', check_internal_glossary.GLOSSARY),
                        ('atlas', check_internal_glossary.MONSTER_ATLAS)):
        with path.open('rb') as f:
            result[label] = hashlib.file_digest(f, 'sha256').hexdigest()
    return result


def require_glossaries_unchanged(expected):
    actual = glossary_hashes()
    if actual != expected:
        raise ValueError('术语库在验证或构建期间发生变化，请重新构建')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('iso', type=Path, help='original Japanese ISO')
    parser.add_argument('outdir', type=Path, help='new output directory')
    parser.add_argument('--lha', type=Path, default=ROOT / 'build/lha-repro/lha-8192')
    parser.add_argument('--tracer', type=Path, default=ROOT / 'build/lha-repro/lha-tracer')
    args = parser.parse_args()
    args.user_images = prepare_confirmed_images.INPUTS
    args.user_image_manifest = args.user_images / "manifest.json"
    prepare_confirmed_images.load(args.user_images)
    build(args)


def build(args, whole=False):
    verified_glossaries = glossary_hashes()
    inputs = {
        '--opening': 'translation/opening_events_draft.json',
        '--menu': 'translation/menu_settings_draft.json',
        '--items': 'translation/part21_full_draft.json',
        '--battle': 'translation/battle_messages_draft.json',
        '--extra-manifest': 'translation/shared_scenes/manifest_with_prison.json',
        '--mov-manifest': 'translation/mov_scripts/manifest.json',
        '--banners': 'translation/banners.json',
        '--picture-book': 'translation/picture_book_dungeons.json',
        '--picture-book-labels': 'translation/picture_book_labels.json',
        '--help-labels': 'translation/help_image_labels.json',
        '--hud-labels': 'translation/hud_image_labels.json',
        '--title-labels': 'translation/title_image_labels.json',
        '--status-icons': 'translation/status_icon_labels.json',
    }
    if whole:
        for flag in ('--opening', '--menu', '--items', '--battle', '--extra-manifest', '--mov-manifest'):
            inputs[flag] = inputs[flag].replace('translation/', 'translation_whole/', 1)
    core = 'tools/build_core_whole.py' if whole else 'tools/build_core_menu.py'
    cmd = [sys.executable, str(ROOT / core), str(args.iso.resolve()), str(args.outdir.resolve()),
           '--lha', str(args.lha.resolve()), '--tracer', str(args.tracer.resolve()),
           '--user-images', str(args.user_images.resolve()), '--user-image-manifest', str(args.user_image_manifest.resolve())]
    for flag, path in inputs.items():
        cmd.extend([flag, str(ROOT / path)])
    glossary = json.loads(check_internal_glossary.GLOSSARY.read_text(encoding='utf-8'))
    glossary_inputs = (check_internal_glossary.build_whole_inputs() if whole else
                       check_internal_glossary.build_inputs())
    issues = check_internal_glossary.check(glossary, glossary_inputs,
                                           args.user_images.resolve(), args.user_image_manifest.resolve())
    if issues:
        print(json.dumps({'terminology_conflicts': issues}, ensure_ascii=False, indent=2), file=sys.stderr)
        raise SystemExit('Internal terminology conflicts must be resolved before the confirmed build.')
    require_glossaries_unchanged(verified_glossaries)
    pending_path = ROOT / 'assets/confirmed_textures/revision_catalog.json'
    pending = []
    if pending_path.exists():
        _, files = prepare_confirmed_images.load(args.user_images)
        image_names = {entry['filename'] for entry, _ in files}
        pending = [e for e in json.loads(pending_path.read_text(encoding='utf-8'))['entries']
                   if e.get('previous_filename') in image_names]
    if pending:
        print('图片译文已调整，以下旧图片仍待用户编辑并导入：' + ', '.join(e['id'] for e in pending), file=sys.stderr, flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)
    require_glossaries_unchanged(verified_glossaries)
    log_path = args.outdir.resolve() / 'build-log.json'
    log = json.loads(log_path.read_text(encoding='utf-8'))
    digest = verified_glossaries['internal']
    log['pending_image_translations'] = [{'id': e['id'], 'desired': e['translation'], 'current': e['previous_translation']} for e in pending]
    log['internal_glossary'] = {'sha256': digest, 'known_conflicts': 0,
                                'checked_rules': sum(bool(e.get('disallowed_variants') or e.get('variant_replacements')) for e in glossary['entries']),
                                'scope': 'known variants in source/translation pairs; image filenames/manifest, not PNG pixels'}
    atlas_path = check_internal_glossary.MONSTER_ATLAS
    atlas_digest = verified_glossaries['atlas']
    atlas = json.loads(atlas_path.read_text(encoding='utf-8'))
    log['monster_atlas_glossary'] = {
        'sha256': atlas_digest,
        'entries': len(atlas['entries']),
        'scope': 'exact Japanese monster roster names in part21_full_draft.json, group 80',
    }
    log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
