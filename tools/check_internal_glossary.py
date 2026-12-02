#!/usr/bin/env python3
"""Check known terminology conflicts in the confirmed build inputs.

Only matched source/translation pairs are checked. Results are diagnostics,
not proof that every occurrence or the pixels of an edited image are correct.
"""
import argparse
import json
import prepare_confirmed_images
import term_tokens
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


def build_whole_inputs():
    """Use whole-message inputs for message tables; other assets are shared."""
    message_names = {'opening_events_draft.json', 'menu_settings_draft.json',
                     'part21_full_draft.json', 'battle_messages_draft.json'}
    scene_manifest = ROOT / 'translation_whole/shared_scenes/manifest_with_prison.json'
    scene_paths = [(scene_manifest.parent / e['edits']).resolve()
                   for e in json.loads(scene_manifest.read_text(encoding='utf-8'))]
    shared = [ROOT / 'translation' / x for x in (
        'banners.json', 'help_image_labels.json', 'hud_image_labels.json',
        'title_image_labels.json', 'picture_book_dungeons.json',
        'picture_book_labels.json', 'status_icon_labels.json')]
    mov = ROOT / 'translation_whole/mov_scripts/manifest.json'
    shared.extend((mov.parent / p).resolve() for p in json.loads(mov.read_text(encoding='utf-8')).values())
    return ([ROOT / 'translation_whole' / name for name in sorted(message_names)] +
            scene_paths + shared)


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


def has_disallowed_occurrence(text, variant, preferred):
    """Ignore a forbidden substring inside the full current preferred name."""
    covered = []
    start = 0
    while preferred:
        start = text.find(preferred, start)
        if start < 0:
            break
        covered.append((start, start + len(preferred)))
        start += 1
    start = 0
    while True:
        start = text.find(variant, start)
        if start < 0:
            return False
        if not any(a <= start and start + len(variant) <= b for a, b in covered):
            return True
        start += 1


def check(glossary, inputs, image_inputs=None, image_manifest=None):
    registry = term_tokens.load_registry(MONSTER_ATLAS, GLOSSARY)
    atlas = {}
    for entry in json.loads(MONSTER_ATLAS.read_text(encoding='utf-8'))['entries']:
        source, translation = entry['source'], entry['translation']
        if not source or not translation or source in atlas:
            raise ValueError('invalid or duplicate atlas terminology: ' + source)
        atlas[source] = term_tokens.expand(translation, registry)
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
                    preferred = term_tokens.expand(preferred, registry)
                    if has_disallowed_occurrence(translation, variant, preferred):
                        issues.append({'file': str(path), 'id': ident, 'source': rule['source'],
                                       'found': variant, 'preferred': [preferred]})
    for path in inputs:
        obj = json.loads(path.read_text(encoding='utf-8'))
        if isinstance(obj, list):
            obj = term_tokens.expand_entries(obj, registry)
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
        elif isinstance(obj, dict) and obj.get('format') == 'whole-message-v1':
            input_pairs = ((record['id'],
                            ''.join(n.get('display_text', '').strip() for n in record['source']),
                            ''.join(term_tokens.expand(n['text'], registry).strip()
                                    for n in record['translation'] if 'text' in n))
                           for record in obj['records'])
        else:
            input_pairs = pairs(obj)
        for ident, source, translation in input_pairs:
            pair = grouped.setdefault(ident, ['', ''])
            # Ignore indentation at fragment boundaries when matching a term.
            pair[0] += source.strip()
            pair[1] += translation.strip()
        for ident, (source, translation) in grouped.items():
            inspect(path.relative_to(ROOT), ident, source, translation)
            if path in (ROOT / 'translation/part21_full_draft.json', ROOT / 'translation_whole/part21_full_draft.json') and ident.startswith('80:') and source in atlas and translation != atlas[source]:
                issues.append({'file': str(path.relative_to(ROOT)), 'id': ident,
                               'source': source, 'found': translation,
                               'preferred': [atlas[source]]})
    if image_inputs:
        if image_manifest is None:
            raise ValueError('image manifest required')
        if image_manifest.resolve() != Path(image_inputs).resolve() / 'manifest.json':
            raise ValueError('image manifest must belong to the structured texture directory')
        _, files = prepare_confirmed_images.load(image_inputs)
        for entry, _ in files:
            inspect(image_inputs, entry['id'], entry.get('source', ''), entry.get('translation', ''))
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path)
    parser.add_argument('--image-manifest', type=Path, default=ROOT / 'assets/confirmed_textures/manifest.json')
    args = parser.parse_args()
    glossary = json.loads(GLOSSARY.read_text(encoding='utf-8'))
    issues = check(glossary, build_inputs(), args.images, args.image_manifest)
    print(json.dumps({'rule_count': sum(bool(e.get('disallowed_variants') or e.get('variant_replacements')) for e in glossary['entries']),
                      'conflict_count': len(issues), 'conflicts': issues}, ensure_ascii=False, indent=2))
    return 1 if issues else 0


if __name__ == '__main__':
    raise SystemExit(main())
