#!/usr/bin/env python3
"""Whole-record message representation and lossless legacy migration.

Offsets in references always address the original record, never the output.
Only explicitly referenced bytes survive. Text nodes choose an encoding so a
migrated document reproduces the legacy builder byte for byte.
"""
import hashlib
import json
import struct

import message_table
import term_tokens


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _annotated_refs(raw, start, end, spans):
    """Split unedited source bytes at recognized controls, without decoding gaps.

    Spans and six-byte controls are skipped as units so a parameter byte is
    never independently identified as a control. Unknown data stays opaque.
    """
    lengths = bytes.fromhex('020202020202020202020606020202060606040606060606060606060606060606060a0a0a0a0606060606060606060606060606060202040202000000000000')
    meanings = {0x00: '换行', 0x01: '高亮结束',
                0x04: '高亮开始（具体外观待验证）',
                0x07: '高亮开始', 0x09: '高亮开始（具体外观待验证）',
                0x11: '控制码 0x11；具体作用待确认',
                0x20: '动态控制码 0x20；对象由调用决定，具体作用待确认',
                0x21: '动态控制码 0x21；数值由调用决定，具体作用待确认'}
    icons = {'ce91': '武器图标', 'ce92': '盾图标', 'ce94': '护符图标',
             'ce95': '箭图标', 'ce99': '面包图标', 'ce9a': '道具图标',
             'ce9b': '卷轴图标', 'ce9c': '法杖图标', 'ce9d': '壶图标',
             'ce9e': '金币图标', 'ce9f': '钥匙图标', 'cea0': '徽章图标',
             'cea1': '怪物之心图标', 'd0a0': '铭文标记图标'}
    span_ends = {s['record_offset']: s['record_offset'] + 3 + 2*s['utf16_code_units'] for s in spans}
    nodes, pending = [], start
    i = start
    while i < end:
        if i in span_ends:
            i = min(span_ends[i], end)
            continue
        icon = raw[i:i+2].hex()
        if i+2 <= end and icon in icons:
            if pending < i:
                nodes.append({'ref': [pending, i]})
            nodes.append({'ref': [i, i+2], 'meaning': icons[icon] + '（具体画面待验证）',
                          'evidence': 'WHOLE_MESSAGE_BUILD.md'})
            i += 2
            pending = i
            continue
        if raw[i] == 0x40 and i + 1 < end and raw[i+1] < len(lengths):
            opcode = raw[i+1]
            n = lengths[opcode]
            if n and i+n <= end:
                if opcode in meanings:
                    if pending < i:
                        nodes.append({'ref': [pending, i]})
                    nodes.append({'ref': [i, i+n], 'meaning': meanings[opcode],
                                  'evidence': 'reports/控制码4011与动态变量长度静态核查.json' if opcode in (0x11, 0x20, 0x21) else 'WHOLE_MESSAGE_BUILD.md'})
                    pending = i+n
                i += n
                continue
        # UTF-8 text in gaps is not interpreted as control data.
        first = raw[i]
        length = 2 if 0xc2 <= first <= 0xdf else 3 if 0xe0 <= first <= 0xef else 4 if 0xf0 <= first <= 0xf4 else 1
        if length > 1 and i+length <= end:
            try:
                raw[i:i+length].decode('utf-8')
            except UnicodeDecodeError:
                length = 1
        else:
            length = 1
        i += length
    if pending < end:
        nodes.append({'ref': [pending, end]})
    return nodes


def describe_source(raw, spans):
    """Keep complete original bytes, with readable text where unambiguous."""
    nodes, pos = [], 0
    def gap(a, b):
        for node in _annotated_refs(raw, a, b, spans):
            start, stop = node['ref']
            if start == len(raw) - 1 and raw[start:stop] == b'\x0a':
                node['meaning'] = '消息记录结束符'
            elif 'meaning' not in node:
                try:
                    value = raw[start:stop].decode('utf-8')
                except UnicodeDecodeError:
                    value = ''
                if value and all(ch.isprintable() for ch in value):
                    node['display_text'] = value
                    node['encoding'] = 'utf8'
            nodes.append(node)
    for span in spans:
        start = span['record_offset']
        end = start + 3 + 2*span['utf16_code_units']
        if pos < start:
            gap(pos, start)
        nodes.append({'ref': [start, end], 'display_text': span['text'],
                      'encoding': 'utf16be_segment'})
        pos = end
    if pos < len(raw):
        if raw[-1] != 0x0a:
            raise ValueError('source terminator missing')
        if pos < len(raw) - 1:
            gap(pos, len(raw) - 1)
        nodes.append({'ref': [len(raw)-1, len(raw)], 'meaning': '消息记录结束符'})
    return nodes


