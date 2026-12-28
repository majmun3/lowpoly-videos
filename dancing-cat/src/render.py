"""Render frames of the .blend. Usage: python render.py file.blend out_dir [scale%] [frames a-b[/step] ...]"""
import os, sys, time
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); out = os.path.abspath(sys.argv[2]); sc = bpy.context.scene
sc.render.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 100
fr = []
for a in sys.argv[4:]:
    r, _, st = a.partition('/'); lo, _, hi = r.partition('-'); fr += range(int(lo), int(hi or lo) + 1, int(st or 1))
for f in fr or range(sc.frame_start, sc.frame_end + 1):
    p = f'{out}/{f:04d}.png'
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(sys.argv[1]):
        continue
    t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print(f'frame {f} {time.time() - t:.1f}s', flush=True)
