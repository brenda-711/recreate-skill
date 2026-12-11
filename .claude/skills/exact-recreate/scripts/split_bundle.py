#!/usr/bin/env python3
"""split_bundle.py <bundle.bin> <outdir>
Splits the one-file bundle the in-page Instagram fetch downloads (see references/pull-instagram.md):
line 1 = JSON list of {"code","size"}, then the mp4s back to back. Writes <outdir>/<code>/reel.mp4."""
import json, os, sys
raw = open(sys.argv[1], 'rb').read(); nl = raw.index(b'\n'); head = json.loads(raw[:nl]); pos = nl + 1
for it in head:
    d = os.path.join(sys.argv[2], it['code']); os.makedirs(d, exist_ok=True)
    open(f'{d}/reel.mp4', 'wb').write(raw[pos:pos + it['size']]); pos += it['size']
    print(it['code'], it['size'], 'bytes ->', f'{d}/reel.mp4')
assert pos == len(raw), f'bundle size mismatch: {pos} vs {len(raw)}'
