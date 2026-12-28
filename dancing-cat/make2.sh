#!/bin/bash
# Second video: the cat alone, no text. Usage: ./make2.sh song.wav [blender_python] [python]   (FINISH=1 skips the 3D render)
set -euo pipefail
SONG=$(realpath "$1"); BPY=${2:-/opt/bvenv/bin/python}; PY=${3:-/opt/ttsvenv/bin/python}; cd "$(dirname "$0")"; mkdir -p build/frames2 out
if [ -z "${FINISH:-}" ]; then
  "$BPY" src/scene2.py out/true_dance_cat.blend
  pids=(); for k in 1 2 3 4; do "$BPY" src/render.py out/true_dance_cat.blend build/frames2 100 $k-396/4 & pids+=($!); done; for p in "${pids[@]}"; do wait "$p"; done
fi
"$PY" src/post2.py build/frames2 build/final2
# song: beat 0 is 0.028 s in; 22 beats = 13.2 s = 396 frames; +7 dB because the file is quiet (peak stays below -2 dB)
ffmpeg -y -loglevel error -framerate 30 -i build/final2/%04d.png -ss 0.028 -t 13.2 -i "$SONG" -map 0:v -map 1:a -af "volume=7dB,afade=t=in:d=0.004,afade=t=out:st=13.195:d=0.005" \
  -c:v libx264 -preset medium -crf 20 -maxrate 24M -bufsize 36M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/true_dance_cat.mp4