def migrate(table, edits):
    """Translate existing source-offset edits to whole-record segment lists."""
    parsed = message_table.parse(table)
    records = {r['id']: r for r in parsed['messages']}
    changes = {}
    seen = set()
    for e in edits:
        r = records.get(e.get('id'))
        if r is None:
            raise ValueError('unknown message id')
        raw = bytes.fromhex(r['raw_hex'])
        if set(e) == {'id', 'span', 'source', 'translation'}:
            i = e['span']
            if type(i) is not int or not 0 <= i < len(r['candidate_text']):
                raise ValueError('unknown message span')
            span = r['candidate_text'][i]
            if span['text'] != e['source']:
                raise ValueError('source mismatch')
            start = span['record_offset']
            end = start + 3 + 2 * span['utf16_code_units']
            nodes = [{'text': e['translation'], 'encoding': 'utf16be_segment'}]
        elif set(e) in ({'id', 'offset', 'source_hex', 'translation'},
                        {'id', 'offset', 'source_hex', 'translation', 'suffix_hex'}):
            start = e['offset']
            src = bytes.fromhex(e['source_hex'])
            if type(start) is not int or not src or start < 0 or raw[start:start+len(src)] != src:
                raise ValueError('raw source mismatch')
            end = start + len(src)
            for span in r['candidate_text']:
                s = span['record_offset']
                if start < s + 3 + 2 * span['utf16_code_units'] and s < end:
                    raise ValueError('raw edit overlaps text span')
            suffix = bytes.fromhex(e.get('suffix_hex', ''))
            if suffix and suffix != src:
                raise ValueError('invalid control suffix')
            nodes = [{'text': e['translation'], 'encoding': 'utf8'}]
            if suffix:
                nodes.extend(_annotated_refs(raw, start, end, r['candidate_text']))
        else:
            raise ValueError('invalid legacy edit')
        key = (e['id'], start, end)
        if key in seen:
            raise ValueError('duplicate edit')
        seen.add(key)
        changes.setdefault(e['id'], []).append((start, end, nodes))
    result = []
    for r in parsed['messages']:
        if r['id'] not in changes:
            continue
        raw = bytes.fromhex(r['raw_hex'])
        nodes = []
        pos = 0
        for start, end, replacement in sorted(changes[r['id']]):
            if start < pos:
                raise ValueError('overlapping edits')
            if start > pos:
                nodes.extend(_annotated_refs(raw, pos, start, r['candidate_text']))
            nodes.extend(replacement)
            pos = end
        if pos < len(raw):
            nodes.extend(_annotated_refs(raw, pos, len(raw), r['candidate_text']))
        result.append({'id': r['id'], 'source_sha256': _sha(raw),
                       'source': describe_source(raw, r['candidate_text']),
                       'translation': nodes})
    return result


