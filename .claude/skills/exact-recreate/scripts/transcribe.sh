#!/usr/bin/env bash
# transcribe.sh <video-or-audio> <outdir> [name]
# Writes <outdir>/<name>.txt (plain) and <name>.srt (timestamps) with whisper (large-v3-turbo).
# Used for the reference's spoken script AND for matching Dani's takes to her script.
set -euo pipefail
in="${1:?input}"; out="${2:?outdir}"; name="${3:-transcript}"
# Mac: Yanny Studio's whisper.cpp build. VPS: set HOB_WHISPER / HOB_WHISPER_MODEL (setup.sh builds whisper.cpp).
W="${HOB_WHISPER:-$HOME/.yanny-studio/bin/whisper-cli}"
M="${HOB_WHISPER_MODEL:-$HOME/.yanny-studio/models/ggml-large-v3-turbo-q5_0.bin}"
FF="${HOB_FFMPEG:-$HOME/.yanny-studio/bin/ffmpeg}"; [ -x "$FF" ] || FF="$HOME/bin/ffmpeg"; [ -x "$FF" ] || FF="$(command -v ffmpeg)"
[ -x "$W" ] && [ -f "$M" ] || { echo "whisper not found at $W / $M"; exit 1; }
mkdir -p "$out"; tmp=$(mktemp -d)
"$FF" -v error -y -i "$in" -vn -ac 1 -ar 16000 -c:a pcm_s16le "$tmp/a.wav"
"$W" -m "$M" -f "$tmp/a.wav" -l auto -osrt -otxt -of "$out/$name" >/dev/null 2>&1
rm -rf "$tmp"
echo "$out/$name.txt"; cat "$out/$name.txt"
