import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import audit_embedded_kana


class EmbeddedKanaTests(unittest.TestCase):
    def test_reports_gap_kana_without_scanning_candidate_spans(self):
        # A valid UTF-16 candidate contains bytes e3 81 8c as part of its
        # payload, but only the separate UTF-8 gap represents an inventory hit.
        raw = b'\xff\xff\x02\xe3\x81\x8c\x00' + 'が'.encode('utf-8') + b'\x0a'
        head = bytearray(28)
        struct.pack_into('<III', head, 0, 1, 1, len(raw))
        struct.pack_into('<III', head, 12, 0x83, 1, 24)
        struct.pack_into('<I', head, 24, 28)
        result = audit_embedded_kana.inventory(bytes(head) + raw)
        self.assertEqual([(x['record_offset'], x['candidate']) for x in result['matches']], [(7, 'が')])


if __name__ == '__main__':
    unittest.main()
