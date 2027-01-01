"""Second video: the cat alone, no text. Eight low-poly places, one per move, cut on the beat of the 200 BPM song.
Usage: python scene2.py out.blend"""
import math, os, random, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
import bpy
from mathutils import Vector as V3, Matrix
import ps1, sets                                            # the knight video's low-poly kit
from cat import build_cat
from truedance import TrueDance, BEATS, CUTS, check, kick, smooth

FPS, FRAMES = 30, 396                                       # 22 beats of 0.6 s; every kick is exactly 9 frames
beat = lambda f: (f - 1 + .5) * BEATS / FRAMES
frame_of = lambda b: round(b * FRAMES / BEATS) + 1
lerp = lambda a, b, t: a + (b - a) * t
R = math.radians

# per shot: set, fog colour / near / far, ambient, key colour+energy, rim colour+energy, camera(u) -> az, dist, cam z, target z, lens, roll
SHOTS = {
    0:  ('tunnel', (.02, .05, .07), 3, 16, (.10, .13, .15), ((1, .93, .85), 170), ((.15, .75, 1), 300), lambda u: (6 - 10 * u, 1.75 - .15 * u, .42, .56, 28, -3 + 5 * u)),
    2:  ('space', (.05, .02, .12), 9, 60, (.13, .10, .22), ((1, .95, .95), 150), ((.65, .25, 1), 330), lambda u: (-14 + 10 * u, 1.72, .22, .56, 27, 5 - 6 * u)),
    4:  ('desert', (.75, .28, .12), 7, 55, (.30, .19, .17), ((1, .80, .58), 175), ((1, .35, .10), 380), lambda u: (12 - 9 * u, 1.70 - .1 * u, .26, .58, 27, -4 + 3 * u)),
    6:  ('street', (.42, .55, .70), 9, 60, (.38, .40, .44), ((1, .97, .90), 190), ((1, .95, .85), 120), lambda u: (-5, 1.70, .46, .52, 28, 0)),
    7:  ('street', (.42, .55, .70), 9, 60, (.38, .40, .44), ((1, .97, .90), 190), ((1, .95, .85), 120), lambda u: (-5 + 3 * u, 1.45 - .50 * u, .56 + .08 * u, .60 + .14 * u, 28, -7 * u)),
    8:  ('temple', (.86, .86, .88), 12, 130, (.34, .34, .35), ((1, 1, 1), 210), ((1, 1, 1), 200), lambda u: (lerp(-10, 6, u), lerp(.40, 1.72, smooth(u * 1.35) ** .8), lerp(.80, .20, smooth(u * 1.35)), lerp(.93, .56, smooth(u * 1.35)), lerp(20, 27, u), lerp(9, -2, smooth(u * 1.2)))),
    12: ('door', (.015, .015, .02), 3, 12, (.035, .035, .04), ((1, 1, 1), 250), ((1, 1, 1), 520), lambda u: (-15 + 8 * u, 1.62, .22, .58, 27, 3 - 3 * u)),
    16: ('castle', (.82, .82, .84), 14, 90, (.36, .36, .37), ((1, 1, 1), 210), ((1, 1, 1), 160), lambda u: (13 - 16 * u, 1.55 - .1 * u, .24, .57, 26, -5 + 8 * u)),
    20: ('field', (.55, .56, .58), 3.5, 26, (.26, .26, .27), ((1, 1, 1), 190), ((1, 1, 1), 230), lambda u: (-8 + 10 * u, 1.62 - .12 * u, .34, .60, 27, 2)),
}


def shot(b, cuts=CUTS, beats=BEATS):
    b %= beats; c = max(x for x in cuts if x <= b + 1e-9); i = cuts.index(c); end = cuts[i + 1] if i + 1 < len(cuts) else beats
    return c, (b - c) / (end - c)


