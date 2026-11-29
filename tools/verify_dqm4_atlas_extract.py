#!/usr/bin/env python3
"""Verify DQM4 names extracted from the user-provided MHTML snapshot."""
import html
import json
import re
from email import policy
from email.parser import BytesParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / '怪物 - 勇者斗恶龙怪物仙境4 枯木国的碧安卡与芙萝拉 Wiki.mhtml'


def main():
    message = BytesParser(policy=policy.default).parsebytes(SNAPSHOT.read_bytes())
    page = next(part for part in message.walk() if part.get_content_type() == 'text/html')
    source = page.get_payload(decode=True).decode('utf-8')
    rows = []
    for block in re.findall(r'<a\b[^>]*class="card\b[^>]*>.*?</a>', source, re.S):
        japanese = re.search(r'<span class="ja"[^>]*>(.*?)</span>', block, re.S)
        chinese = re.search(r'<span class="cname"[^>]*>(.*?)</span>', block, re.S)
        link = re.search(r'href="([^"]+)"', block)
        meta = re.search(r'<span class="meta"[^>]*>(.*?)</span>', block, re.S)
        if not (japanese and chinese and link):
            continue
        clean = lambda text: html.unescape(re.sub('<[^>]+>', '', text)).strip()
        ja = clean(japanese.group(1))
        zh = clean(chinese.group(1))
        rows.append({'ja': ja, 'zh': zh, 'url': html.unescape(link.group(1)),
                     'meta': clean(meta.group(1)) if meta else '',
                     'has_chinese': bool(re.search(r'[\u3400-\u9fff]', zh))})
    recorded = json.loads((ROOT / 'reports/DQM4怪物日中图鉴.json').read_text(encoding='utf-8'))['entries']
    if rows != recorded:
        raise ValueError('saved DQM4 extraction differs from MHTML snapshot')
    print(f'Verified {len(rows)} DQM4 entries against the MHTML snapshot')


if __name__ == '__main__':
    main()
