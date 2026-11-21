#!/usr/bin/env python3
"""Extract embedded subtitle scripts from MOV*JP.BIN movie containers.

Each script is a run of ``start_frame<TAB>duration<TAB>text<CR><LF>`` entries;
a TAB inside the text separates display lines. Regions are found by scanning
for that entry pattern. Offsets are relative to the start of the MOV file.
"""
import argparse
import json
import re

ENTRY = re.compile(rb'(\d{1,7})\t(\d{1,7})\t([^\r\n\x00-\x08\x0b-\x1f]+)\r\n')
# The last entry of a script may end at a zero terminator instead of CRLF.
FINAL_ENTRY = re.compile(rb'(\d{1,7})\t(\d{1,7})\t([^\r\n\x00-\x1f]{1,200})\x00')
# A script region needs at least this many consecutive entries.
MIN_ENTRIES = 2


def find_scripts(data, base=0):
    scripts = []
    pos = 0
    while True:
        m = ENTRY.search(data, pos)
        if not m:
            break
        entries = []
        start = m.start()
        while m:
            entries.append({
                'offset': base + m.start(),
                'start_frame': int(m.group(1)),
                'duration': int(m.group(2)),
                'text': m.group(3).decode('utf-8'),
            })
            nxt = ENTRY.match(data, m.end())
            if not nxt:
                fin = FINAL_ENTRY.match(data, m.end())
                if fin:
                    entries.append({
                        'offset': base + fin.start(),
                        'start_frame': int(fin.group(1)),
                        'duration': int(fin.group(2)),
                        'text': fin.group(3).decode('utf-8'),
                    })
                    m = fin
                break
            m = nxt
        if len(entries) >= MIN_ENTRIES:
            end = entries[-1]
            scripts.append({
                'offset': base + start,
                'end': base + m.end(),
                'entries': entries,
            })
        pos = m.end()
    return scripts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('iso')
    ap.add_argument('output')
    args = ap.parse_args()
    # MOV regions from reports/file_inventory.json (ISO byte offsets, sizes).
    movs = {
        'MOV00JP.BIN': (602112, 1319010304),
        'MOV01JP.BIN': (1319612416, 1566857216),
        'MOV02JP.BIN': (2886469632, 589672448),
    }
    result = {}
    with open(args.iso, 'rb') as f:
        for name, (base, size) in movs.items():
            scripts = []
            chunk = 64 * 1024 * 1024
            pos = 0
            carry = b''
            while pos < size:
                f.seek(base + pos)
                buf = f.read(min(chunk, size - pos))
                data = carry + buf
                for s in find_scripts(data, base + pos - len(carry)):
                    if not scripts or s['offset'] > scripts[-1]['offset']:
                        scripts.append(s)
                # entries are short; a small carry avoids boundary misses
                carry = data[-256:]
                pos += chunk
            # de-duplicate overlaps from chunk carries
            dedup = []
            for s in scripts:
                if not dedup or s['offset'] >= dedup[-1]['end']:
                    dedup.append(s)
            result[name] = dedup
            total = sum(len(s['entries']) for s in dedup)
            print(f"{name}: {len(dedup)} scripts, {total} entries")
    with open(args.output, 'w', encoding='utf-8') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
