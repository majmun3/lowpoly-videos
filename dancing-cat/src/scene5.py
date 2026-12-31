"""Fifth video: 2026 -> 2027. A bedroom with a real mirror (a mirrored copy of the room behind a hole), a sunset beach, New Year's night. Usage: python scene5.py out.blend"""
import math, os, random, sys
import bpy
from mathutils import Vector as V3, Matrix
from scene2 import ps1, backdrop, lerp, smooth, R
from scene4 import FONT, orb
import buff
from truedance import check
from hungry import thump
from glowup import Poser, FRAMES, FPB, DROP, CUTF

FPS, YM = 30, -.72                                          # YM: the mirror stands at this y
CREAM, RED, SUN, PINK, BLUE, COLD = (1, .95, .86), (1, .16, .10), (1, .60, .30), (1, .45, .40), (.35, .55, 1), (.62, .76, 1)
# lights: (position, target, energy, colour) x 4
def front(ke, kc, re, rc, s=1.0, fe=.16, fc=None):
    return [((-1.25 * s, -1.75 * s, 2.35), (0, 0, .75), ke, kc), ((1.5 * s, -2.2 * s, .9), (0, 0, .7), ke * fe, fc or kc), ((-1.35 * s, 1.2, 1.7), (0, 0, .8), re, rc), ((1.35 * s, 1.2, 1.5), (0, 0, .8), re, rc)]
def mirrored(ke, kc, re, rc):
    return [((.35, .75, 2.45), (0, 0, .7), ke * .35, kc), ((-.95, 2 * YM + 1.55 - .95, 2.30), (0, 2 * YM, .75), ke, kc), ((-1.2, 1.3, 1.9), (0, 0, .8), re, rc), ((1.0, 2 * YM + .5, .8), (0, 2 * YM, .8), re * .35, rc)]
SAD, MAD = ('room', 'mirror'), ('room', 'mirror')
# frame of the cut: sets, who, fog, ambient, lights, camera(u) -> position, target, lens, roll
SHOTS = {
    0:   (SAD, 'S', (.05, .07, .10), (.13, .16, .21), mirrored(105, COLD, 40, BLUE), lambda u: ((.55 - .03 * u, 1.18 - .12 * u, 1.10), (-.02, YM, .86), 33, 0)),
    46:  (('room',), 'S', (.05, .07, .10), (.13, .16, .21), front(120, COLD, 60, BLUE), lambda u: orb(-9 + 4 * u, 1.55 - .10 * u, .86, .88, 34, 0)),
    78:  (('room',), 'S', (.05, .07, .10), (.13, .16, .21), front(120, COLD, 60, BLUE), lambda u: orb(4 - 4 * u, .92 - .10 * u - .34 * max(0, u - .70) / .3, .92, 1.00, 32, 0)),
    105: (MAD, 'J', (.10, .02, .03), (.26, .06, .08), mirrored(185, CREAM, 170, RED), lambda u: ((.90 - .06 * u, 1.04 - .08 * u, 1.02), (.20, YM, .93), 35, 3 - 4 * u)),
    127: (('room',), 'J', (.10, .02, .03), (.26, .06, .08), front(185, CREAM, 260, RED), lambda u: orb(5 - 10 * u, 1.08 - .12 * u, .84, .93, 32, -3 + 5 * u)),
    149: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(215, SUN, 330, PINK), lambda u: orb(-10 + 9 * u, 1.72 - .20 * u, .58, .99, 33, -3 + 3 * u)),
    171: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(215, SUN, 330, PINK), lambda u: orb(12 - 10 * u, 1.66 - .16 * u, .70, .99, 33, 3 - 3 * u)),
    193: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(215, SUN, 240, PINK), lambda u: orb(-5 + 8 * u, 1.70 - .12 * u, .80, .96, 33, 0)),
    215: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(215, SUN, 240, PINK), lambda u: orb(6 - 8 * u, 1.86 - .10 * u, .62, .98, 32, -4 + 5 * u, .06)),
    237: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(225, SUN, 330, PINK), lambda u: orb(-24 + 12 * u, .84 - .10 * u, .98, 1.03, 33, -6 + 6 * u, .17)),
    259: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(215, SUN, 330, PINK), lambda u: orb(9 - 9 * u, 1.18 - .08 * u, .56, lerp(.72, .92, smooth(u * 1.4)), 32, 2)),
    281: (('beach', 'sunset'), 'J', (.95, .52, .36), (.40, .27, .25), front(225, SUN, 360, PINK, 1.15), lambda u: orb(-13 + 26 * u, 2.15 - .25 * u, .26, .70, 27, -5 + 10 * u)),
    325: (('beach', 'sunset'), 'SJ', (.95, .52, .36), (.40, .27, .25), front(230, SUN, 330, PINK, 1.2), lambda u: orb(-3 + 6 * u, 2.12 - .12 * u, .62, .88, 29, 0, -.07)),
    369: (('beach', 'night'), 'J', (.03, .03, .08), (.13, .12, .22), front(205, CREAM, 330, (1, .35, .55), 1, .2, BLUE), lambda u: orb(-9 + 9 * u, 1.62 - .16 * u, .52, .96, 31, 3 - 3 * u)),
    391: (('beach', 'night'), 'J', (.03, .03, .08), (.13, .12, .22), front(205, CREAM, 360, (1, .62, .25), 1, .2, BLUE), lambda u: orb(7 - 7 * u, 1.66 - .24 * smooth(u), .50, 1.00, 31, -3 + 3 * u)),
}
assert list(SHOTS) == CUTF, 'cameras and poses must cut together'
SPOT = {('S', 325): (-.40, .02), ('J', 325): (.25, .10)}     # side by side
BURSTS = [(369, -3.2, 13.5, 3.6, (1, .75, .25)), (376, 4.0, 17, 3.0, (1, .25, .30)), (380, -.5, 21, 4.0, (.55, .8, 1)), (386, -5.0, 19, 3.0, (1, .4, .8)), (391, 2.6, 15.5, 4.4, (1, .82, .35)), (396, -4.4, 16, 3.8, (.45, 1, .75)), (402, 1.2, 22, 4.4, (1, .35, .25)), (407, 5.0, 18, 3.2, (.6, .7, 1)), (411, -2.0, 18.5, 4.4, (1, .85, .5))]


