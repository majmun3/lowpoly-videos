#!/bin/bash
# Third video: hip-led groove. Usage: ./make3.sh reference_clip.mp4 [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
REF=$(realpath "$1"); BPY=${2:-/opt/bvenv/bin/python}; PY=${3:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames3 out
if [ -z "${FINISH:-}" ]; then
  "$BPY" src/scene3.py out/groove_cat.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/groove_cat.blend build/frames3 100 $k-823/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
"$PY" src/post3.py build/frames3 build/final3
ffmpeg -y -loglevel error -i "$REF" -vn build/ref3.wav; "$PY" src/audio3.py build/ref3.wav build/music3.wav
ffmpeg -y -loglevel error -framerate 30 -i build/final3/%04d.png -i build/music3.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 20M -bufsize 30M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/groove_cat.mp4
