---
name: exact-recreate
description: "Recreate Instagram/TikTok reels EXACTLY (same cut timing on the same beats, same sound, same structure and length, same font/size/case/color/position, same words) on clips from a Google Drive folder, one version per reference labeled V1, V2..., then save each approved final to a dated folder in Drive. Use when Brenda sends reel links plus a Drive clips folder and says recreate these, keep exact, same tempo/audio/font/copy, or 'do it like the 12-10 UGC ones' (Daniella / Her Own Boss UGC reels). Not for First Chair-inspired remakes (fc-recreate) or Rehan-rule Dani versions (dani-recreate)."
---

# exact-recreate

Made 2026-12-10 from the four UGC reels Brenda loved (V1f, V2, V3c, V4b in
`~/fc-social-posts/2026-12-10-91-fourref-drive-recreate/`; its scripts v1.py to v4.py are worked examples).
Personal / Her Own Boss work, not First Chair: no FC fonts, catalog or folders.

## Inputs
- Reference links (IG reel, TikTok) or files.
- A Drive folder of raw clips (default for Daniella: "RAW CLIPS ALL" `12wnuDLR4vQxrc1xVvgh7Quk84UzsnSIs`).
- Where approved finals go (default: "EDITED (ready to post)" `1TeB2MVwKbvJdSAt34ZuQX9jCemT7Npr6`,
  inside a folder named for the day, e.g. "Thursday 12/10 Content". Create it if missing).

## KEEP EXACT (the brief)
| | Rule | How |
|---|---|---|
| Tempo | same cut times, on the same beats | `ref_sheet.sh` cuts.txt, checked against `beats.py`; copy the numbers |
| Audio | same sound | the reel's own audio. If it can't be used (it is the creator's own voice, or Brenda says no), give **3 trending alternatives** with **dani-trending-audios** and cut on that song's beat grid |
| Format | same structure and length | same number of shots, same hook / middle / ending, same total seconds |
| Font | same typeface, size, case, color, position, **no added shadow** | identify the face, put the ttf in `fonts/`, measure with `measure_text.py` |
| Copy | same words | verbatim, including line breaks and blank rows |

Two things never carry over:
- **Another creator's voice or identity.** A talking voiceover ("my name is Sophie") is not ours: offer text-only +
  trending song (what V4 became) or a new voiceover by our creator. Swap names (Jasmine -> Daniella on the V1 email card).
- **Their personal numbers** stay only as placeholders; always tell Brenda which $ figures are the source creator's.

## Steps
1. `scripts/new_kit.sh <slug>` makes the kit folder. Keep notes in its `EXTRACTION.md` table as you go.
2. **Pull the references** into `ref/<code>/reel.mp4` (`references/pull-instagram.md`). Then
   `scripts/ref_sheet.sh ref/<code>/reel.mp4 ref/<code>/` (sheet, cuts, frames, audio) and, if anyone talks,
   `scripts/transcribe.sh ref/<code>/reel.mp4 ref/<code>/`.
3. **Pull the clips** from Drive into `clips/src/` (`references/drive.md`). Contact-sheet every clip
   (`ffmpeg -vf fps=1,scale=180:-1,tile=8x4`) and note what is on screen each second; wrong offsets were the
   most common fix (a "laptop" moment that was really a selfie).
4. **Extract**, per reference, into EXTRACTION.md: cut list, beat check, every text layer (font, size, color,
   cap top, pitch, tracking, center x, on/off times), stickers and cards, audio source. Measure on frames:
   `scripts/measure_text.py frame.png --pick x,y` for the color, then `scripts/measure_text.py frame.png r,g,b [tol]`.
   Size the font by matching the measured line width (binary-search the px size against `getbbox`).
5. **Build.** Write `specs/vN.json` (format in `references/spec.md`, example `references/example-spec.json`) and run
   `python3 scripts/build.py <kit> specs/vN.json V1`. It handles shots, HDR iPhone clips (auto tonemap), static text,
   sticker PNGs, audio, the V label, the under-10 MB Drive copy and `compare.jpg` (reference row over ours).
   Anything animated (word wipes, typing, sliding cards) goes in a per-reel script copied from the 12-10 kit's
   v1.py (wipe) or v4.py (beat-grid caption cards); keep the same output names.
6. **Check before sending:** look at compare.jpg; re-measure one frame of ours with measure_text.py, it should land
   within ~3 px of the reference. Text hard to read over bright footage: say so and offer a fix, don't silently change it.
7. **Send** `<TAG>-<slug>.mp4` (labeled) + compare.jpg with SendUserFile. Over 30 MB won't reach her phone, so send a
   `-b:v 9M` review copy. One reel at a time; each round of notes is V1b, V1c... (never overwrite).
8. **On approval** ("save it"): upload `drive/<TAG> - <title>.mp4` (clean, no label) to the dated folder
   (`references/drive.md`), confirm it is listed with its size, then start the next reference.
9. Log trending songs in `~/her-own-boss-studio/audio/used.json`; tell Brenda to add the song natively in the IG
   composer (our file only has a 30 s preview, for review).

## Brenda's notes on the 12-10 set (her taste)
- Titles: bigger, readable (no script/cursive), lines separated, no background box; pink (255,126,182) won on V1.
- Montage over one long take ("use different clips").
- Her reaction / face first; copy centered when it sits over people.
