#!/bin/bash
# Seventh video: "every time you scroll, a cat disappears". Usage: ./make7.sh song.mp3 [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
SONG=$(realpath "$1"); BPY=${2:-/opt/bvenv/bin/python}; PY=${3:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames7 out
if [ -z "${FINISH:-}" ]; then
  "$BPY" src/scene7.py out/last_cat.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/last_cat.blend build/frames7 100 $k-450/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
rm -rf build/final7; "$PY" src/post7.py build/frames7 build/final7
ffmpeg -y -loglevel error -i "$SONG" build/song7.wav; "$PY" src/audio7.py build/song7.wav voice/last_cat.wav build/music7.wav
ffmpeg -y -loglevel error -framerate 30 -i build/final7/%04d.png -i build/music7.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/last_cat.mp4
