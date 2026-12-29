"""Fourth video: night town, one hungry cat, an empty bowl and up to fifteen clones. Usage: python scene4.py out.blend"""
import math, os, random, sys
import bpy
from mathutils import Vector as V3, Matrix
from scene2 import ps1, sets, backdrop, light, shot, lerp, smooth, R
from cat import build_cat
from hungry import Hungry, thump, check, BEATS, FRAMES, DROP, END

FPS = 30
beat, frame_of = (lambda f: (f - .5) * BEATS / FRAMES), (lambda b: round(b * FRAMES / BEATS) + 1)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'Anton-Regular.ttf')


def orb(az, dist, z, tz, lens=28, roll=0, cx=0, cy=0):
    a = R(az); return (cx + math.sin(a) * dist, cy - math.cos(a) * dist, z), (cx, cy, tz), lens, roll


def fly(u):
    t = smooth(u) * .55 + .45 * (1 - (1 - u) ** 3); return (lerp(1.6, 0, t), lerp(-25, -2.6, t), lerp(7.6, .62, t ** 1.25)), (0, lerp(4, 0, t), lerp(2.6, .66, t)), lerp(20, 26, t), lerp(-7, 0, t)


# formations: where the lead and his clones stand
SOLO, TRIO, LINE = [(0, 0)], [(0, 0), (-.60, .58), (.60, .58)], [(0, 0), (-.52, 0), (.52, 0)]
PENTA = [(0, 0), (-.60, .58), (.60, .58), (-1.22, 1.45), (1.22, 1.45)]
STACK = [(0, .40 * k) for k in range(5)]
ARMY = [((k - r / 2) * .72, r * .64) for r in range(5) for k in range(r + 1)]
HUG = [(0, 0), (-.40, .30), (.40, .30)]
BORN = {12: [0, 1, 1, 2, 2], 28: [0, 1, 1, 2, 2, 2] + [3] * 9}     # clones pop out of thin air on these drums (beats into the shot)
# beat: set, formation, bowl xy, light spread, key energy, rim energy, camera(u) -> position, target, lens, roll
SHOTS = {
    0:     ('town', SOLO, (-.30, -.42), 1.0, 150, 230, fly),
    2.5:   ('town', SOLO, (-.30, -.42), 1.0, 150, 230, lambda u: orb(-13 + 6 * u, 2.10 - .18 * u, .40, .58, 28, -2, .10)),
    4.625: ('market', SOLO, (-.34, -.40), 1.0, 150, 200, lambda u: orb(5 - 5 * u, 2.25 - .20 * u, .52, .68, 28, 1.5)),
    7.375: ('town', SOLO, (0, -.44), 1.0, 170, 200, lambda u: ((.14 - .10 * u, -.98 + .13 * u, .66 - .12 * u), (0, -.47, .03), 28, 5 - 5 * u)),
    10.125: ('town', SOLO, (0, -.44), 1.0, 150, 230, lambda u: orb(3 - 3 * u, .66 - .15 * u, 1.00, 1.045, 30, 0)),
    12:    ('town', PENTA, (0, -.55), 1.25, 200, 330, lambda u: orb(-7 + 12 * u, 1.75 + .35 * smooth(u * 1.6), .26, .63, 25, -4 + 6 * u)),
    16:    ('town', HUG, (0, -.55), 1.1, 200, 330, lambda u: orb(14 - 20 * u, 1.62 - .10 * u, .16, .46, 25, 4 - 6 * u)),
    19:    ('town', HUG, (0, -.70), 1.0, 210, 330, lambda u: orb(-6 + 6 * u, .98 - .22 * u, .72, .74, 24, -8 + 12 * u)),
    20:    ('fountain', STACK, (0, -.55), 1.25, 200, 330, lambda u: orb(3 - 6 * u, 3.45 - .25 * u, .62, .66, 52, -2 + 4 * u)),
    24:    ('market', LINE, (0, -.55), 1.25, 200, 260, lambda u: orb(-9 + 16 * u, 2.18 - .12 * u, .20, .68, 26, 3 - 5 * u)),
    27:    ('market', LINE, (0, -.70), 1.1, 210, 260, lambda u: orb(4 - 8 * u, 1.35 - .30 * u, .85, .80, 24, 7 - 14 * u)),
    28:    ('town', ARMY, (0, -.60), 2.0, 230, 330, lambda u: (lambda t: ((lerp(-.4, .4, u), lerp(-1.75, -2.35, t), lerp(.35, 1.55, t)), (0, lerp(0, .9, t), lerp(.62, .50, t)), 25, lerp(5, -2, t)))(smooth(u * 1.15))),
    32:    ('fountain', TRIO, (0, -.55), 1.25, 200, 330, lambda u: orb(8 - 16 * u, 1.95 - .20 * u, .20, .66, 24, -6 + 12 * u)),
    36:    ('roof', LINE, (0, -.55), 1.25, 85, 520, lambda u: orb(-4 + 8 * u, 2.25 - .20 * u, .14, .74, 27, 2 - 4 * u)),
    40:    ('town', ARMY, (0, -.60), 2.0, 230, 330, lambda u: orb(-12 + 22 * u, 1.85 + .30 * u, .30, .68, 23, -5 + 9 * u, 0, .1)),
    44:    ('town', SOLO, (0, -.44), 1.0, 150, 220, lambda u: ((.05, -1.36 + .04 * u, .40), (0, 0, .52), 24, 0)),
    46.25: ('town', SOLO, (0, -.44), 1.0, 150, 230, lambda u: orb(0, .56 - .06 * u, 1.00, 1.045, 30, 0)),
}
CUTS = list(SHOTS)
DRY, WET = 44.35, 45.25                                     # the one kibble: leaves the sky, hits the bowl