def cut_at(f):
    c = max(x for x in CUTF if x <= f); i = CUTF.index(c); return c, (f - c) / ((CUTF[i + 1] if i + 1 < len(CUTF) else FRAMES) - c)


def fireworks(bursts, rnd):
    """(frame, x, z, radius, colour): each one opens, sags and fades by itself. -> objects"""
    out = []
    m = bpy.data.materials.new('spark5'); nt = m.node_tree; nt.nodes.clear(); oi, em, tr, mx, o = (nt.nodes.new(n) for n in ('ShaderNodeObjectInfo', 'ShaderNodeEmission', 'ShaderNodeValToRGB', 'ShaderNodeMath', 'ShaderNodeOutputMaterial')); nt.nodes.remove(tr); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = 1.6
    nt.links.new(oi.outputs['Color'], em.inputs[0]); nt.links.new(oi.outputs['Alpha'], mx.inputs[0]); nt.links.new(mx.outputs[0], em.inputs[1]); ad, tp = nt.nodes.new('ShaderNodeAddShader'), nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tp.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'      # light only: a dying rocket must not leave black lines
    for k, (f0, x, z, r, col) in enumerate(bursts):
        P = []
        for i in range(64):
            t = i * 2.39996; h = 1 - 2 * (i + .5) / 64; q = math.sqrt(1 - h * h); d = V3((math.cos(t) * q, math.sin(t) * q * .3, h)); s = d.cross(V3((0, 1, 0))).normalized() * .035; a, b = d * .45, d * rnd.uniform(.88, 1.05); P.append(([tuple(a), tuple(b + s), tuple(b + d * .05), tuple(b - s)], [(0, 1, 2, 3)]))
        b_ = ps1.obj(f'burst{k}', P, m, loc=(x, 34, z)); b_.color = (*col, 1); out.append(b_)
        for f in range(max(0, int(f0) - 2), int(f0) + 36):
            age = f - .5 - f0
            if -2 < age < 34:
                g = max(.001, r * (1 - math.exp(-age * .22))) if age > 0 else .001; b_.scale = (g,) * 3; b_.location.z = z - .0016 * max(0, age) ** 2; b_.color = (*[c * max(0, 1 - max(0, age - 6) / 24) for c in col], max(0, 1 - max(0, age - 6) / 24) if age > 0 else 0); [b_.keyframe_insert(p, frame=f) for p in ('scale', 'location', 'color')]
    return out


