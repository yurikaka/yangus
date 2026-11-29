import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import fpk
import replace_fpk_entries


def raw_v3(data):
    return b'\0V3a' + struct.pack('<III', 1, len(data), len(data) + 16) + data


def archive():
    base = 0x800
    data = bytearray(0x2000)
    data[:4] = b'fpk\0'
    struct.pack_into('<5I', data, 8, 2, 2048, 128, 128, 32)
    struct.pack_into('<2I', data, 40, base, len(data) - base)
    for i, payload in enumerate((raw_v3(b'first'), raw_v3(b'second'))):
        offset = i * 2048
        struct.pack_into('<4I', data, 0x80 + i * 16, 0, offset, len(payload), len(payload) - 16)
        data[base + offset:base + offset + len(payload)] = payload
    return bytes(data)


class MultiEntryTests(unittest.TestCase):
    def test_replaces_two_entries_and_verifies_readback(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/'source'; output = Path(folder)/'out'
            source.write_bytes(archive())
            report = replace_fpk_entries.replace_many(source, {0:(raw_v3(b'hello'), b'hello'), 1:(raw_v3(b'world'), b'world')}, output)
            self.assertEqual(report['entries'], 2)
            with output.open('rb') as f:
                entries = fpk.read_index(f)['entries']
                f.seek(entries[0]['offset']); self.assertEqual(f.read(entries[0]['stored_size']), raw_v3(b'hello'))
                f.seek(entries[1]['offset']); self.assertEqual(f.read(entries[1]['stored_size']), raw_v3(b'world'))
            self.assertEqual(source.read_bytes(), archive())

    def test_rejects_oversized_and_invalid_payloads_before_output(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/'source'; output = Path(folder)/'out'
            source.write_bytes(archive())
            data = b'a' * 2050
            with self.assertRaisesRegex(ValueError, 'exceeds allocation'):
                replace_fpk_entries.replace_many(source, {0:(raw_v3(data), data)}, output)
            self.assertFalse(output.exists())
            with self.assertRaisesRegex(ValueError, 'invalid replacement'):
                replace_fpk_entries.replace_many(source, {0:(raw_v3(b'x'), b'y')}, output)
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
