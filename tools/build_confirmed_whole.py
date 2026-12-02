#!/usr/bin/env python3
"""Build the confirmed ISO with the whole-message translation documents."""
import argparse
from pathlib import Path

import build_confirmed
import prepare_confirmed_images

ROOT = Path(__file__).resolve().parent.parent

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('iso', type=Path, help='original Japanese ISO')
    p.add_argument('outdir', type=Path, help='new output directory')
    p.add_argument('--lha', type=Path, default=ROOT / 'build/lha-repro/lha-8192')
    p.add_argument('--tracer', type=Path, default=ROOT / 'build/lha-repro/lha-tracer')
    args = p.parse_args()
    args.user_images = prepare_confirmed_images.INPUTS
    args.user_image_manifest = args.user_images / 'manifest.json'
    prepare_confirmed_images.load(args.user_images)
    build_confirmed.build(args, whole=True)