def backdrop(name, top, bottom, stars=0, y=45, h=210):
    """Emissive gradient sky card behind the set."""
    n = 420; rnd = random.Random(3); px = []
    for j in range(n):
        t = min(1, max(0, (j / (n - 1) - .484) / .15)); px += [c for _ in range(n) for c in (*[lerp(a, b, t) for a, b in zip(bottom, top)], 1)]
    for _ in range(stars):
        k = 4 * (rnd.randrange(int(n * .47), int(n * .75)) * n + rnd.randrange(n)); v = rnd.uniform(.5, 1); px[k:k + 3] = [v, v, 1]
    im = bpy.data.images.new('sky_' + name, n, n); im.pixels.foreach_set(px); im.pack(); m = bpy.data.materials.new('sky_' + name); nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest' if stars else 'Linear'; e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new('sky_' + name); me.from_pydata([(-h, y, -h / 2 + 2), (h, y, -h / 2 + 2), (h, y, h / 2 + 2), (-h, y, h / 2 + 2)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    me.uv_layers.new().data.foreach_set('uv', (0, 0, 1, 0, 1, 1, 0, 1)); ob = bpy.data.objects.new('sky_' + name, me); bpy.context.scene.collection.objects.link(ob); return ob


def build_sets():
    """name -> objects. Everything stands around the origin; only the live set is rendered."""
    sc = bpy.context.scene; ps1.CUR = sc; out = {}; mat, obj, box, loft = ps1.mat, ps1.obj, ps1.box, ps1.loft; S = sets.sm(); rnd = random.Random(8)
    def group(name, fn):
        before = set(sc.objects); fn(); out[name] = [o for o in sc.objects if o not in before]
    glow = lambda n, c, s: mat(n, None, (0, 0, 0), emit=c, emit_strength=s, fog=.5)
    def ring(r0, r1, y, d, zc, n=8):
        V, F = [], []
        for yy, r in ((y, r0), (y, r1), (y + d, r1), (y + d, r0)):
            V += [(math.cos(math.pi / n + 2 * math.pi * k / n) * r, yy, zc + math.sin(math.pi / n + 2 * math.pi * k / n) * r) for k in range(n)]
        for a in range(4):
            c = (a + 1) % 4; F += [(a * n + k, a * n + (k + 1) % n, c * n + (k + 1) % n, c * n + k) for k in range(n)]
        return V, F
    def tunnel():
        wall = mat('t_wall', 'metal_dark', (.55, .62, .70), scale=.8)
        obj('t_floor', [box(3.4, 24, .1, (0, 8, -.05))], mat('t_floor', 'metal', (.34, .38, .42), scale=.9))
        for i in range(12):
            y = -2.2 + i * 1.5; obj(f't_ring{i}', [ring(1.55, 1.9, y, .9, 1.05)], wall); obj(f't_glow{i}', [ring(1.60, 1.72, y + 1.05, .10, 1.05)], glow('t_cyan', (.10, .75, 1), 1.5) if i % 3 else glow('t_orange', (1, .38, .06), 1.7))
        obj('t_end', [box(5, .1, 5, (0, 15, 1))], glow('t_end', (.25, .75, 1), .8))
        for o in sc.objects:
            o.visible_shadow = not o.name.startswith('t_ring')          # the key light shines through the ceiling
    def space():
        backdrop('space', (.02, .01, .07), (.30, .06, .42), stars=1100)
        V, F = loft([(-1.6, .3, .3), (-.5, 1.5, 1.4), (-.06, 2.3, 2.2), (0, 2.35, 2.25)], 9); V = ps1.jitter(V, .10, 2, (1, 1, 0)); obj('s_rock', [(V, F)], mat('s_rock', 'rock', (.95, .75, 1.25), scale=.9))
        obj('s_planet', [ps1.sphere(6.5, 14, 9, (7.5, 34, 13))], mat('s_planet', 'mud', (3.6, 1.7, 3.2), scale=.10, emit=(.10, .03, .12), fog=.35), smooth=False)
        o = obj('s_ring', [ring(8.2, 11.0, 0, .05, 0, 28)], mat('s_ring', None, (.75, .5, .9), emit=(.35, .2, .45), fog=.35), loc=(7.5, 34, 13), rot=(R(72), R(22), 0))
        for i in range(16):
            sets.rock(f's_ast{i}', (rnd.uniform(-9, 9), rnd.uniform(6, 22), rnd.uniform(-2, 11)), rnd.uniform(.15, .7), mat('s_rock', 'rock'), seed=i)
    def desert():
        backdrop('desert', (.34, .07, .22), (1.0, .42, .10)); h = sets.hfield(3, .8, .16); sand = mat('d_sand', 'mud', (3.3, 1.85, 1.0), scale=.35)
        sets.terrain('d_ground', (70, 50), (34, 26), sand, h=lambda x, y: h(x, y) * min(1, max(0, math.hypot(x, y) - 2.2) / 5), center=(0, 18))
        obj('d_sun', [([(math.cos(k * math.pi / 9) * 7.5, 43, 7 + math.sin(k * math.pi / 9) * 7.5) for k in range(18)], [tuple(range(18))])], glow('d_sun', (1, .80, .30), 1.25))
        for i, (x, y, r, hh) in enumerate(((-12, 30, 5, 7), (13, 33, 6, 9), (-22, 36, 6, 6), (6, 38, 3, 5))):
            V, F = loft([(-1, r, r * .8), (hh * .75, r * .72, r * .6), (hh, r * .68, r * .55)], 7); obj(f'd_mesa{i}', [(ps1.jitter(V, .35, i, (1, 1, 0)), F)], mat('d_mesa', 'rock', (2.0, .75, .55), scale=.2), loc=(x, y, 0))
        cg = mat('d_cactus', 'grass', (1.1, 1.3, .9), scale=1.2)
        for i, (x, y, s) in enumerate(((-2.3, 3.6, 1.5), (2.5, 5.2, 1.8), (-4.6, 9, 2.2), (5.2, 10, 2.0), (1.4, 12, 2.0))):
            P = [loft([(-.3, .13, .13), (.9, .14, .14), (1.06, .05, .05)], 6)]
            for sx, z in ((1, .42), (-1, .56)):
                P.append(ps1.tube([(0, 0, z), (sx * .28, 0, z + .02), (sx * .32, 0, z + .34)], [.075, .08, .05], 6))
            obj(f'd_cactus{i}', P, cg, loc=(x, y, 0), scale=(s,) * 3)
    def street():
        backdrop('street', (.16, .38, .80), (.62, .80, .95)); obj('r_road', [box(60, 60, .1, (0, 20, -.05))], mat('r_road', 'rock', (1.35, 1.35, 1.4), scale=.35))
        for i, (x, y, a) in enumerate(((-4.6, 5, 62), (4.8, 5.5, -62), (-6.2, 11.5, 75), (6.4, 12, -75), (-2.6, 17, 8), (3.6, 18.5, -6))):
            sets.house(f'r_house{i}', (x, y, 0), a, S, w=4.6, d=4, h=3.2, seed=i, lit=False)
        for i, (x, y) in enumerate(((-2.3, 3.2), (2.4, 3.6))):
            obj(f'r_barrel{i}', [loft([(0, .22, .22), (.3, .28, .28), (.6, .22, .22)], 8)], S['wood'], loc=(x, y, 0))
    def temple():
        backdrop('temple', (.55, .55, .56), (.98, .98, .98)); st = mat('e_stone', 'stone', (.30, .30, .31), scale=.35); dk = mat('e_dark', 'stone', (.05, .05, .05), scale=.35)
        obj('e_plaza', [box(60, 50, .1, (0, 18, -.05))], mat('e_plaza', 'tile', (2.0, 2.0, 2.0), scale=.45))
        P = [box(22 - i * 1.0, 6, .35, (0, 15 + i * .5, .17 + i * .35)) for i in range(4)] + [box(18, 4, .9, (0, 17, 8.3))]
        P += [loft([(1.4, .62, .62, x, 15.6), (1.7, .5, .5, x, 15.6), (7.4, .42, .42, x, 15.6), (7.9, .62, .62, x, 15.6)], 8) for x in (-7.7, -5.5, -3.3, -1.1, 1.1, 3.3, 5.5, 7.7)]
        P.append(([(-9.6, 14.8, 8.75), (9.6, 14.8, 8.75), (0, 14.8, 12.2), (-9.6, 19, 8.75), (9.6, 19, 8.75), (0, 19, 12.2)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2), (3, 5, 4)])); obj('e_temple', P, st); obj('e_inside', [box(17, .4, 7, (0, 18, 4.5))], dk)
    def door():
        w = mat('f_wall', 'wood', (.16, .16, .17), scale=.6); obj('f_floor', [box(12, 16, .1, (0, 3, -.05))], mat('f_floor', 'tile', (.55, .55, .55), scale=.55))
        obj('f_wall', [box(6, .3, 7, (-3.75, 2.6, 3.5)), box(6, .3, 7, (4.55, 2.6, 3.5)), box(3, .3, 4, (.4, 2.6, 4.6))], w)      # centred as seen from this shot's camera
        obj('f_frame', [box(.16, .5, 2.7, (-.72, 2.5, 1.3)), box(.16, .5, 2.7, (1.52, 2.5, 1.3)), box(2.5, .5, .2, (.4, 2.5, 2.68))], mat('f_frame', 'wood', (1.3, 1.3, 1.3), scale=1))
        obj('f_hall', [box(9, .1, 7, (0, 5, 2))], glow('f_light', (.95, .95, .97), .95))
    def castle():
        backdrop('castle', (.60, .60, .61), (.98, .98, .98)); h = sets.hfield(5, .7, .12); sets.terrain('g_ground', (80, 60), (40, 30), mat('g_ground', 'grass', (2.3, 2.3, 2.3), scale=.5), h=lambda x, y: h(x, y) * min(1, max(0, math.hypot(x, y) - 2.5) / 6), center=(0, 22))
        sets.castle('g_castle', (-3.5, 30, -.4), .52, S, seed=6)
        for i in range(5):
            sets.dead_tree(f'g_tree{i}', ((-1) ** i * rnd.uniform(4, 9), rnd.uniform(8, 18), 0), rnd.uniform(3, 5), S['bark'], seed=i + 5)
    def field():
        backdrop('field', (.42, .43, .45), (.80, .81, .83)); h = sets.hfield(9, .9, .10); sets.terrain('h_ground', (70, 50), (36, 28), mat('h_ground', 'grass', (1.4, 1.4, 1.4), scale=.5), h=lambda x, y: h(x, y) * min(1, max(0, math.hypot(x, y) - 2.2) / 5), center=(0, 18))
        for i in range(24):
            sets.dead_tree(f'h_tree{i}', ((-1) ** i * rnd.uniform(1.9 + i * .10, 4.5 + i * .4), 3.2 + i * .75, -.1), rnd.uniform(3.2, 6), S['bark'], seed=i + 40)
        for i in range(9):
            sets.grave(f'h_grave{i}', (rnd.uniform(-4, 4), rnd.uniform(3, 9), 0), S['stone'], seed=i, kind='cross' if i % 2 else 'stone')
    for f in (tunnel, space, desert, street, temple, door, castle, field):
        group(f.__name__, f)
    return out


