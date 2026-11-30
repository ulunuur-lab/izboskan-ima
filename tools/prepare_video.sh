#!/usr/bin/env bash
# Make the hero video small and web-friendly (no sound, loops smoothly, loads fast).
#   bash tools/prepare_video.sh path/to/original.mov
# Writes assets/video/hero.mp4 (+ hero.webm) and a still frame assets/video/hero.jpg.
# Then set in content/site.yaml:
#   hero_video: "assets/video/hero.mp4"
#   hero_video_webm: "assets/video/hero.webm"
#   hero_image: "assets/video/hero.jpg"     # shown while the video loads
set -euo pipefail
IN="${1:?usage: prepare_video.sh <video file>}"
OUT="$(dirname "$0")/../assets/video"
mkdir -p "$OUT"
SCALE="scale='min(1600,iw)':-2:flags=lanczos,fps=30"
ffmpeg -loglevel error -y -i "$IN" -an -vf "$SCALE" -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart "$OUT/hero.mp4"
ffmpeg -loglevel error -y -i "$IN" -an -vf "$SCALE" -c:v libvpx-vp9 -crf 36 -b:v 0 -row-mt 1 "$OUT/hero.webm"
ffmpeg -loglevel error -y -i "$OUT/hero.mp4" -vf "select=eq(n\,0)" -frames:v 1 -q:v 4 "$OUT/hero.jpg"
ls -lh "$OUT"
