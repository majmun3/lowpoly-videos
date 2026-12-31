#!/bin/bash
# Sixth video: "everyone gets jacked at midnight, this cat fell asleep". Usage: ./make6.sh song.mp3 kokoro.onnx voices.bin [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
SONG=$(realpath "$1"); ONNX=$(realpath "$2"); VOICES=$(realpath "$3"); BPY=${4:-/opt/bvenv/bin/python}; PY=${5:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames6 out
if [ -z "${FINISH:-}" ]; then
  "$BPY" src/scene6.py out/midnight_cat.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/midnight_cat.blend build/frames6 100 $k-450/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
rm -rf build/final6; "$PY" src/post6.py build/frames6 build/final6
ffmpeg -y -loglevel error -i "$SONG" build/song6.wav; "$PY" src/audio6.py build/song6.wav "$ONNX" "$VOICES" build/music6.wav
ffmpeg -y -loglevel error -framerate 30 -i build/final6/%04d.png -i build/music6.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/midnight_cat.mp4
