#!/usr/bin/env python3
"""build.py <kit> <spec.json> <TAG>
Generic exact-recreate builder. Reads a JSON spec (see references/spec.md), cuts the clips on the
reference's cut times, draws every text layer measured from the reference, lays the audio, and writes
  <kit>/<TAG>-<slug>/<TAG>-<slug>-clean.mp4   no label (the one that ships)
  <kit>/<TAG>-<slug>/<TAG>-<slug>.mp4         'TAG' label top-right (for review)
  <kit>/<TAG>-<slug>/drive/<TAG> - <title>.mp4  under 10 MB for the Drive upload
  <kit>/<TAG>-<slug>/compare.jpg              reference (top) vs ours (bottom) at each shot's middle
Bespoke effects (wipes, animated cards) stay in a per-reel script; this covers cuts + static text + stickers + audio."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
FF = next(p for p in [os.path.expanduser('~/bin/ffmpeg'), os.path.expanduser('~/.yanny-studio/bin/ffmpeg'), 'ffmpeg'] if p == 'ffmpeg' or os.path.exists(p))
HEL = '/System/Library/Fonts/Helvetica.ttc'
HDR = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
       'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.12')
kit, specp, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
kit = os.path.expanduser(kit); S = json.load(open(specp))
P = lambda p: os.path.expanduser(p) if p.startswith('~') or os.path.isabs(p) else os.path.join(kit, p)
W, H = S.get('size', [1080, 1920]); FPS = S.get('fps', 30)
slug = S['slug']; OUT = f'{kit}/{TAG}-{slug}'; os.makedirs(f'{OUT}/layers', exist_ok=True); os.makedirs(f'{OUT}/drive', exist_ok=True)
cuts = S['cuts']; total = cuts[-1]; shots = S['shots']
assert len(shots) == len(cuts) - 1, f'{len(shots)} shots for {len(cuts)-1} cut segments'

def is_hdr(path):
    r = subprocess.run([FF, '-hide_banner', '-i', path], capture_output=True, text=True).stderr
    return bool(re.search(r'arib-std-b67|smpte2084|bt2020', r))

def text_layer(L, i):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(P(L['font']), L['size']); col = tuple(L.get('color', [255, 255, 255])) + (255,)
    cap = -f.getbbox('H', anchor='ls')[1]            # cap height: y in the spec is the measured CAP TOP of line 1
    pitch = L.get('pitch', round(L['size'] * 1.25)); tr = L.get('tracking', 0); st = L.get('stroke', 0)
    lines = L['lines']; y0 = L['y']
    if L.get('valign') == 'center':                   # y = the block's middle instead of line 1's cap top
        y0 = L['y'] - ((len(lines) - 1) * pitch + cap) / 2
    for j, ln in enumerate(lines):
        base = y0 + cap + j * pitch
        widths = [d.textlength(c, font=f) for c in ln]; lw = sum(widths) + tr * max(0, len(ln) - 1)
        x = L.get('x', W / 2); align = L.get('align', 'center')
        x = x - lw / 2 if align == 'center' else (x - lw if align == 'right' else x)
        if L.get('box'):                              # rgb box behind each line, padding px
            bc, pad = L['box']['color'], L['box'].get('pad', 14)
            d.rounded_rectangle([x - pad, base - cap - pad, x + lw + pad, base + f.getbbox('g', anchor='ls')[3] + pad],
                                radius=L['box'].get('radius', 8), fill=tuple(bc) + (255,))
        if tr == 0:
            d.text((x, base), ln, font=f, fill=col, anchor='ls', stroke_width=st, stroke_fill=col)
        else:
            for c, w in zip(ln, widths):
                d.text((x, base), c, font=f, fill=col, anchor='ls', stroke_width=st, stroke_fill=col); x += w + tr
    p = f'{OUT}/layers/t{i:02d}.png'; im.save(p); return p

layers = []   # (png, from, to, x, y)
for i, L in enumerate(S.get('text', [])):
    layers.append((text_layer(L, i), L.get('from', 0), L.get('to', total), 0, 0))
for im in S.get('images', []):
    layers.append((P(im['file']), im.get('from', 0), im.get('to', total), im.get('x', 0), im.get('y', 0)))

ins, fl = [], []
for i, sh in enumerate(shots):
    dur = cuts[i + 1] - cuts[i]; src = P(sh['clip'])
    ins += ['-ss', str(sh.get('at', 0)), '-t', f'{dur + 0.15:.3f}', '-i', src]
    g = HDR + ',' if sh.get('hdr', is_hdr(src)) else ''
    mirror = 'hflip,' if sh.get('flip') else ''
    zoom = sh.get('zoom', 1.0)
    sc = f'scale={int(W*zoom)}:{int(H*zoom)}:force_original_aspect_ratio=increase,crop={W}:{H}' if zoom != 1 else \
         f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
    fl.append(f'[{i}:v]{g}{mirror}{sc},fps={FPS},setsar=1,format=yuv420p,trim=duration={dur:.4f},setpts=PTS-STARTPTS[s{i}]')
n = len(shots)
fl.append(''.join(f'[s{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[v0]')
last = 'v0'
for k, (png, a, b, x, y) in enumerate(layers):
    ins += ['-loop', '1', '-t', f'{total:.3f}', '-i', png]
    fl.append(f'[{last}][{n + k}:v]overlay={x}:{y}:enable=\'between(t,{a},{b})\'[v{k+1}]'); last = f'v{k+1}'
fl.append(f'[{last}]format=yuv420p[v]')
A = S['audio']; ai = n + len(layers)
ins += ['-ss', str(A.get('start', 0)), '-i', P(A['file'])]
fade = A.get('fade_out', 0.4)
fl.append(f'[{ai}:a]atrim=duration={total},afade=t=out:st={max(0, total - fade)}:d={fade}' + (',loudnorm=I=-14' if A.get('normalize') else '') + '[a]')
clean = f'{OUT}/{TAG}-{slug}-clean.mp4'
subprocess.run([FF, '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '[a]', '-t', f'{total:.3f}',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
                '-movflags', '+faststart', clean], check=True)
subprocess.run([FF, '-v', 'error', '-y', '-i', clean, '-vf',
                f"drawtext=fontfile={HEL}:text={TAG}:fontsize=44:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=12:x=w-tw-40:y=60",
                '-c:v', 'libx264', '-crf', '18', '-c:a', 'copy', '-movflags', '+faststart', f'{OUT}/{TAG}-{slug}.mp4'], check=True)
# Drive copy: bitrate sized to land near 9 MB (the Chrome upload path chokes above 10 MB)
vb = max(1.5, min(10, (9 * 8) / total - 0.2))
title = S.get('title', slug)
subprocess.run([FF, '-v', 'error', '-y', '-i', clean, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{vb:.1f}M', '-maxrate', f'{vb*1.25:.1f}M',
                '-bufsize', f'{vb*2:.1f}M', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', f'{OUT}/drive/{TAG} - {title}.mp4'], check=True)
# compare sheet: reference row over ours, one frame per shot middle
ref = S.get('ref'); mids = [(cuts[i] + cuts[i + 1]) / 2 for i in range(n)]
rows = [('ref', P(ref))] if ref and os.path.exists(P(ref)) else []
rows.append(('ours', clean)); tw, th = 160, 284
sheet = Image.new('RGB', (tw * n, th * len(rows)), 'black')
for r, (_, v) in enumerate(rows):
    for i, m in enumerate(mids):
        fp = f'{OUT}/layers/_f.png'
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{m:.3f}', '-i', v, '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-strict', 'unofficial', fp], check=True)
        sheet.paste(Image.open(fp), (i * tw, r * th))
sheet.save(f'{OUT}/compare.jpg', quality=85)
print(f'{TAG}: {total:.2f}s, {n} shots, {len(layers)} layers -> {OUT}')
for f_ in sorted(os.listdir(f'{OUT}/drive')): print('  drive copy:', f_, round(os.path.getsize(f'{OUT}/drive/{f_}') / 1e6, 1), 'MB')