def build_sets():
    sc = bpy.context.scene; ps1.CUR = sc; out = {}; rnd = random.Random(6); mat, obj, box, loft, sph = ps1.mat, ps1.obj, ps1.box, ps1.loft, ps1.sphere; glow = lambda n, c, s, fog=.3: mat(n, None, (0, 0, 0), emit=c, emit_strength=s, fog=fog)
    def group(name, fn):
        before = set(sc.objects); fn(); out[name] = [o for o in sc.objects if o not in before]
    def text(name, s, loc, size, m, rot):
        cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.space_line = .95; cu.materials.append(m)
        o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o
    wall, wood, white, dark = mat('r5_wall', None, (.21, .25, .30)), mat('r5_wood', 'wood', (.62, .46, .36), scale=1.1), mat('r5_white', None, (.62, .62, .64)), mat('r5_dark', None, (.05, .05, .06))
    def room():
        obj('r5_floor', [box(3.6, 3.6, .1, (0, 1.0, -.05))], wood); obj('r5_walls', [box(.1, 3.6, 2.7, (sx * 1.75, 1.0, 1.35)) for sx in (-1, 1)] + [box(3.6, .1, 2.7, (0, 2.75, 1.35)), box(3.6, 3.6, .1, (0, 1.0, 2.72))], wall); obj('r5_skirt', [box(3.5, .04, .12, (0, 2.68, .06))], white)
        obj('r5_window', [box(.78, .03, 1.0, (.82, 2.69, 1.55))], glow('r5_night', (.13, .22, .46), .55)); obj('r5_bars', [box(.88, .06, .06, (.82, 2.67, z)) for z in (1.03, 1.55, 2.07)] + [box(.06, .06, 1.1, (.82 + x, 2.67, 1.55)) for x in (-.41, 0, .41)], white)
        obj('r5_bed', [(*box(1.25, 1.5, .32, (-.95, 1.85, .16)), 0), (*box(1.2, 1.46, .16, (-.95, 1.85, .40)), 1), (*box(1.22, .9, .05, (-.95, 1.55, .50)), 2), (*box(.7, .34, .14, (-.95, 2.38, .54)), 1), (*box(1.3, .08, .85, (-.95, 2.62, .42)), 0)], [wood, white, mat('r5_blanket', None, (.10, .13, .24))])
        obj('r5_poster', [box(.62, .02, .86, (-.42, 2.68, 1.62))], mat('r5_paper', None, (.60, .54, .42))); text('r5_say', 'NO PAIN\nNO TUNA', (-.42, 2.66, 1.62), .20, mat('r5_ink', None, (.45, .03, .03)), (90, 0, 0))
        obj('r5_dumbbell', [box(.16, .026, .026, (-.62, -.18, .045))] + [box(.045, .09, .09, (-.62 + sx * .075, -.18, .045)) for sx in (-1, 1)], mat('r5_pink', None, (.80, .25, .42)), rot=(0, 0, R(14)))
        obj('r5_pizza', [box(.42, .42, .05, (.95, .55, .025)), box(.42, .03, .40, (.95, .78, .20))], mat('r5_card', None, (.50, .36, .22)), rot=(0, 0, R(-9))); obj('r5_bulb', [sph(.05, 8, 6, (0, .55, 2.35)), box(.012, .012, .34, (0, .55, 2.55))], glow('r5_bulb', (1, .95, .85), 1.2))
    def mirror():
        w, z0, z1 = .60, .06, 1.78; y = YM - .05; obj('m5_wall', [box(1.8 - w, .08, 2.7, (sx * (1.8 + w) / 2, y, 1.35)) for sx in (-1, 1)] + [box(2 * w, .08, 2.7 - z1, (0, y, (2.7 + z1) / 2)), box(2 * w, .08, z0, (0, y, z0 / 2))], wall)
        obj('m5_frame', [box(.07, .14, z1 - z0 + .10, (sx * (w + .02), YM - .02, (z0 + z1) / 2)) for sx in (-1, 1)] + [box(2 * w + .11, .14, .07, (0, YM - .02, z)) for z in (z0, z1)], mat('m5_gold', None, (.42, .30, .14)))
    def beach():
        nx, ny = 26, 22; V = [((i / nx - .5) * 26 + rnd.uniform(-.2, .2), -4 + j / ny * 8.2 + rnd.uniform(-.1, .1), rnd.uniform(-.035, 0) if math.hypot((i / nx - .5) * 26, -4 + j / ny * 8.2) > 1.1 else 0) for j in range(ny + 1) for i in range(nx + 1)]
        F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; o = obj('b5_sand', [(V, [t for a, b, c, d in F for t in ((a, b, c), (a, c, d))])], mat('b5_sand', None, (.36, .255, .19))); obj('b5_wet', [box(30, 1.5, .02, (0, 3.6, .000))], mat('b5_wet', None, (.24, .17, .16), emit=(.10, .05, .05)))
        nx, ny = 44, 60; V = [((i / nx - .5) * (14 + j * 1.6), 4.0 + (j / ny) ** 1.7 * 41, .03 + rnd.uniform(0, .10) * min(1, .3 + j / 10)) for j in range(ny + 1) for i in range(nx + 1)]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        obj('b5_sea', [(V, [t for a, b, c, d in F for t in ((a, b, c), (a, c, d))])], mat('b5_sea', None, (.10, .20, .30), emit=(.030, .030, .055), fog=.55)); foam = mat('b5_foam', None, (.85, .80, .80), emit=(.16, .11, .12), fog=.4)
        for k, (y, w, h) in enumerate(((3.55, .40, .02), (4.6, .30, .10), (6.4, .34, .16), (9.0, .40, .20))):
            n = 40; top = [((i / n - .5) * 24, rnd.uniform(-w, w) * .5) for i in range(n + 1)]; V = [(x, d, h) for x, d in top] + [(x, d + w * rnd.uniform(.5, 1.2), h * .5) for x, d in top] + [(x, d - .03, 0) for x, d in top]; obj(f'b5_foam{k}', [(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [(2 * n + 2 + i, 2 * n + 3 + i, i + 1, i) for i in range(n)])], foam, loc=(0, y, .02))
        obj('b5_cape', [(ps1.jitter(loft([(-1, 7, 2), (1.6, 5, 1.4), (2.6, 2, .6)], 9)[0], .4, 2), loft([(-1, 7, 2), (1.6, 5, 1.4), (2.6, 2, .6)], 9)[1])], mat('b5_cape', None, (.10, .07, .09), fog=.5), loc=(-13, 40, 0))
        for q, (x, y, h, lean) in enumerate(((-2.5, 3.0, 3.3, .5), (3.3, 4.4, 3.8, -.7))):                                                       # palms
            P = [ps1.tube([(0, 0, -.1), (lean * .25, 0, h * .4), (lean * .7, 0, h * .75), (lean * 1.2, 0, h)], [.11, .085, .07, .06], 6)]; L = []
            for a in range(9):
                t = a * 2 * math.pi / 9 + rnd.uniform(-.2, .2); c, s_ = math.cos(t), math.sin(t); pts = [(lean * 1.2 + c * r, s_ * r, h + z) for r, z in ((0, .04), (.45, .20), (.95, .06), (1.35, -.42))]; V = []
                for (px, py, pz), w in zip(pts, (.05, .17, .15, .01)):
                    V += [(px - s_ * w, py + c * w, pz - .05), (px, py, pz), (px + s_ * w, py - c * w, pz - .05)]
                L.append((V, [f for i in range(3) for f in ((i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4))]))
            obj(f'b5_trunk{q}', P, mat('b5_trunk', None, (.17, .10, .07)), loc=(x, y, 0)); obj(f'b5_leaves{q}', L, mat('b5_leaves', None, (.06, .11, .05)), loc=(x, y, 0))
    def sunset():
        backdrop('sunset5', (.30, .38, .66), (1.0, .50, .26)); obj('u5_sun', [([(math.cos(k * math.pi / 14) * 3.1 + 2.6, 43.5, math.sin(k * math.pi / 14) * 3.1 + 2.7) for k in range(28)], [tuple(range(28))])], glow('u5_sun', (1, .86, .50), 1.3, 0)); P = []
        for i in range(70):
            y = 5 + 36 * rnd.random() ** 1.3; w = rnd.uniform(.15, .5) * (.5 + y * .06); x = 2.6 * y / 43.5 + rnd.gauss(0, .15 + y * .028); P.append(([(x - w, y, .15), (x + w, y, .15), (x + w * .6, y + .05 * y ** .5, .15), (x - w * .6, y + .05 * y ** .5, .15)], [(0, 1, 2, 3)]))
        obj('u5_glitter', P, glow('u5_glitter', (1, .66, .34), 1.0, 0)); P = []
        for i in range(8):
            cx, cz = rnd.uniform(-14, 14), rnd.uniform(7, 21)
            for k in range(4):
                P.append(sph(rnd.uniform(.5, 1.0), 7, 5, (cx + k * 1.3 - 2, 43 + k * .1, cz + rnd.uniform(-.15, .15)), .6, .28))
        obj('u5_clouds', P, glow('u5_clouds', (1, .56, .46), .82, 0))
    def night():
        backdrop('night5', (.012, .014, .045), (.13, .07, .20), stars=90)
    for f in (room, mirror, beach, sunset, night):
        group(f.__name__, f)
    out['night'] += fireworks(BURSTS, rnd)
    return out


