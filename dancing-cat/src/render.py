"""Render frames of the .blend. Usage: [PASS=main|crowd] python render.py file.blend out_dir [scale%] [frames a-b[/step] ...]
Two passes, combined in post.py: `main` = cat + stage, `crowd` = ravers on transparent film with the cat cut out."""
import os, sys, time
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); out = os.path.abspath(sys.argv[2]); sc = bpy.context.scene
sc.render.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 100
for o in sc.objects:
    crowd = o.users_collection[0].name == 'Crowd'; fx = o.name.startswith(('ring', 'trail'))
    if os.environ.get('PASS', 'main') == 'main':
        o.hide_render = crowd
    else:
        o.hide_render = not (crowd or fx or o.name == 'LowPolyTabby'); o.is_holdout = o.name == 'LowPolyTabby'
        sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'
if os.environ.get('PASS') == 'crowd':
    sc.world = None; sc.eevee.use_shadows = False          # only emission here: 3x faster, same picture
if sys.argv[4:5] == ['slow']:                              # slow <first file number> <from> <to> <count>: the same moment again with in-between frames
    n0, lo, hi, n = map(int, sys.argv[5:9])
    for i in range(n):
        f = lo + i * (hi - lo) / (n - 1); sc.frame_set(int(f), subframe=f - int(f)); sc.render.filepath = f'{out}/{n0 + i:04d}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
fr = []
for a in sys.argv[4:]:
    r, _, st = a.partition('/'); lo, _, hi = r.partition('-'); fr += range(int(lo), int(hi or lo) + 1, int(st or 1))
for f in fr or range(sc.frame_start, sc.frame_end + 1):
    p = f'{out}/{f:04d}.png'
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(sys.argv[1]):
        continue
    t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print(f'frame {f} {time.time() - t:.1f}s', flush=True)
