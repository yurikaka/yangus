#!/usr/bin/env python3
"""Check known terminology conflicts in the confirmed build inputs.

Only matched source/translation pairs are checked. Results are diagnostics,
not proof that every occurrence or the pixels of an edited image are correct.
"""
import argparse
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / 'translation/glossary_internal.json'
MONSTER_ATLAS = ROOT / 'translation/glossary_monster_atlas.json'


def build_inputs():
    paths = [ROOT / 'translation' / x for x in (
        'opening_events_draft.json', 'menu_settings_draft.json',
        'part21_full_draft.json', 'battle_messages_draft.json',
        'banners.json', 'help_image_labels.json', 'hud_image_labels.json',
        'title_image_labels.json', 'picture_book_dungeons.json',
        'picture_book_labels.json', 'status_icon_labels.json')]
    manifest = ROOT / 'translation/shared_scenes/manifest_with_prison.json'
    paths.extend(manifest.parent / entry['edits'] for entry in json.loads(manifest.read_text(encoding='utf-8')))
    manifest = ROOT / 'translation/mov_scripts/manifest.json'
    paths.extend(manifest.parent / p for p in json.loads(manifest.read_text(encoding='utf-8')).values())
    return list(dict.fromkeys(paths))


def pairs(value, location=''):
    if isinstance(value, dict):
        if isinstance(value.get('source'), str) and isinstance(value.get('translation'), str):
            ident = value.get('id', value.get('start_frame', location))
            yield str(ident), value['source'], value['translation']
        for k, child in value.items():
            if isinstance(child, (dict, list)):
                yield from pairs(child, f'{location}/{k}')
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from pairs(child, f'{location}/{index}')


def check(glossary, inputs, image_zip=None, image_manifest=None):
    atlas = {}
    for entry in json.loads(MONSTER_ATLAS.read_text(encoding='utf-8'))['entries']:
        source, translation = entry['source'], entry['translation']
        if not source or not translation or source in atlas:
            raise ValueError('invalid or duplicate atlas terminology: ' + source)
        atlas[source] = translation
    rules = [e for e in glossary['entries'] if e.get('disallowed_variants') or e.get('variant_replacements')]
    seen = set()
    for e in rules:
        if e['source'] in seen or not e.get('translations') or not all(e.get('disallowed_variants', [])) or not all(e.get('variant_replacements', {}).values()):
            raise ValueError('invalid or duplicate terminology rule: ' + e['source'])
        seen.add(e['source'])
    issues = []
    def inspect(path, ident, source, translation):
        for rule in rules:
            if rule['source'] in source:
                for variant, preferred in ({**{v: rule['translations'][0] for v in rule.get('disallowed_variants', [])}, **rule.get('variant_replacements', {})}).items():
                    if variant in translation:
                        issues.append({'file': str(path), 'id': ident, 'source': rule['source'],
                                       'found': variant, 'preferred': [preferred]})
    for path in inputs:
        obj = json.loads(path.read_text(encoding='utf-8'))
        grouped = {}
        if path == ROOT / 'translation/title_image_labels.json':
            manifest = ROOT / 'assets/confirmed_textures/source_catalog.json'
            originals = {e['id']: e['source'] for e in json.loads(manifest.read_text(encoding='utf-8'))['entries']}
            title_sources = {
                ('9', '0'): ['标题153-4-2', '标题153-4-1', '标题153-2-1', '标题9-0-2'],
                ('153', '0'): ['标题153-4-2', '标题153-4-1'],
                ('153', '1'): ['标题153-1-1'],
                ('153', '2'): ['标题153-2-1', '标题153-2-2', '标题153-2-3'],
                ('153', '4'): ['标题153-4-1', '标题153-4-2'],
            }
            title_pairs = []
            for image, planes in obj.items():
                for plane, config in planes.items():
                    ids = title_sources.get((image, plane))
                    texts = config.get('text', [])
                    if ids is None or len(ids) != len(texts):
                        raise ValueError(f'unmapped title image labels: {image}/{plane}')
                    for ident, text in zip(ids, texts, strict=True):
                        if ident not in originals:
                            raise ValueError('missing title original: ' + ident)
                        title_pairs.append((ident, originals[ident], text['translation']))
            input_pairs = title_pairs
        elif path == ROOT / 'translation/picture_book_dungeons.json':
            manifest = ROOT / 'assets/confirmed_textures/source_catalog.json'
            originals = {e['id']: e['source'] for e in json.loads(manifest.read_text(encoding='utf-8'))['entries']}
            picture_pairs = []
            for image, names in obj.items():
                for index, translation in enumerate(names, 1):
                    ident = f'图鉴5-{image}-{index}'
                    if ident not in originals:
                        raise ValueError('missing picture-book original: ' + ident)
                    picture_pairs.append((ident, originals[ident], translation))
            input_pairs = picture_pairs
        else:
            input_pairs = pairs(obj)
        for ident, source, translation in input_pairs:
            pair = grouped.setdefault(ident, ['', ''])
            # Ignore indentation at fragment boundaries when matching a term.
            pair[0] += source.strip()
            pair[1] += translation.strip()
        for ident, (source, translation) in grouped.items():
            inspect(path.relative_to(ROOT), ident, source, translation)
            if path == ROOT / 'translation/part21_full_draft.json' and ident.startswith('80:') and source in atlas and translation != atlas[source]:
                issues.append({'file': str(path.relative_to(ROOT)), 'id': ident,
                               'source': source, 'found': translation,
                               'preferred': [atlas[source]]})
    if image_zip:
        if image_manifest is None:
            raise ValueError('image manifest required')
        mapping = {e['filename']: e for e in json.loads(image_manifest.read_text(encoding='utf-8'))['entries']}
        with zipfile.ZipFile(image_zip) as archive:
            for item in archive.infolist():
                if item.is_dir():
                    continue
                if item.filename not in mapping:
                    raise ValueError('unmapped image: ' + item.filename)
                entry = mapping[item.filename]
                inspect(image_zip, entry['id'], entry.get('source', ''), entry.get('translation', ''))
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path)
    parser.add_argument('--image-manifest', type=Path, default=ROOT / 'assets/confirmed_textures/source_catalog.json')
    args = parser.parse_args()
    glossary = json.loads(GLOSSARY.read_text(encoding='utf-8'))
    issues = check(glossary, build_inputs(), args.images, args.image_manifest)
    print(json.dumps({'rule_count': sum(bool(e.get('disallowed_variants') or e.get('variant_replacements')) for e in glossary['entries']),
                      'conflict_count': len(issues), 'conflicts': issues}, ensure_ascii=False, indent=2))
    return 1 if issues else 0


if __name__ == '__main__':
    raise SystemExit(main())