def compile_record(raw, record, registry):
    if _sha(raw) != record.get('source_sha256'):
        raise ValueError('source record hash mismatch')
    if 'source' in record:
        pos = 0
        for node in record['source']:
            ref = node.get('ref')
            if (not isinstance(ref, list) or len(ref) != 2 or
                    any(type(i) is not int for i in ref) or
                    ref[0] != pos or not pos < ref[1] <= len(raw)):
                raise ValueError('source description does not cover original record')
            pos = ref[1]
            if 'display_text' in node:
                data = raw[ref[0]:ref[1]]
                if node.get('encoding') == 'utf16be_segment':
                    if data[:2] != b'\xff\xff' or len(data) != 3 + 2*data[2]:
                        raise ValueError('invalid original text segment')
                    text = data[3:].decode('utf-16-be')
                elif node.get('encoding') == 'utf8':
                    text = data.decode('utf-8')
                else:
                    raise ValueError('invalid original text encoding')
                if text != node['display_text']:
                    raise ValueError('original displayed text mismatch')
        if pos != len(raw):
            raise ValueError('source description incomplete')
    nodes = record.get('translation')
    if not isinstance(nodes, list):
        raise ValueError('translation must be a node list')
    output = bytearray()
    refs = []
    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError('invalid node')
        if set(node) in ({'ref'}, {'ref', 'meaning'}, {'ref', 'meaning', 'evidence'}):
            if 'meaning' in node and (not isinstance(node['meaning'], str) or not node['meaning']):
                raise ValueError('invalid reference meaning')
            if 'evidence' in node and (not isinstance(node['evidence'], str) or not node['evidence']):
                raise ValueError('invalid reference evidence')
            v = node['ref']
            if not isinstance(v, list) or len(v) != 2 or any(type(n) is not int for n in v):
                raise ValueError('invalid source reference')
            a, b = v
            if not 0 <= a < b <= len(raw):
                raise ValueError('source reference outside record')
            if any(a < d and c < b for c, d in refs):
                raise ValueError('overlapping or duplicate source references')
            refs.append((a, b))
            output.extend(raw[a:b])
        elif set(node) in ({'hex'}, {'hex', 'meaning'}, {'hex', 'meaning', 'evidence'}):
            if 'meaning' in node and (not isinstance(node['meaning'], str) or not node['meaning']):
                raise ValueError('invalid inserted byte meaning')
            if 'evidence' in node and (not isinstance(node['evidence'], str) or not node['evidence']):
                raise ValueError('invalid inserted byte evidence')
            output.extend(bytes.fromhex(node['hex']))
        elif set(node) in ({'text', 'encoding'}, {'text', 'encoding', 'glyph_id'}):
            value = term_tokens.expand(node['text'], registry)
            if node['encoding'] == 'utf8':
                output.extend(value.encode('utf-8'))
            elif node['encoding'] == 'utf16be_segment':
                encoded = value.encode('utf-16-be')
                if len(encoded) // 2 > 255:
                    raise ValueError('translation exceeds 255 UTF-16 code units')
                output.extend(b'\xff\xff' + bytes([len(encoded) // 2]) + encoded)
            else:
                raise ValueError('unknown text encoding')
        else:
            raise ValueError('unknown node type')
    if not output or output[-1] != 0x0a:
        raise ValueError('record terminator missing')
    return bytes(output)


def rebuild(table, records, registry):
    parsed = message_table.parse(table)
    edits = {}
    for r in records:
        if not isinstance(r, dict) or set(r) not in ({'id', 'source_sha256', 'translation'},
                                                     {'id', 'source_sha256', 'source', 'translation'}):
            raise ValueError('invalid whole-record entry')
        if r['id'] in edits:
            raise ValueError('duplicate record')
        edits[r['id']] = r
    head = bytearray(table[:parsed['payload_offset']])
    payload = bytearray()
    used = set()
    for r in parsed['messages']:
        raw = bytes.fromhex(r['raw_hex'])
        if r['id'] in edits:
            raw = compile_record(raw, edits[r['id']], registry)
            used.add(r['id'])
        struct.pack_into('<I', head, r['index_offset'], len(head) + len(payload))
        payload.extend(raw)
    if used != set(edits):
        raise ValueError('unknown message id')
    struct.pack_into('<I', head, 8, len(payload))
    end = parsed['payload_offset'] + parsed['payload_size']
    output = bytes(head) + bytes(payload) + table[end:]
    check = message_table.parse(output)
    if check['groups'] != parsed['groups'] or check['message_count'] != parsed['message_count']:
        raise ValueError('rebuilt table structure changed')
    return output


def load_document(path, registry):
    """Load a whole-message input and its explicit font first-use order."""
    with open(path, encoding='utf-8') as f:
        document = json.load(f)
    if document.get('format') != 'whole-message-v1':
        raise ValueError('unsupported whole-message format')
    records = document.get('records')
    order = document.get('glyph_order')
    if not isinstance(records, list) or not isinstance(order, list):
        raise ValueError('invalid records or glyph order')
    nodes = {}
    discovery = []
    for record in records:
        for index, node in enumerate(record['translation']):
            if 'text' in node:
                node_id = node.get('glyph_id', f'@{index}')
                if not isinstance(node_id, str) or not node_id:
                    raise ValueError('invalid glyph id')
                key = (record['id'], node_id)
                if key in nodes:
                    raise ValueError('duplicate glyph reference')
                nodes[key] = term_tokens.expand(node['text'], registry)
                discovery.append(key)
    if any(not isinstance(x, list) or len(x) != 2 for x in order):
        raise ValueError('invalid glyph order entry')
    keys = [tuple(x) for x in order]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate glyph order entry')
    # Removed nodes need no glyphs; newly inserted nodes follow the original
    # first-use order in document order, so editing a sentence is self-contained.
    existing = [k for k in keys if k in nodes]
    existing_set = set(existing)
    ordered = existing + [k for k in discovery if k not in existing_set]
    return records, [nodes[k] for k in ordered]


def check(before, after, records, registry):
    """Compare all records and index structure against the requested output."""
    expected = rebuild(before, records, registry)
    if expected != after:
        raise ValueError('whole-message readback mismatch')
    parsed = message_table.parse(after)
    return {'record_count': parsed['message_count'], 'edited_records': len(records),
            'sha256': _sha(after), 'warning': 'Runtime display is not verified.'}