def build():
    sc = bpy.context.scene; sc.name = 'GlowUpCat'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES; sc.eevee.taa_render_samples = 3; r.use_motion_blur = True; r.motion_blur_shutter = .30; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'; sc.world = None
    for k, v in (('fog_color', [0., 0, 0]), ('fog_near', 8.), ('fog_far', 75.), ('ambient', [.1, .1, .1]), ('flash', 0.), ('flash_color', [1., 1, 1])):
        sc[k] = v
    S = build_sets(); who, action = {}, {}; empty = lambda n, **k: ps1.empty(n, **k); glass = empty('through_the_mirror', loc=(0, 2 * YM, 0)); glass.scale = (1, -1, 1)
    for tag, kind in (('S', 'skinny'), ('J', 'jacked')):
        c = buff.build(kind, sc.collection); d = Poser(kind); root = empty('root' + tag); c['rig'].parent = root
        def gaze(b, tag=tag):
            f = b * FPB; c_, u = cut_at(f); x, y = SPOT.get((tag, c_), (0, 0)); p = SHOTS[c_][-1](u)[0]
            return 0. if c_ in (0, 105) else R(78) if tag == 'S' and c_ == 325 and f < 325 + 13 else math.atan2(p[0] - x, y - p[1])
        d.gaze = gaze; d.armover = 0; check(d, FRAMES); d.bake(c['rig'], FPS, FRAMES); twin = c['rig'].copy(); sc.collection.objects.link(twin); twin.parent = glass; copies = []
        for n in ('body', 'head', 'shorts', 'chain', 'shades'):
            if n in c:
                o = c[n].copy(); sc.collection.objects.link(o); o.parent = twin; o.modifiers['Armature'].object = twin; copies.append((n, o))
        who[tag] = (c, root, copies, twin)
    room2 = []
    for o in S['room']:
        q = o.copy(); sc.collection.objects.link(q); q.parent = glass; room2.append(q)
    lamps = []
    for i in range(4):
        ld = bpy.data.lights.new(f'light{i}', 'SPOT'); ld.spot_size = R(62); ld.spot_blend = .8; ld.shadow_soft_size = (.10, .4, .10, .10)[i]; ld.use_shadow = i < 2; ld.specular_factor = 0; o = bpy.data.objects.new(f'light{i}', ld); sc.collection.objects.link(o); lamps.append(o)
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cam.rotation_mode = 'QUATERNION'; pq = None
    keysJ, keysS, slip = who['J'][0]['body'].data.shape_keys, who['S'][0]['body'].data.shape_keys, who['J'][0]['shades'].data.shape_keys; K = lambda o, p, f, v: (setattr(o, p, v), o.keyframe_insert(p, frame=f))
    for f in range(1, FRAMES + 2):
        t = min(f - .5, FRAMES - .5); c, u = cut_at(t); names, tags, fog, amb, rig4, camf = SHOTS[c]; q = t / FPB - DROP; beat = q >= 0; k = thump(q) if beat and q < 27.2 else 0; pos, tgt, lens, roll = camf(u); pos, tgt = V3(pos), V3(tgt)
        pos = tgt + (pos - tgt) * (1 - .050 * k); sh = V3((math.sin(t * 6.3), 0, math.sin(t * 8.1 + 1))) * (.007 * k if beat else 0) + (V3() if beat else V3((math.sin(t * .13), 0, math.sin(t * .17 + 1))) * .006); pos += sh; tgt += sh
        qn = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion(); qn = -qn if pq and pq.dot(qn) < 0 else qn; pq = qn; K(cam, 'location', f, pos); K(cam, 'rotation_quaternion', f, qn); K(cd, 'lens', f, lens)
        for o, (_, _, e, col) in zip(lamps, rig4):
            K(o.data, 'energy', f, e * 1.3 * (1 + .30 * k) * (1 if beat or int(t * 1.7) % 23 else .45)); K(o.data, 'color', f, col)                       # the bedroom bulb flickers
        kb = keysJ.key_blocks; K(kb['pump'], 'value', f, .30 + .75 * k); side = int(q * 2) % 2 if 2 <= q < 4 else -1; pop = max(0, math.sin(math.pi * min(1, (q * 2 % 1) * 1.5)))      # pecs take turns, two per kick
        K(kb['pecL'], 'value', f, 1.35 * pop if side == 0 else .5 * k); K(kb['pecR'], 'value', f, 1.35 * pop if side == 1 else .5 * k); a = t - 52 if t < 200 else t - 341; K(keysS.key_blocks['flop'], 'value', f, (smooth(a / 4) * (1 + .55 * math.exp(-a / 9) * math.sin(a * 1.15))) if 0 < a < 24 or t > 341 else 0)
        K(slip.key_blocks['slip'], 'value', f, smooth((t - 402) / 5))
        for i, o in enumerate(x for x in S['beach'] if 'foam' in x.name):
            o.location.y += .012 * math.sin(t * .055 + i * 1.7); o.keyframe_insert('location', frame=f)
        if t - .5 in CUTF:
            for p, v in (('fog_color', list(fog)), ('ambient', list(amb))):
                sc[p] = v; sc.keyframe_insert(f'["{p}"]', frame=f)
            for o, (p, g, _, _) in zip(lamps, rig4):
                K(o, 'location', f, p); K(o, 'rotation_euler', f, (V3(g) - V3(p)).to_track_quat('-Z', 'Y').to_euler())
            for n, obs in S.items():
                for o in obs:
                    K(o, 'hide_render', f, n not in names)
            for o in room2:
                K(o, 'hide_render', f, 'mirror' not in names)
            for tag, (c5, root, copies, _) in who.items():
                K(root, 'location', f, (*SPOT.get((tag, c), (0, 0)), 0)); bare = c < 149          # shades go on at the beach
                for n in ('body', 'head', 'shorts', 'chain', 'shades'):
                    if n in c5:
                        K(c5[n], 'hide_render', f, tag not in tags or (n == 'shades' and bare))
                for n, o in copies:
                    K(o, 'hide_render', f, tag not in tags or 'mirror' not in names or (n == 'shades' and bare))
    held = {c for c in CUTF if c} | {FRAMES}; free = {cam, cd, keysJ, keysS, slip, *(w[0]['rig'] for w in who.values()), *(o for o in S['beach'] if 'foam' in o.name), *(o for o in S['night'] if 'burst' in o.name)}
    for idb in {*bpy.data.objects, *bpy.data.lights, *bpy.data.shape_keys, cd, sc}:                      # frame c is the last one before a cut: hold it, nothing smears across an edit
        if idb.animation_data and idb.animation_data.action:
            for lay in idb.animation_data.action.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = 'LINEAR' if idb in free and fc.data_path != 'hide_render' and round(kp.co.x) not in held else 'CONSTANT'


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
