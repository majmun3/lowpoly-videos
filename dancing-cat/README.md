# "In this world, there's a cat that can't stop dancing."

14.2 s vertical (1080x1920, 30 fps) seamless-loop Jumpstyle meme video.

| file | does |
|---|---|
| `src/landmarks.py`, `src/textures.py` | measure the reference sheet and cut low-res fur/face textures out of it |
| `src/cat.py` | the low-poly tabby: ~1,000 polygons, one skinned mesh, 27-bone rig |
| `src/dance.py` | the choreography (`STEPS`, one line per hop) and the solver: leg IK, locked feet, tail/ear/arm springs |
| `src/scene.py` | stage, camera cuts (`SHOTS`), beat-synced lights, paw trails -> `out/dancing_cat.blend` |
| `src/crowd.py` | 39 low-poly ravers: stunned during the narration, jumping after the drop |
| `src/render.py`, `src/post.py` | render frames; grade, glow, impact effects, subtitles |
| `src/audio.py` | song cut (135.05 BPM, drop on beat 8) + narrator |

Change the dance by editing `STEPS`: beat, support leg, free-leg move, body angle. `python src/dance.py` checks that feet
don't slide and the loop closes. The song itself is not stored here on its own; pass it to `make.sh`.

## Second video: `true_dance_cat.mp4` (13.2 s, no text, cat only)
Same cat and solver, new song (200 BPM). `src/truedance.py` holds the moves, `src/scene2.py` the eight places and cameras,
`src/post2.py` the fisheye / edge blur / black-and-white finish. Build with `make2.sh`.
