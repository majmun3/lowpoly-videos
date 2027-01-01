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

## Third video: `groove_cat.mp4` (27.4 s, no text, cat only)
Smooth 140 BPM groove led by the hips. `src/groove.py` (moves), `src/scene3.py` (tiled stage, cameras), `src/post3.py` (white-flash finish),
`src/audio3.py` (music). Starts and ends on white, so it can follow the "In this town..." intro directly. Build with `make3.sh`.

## Fourth video: `hungry_cat.mp4` (18 s, narrator, captions, clones)
"In this town, this cat has to dance for food. Its bowl was empty." Then a 160 BPM Hardtekk drop with up to 15 clones. `src/hungry.py` (moves), `src/scene4.py`
(night town, formations, cameras), `src/post4.py` (black & white + red finish, captions), `src/audio4.py` (voice, foley, song). Build with `make4.sh`.

## Fifth video: `glow_up_cat.mp4` (13.9 s, year text only)
Skinny 2026 in front of his bedroom mirror, jacked 2027 from the drop on. `src/buff.py` (both bodies), `src/glowup.py` (poses), `src/scene5.py` (mirror room, beach, fireworks),
`src/post5.py` (finish, year text), `src/audio5.py` (song). Build with `make5.sh`.

## Sixth video: `midnight_cat.mp4` (14.5 s, narrator, captions, clones)
"In this town, everyone gets jacked at midnight! But this cat fell asleep! He danced anyway!" New Year's episode of the town series with the drop of the "dance for food" song. `src/town.py` (moves),
`src/scene6.py` (crowd, clock, fireworks, cameras), `src/post6.py` (finish, captions, which frames are shown), `src/audio6.py` (foley, song, mix), `src/voice.py` (the narrator, a friend's voice used with his permission). Build with `make6.sh`.

## Seventh video: `last_cat.mp4` (15 s, narrator, captions, counter)
"In this town, every time you scroll, a cat disappears! There's only one left. Please don't scroll!" The sunny town loses its colour and its music with every cat and gets both back on the drums. `src/headcount.py` (who is in town when),
`src/lastcat.py` (moves, with Floss and Griddy), `src/scene7.py` (day town, hats, cameras), `src/post7.py` (finish, counter, captions), `src/audio7.py` (sound). Build with `make7.sh`.

## Eighth video: `dad_story.mp4` (27 s, told in pictures, three spoken lines)
"Dad said cats don't dance. He danced anyway." A torn drawing, rain, three bad marks, a stage, and a dad whose foot starts tapping. `src/drawings.py` (the kid's crayon pictures), `src/dadstory.py` (acting),
`src/scene8.py` (sets, props, 26 shots), `src/post8.py` (finish, speech bubbles), `src/audio8.py` (piano score, foley, song, voice). Build with `make8.sh`.