def fish(s=1, loc=(0, 0, 0), rot=(0, 0, 0)):
    V, F = ps1.loft([(-.50, .02, .05), (-.40, .05, .13), (-.10, .10, .23), (.20, .08, .17), (.42, .025, .05)], 6); n = len(V)
    V = V + [(0, .0, .38), (0, -.20, .66), (0, .20, .66), (0, 0, .56), (0, -.20, -.05), (0, -.36, .12), (0, -.17, .14)]; F = F + [(n, n + 1, n + 3), (n, n + 3, n + 2), (n + 4, n + 5, n + 6)]
    return ps1.xf(V, loc, rot, (s, s, s)), F


def build_town():
    """name -> objects for each set. Same night, same kit: gabled houses, bulbs, bunting, flagstones."""
    sc = bpy.context.scene; ps1.CUR = sc; out = {}; rnd = random.Random(4); mat, obj, box, loft = ps1.mat, ps1.obj, ps1.box, ps1.loft
    glow = lambda n, c, s: mat(n, None, (0, 0, 0), emit=c, emit_strength=s, fog=.45)
    wall = [mat('w_cream', None, (.50, .42, .26)), mat('w_slate', None, (.20, .24, .30)), mat('w_wood', 'wood', (.75, .60, .50), scale=.8), mat('w_white', None, (.48, .48, .47))]
    trim, dark, roof, win = mat('trim', None, (.62, .62, .60)), mat('dark', None, (.035, .035, .045)), mat('roof', None, (.13, .075, .075)), glow('win', (1, .80, .46), .95); gold, red, cream = mat('goldfish', None, (.85, .55, .12), emit=(.30, .17, .02)), mat('red', None, (.55, .015, .015), emit=(.05, .0, .0)), mat('cream', None, (.72, .68, .55), emit=(.10, .09, .07))
    bulb, stone = glow('bulb', (1, .86, .60), 1.5), [mat(f'flag{i}', None, (c, c, c * 1.12)) for i, c in enumerate((.052, .068, .088))]
    def group(name, fn):
        before = set(sc.objects); fn(name); out[name] = [o for o in sc.objects if o not in before]
    def text(name, s, loc, size, m, rot=(90, 0, 0)):
        cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .008; cu.materials.append(m)
        o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o
    def sky(name, moon=(5.2, 42, 20, 2.7)):
        backdrop(name, (.012, .016, .032), (.10, .12, .19), stars=70); x, y, z, r = moon; obj(name + '_moon', [ps1.sphere(r, 14, 9, (x, y, z))], mat('moon4', None, (0, 0, 0), emit=(.95, .94, .84), emit_strength=1, fog=0))
        P = []
        for i in range(9):
            cx, cz, s = rnd.uniform(-15, 15), rnd.uniform(11, 27), rnd.uniform(.9, 1.7)
            P += [ps1.sphere(s * q, 7, 5, (cx + dx * s, 39 - q, cz + dz * s), .6, .62) for dx, dz, q in ((-1.5, -.1, .8), (0, .15, 1.15), (1.4, -.05, .85), (2.4, -.2, .5))]
        obj(name + '_clouds', P, mat('cloud4', None, (.10, .11, .14), emit=(.075, .085, .115), fog=0), smooth=False)
    def ground(name, x0=-4.4, x1=4.4, y0=-5, y1=14, s=.62):
        nx, ny = round((x1 - x0) / s), round((y1 - y0) / s); g = [[(x0 + (i + rnd.uniform(-.27, .27)) * s, y0 + (j + rnd.uniform(-.27, .27)) * s) for i in range(nx + 1)] for j in range(ny + 1)]; P = []
        for j in range(ny):
            for i in range(nx):
                q = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]; cx, cy = sum(a for a, _ in q) / 4, sum(a for _, a in q) / 4; P.append(([(cx + (a - cx) * .91, cy + (b - cy) * .91, 0) for a, b in q], [(0, 1, 2, 3)], rnd.randrange(3)))
        obj(name + '_flags', P, stone); obj(name + '_grout', [box(90, 90, .1, (0, 10, -.068))], mat('grout', None, (.022, .022, .03)))
    def house(name, x, y, rot, w=3.0, h=3.0, seed=0, z=0):
        r = random.Random(seed); d = 3.0; f = -d / 2; g = w * .52; P = [(*box(w, d, h, (0, 0, h / 2)), 0)]; e = .22
        P += [([(-w / 2, f, h), (w / 2, f, h), (0, f, h + g), (-w / 2, -f, h), (w / 2, -f, h), (0, -f, h + g)], [(0, 1, 2), (4, 3, 5)], 0)]
        for sx in (-1, 1):                                  # two thick roof planes with an overhang
            a, b = (sx * (w / 2 + e), h - e * 1.04), (0, h + g + .02); P.append(([(a[0], f - e, a[1]), (b[0], f - e, b[1]), (b[0], -f + e, b[1]), (a[0], -f + e, a[1]), (a[0], f - e, a[1] + .16), (b[0], f - e, b[1] + .16), (b[0], -f + e, b[1] + .16), (a[0], -f + e, a[1] + .16)], [(0, 1, 5, 4), (4, 5, 6, 7), (0, 3, 2, 1), (0, 4, 7, 3)], 3))
            P.append(([(a[0], f - e - .02, a[1] - .10), (b[0], f - e - .02, b[1] - .10), (b[0], f - e - .02, b[1] + .03), (a[0], f - e - .02, a[1] + .03)], [(0, 1, 2, 3)], 1))
        P.append((*loft([(0, .24, .24), (.05, .24, .24)], 10, axis='-Y'), 4)); P[-1] = (ps1.xf(P[-1][0], (0, f - .01, h + g * .42)), P[-1][1], 4)
        for wx in (-w * .27, w * .27):
            for wz in (.30, .72):
                if wz < .5 and wx < 0:
                    P += [(*box(.62, .08, 1.35, (wx, f - .03, .68)), 1), (*box(.48, .10, 1.25, (wx, f - .05, .63)), 2)]; continue
                lit = r.random() < .78; cz = h * wz; P += [(*box(.62, .06, .80, (wx, f - .02, cz)), 1), (*box(.50, .08, .68, (wx, f - .03, cz)), 4 if lit else 2), (*box(.04, .10, .68, (wx, f - .04, cz)), 1), (*box(.50, .10, .04, (wx, f - .04, cz)), 1)]
                P += [(*box(.17, .07, .80, (wx + sx * .42, f - .03, cz)), 2) for sx in (-1, 1)]
        obj(name, P, [wall[seed % 4], trim, dark, roof, win], loc=(x, y, z), rot=(0, 0, R(rot)))
    def lights(name, spans, flags=()):
        P = []
        for k, (p, q) in enumerate(spans):
            a = ps1.arc(p, q, -.38, 13); P.append((*ps1.tube(a, .008, 3), 1)); P += [(*ps1.sphere(.042, 6, 4, (x, y, z - .05)), 0) for x, y, z in a[1:-1]]
        for p, q in flags:
            a = ps1.arc(p, q, -.30, 13); P.append((*ps1.tube(a, .008, 3), 1))
            for i in range(12):
                u, v = V3(a[i]).lerp(V3(a[i + 1]), .12), V3(a[i]).lerp(V3(a[i + 1]), .88); P.append(([tuple(u), tuple(v), tuple((u + v) / 2 - V3((0, 0, .30)))], [(0, 1, 2)], 2 + i % 2))
        obj(name + '_lights', P, [bulb, dark, red, cream])
    def street(n, ys, x=3.55):
        for i, y in enumerate(ys):
            for sx in (-1, 1):
                house(f'{n}_h{i}{"LR"[sx > 0]}', sx * (x + 1.0), y + .4 * (sx > 0), -90 * sx, 2.7 + .3 * (i % 2), 2.7 + .5 * ((i + (sx > 0)) % 3) / 2, seed=i * 2 + (sx > 0))
    def tower(n, x, y):
        obj(n + '_tower', [(*box(1.7, 1.7, 6.2, (0, 0, 3.1)), 0), (*box(2.0, 2.0, .18, (0, 0, 4.25)), 1), (*box(2.0, 2.0, .2, (0, 0, 6.25)), 1)], [mat('brick', 'stone', (.46, .20, .15), scale=.9), trim, roof], loc=(x, y, 0))
        obj(n + '_cap', [ps1.cone(1.55, 1.7, 4)], roof, loc=(x, y, 6.35), rot=(0, 0, R(45))); hand = box(.05, .04, .36, (0, 0, .16))
        P = [(*loft([(0, .66, .66), (.05, .66, .66)], 16, axis='-Y'), 0), (*box(.05, .04, .50, (0, -.08, .22)), 1), (ps1.xf(hand[0], (0, -.08, 0), (0, R(125), 0)), hand[1], 1)]
        P += [(*box(.05, .03, .10, (math.sin(k * math.pi / 6) * .56, -.07, math.cos(k * math.pi / 6) * .56)), 1) for k in range(12)]; obj(n + '_clock', P, [glow('clock', (1, .95, .80), 1.0), dark], loc=(x, y - .87, 5.2))
    def sign(n):
        obj(n + '_sign', [(*box(.05, .04, .62, (0, .03, .31)), 1), (*box(.56, .025, .40, (0, 0, .60)), 0)], [mat('card', None, (.42, .28, .15)), wall[2]], loc=(.56, .16, 0), rot=(R(-6), R(5), R(-10)))
        for i, (s, z, q) in enumerate((('WILL DANCE', .675, .115), ('FOR FOOD', .535, .140))):
            o = text(f'{n}_say{i}', s, (0, -.022, z), q, dark); o.parent = bpy.data.objects[n + '_sign']
    def town(n):
        sky(n); ground(n, y0=-28); street(n, [-22, -18.6, -15.2, -11.8, -8.4, -5, 3.2, 6.6, 10.0]); tower(n, -.6, 15.5); house(n + '_b1', -4.0, 16.5, 0, 3.2, 3.0, 5); house(n + '_b2', 3.0, 16.5, 0, 3.2, 3.2, 8)
        lights(n, [((-3.0, y, z), (3.0, y + .4, z)) for y, z in ((-20, 3.5), (-14, 3.5), (3.6, 3.5), (6.2, 3.5), (9.2, 3.5), (12, 3.5))], [((-3.0, y, 3.3), (3.0, y, 3.3)) for y in (-17, -11, 4.8, 8)]); sign(n)
    def market(n):
        sky(n, (-4.6, 42, 22, 2.4)); ground(n); [house(f'{n}_h{i}', x, 6.4 + abs(x) * .1, -4 * x, 3.0, 3.0, i + 1) for i, x in enumerate((-3.5, 0, 3.5))]
        P = [(*box(2.9, .75, .80, (0, 1.95, .40)), 0)] + [(*box(.36, .03, .74, (-1.27 + i * .363, 1.56, .40)), 1 + i % 2) for i in range(8)]
        for i in range(8):                                  # striped awning
            a = -1.62 + i * .405; P.append(([(a, 1.30, 1.92), (a + .405, 1.30, 1.92), (a + .405, 2.5, 2.30), (a, 2.5, 2.30), (a, 1.30, 1.74), (a + .405, 1.30, 1.74)], [(0, 1, 2, 3), (4, 5, 1, 0)], 1 + i % 2))
        P += [(*box(.07, .07, 2.1, (sx * 1.5, y, 1.05)), 0) for sx in (-1, 1) for y in (1.45, 2.4)]; obj(n + '_stall', P, [wall[2], red, cream])
        obj(n + '_fish', [fish(.42, (-1.15 + i * .46, 1.78, .90), (R(12), R(90), R(20 * (-1) ** i))) for i in range(6)] + [fish(.40, (-1.2 + i * .48, 1.42, 1.48), (R(180), 0, R(90 + 12 * (-1) ** i))) for i in range(6)], gold); obj(n + '_back', [box(2.9, .05, 1.0, (0, 2.46, 1.35))], glow('stall', (1, .66, .28), .26))
        obj(n + '_board', [box(1.35, .06, .50, (0, 1.36, 2.36))], dark); text(n + '_fishword', 'FISH', (0, 1.31, 2.36), .46, glow('neon', (1, .90, .70), 1.1)); lights(n, [((-3.4, 3.4, 3.7), (3.4, 3.2, 3.6)), ((-3.4, 5, 4.3), (3.4, 5, 4.2))], [((-3.2, 2.9, 3.2), (3.2, 2.9, 3.3))])
    def fountain(n):
        sky(n, (4.4, 42, 23, 2.4)); ground(n); [house(f'{n}_h{i}', x, y, a, 3.0, 2.9, i + 3) for i, (x, y, a) in enumerate(((-5.2, 5.2, 62), (-3.0, 9.6, 22), (.4, 11, 0), (3.8, 9.8, -22), (5.6, 5.4, -62)))]
        V, F = loft([(0, 1.55, 1.55), (.42, 1.62, 1.62), (.50, 1.72, 1.72), (.58, 1.62, 1.62)], 14); obj(n + '_basin', [(V, F, 0), (*loft([(.5, .5, .5), (.9, .30, .30), (1.35, .26, .26), (1.45, .62, .62), (1.55, .60, .60)], 10), 0)], wall[1], loc=(0, 3.9, 0)); water = glow('water', (.55, .80, 1), .55)
        obj(n + '_water', [loft([(.585, 1.52, 1.52), (.59, 1.52, 1.52)], 14)] + [ps1.tube([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.25, 1.9), (.55, 2.05), (.85, 1.65), (1.05, .6))], [.02, .03, .03, .05], 4) for a in [k * math.pi / 4 for k in range(8)]], water, loc=(0, 3.9, 0))
        obj(n + '_fish', [fish(1.30, (0, 3.9, 2.62), (R(180), R(24), R(84)))], gold); obj(n + '_eye', [ps1.sphere(.075, 6, 4, (.27, 3.78, 3.0))], dark); lights(n, [((-4, 4, 3.6), (4, 4.2, 3.6)), ((-4, 7, 4), (4, 7, 4))], [((-4, 5.6, 3.7), (4, 5.4, 3.7))])
    def roof_(n):
        sky(n, (0, 36, 7.6, 6.4)); obj(n + '_top', [box(5.2, 6.2, .3, (0, -.4, -.15))], mat('tiles4', 'tile', (.50, .30, .28), scale=.9)); obj(n + '_edge', [box(5.4, .14, .20, (0, 2.7, .02))], trim)
        obj(n + '_chim', [(*box(.55, .5, 1.5, (sx * 1.75, 2.2, .7)), 0) for sx in (-1, 1)] + [(*box(.68, .62, .12, (sx * 1.75, 2.2, 1.45)), 1) for sx in (-1, 1)], [bpy.data.materials['brick'], trim])
        for i in range(12):
            house(f'{n}_h{i}', rnd.uniform(-8, 8), 7 + i * 1.7, rnd.uniform(-25, 25), 3.2, 3, i, z=-5.2 + i * .10)
        lights(n, [((-2.6, 2.6, 1.9), (2.6, 2.6, 1.9))])
    for nm, f in (('town', town), ('market', market), ('fountain', fountain), ('roof', roof_)):
        group(nm, f)
    return out


