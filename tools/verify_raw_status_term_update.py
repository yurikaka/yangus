#!/usr/bin/env python3
"""Verify raw poison and monster family labels follow glossary-only changes."""
import argparse
import hashlib
import json
from pathlib import Path
import message_table
import rebuild_message_table
import term_tokens

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / 'translation/part21_full_draft.json'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(slot_path):
    slot = slot_path.read_bytes()
    if digest(slot) != message_table.SLOT154_SHA256:
        raise ValueError('unexpected original slot 154')
    start, end = message_table.locate(slot, 21)
    original = slot[start:end]
    expected_entries = [
        {'id': 'e9:0015', 'offset': 0, 'source_hex': 'e6af92', 'translation': '{{term:internal:毒}}'},
        {'id': 'ed:0005', 'offset': 0, 'source_hex': 'e899ab', 'translation': '{{term:internal:怪物系别:虫}}'},
        {'id': 'ed:0008', 'offset': 0, 'source_hex': 'e6b0b4', 'translation': '{{term:internal:怪物系别:水}}'},
    ]
    entries = [e for e in json.loads(INPUT.read_bytes()) if e.get('id') in {x['id'] for x in expected_entries}]
    if entries != expected_entries:
        raise ValueError('unexpected raw label edits')
    registry = term_tokens.load_registry()
    baseline = rebuild_message_table.rebuild(original, term_tokens.expand_entries(entries, registry))
    if baseline != original:
        raise ValueError('identity edit changed original table')
    registry['internal']['毒'] = ['毒素']
    registry['internal']['怪物系别:虫'] = ['虫族']
    registry['internal']['怪物系别:水'] = ['水族']
    updated = rebuild_message_table.rebuild(original, term_tokens.expand_entries(entries, registry))
    before = message_table.parse(original)['messages']
    after = message_table.parse(updated)['messages']
    if len(before) != len(after):
        raise ValueError('message count changed')
    changed = [(a['id'], a['raw_hex'], b['raw_hex']) for a, b in zip(before, after)
               if a['id'] != b['id'] or a['raw_hex'] != b['raw_hex']]
    expected = [('e9:0015', '毒\n'.encode().hex(), '毒素\n'.encode().hex()),
                ('ed:0005', '虫\n'.encode().hex(), '虫族\n'.encode().hex()),
                ('ed:0008', '水\n'.encode().hex(), '水族\n'.encode().hex())]
    if changed != expected:
        raise ValueError('unexpected changed records: ' + repr(changed[:5]))
    return {'method': '仅在内存中修改毒、虫系和水系标签，展开原始字节编辑并重建原版消息表；逐条比较全部记录。',
            'limitations': '验证编码、索引和其他记录未变化；不证明任意新字在模拟器中显示正确或任意译名适合界面。',
            'source_slot_sha256': digest(slot), 'structured_input_sha256': digest(INPUT.read_bytes()),
            'glossary_sha256': digest(term_tokens.INTERNAL.read_bytes()),
            'records_compared': len(before), 'identity_table_byte_equal': baseline == original,
            'changed_records': [{'id': ident, 'before_hex': a, 'after_hex': b} for ident, a, b in changed]}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--slot154', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = verify(args.slot154)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('records compared', result['records_compared'], 'changed', len(result['changed_records']))

if __name__ == '__main__':
    main()
