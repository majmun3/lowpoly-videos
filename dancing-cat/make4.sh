#!/bin/bash
# Fourth video: "this cat has to dance for food". Usage: ./make4.sh song.mp3 kokoro.onnx voices.bin [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
SONG=$(realpath "$1"); ONNX=$(realpath "$2"); VOICES=$(realpath "$3"); BPY=${4:-/opt/bvenv/bin/python}; PY=${5:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames4 out
if [ -z "${FINISH:-}" ]; then
  "$BPY" src/scene4.py out/hungry_cat.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/hungry_cat.blend build/frames4 100 $k-540/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
"$PY" src/post4.py build/frames4 build/final4
ffmpeg -y -loglevel error -i "$SONG" build/song4.wav; "$PY" src/audio4.py build/song4.wav "$ONNX" "$VOICES" build/music4.wav
ffmpeg -y -loglevel error -framerate 30 -i build/final4/%04d.png -i build/music4.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 22M -bufsize 33M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/hungry_cat.mp4
