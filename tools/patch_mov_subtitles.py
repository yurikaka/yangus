#!/usr/bin/env python3
"""Patch one embedded subtitle script inside a MOV*JP.BIN file in an ISO.

The script region is located through the ISO9660 directory (no hardcoded ISO
offset), verified against the recorded original SHA-256, then rewritten in
place with the translated entries. The new script must fit the original
region; leftover bytes are zeroed, matching the approach observed in the
Korean reference patch. Frame timings are never changed.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iso9660
import term_tokens

SCRIPTS = {
    'mov00_prologue': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x15BA000,
        'length': 0x41F,
        'original_sha256': 'da5321afd6181d422017ad4af1c9a8d3e6ad868f2134f3c0c389e7a7cc770891',
    },
    'mov00_01': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x634F000,
        'length': 0x223,
        'original_sha256': '98446e2ceb02075ade61526f922eb34e6755d2a560e5ae41376226cbd4aa9530',
    },
    'mov00_02': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x10BEC800,
        'length': 0x169,
        'original_sha256': '1166b9c6ff11c58e827f0fc402ad856a01823578df3cb3a779518cff6919ae3d',
    },
    'mov00_03': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x12C2D800,
        'length': 0x392,
        'original_sha256': 'c74bc501f6f5ad04ca8d9910ccd83f879028cb03b32680090b535a2fe1718dec',
    },
    'mov00_04': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x2D183000,
        'length': 0x1D5,
        'original_sha256': '4b6d3579c503a5d1f917afe9a854f53e9e2350a5a4ebd1f679fea38f37d96790',
    },
    'mov00_05': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x2F4F0000,
        'length': 0x304,
        'original_sha256': '135f53d722ffa82809198ccdc6b0fe736c9882f7c877a0821b0fd8032630e394',
    },
    'mov00_06': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x330B9000,
        'length': 0x12A,
        'original_sha256': 'c19c68db8619ee03bc721a60011fdc89a7d2c562d431ace2d998b98d4c870515',
    },
    'mov00_07': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x34342000,
        'length': 0x148,
        'original_sha256': 'ac1d4a4582988d56d31e620772917d24484de8c136cfc04d78fb4319d0c1ebb6',
    },
    'mov00_08': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x358C3000,
        'length': 0x778,
        'original_sha256': '67675460ff2b8137ea6fea05749310d155b5f6cd4c65c89ee61f9aa79ff926bd',
    },
    'mov00_09': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x3D4E0000,
        'length': 0x559,
        'original_sha256': '3577e20f5235b7aaf53b167ec15d81bd5da54db2a9c60b885d1e65f0ba489665',
    },
    'mov00_10': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x434DD000,
        'length': 0x3C5,
        'original_sha256': 'c42e45d59a3c0869562449dab816e304ccda8eebea555590cc19493ab849cb44',
    },
    'mov00_11': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x47C66000,
        'length': 0x33D,
        'original_sha256': 'fe783779f4a9df8e9595f288bb1afa9ff092dbc8f7d1cb5acb4469ad4c5d7a88',
    },
    'mov00_12': {
        'file': '/MOV00JP.BIN;1',
        'rel_offset': 0x4B997000,
        'length': 0x2D2,
        'original_sha256': '005eedb6fdbaa39c47f40aa439c10a3b05771cd21dc97e68b9bfd12dfec9eb7b',
    },
    'mov01_00': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x1000,
        'length': 0x4C2,
        'original_sha256': '3d57075de1f8c5ca878a70b609fb570d18dc2e6063db0de807852af84168cc4e',
    },
    'mov01_01': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x48A2000,
        'length': 0x3D6,
        'original_sha256': 'b0ba0a3b189c2f4ca8f3aff4f552e88c99053f9dd0f18e6c8b717a7629efdff7',
    },
    'mov01_02': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x8D27000,
        'length': 0x261,
        'original_sha256': 'f54e3372925b9a60bc90b4725cb9efde2f910244251228a19522f5503cfce86c',
    },
    'mov01_03': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0xC664000,
        'length': 0x368,
        'original_sha256': '543bb5a03909ed45d860da77df4195578861143cae446aeacf399959a1df8bac',
    },
    'mov01_04': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0xFF7D000,
        'length': 0x41C,
        'original_sha256': '52efefb5305d086549dc76ee031b50a5f80dba23f4d0ff3d3e287d31c90d71e2',
    },
    'mov01_05': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x1597E000,
        'length': 0x568,
        'original_sha256': '15bf4464dfec4234cf47013dd08dd44c91ee54680246c65dd8818a3e3815c340',
    },
    'mov01_06': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x1C3AF000,
        'length': 0x762,
        'original_sha256': 'db987db3d8d23413a726965fdc302a89e0b210e695a73bd66494afba6646e11c',
    },
    'mov01_07': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x23E74000,
        'length': 0x443,
        'original_sha256': '6c00e749092b048ec63d52e944b4c07536c60fa46e7dd47f26ab44767c86d53f',
    },
    'mov01_08': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x27D99000,
        'length': 0x678,
        'original_sha256': 'ccf12daa347f8612adbeadf0eedd6367a17fe62b98b3cf03f68de7a4fcfb91b0',
    },
    'mov01_09': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x31E42000,
        'length': 0x4D4,
        'original_sha256': '5c07eb28a6c8a5dedee1e316cc704ba1fe89221bdcf383d839f937b06a131a2f',
    },
    'mov01_10': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x371C3000,
        'length': 0x4BF,
        'original_sha256': '0322df71808af6878e3f75a4f7927674e9c7b52da2b99940dd9c71b069628c43',
    },
    'mov01_11': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x3CB80000,
        'length': 0x66F,
        'original_sha256': 'aa11a08dc1d77e0d1a4d38e0f5cd08eaa9d349c5c54b78751f194f8743029c0f',
    },
    'mov01_12': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x4334D000,
        'length': 0x633,
        'original_sha256': '183388a4301cfb4b9caa9aadf8f5ac908b27bb4cbc8fcaeb15bd4f1b768cdc25',
    },
    'mov01_13': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x4B84A000,
        'length': 0xA95,
        'original_sha256': '1e06324b18a9bf707063d7a0821814c987d393ff0aca67704cd5e342338a445b',
    },
    'mov01_14': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x570D3800,
        'length': 0x1FF,
        'original_sha256': 'b1ad50d5cac03285854c1a3842192e7fccd00648b2be0b86faca4645c5654089',
    },
    'mov01_15': {
        'file': '/MOV01JP.BIN;1',
        'rel_offset': 0x59924800,
        'length': 0x331,
        'original_sha256': 'd5c65623b55b2cd79cb2227dbb697be6aae7aa43afe746a309d1e1bc172f6ff9',
    },
    'mov02_00': {
        'file': '/MOV02JP.BIN;1',
        'rel_offset': 0x1000,
        'length': 0x25A,
        'original_sha256': '98626ab7d4629766251735922400f2b25a67ea82055f6cdbde3260268c10d677',
    },
}


def render(entries):
    entries = term_tokens.expand_entries(entries, term_tokens.load_registry())
    # Entries are "start\tduration\ttext\r\n"; the final entry ends without
    # the CRLF (both the original and the Korean patch terminate with zeros).
    lines = []
    for e in entries:
        lines.append(f"{e['start_frame']}\t{e['duration']}\t{e['translation']}")
    return "\r\n".join(lines).encode('utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('iso', help='ISO to patch in place (read-write)')
    ap.add_argument('script', choices=sorted(SCRIPTS))
    ap.add_argument('draft', type=Path)
    args = ap.parse_args()
    spec = SCRIPTS[args.script]
    draft = term_tokens.expand_entries(json.loads(args.draft.read_text(encoding='utf-8')), term_tokens.load_registry())
    if not draft:
        raise ValueError('empty draft')
    for e in draft:
        if set(e) != {'start_frame', 'duration', 'source', 'translation'}:
            raise ValueError('invalid draft entry keys')
        if not e['translation'].strip():
            raise ValueError('empty translation')
    new = render(draft)
    if len(new) > spec['length']:
        raise ValueError(f"translated script too long: {len(new)} > {spec['length']}")

    with open(args.iso, 'r+b') as f:
        info = iso9660.scan(f)
        match = [x for x in info['entries'] if x['path'] == spec['file']]
        if len(match) != 1:
            raise ValueError('movie file not found: ' + spec['file'])
        base = match[0]['byte_offset']
        f.seek(base + spec['rel_offset'])
        region = f.read(spec['length'])
        digest = hashlib.sha256(region).hexdigest()
        if digest != spec['original_sha256']:
            raise ValueError(f"original script region hash mismatch: {digest}")
        f.seek(base + spec['rel_offset'])
        f.write(new)
        f.write(b'\x00' * (spec['length'] - len(new)))
    print(json.dumps({
        'iso': args.iso,
        'script': args.script,
        'entries': len(draft),
        'script_bytes': len(new),
        'region_bytes': spec['length'],
        'padded': spec['length'] - len(new),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
