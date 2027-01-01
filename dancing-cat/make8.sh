#!/bin/bash
# Eighth video: "Dad said cats don't dance. He danced anyway." Usage: ./make8.sh song.mp3 [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
SONG=$(realpath "$1"); BPY=${2:-/opt/bvenv/bin/python}; PY=${3:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames8 textures/story out
if [ -z "${FINISH:-}" ]; then
  "$PY" src/drawings.py textures/story; "$BPY" src/scene8.py out/dad_story.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/dad_story.blend build/frames8 100 $k-810/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
rm -rf build/final8; "$PY" src/post8.py build/frames8 build/final8
ffmpeg -y -loglevel error -i "$SONG" build/song8.wav; "$PY" src/audio8.py build/song8.wav voice/dad.wav build/music8.wav
ffmpeg -y -loglevel error -framerate 30 -i build/final8/%04d.png -i build/music8.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/dad_story.mp4
