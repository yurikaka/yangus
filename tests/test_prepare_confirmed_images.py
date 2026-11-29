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
            root = Path(tmp)
            inputs = root / 'inputs'
            (inputs / 'images').mkdir(parents=True)
            (inputs / 'images/a.png').write_bytes(b'png')
            manifest = inputs / 'manifest.json'
            entry = {'id': 'a', 'filename': 'a.png', 'asset': 'images/a.png'}
            def write(entries):
                manifest.write_text(json.dumps({'entries': entries}), encoding='utf-8')
            write([entry])
            _, files = subject.load(inputs)
            before = subject.digest(files)
            (inputs / 'images/a.png').write_bytes(b'edited png')
            self.assertNotEqual(before, subject.digest(files))
            for bad in ([entry, dict(entry)],
                        [entry, dict(entry, id='b', asset='images/b.png')],
                        [dict(entry, asset='../outside.png')],
                        [dict(entry, asset='images/missing.png')]):
                write(bad)
                with self.assertRaises(ValueError):
                    subject.load(inputs)
