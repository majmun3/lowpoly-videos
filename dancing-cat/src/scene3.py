"""Third video: 27 s of hip-led groove on a bright tiled stage. Usage: python scene3.py out.blend"""
import os, sys
import bpy
from scene2 import build, backdrop, ps1, lerp, smooth, V3, R
from groove import Groove, CUTS, BEATS, math

FRAMES = 823                                                # 64 beats at 140 BPM, 30 fps
# floor, grid lines, pillars, blocks, sky top, rim light
LOOKS = {'pink': ((.93, .42, .80), (1, .90, 1), (.95, .45, .85), (.50, .62, .98), (.72, .88, .96), (1, .55, .92)),
         'blue': ((.33, .60, .97), (.92, .97, 1), (.42, .66, 1.0), (1.0, .84, .42), (.98, .90, .80), (.45, .75, 1)),
         'orange': ((1.0, .58, .30), (1, .95, .86), (1.0, .62, .36), (.62, .46, .95), (.86, .84, .98), (1, .70, .40)),
         'mint': ((.30, .80, .62), (.92, 1, .96), (.36, .84, .68), (1.0, .56, .62), (.99, .88, .90), (.50, 1, .80))}
W = 1.0
# camera per part: u -> azimuth, distance, height, target height, lens, roll.  'hips' shots frame waist to feet.
full = lambda a0, a1, d0, d1, z=.36, tz=.60, r=0: lambda u: (lerp(a0, a1, u), lerp(d0, d1, smooth(u)) - .30, z, tz, 30, r * (1 - 2 * u))
hips = lambda a0, a1, d0=.98, d1=1.03: lambda u: (lerp(a0, a1, u), lerp(d0, d1, u), .34, .365, 30, 0)
hips_out = lambda a0, a1: lambda u: (lerp(a0, a1, u), lerp(.95, 1.68, smooth((u - .28) * 2.6)), .34, lerp(.365, .60, smooth((u - .28) * 2.6)), 30, 0)      # starts on the hips, then reveals
CAMS = [full(6, -4, 2.05, 1.85), full(-8, 4, 2.0, 1.85, .28, .61, 2), hips_out(5, -3), hips(-6, 6), full(4, -6, 2.05, 1.9, .30), full(-4, 4, 1.95, 1.8, .34, .59), full(0, 0, 2.25, 2.15, .34), hips_out(4, -4),
        full(-7, 5, 1.95, 1.85, .26, .63, -2), full(6, -6, 1.85, 1.7, .40, .55), hips_out(-5, 4), full(5, -4, 1.85, 1.6, .38, .58), hips(6, -6, 1.05, 1.18), full(4, -4, 1.95, 1.8, .32, .59), full(-6, 6, 1.95, 1.75, .30, .62), full(5, 0, 2.10, 1.60, .32, .60)]
SHOTS = {c: (list(LOOKS)[c // 16], (.985, .985, .99), 7, 30, (.30, .30, .31), ((1, .985, .96), 330), (LOOKS[list(LOOKS)[c // 16]][5], 260), CAMS[c // 4]) for c in CUTS}


def stage():
    sc = bpy.context.scene; ps1.CUR = sc; out = {}; obj, box, loft = ps1.obj, ps1.box, ps1.loft
    for name, (fl, ln, pl, bl, top, _) in LOOKS.items():
        before = set(sc.objects); backdrop('g_' + name, top, (1, 1, 1))
        F = lambda n, c, e=.0: ps1.mat(f'{name}_{n}', None, c, emit=[x * .30 for x in c] if not e else c, emit_strength=1 if not e else e)
        obj(f'{name}_floor', [box(70, 60, .1, (0, 20, -.05))], ps1.mat(f'{name}_floor', None, [c * .22 for c in fl], emit=fl, emit_strength=.62))      # mostly self-lit, so the strong light on the cat can't burn it out
        L = [box(.026, 60, .004, (x * W + .5, 20, .002)) for x in range(-22, 22)] + [box(70, .026, .004, (0, y * W - 6.4, .002)) for y in range(0, 46)]; obj(f'{name}_lines', L, F('lines', ln, .8))
        P = []
        for x, y in ((-2.1, 4.2), (2.3, 4.8), (-3.0, 8.2), (3.2, 8.8), (-4.0, 12.6), (4.2, 13.2), (-5.4, 17.5), (5.6, 18)):          # stepped low-poly pillars
            P += [box(.95, .95, .22, (x, y, .11)), box(.76, .76, .18, (x, y, .31)), loft([(.40, .27, .27, x, y), (2.2, .23, .23, x, y)], 8), box(.62, .62, .16, (x, y, 2.28)), box(.84, .84, .18, (x, y, 2.45))]
        obj(f'{name}_pillars', P, F('pillars', pl)); obj(f'{name}_blocks', [box(.9, .9, h, (x, y, h / 2)) for x, y, h in ((-1.1, 15, 1.6), (1.5, 16, 2.1), (-2.6, 20, 2.6), (.2, 21, 1.3), (3.0, 22, 2.8), (-6.6, 10, 1.8), (6.8, 11, 2.2))], F('blocks', bl))
        out[name] = [o for o in sc.objects if o not in before]
    return out


def pulse(b, u):
    k = math.exp(-3.0 * (b % 1)) * (0 if 12 <= b % 16 else 1); return .5 * k, .022 * k, 0          # no kick drum in the breaks


def follow(d, b, c, u, tz):
    """Half-follow the hips so close shots stay framed without killing the sway."""
    p = d.at(b); q = d.spin(p) @ V3((p['x'], p['y'], 0)); return V3((q.x * .22 + p['tx'] * .75, 0, 0))


if __name__ == '__main__':
    build('GrooveCat', Groove, SHOTS, CUTS, FRAMES, stage, pulse, follow); bpy.context.scene.eevee.taa_render_samples = 3; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
