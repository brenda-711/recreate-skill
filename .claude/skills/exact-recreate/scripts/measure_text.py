#!/usr/bin/env python3
"""measure_text.py <frame.jpg|png> <r,g,b> [tol=40] [scale=auto]
Finds the reference's text by its color and prints, per line: cap top, bottom, left, right, width, center x,
all in 1080x1920 coordinates (auto-scales a 720p frame by 1.5), plus the line pitch and the average color of the ink.
Pick the text color with --pick x,y first if unsure: measure_text.py frame.jpg --pick 540,960"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); w, h = im.size
if sys.argv[2] == '--pick':
    x, y = map(int, sys.argv[3].split(',')); print('color at', x, y, '=', im.getpixel((x, y))); sys.exit()
tc = tuple(map(int, sys.argv[2].split(','))); tol = int(sys.argv[3]) if len(sys.argv) > 3 else 40
sc = float(sys.argv[4]) if len(sys.argv) > 4 else 1080 / w
px = im.load()
hit = lambda c: all(abs(c[k] - tc[k]) <= tol for k in range(3))
rows = [sum(1 for x in range(w) if hit(px[x, y])) for y in range(h)]
lines, y = [], 0
while y < h:
    if rows[y] > 2:
        y0 = y
        while y < h and rows[y] > 0: y += 1
        if y - y0 >= 4: lines.append((y0, y - 1))
    y += 1
prev = None
for i, (a, b) in enumerate(lines):
    xs = [x for yy in range(a, b + 1) for x in range(w) if hit(px[x, yy])]
    cols = [px[x, yy] for yy in range(a, b + 1) for x in range(w) if hit(px[x, yy])]
    avg = tuple(round(sum(c[k] for c in cols) / len(cols)) for k in range(3))
    L, R = min(xs), max(xs)
    print(f'line {i+1}: top {a*sc:.0f} bottom {b*sc:.0f} left {L*sc:.0f} right {R*sc:.0f} width {(R-L)*sc:.0f} '
          f'center_x {(L+R)/2*sc:.0f} ink_rgb {avg}' + (f' pitch {(a-prev)*sc:.1f}' if prev is not None else ''))
    prev = a
if not lines: print('no text found: try --pick to read the color, or raise tol')
