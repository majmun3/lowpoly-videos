#!/bin/bash
# Fifth video: skinny 2026 -> jacked 2027. Usage: ./make5.sh song.mp3 [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
SONG=$(realpath "$1"); BPY=${2:-/opt/bvenv/bin/python}; PY=${3:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames5 out
if [ -z "${FINISH:-}" ]; then
  "$BPY" src/scene5.py out/glow_up_cat.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/glow_up_cat.blend build/frames5 100 $k-418/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
"$PY" src/post5.py build/frames5 build/final5
ffmpeg -y -loglevel error -i "$SONG" build/song5.wav; "$PY" src/audio5.py build/song5.wav build/music5.wav
ffmpeg -y -loglevel error -framerate 30 -i build/final5/%04d.png -i build/music5.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -maxrate 18M -bufsize 27M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/glow_up_cat.mp4
