#!/bin/bash
# Rebuild "In this world, there's a cat that can't stop dancing" from scratch.
# Usage: ./make.sh song.wav kokoro-v1.0.onnx voices-v1.0.bin [blender_python] [python]
#   blender_python: venv with `bpy`;  python: venv with kokoro-onnx soundfile scipy numpy pillow opencv-python-headless
set -euo pipefail
SONG=$(realpath "$1"); ONNX=$(realpath "$2"); VOICES=$(realpath "$3"); BPY=${4:-/opt/bvenv/bin/python}; PY=${5:-/opt/ttsvenv/bin/python}
cd "$(dirname "$0")"; mkdir -p build/frames build/crowd out/audio
"$PY" src/textures.py
"$BPY" src/scene.py out/dancing_cat.blend
for pass in main:frames crowd:crowd; do
  pids=(); for k in 1 2 3 4; do PASS=${pass%:*} "$BPY" src/render.py out/dancing_cat.blend build/${pass#*:} 100 $k-427/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
done
"$PY" src/post.py build/frames build/crowd build/final
"$PY" src/audio.py "$SONG" "$ONNX" "$VOICES" out/audio
ffmpeg -y -loglevel error -framerate 30 -i build/final/%04d.png -i out/audio/mix.wav -c:v libx264 -preset medium -crf 20 -maxrate 24M -bufsize 36M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/cat_that_cant_stop_dancing.mp4
