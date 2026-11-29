#!/usr/bin/env python3
"""Adapt edited PNGs to the original game palette before building."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont
import build_user191_original_palette as codec
import prepare_confirmed_images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_archive', type=Path, help='IMAGE.BIN extracted from the original Japanese ISO')
    parser.add_argument('--inputs', type=Path, default=prepare_confirmed_images.INPUTS)
    parser.add_argument('--report-dir', type=Path, default=prepare_confirmed_images.ROOT / 'build/texture-adaptation-report')
    args = parser.parse_args()
    root = args.inputs.resolve()
    if codec.sha(args.source_archive) != codec.ORIG_HASH:
        raise ValueError('unexpected original IMAGE.BIN')
    manifest_path = root / 'manifest.json'
    data = json.loads(manifest_path.read_text(encoding='utf-8'))
    entries = data['entries']
    if len({e['id'] for e in entries}) != len(entries) or len({e['filename'] for e in entries}) != len(entries):
        raise ValueError('duplicate image ID or filename')
    originals = codec.read_slots(args.source_archive, sorted({e['slot'] for e in entries}))
    locations = {slot: codec.locations(raw) for slot, raw in originals.items()}
    updates = []
    report = []
    comparisons = []
    for e in entries:
        ident = e['id']; path = (root / e['asset']).resolve()
        if not path.is_relative_to(root / 'images') or not path.is_file():
            raise ValueError(f'invalid source PNG: {ident}')
        raw = originals[e['slot']]; a,b = locations[e['slot']][(e['outer'],e['inner'])]
        blob = raw[a:b]; meta = codec.decode_blob(blob)
        x0,y0,x1,y1 = e['box_inclusive']
        if not (0<=x0<=x1<meta['width'] and 0<=y0<=y1<meta['height']):
            raise ValueError(f'box outside texture: {ident}')
        with Image.open(path) as im:
            im.load(); png=np.asarray(im.convert('RGBA')).copy()
        if png.shape != (y1-y0+1,x1-x0+1,4):
            raise ValueError(f'invalid PNG dimensions: {ident}')
        chosen,target,error,_,_=codec.quantize(png,meta['palette'],meta['index'][y0:y1+1,x0:x1+1])
        report.append({'id':ident,'visible_changed_pixels':int((error > 1.0).sum()), 'mean_composite_error':round(float(error.mean()),4), 'max_composite_error':round(float(error.max()),4)})
        comparisons.append((ident,png,target))
        payload=chosen.astype(np.uint8).tobytes()
        asset=f'indices/{ident}.bin'
        if (root/asset).resolve().parent != root/'indices':
            raise ValueError(f'invalid ID: {ident}')
        update={'index_asset':asset,'index_sha256':hashlib.sha256(payload).hexdigest(),
                'source_png_sha256':codec.sha(path),'original_texture_sha256':hashlib.sha256(blob).hexdigest(),
                'palette_sha256':hashlib.sha256(blob[meta['clut_offset']:meta['clut_offset']+meta['clut_size']]).hexdigest(),
                'bits':meta['bits']}
        updates.append((e,update,payload))
    (root/'indices').mkdir(exist_ok=True)
    for entry,update,payload in updates:
        (root/update['index_asset']).write_bytes(payload)
        entry.update(update)
    manifest_path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    args.report_dir.mkdir(parents=True,exist_ok=True)
    font=ImageFont.truetype(str(codec.FONT),16)
    for ident,png,target in comparisons:
        codec.comparison(png,target,ident,args.report_dir / (ident + '.png'),font)
    (args.report_dir / 'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'adapted {len(updates)} images to their original palettes; report: {args.report_dir}')


if __name__ == '__main__':
    main()
