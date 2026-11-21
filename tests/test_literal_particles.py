import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import inventory_literal_particles


class LiteralParticleInventoryTest(unittest.TestCase):
    def test_ignores_candidate_spans_and_includes_final_gap(self):
        # UTF-8 は occurs before and after the candidate span, as well as
        # inside its UTF-16BE payload as incidental bytes; only gaps count.
        particle = 'は'.encode('utf-8')
        raw = particle + b'\xff\xff\x02' + b'\xe3\x81\xaf\x00' + particle + b'\x0a'
        record = {'group': 0x81, 'id': '81:0000', 'raw_hex': raw.hex(),
                  'candidate_text': [{'record_offset': 3, 'utf16_code_units': 2}]}
        with patch.object(inventory_literal_particles.message_table, 'parse',
                          return_value={'messages': [record]}):
            result = inventory_literal_particles.inventory(b'source', 0x81)
        self.assertEqual(result['counts'], {'は': 2})
        self.assertEqual([m['record_offset'] for m in result['matches']], [0, 10])


if __name__ == '__main__':
    unittest.main()
