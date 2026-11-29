#!/usr/bin/env python3
"""Export editable image regions and original references from a completed build.

Images are grayscale index previews, not true game-color renders. Manifest
records exact pixels and source hashes; no game resource is modified.
"""
import hashlib
import json
import re
import struct
from pathlib import Path
from PIL import Image
import wzim

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'build/full-repro-v43'
OUT = ROOT / '图片汉化编辑包'
OFFSET = 0x160


def read(name):
    return json.loads((ROOT / 'translation' / name).read_text(encoding='utf-8'))


def blob(slot, image, translated):
    path = BUILD / (f'{slot}-translated.bin' if translated else f'{slot}.bin')
    data = path.read_bytes()
    items = [b for o, i, b in wzim.blobs(data) if o == image and i == 0]
    if len(items) != 1:
        raise ValueError(f'unexpected texture slot={slot} image={image}')
    return items[0]


def decode(b, width, height, bits):
    count = width * height
    size = count * bits // 8
    if len(b) < OFFSET + size:
        raise ValueError('incomplete texture plane')
    raw = b[OFFSET:OFFSET + size]
    pixels = raw if bits == 8 else bytes(v * 17 for x in raw for v in (x & 15, x >> 4))
    return Image.frombytes('L', (width, height), pixels)


def safe(s):
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]', '／', s).strip(' .') or '无文字'


def main():
    OUT.mkdir(exist_ok=False)
    edit = OUT / '待修改'; orig = OUT / '原日文参考'
    edit.mkdir(); orig.mkdir()
    entries = []
    def export(ident, jp, cn, slot, image, size, bits, box, duplicate=None):
        filename = f'{safe(ident)}_{safe(jp)}_{safe(cn)}.png'
        if len(filename.encode('utf-8')) > 240:
            raise ValueError('filename too long: ' + filename)
        xy = (box[0], box[1], box[2] + 1, box[3] + 1)
        a = blob(slot, image, False); b = blob(slot, image, True)
        for directory, data in ((orig, a), (edit, b)):
            img = decode(data, *size, bits).crop(xy)
            img.save(directory / filename)
        entries.append({'id': ident, 'filename': filename, 'source': jp, 'translation': cn,
                        'slot': slot, 'image': image, 'plane_size': list(size), 'bits': bits,
                        'box_inclusive': box, 'repeat_x': duplicate,
                        'original_blob_sha256': hashlib.sha256(a).hexdigest(),
                        'translated_blob_sha256': hashlib.sha256(b).hexdigest(),
                        'png_size': [xy[2]-xy[0], xy[3]-xy[1]]})

    banners = read('banners.json')
    for key, v in banners.items():
        export('地名'+key, v['source'], v['translation'], int(key), 0, (512,128), 4,
               [0,0,255,32], 256)

    names = read('picture_book_dungeons.json')
    manual = {'恐怖大水道': 'おそろしの大水道'}
    for image, rows in names.items():
        for row, cn in enumerate(rows):
            sources = sorted({v['source'] for v in banners.values() if v['translation'] == cn})
            jp = sources[0] if sources else manual.get(cn)
            if not jp: raise ValueError('missing dungeon original: '+cn)
            export(f'图鉴5-{image}-{row+1}', jp, cn, 5, int(image), (512,128), 4,
                   [0,row*21,255,row*21+20], 256)
    for i, v in enumerate(read('picture_book_labels.json'), 1):
        image = v.get('image',4)
        export(f'图鉴5-{image}-标签{i}',v['source'],v['translation'],5,image,
               (512,128) if image==4 else (128,64),4,v['box'],256 if image==4 else None)
    for i, v in enumerate(read('help_image_labels.json'), 1):
        image=v['image']; size=(256,256) if image==2 else (128,128)
        export(f'帮助2-{image}-{i}',v['source'],v['translation'],2,image,size,4,v['box'])
    for i,v in enumerate(read('hud_image_labels.json'),1):
        export(f'界面4-{i}',v['source'],v['translation'],4,0,(256,256),8,v['box'])
    for v in read('status_icon_labels.json'):
        export(f'状态4732-{v["image"]}',v['source'],v['translation'],4732,v['image'],(32,32),4,[0,0,31,31])

    # A title texture can contain several words in one editable artwork region.
    titles=read('title_image_labels.json')
    originals={('9','0',0):'ドラゴンクエスト 少年ヤンガスと不思議のダンジョン',
               ('9','0',1):'PUSH START BUTTON',('153','0',0):'ドラゴンクエスト 少年ヤンガス',
               ('153','1',0):'PUSH START BUTTON',
               ('153','2',0):'不思議のダンジョン・不思議の盗賊王・もっと不思議の冒険記',
               ('153','4',0):'少年ヤンガス',('153','4',1):'ドラゴンクエスト'}
    for slot, images in titles.items():
        for image,spec in images.items():
            raw=blob(int(slot),int(image),False);width,height=struct.unpack_from('<II',raw,0x120)
            for j,rect in enumerate(spec['clear']):
                subset=[v['translation'] for v in spec['text'] if rect[0]<=v['box'][0] and rect[1]<=v['box'][1] and rect[2]>=v['box'][2] and rect[3]>=v['box'][3]]
                if not subset: raise ValueError('missing title region text')
                jp=originals[(slot,image,j)]
                export(f'标题{slot}-{image}-{j+1}',jp,'・'.join(subset),int(slot),int(image),
                       (width,height),spec.get('bits',8),rect)
    (OUT/'manifest.json').write_text(json.dumps({'source_build':'full-repro-v43','entries':entries},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'exported {len(entries)} paired regions to {OUT}')


if __name__=='__main__': main()
