import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import prepare_confirmed_images as subject


class TextureInputsTest(unittest.TestCase):
    def test_valid_and_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            inputs = Path(tmp)
            (inputs / 'indices').mkdir()
            payload = b'\x01\x02'
            (inputs / 'indices/a.bin').write_bytes(payload)
            manifest = inputs / 'manifest.json'
            entry = {'id': 'a', 'filename': 'a.png', 'index_asset': 'indices/a.bin',
                     'index_sha256': hashlib.sha256(payload).hexdigest(), 'bits': 4,
                     'box_inclusive': [0, 0, 1, 0], 'palette_sha256': 'palette',
                     'original_texture_sha256': 'original'}
            def write(entries):
                manifest.write_text(json.dumps({'entries': entries}), encoding='utf-8')
            write([entry])
            _, files = subject.load(inputs)
            before = subject.digest(files)
            (inputs / 'indices/a.bin').write_bytes(b'\x01\x03')
            self.assertNotEqual(before, subject.digest(files))
            with self.assertRaises(ValueError):
                subject.load(inputs)
            (inputs / 'indices/a.bin').write_bytes(payload)
            for bad in ([entry, dict(entry)],
                        [dict(entry, index_asset='../outside.bin')],
                        [dict(entry, index_asset='indices/missing.bin')],
                        [dict(entry, bits=4, index_sha256=hashlib.sha256(b'\x01\x10').hexdigest())]):
                if bad[0].get('index_sha256') != entry['index_sha256']:
                    (inputs / 'indices/a.bin').write_bytes(b'\x01\x10')
                write(bad)
                with self.assertRaises(ValueError):
                    subject.load(inputs)