def build():
    sc = bpy.context.scene; sc.name = 'HungryCat'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES
    sc.eevee.taa_render_samples = 3; r.use_motion_blur = True; r.motion_blur_shutter = .34; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'; sc.world = None
    for k, v in (('fog_color', [.05, .06, .095]), ('fog_near', 7.), ('fog_far', 60.), ('ambient', [.17, .18, .23]), ('flash', 0.), ('flash_color', [1., 1, 1])):
        sc[k] = v
    live = lambda b: shot(b, CUTS, BEATS); S = build_town(); cats = []
    for i in range(5):                                      # five real dancers; the rest of the army shares their moves
        ob, rig = build_cat(sc.collection); d = Hungry(i, CUTS)
        def gaze(b, i=i):
            c, u = live(b); form = SHOTS[c][1]; p, q = SHOTS[c][-1](u)[0], form[i % len(form)]; return math.atan2(p[0] - q[0], q[1] - p[1])
        d.gaze = gaze; check(d, FRAMES); d.bake(rig, FPS, FRAMES); cats.append((ob, rig))
    for j in range(5, len(ARMY)):
        o0, r0 = cats[j % 5]; ob, rig = o0.copy(), r0.copy(); sc.collection.objects.link(ob); sc.collection.objects.link(rig); ob.parent = rig; ob.modifiers['Armature'].object = rig; cats.append((ob, rig))
    roots = [ps1.empty(f'root{j}') for j in range(len(cats))]
    for e, (ob, rig) in zip(roots, cats):
        rig.parent = e
    red = bpy.data.materials['red']; bowl = ps1.obj('bowl', [(*ps1.loft([(0, .128, .128), (.012, .134, .134), (.066, .112, .112), (.070, .098, .098), (.022, .080, .080), (.018, .02, .02)], 14), 0)], red); kib = ps1.obj('kibble', [ps1.loft([(-.012, .018, .014), (.012, .018, .014)], 6)], ps1.mat('kibble', None, (.55, .28, .08), emit=(.10, .05, .01)))
    key = light('key', (-.9, -2.3, 2.7), (0, 0, .55), 200, .08, 55, True); fill = light('fill', (1.4, -2.6, .7), (0, 0, .5), 40, .5, 70, False); rims = [light(f'rim{s}', (s * 1.35, 1.3, 1.5), (0, 0, .6), 200, .1, 70, False) for s in (-1, 1)]; L0 = {x.name: x.location.copy() for x in (key, fill, *rims)}
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cam.rotation_mode = 'QUATERNION'
    cuts = {frame_of(c) for c in CUTS}; pq = None; K = lambda o, p, f, v=None: (setattr(o, p, v) if v is not None else None, o.keyframe_insert(p, frame=f))
    for f in range(0, FRAMES + 2):
        b = beat(f) % BEATS; c, u = live(b); name, form, bw, spread, ke, re, camf = SHOTS[c]; q = b - DROP; dance = DROP <= b < END; k = thump(q) if dance and not (6.667 <= q < 7 or 22.667 <= q < 23) else 0
        pos, tgt, lens, roll = camf(u); pos, tgt = V3(pos), V3(tgt); pos = tgt + (pos - tgt) * (1 - .055 * k); sh = V3((math.sin(b * 71), 0, math.sin(b * 93 + 1))) * .010 * k; pos += sh; tgt += sh
        q = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion()
        if pq and pq.dot(q) < 0:
            q.negate()
        pq = q; K(cam, 'location', f, pos); K(cam, 'rotation_quaternion', f, q); K(cd, 'lens', f, lens)
        warm = name in ('market',); kc = (1, .93, .82) if warm else (.96, .97, 1); rc = (1, .72, .40) if warm else (.62, .76, 1)
        for o, e, col in ((key, ke * 1.45 * (1 + .25 * k), kc), (fill, ke * .42, kc), *((x, re * (1 + .6 * k), rc) for x in rims)):
            K(o.data, 'energy', f, e * spread ** 2); K(o.data, 'color', f, col)
        fall = min(1, max(0, (b - DRY) / (WET - DRY))); hop = max(0, b - WET); kib.location = (bw[0] + .012, bw[1], lerp(1.75, .040, fall ** 2) + .045 * abs(math.sin(hop * 6.5)) * math.exp(-4.5 * hop)); K(kib, 'location', f); kib.rotation_euler = (3 * hop * math.exp(-hop * 2), 9 * fall, 0); K(kib, 'rotation_euler', f)
        if f in cuts or f == 0:
            g = max(f, 1); K(bowl, 'location', g, (*bw, 0)); K(kib, 'hide_render', g, c < END)
            for x in (key, fill, *rims):
                p = L0[x.name] * spread; cy = .9 if form is ARMY else 0; K(x, 'location', g, (p.x, p.y + cy, p.z))
            for j, (e, (ob, _)) in enumerate(zip(roots, cats)):
                K(ob, 'hide_render', g, j >= len(form)); K(e, 'location', g, (*form[j % len(form)], 0)); K(e, 'scale', g, (1, 1, 1))
        for j, t in enumerate(BORN.get(c, ())):              # pop: hidden, oversized for a blink, then normal
            age = b - c - t; ob = cats[j][0]; K(ob, 'hide_render', f, age < -1e-6); z = smooth((age + .05) / .16) * (1 + .20 * max(0, 1 - age / .4)) if t else 1; K(roots[j], 'scale', f, (max(z, .01),) * 3)
        if f in cuts or f == 0:
            for n, obs in S.items():
                for o in obs:
                    K(o, 'hide_render', g, n != name)
            for o in S['town']:                             # his cardboard sign would stand in front of the clones
                if 'sign' in o.name or 'say' in o.name:
                    K(o, 'hide_render', g, name != 'town' or b >= DROP)
    held = {c - 1 for c in cuts} | {FRAMES}; smoothly = {cam, cd, *(rig for _, rig in cats), kib}                # hold the last frame before each cut: nothing smears across an edit
    for idb in [cam, cd, kib, *(r for _, r in cats[:5]), bowl, *roots, *(o for o, _ in cats), key, fill, *rims, *(x.data for x in (key, fill, *rims)), *(o for v in S.values() for o in v)]:
        for lay in idb.animation_data.action.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'CONSTANT' if idb not in smoothly or fc.data_path == 'hide_render' or round(kp.co.x) in held else 'LINEAR'


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
