#!/usr/bin/env bash
# ref_sheet.sh <video.mp4> <outdir> [scene_threshold=0.25]
# Writes: sheet.jpg (4fps contact sheet), cuts.txt (scene-change pts_time), info.txt
# (duration/fps/size), audio.m4a (extracted track), frames/ (one jpg per detected cut + first/last).
set -euo pipefail
in="${1:?video}"; out="${2:?outdir}"; thr="${3:-0.25}"
mkdir -p "$out/frames"
# no ffprobe on Brenda's Mac (only ~/bin/ffmpeg): parse the ffmpeg banner instead. On the VPS ffmpeg is on PATH.
export PATH="$HOME/bin:$HOME/.yanny-studio/bin:$PATH"
ffmpeg -i "$in" 2>&1 | grep -E 'Duration|Stream #0:' > "$out/info.txt" || true
dur=$(grep -o 'Duration: [0-9:.]*' "$out/info.txt" | cut -d' ' -f2 | awk -F: '{print ($1*3600)+($2*60)+$3}')
echo "duration_s=$dur" >> "$out/info.txt"
ffmpeg -v error -y -i "$in" -vf "fps=4,scale=270:-1,tile=10x2" -frames:v 1 "$out/sheet.jpg"
ffmpeg -i "$in" -vf "select='gt(scene,$thr)',showinfo" -vsync vfr -f null - 2>&1 \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$out/cuts.txt" || true
if grep -q 'Audio:' "$out/info.txt"; then
  ffmpeg -v error -y -i "$in" -vn -c:a copy "$out/audio.m4a" 2>/dev/null || \
    ffmpeg -v error -y -i "$in" -vn -c:a aac "$out/audio.m4a"
else
  echo "no audio stream in $in (silent source, or audio was pulled as a separate file)"
fi
ffmpeg -v error -y -ss 0 -i "$in" -frames:v 1 "$out/frames/000_first.jpg"
i=1
while read -r t; do
  [ -z "$t" ] && continue
  t=$(printf '%.3f' "$t")   # ffmpeg rejects ".433333" (no leading zero)
  ffmpeg -v error -y -ss "$t" -i "$in" -frames:v 1 "$(printf '%s/frames/%03d_%s.jpg' "$out" "$i" "$t")"
  i=$((i+1))
done < "$out/cuts.txt"
ffmpeg -v error -y -sseof -0.1 -i "$in" -frames:v 1 "$out/frames/999_last.jpg"
echo "duration=$dur cuts=$(wc -l < "$out/cuts.txt" | tr -d ' ')"
cat "$out/cuts.txt" | tr '\n' ' '; echo
echo "sheet: $out/sheet.jpg  frames: $out/frames/  audio: $out/audio.m4a"