def light(name, loc, tgt, energy, size, angle, shadow):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.spot_size = R(angle); ld.spot_blend = .8; ld.shadow_soft_size = size; ld.use_shadow = shadow; ld.specular_factor = 0; ld.energy = energy
    o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (V3(tgt) - V3(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def pulse2(b, u):
    """(light pulse, camera punch-in, camera shake) for the second video."""
    k = kick(b) if not 7 <= b < 8 else 0; return k, (0 if 8 <= b < 8.16 else (.030 if b < 8 else .055) * k), .007 * k * (b >= 8)


def nose2(d, b, c, u, tz):
    """The drop starts nose to nose: follow the head until the pull-back is done."""
    if c != 8:
        return V3()
    h = d.pose(b)['head'] @ V3((0, .06, .0)); return V3((h.x, 0, h.z - tz)) * (1 - smooth((u - .30) * 1.8))


def build(title='TrueDanceCat', Dancer=TrueDance, shots=SHOTS, cut_beats=CUTS, FRAMES=FRAMES, make_sets=build_sets, pulse=pulse2, follow=nose2):
    BEATS = Dancer.beats; beat = lambda f: (f - 1 + .5) * BEATS / FRAMES; frame_of = lambda b: round(b * FRAMES / BEATS) + 1; live = lambda b: shot(b, cut_beats, BEATS)
    sc = bpy.context.scene; sc.name = title
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES
    sc.eevee.taa_render_samples = 4; r.use_motion_blur = True; r.motion_blur_shutter = .34; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'
    sc.world = None                                        # sky cards do the job; world lighting tripled the render time
    for k, v in (('fog_color', [0., 0, 0]), ('fog_near', 1.), ('fog_far', 10.), ('ambient', [0., 0, 0]), ('flash', 0.), ('flash_color', [1., 1, 1])):
        sc[k] = v
    cat, rig = build_cat(sc.collection); d = Dancer(); d.gaze = lambda b: R(shots[live(b)[0]][-1](live(b)[1])[0]); check(d, FRAMES); d.bake(rig, FPS, FRAMES)
    S = make_sets(); key = light('key', (-.9, -2.3, 2.7), (0, 0, .55), 200, .08, 50, True); fill = light('fill', (1.4, -2.6, .7), (0, 0, .5), 40, .5, 60, False)
    rims = [light(f'rim{s}', (s * 1.35, 1.3, 1.5), (0, 0, .6), 200, .1, 60, False) for s in (-1, 1)]
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cam.rotation_mode = 'QUATERNION'
    cuts = {frame_of(c) for c in cut_beats}; pq = None
    for f in range(0, FRAMES + 2):
        b = beat(f) % BEATS; c, u = live(b); name, fogc, near, far, amb, (kc, ke), (rc, re), camf = shots[c]; k, punch, shake = pulse(b, u)
        az, dist, z, tz, lens, roll = camf(u); a = R(az); dist *= 1 - punch; sh = V3((math.sin(b * 71), 0, math.sin(b * 93 + 1))) * shake + follow(d, b, c, u, tz)
        pos = V3((math.sin(a) * dist, -math.cos(a) * dist, z)) + sh; tgt = V3((0, 0, tz)) + sh; q = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion()
        if pq and pq.dot(q) < 0:
            q.negate()
        pq = q; cam.location, cam.rotation_quaternion, cd.lens = pos, q, lens; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
        for o, e, col in ((key, ke * 1.45 * (1 + .18 * k), kc), (fill, ke * .42, kc), *((x, re * (1 + .5 * k), rc) for x in rims)):
            o.data.energy = e; o.data.color = col; o.data.keyframe_insert('energy', frame=f); o.data.keyframe_insert('color', frame=f)
        if f in cuts or f == 0:
            for p, v in (('fog_color', list(fogc)), ('fog_near', float(near)), ('fog_far', float(far)), ('ambient', list(amb))):
                sc[p] = v; sc.keyframe_insert(f'["{p}"]', frame=max(f, 1))
            for n, obs in S.items():
                for o in obs:
                    o.hide_render = n != name; o.keyframe_insert('hide_render', frame=max(f, 1))
    held = {c - 1 for c in cuts} | {FRAMES}                            # hold the last frame before each cut: nothing smears across an edit
    for idb in (cam, cd, rig, sc, *(o for v in S.values() for o in v)):
        if not (idb.animation_data and idb.animation_data.action):
            continue
        step = idb not in (cam, cd, rig)
        for lay in idb.animation_data.action.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'CONSTANT' if step or round(kp.co.x) in held else 'LINEAR'


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
