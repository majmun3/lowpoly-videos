"""Sixth video: New Year's Eve in the night town. Everyone pops into muscles at midnight, one cat sleeps through it. Usage: python scene6.py out.blend"""
import math, os, random, sys
import bpy
from mathutils import Vector as V3, Matrix
from scene4 import build_town, orb, ps1, light, shot, lerp, smooth, R
from scene5 import fireworks
from hungry import thump
from truedance import check
import buff
from town import Townie, BEATS, FRAMES, DROP, END, POP, FLOP, CUTS

FPS = 30; beat, frame_of = (lambda f: (f - .5) * BEATS / FRAMES), (lambda b: math.ceil(b * FRAMES / BEATS + .5 - 1e-6))
CROWD = [(0, 0), (-.74, .60), (.74, .60), (0, 1.25), (-1.45, 1.25), (1.45, 1.25), (-.74, 1.90), (.74, 1.90), (0, 2.55)]
ARMY = [((k - r / 2) * .86, r * .70) for r in range(1, 5) for k in range(r + 1)]
HUGE = 1.10                                                 # jacked cats are a bit bigger
# hero (x, y, lying?), who else (kind, places), bowl, light (centre, spread), key, rim, camera
def peek(u):
    t = smooth(u * 1.05); return (lerp(.05, -.45, t), lerp(-.50, -2.35, t), lerp(1.02, .62, t)), (0, lerp(0, .3, t), lerp(1.045, .74, t)), lerp(30, 25, t), lerp(0, -4, t)
SHOTS = {
    0:      ('town', None, ('S', CROWD), None, (0, .3, 1.5), 180, 330, peek),
    2.625:  ('town', None, ('S', CROWD), None, (0, .3, 1.5), 215, 330, lambda u: orb(10 - 16 * u, 2.35 - .15 * u, .24, .72, 25, 4 - 7 * u)),
    5.625:  ('town', None, None, None, (-.6, 14.2, 1.6), 0, 0, lambda u: ((-.30 - .2 * u, 10.0 + .7 * u, 4.55), (-.6, 14.6, 5.35), 29, -5 + 7 * u)),
    8:      ('town', (0, 0, 1), None, (-.36, .30), (0, .9, .85), 200, 60, lambda u: ((.10 - .06 * u, .12 + .06 * u, 1.86 - .22 * u), (.08, .74, .05), 28, 4 - 6 * u)),
    11.75:  ('town', (0, -.05, 0), ('J', [(-.60, .22), (.60, .22), (-1.2, 1.05), (1.2, 1.05), (0, 1.2)]), None, (0, .2, 1.2), 215, 330, lambda u: orb(0, 1.95 - .20 * u, .88, .82, 28, 0)),
    14:     ('town', (0, 0, 0), ('J', [(-.78, .62), (.78, .62), (-1.45, 1.35), (1.45, 1.35), (0, 1.45)]), (0, -.55), (0, 0, 1.35), 205, 340, lambda u: orb(-8 + 14 * u, 1.85 + .30 * smooth(u * 1.6), .28, .66, 25, -4 + 7 * u)),
    18:     ('town', (0, -.05, 0), ('J', [(-.66, .34), (.66, .34)]), (0, -.60), (0, 0, 1.15), 205, 340, lambda u: orb(13 - 20 * u, 1.72 - .12 * u, .20, .50, 25, 4 - 7 * u)),
    21:     ('town', (0, -.05, 0), ('J', [(-.62, .40), (.62, .40)]), None, (0, 0, 1.0), 210, 340, lambda u: orb(-6 + 8 * u, 1.00 - .20 * u, .74, .76, 24, -8 + 13 * u)),
    22:     ('market', (0, -.02, 0), ('J', [(-.68, .06), (.68, .06)]), (0, -.60), (0, 0, 1.3), 195, 270, lambda u: orb(-9 + 16 * u, 2.45 - .14 * u, .22, .72, 26, 3 - 5 * u)),
    26:     ('roof', (0, -.05, 0), ('J', [(-.80, .40), (.80, .40)]), (0, -.60), (0, 0, 1.25), 120, 520, lambda u: orb(-6 + 11 * u, 2.10 - .16 * u, .22, .80, 26, 2 - 4 * u)),
    30:     ('town', (0, -.05, 0), ('J', ARMY), (0, -.62), (0, .9, 2.0), 230, 330, lambda u: (lambda t: ((lerp(-.5, .5, u), lerp(-1.75, -2.75, t), lerp(.34, 1.62, t)), (0, lerp(0, .9, t), lerp(.66, .56, t)), 25, lerp(5, -2, t)))(smooth(u * 1.1))),
    34:     ('town', (-.30, -.02, 0), ('J', [(.42, .16)]), None, (0, 0, 1.1), 185, 250, lambda u: orb(3 - 5 * u, 1.72 - .12 * u, .74, .86, 29, 0)),
    37.5:   ('town', (0, 0, 0), None, None, (0, 0, 1.0), 170, 250, lambda u: orb(-3 + 8 * u, .60 - .10 * u, 1.00, 1.045, 30, 0)),
}
assert list(SHOTS) == CUTS, 'cameras and poses must cut together'
HUES = [(1, .56, .03), (1, .05, .12), (.05, .36, 1), (.05, 1, .30), (.80, .06, 1)]


def bursts():
    """A volley behind every shot, denser after midnight and on the drums of the drop."""
    rnd = random.Random(21); B = [0, .9, 1.7, 2.7, 3.6, 4.6, 5.0, 5.7, 6.1, 6.6, 7.1, 7.5, 12, 12.9] + [DROP + q for q in range(20)] + [DROP + q for q in (2.5, 5.5, 10.5, 12.5, 14.5, 16.5, 17.5, 19.5)] + [34.4, 35.8, 37.6, 38.7]
    return [(max(-6, b * FRAMES / BEATS - 5), (-1) ** i * rnd.uniform(.8, 6.4), rnd.uniform(13, 24), rnd.uniform(2.8, 4.8), HUES[i % 5]) for i, b in enumerate(sorted(B))]


def sleep_mask(rig, coll):
    """His pink sleep mask, worn all night. Shape key `up` pushes it onto the forehead."""
    X = [(-.112, -.030), (-.090, -.094), (-.047, -.122), (0, -.128), (.047, -.122), (.090, -.094), (.112, -.030)]; V, F, mi = [], [], []
    for x, y in X:
        V += [(x, y, 1.136), (x * 1.03, y - .010, 1.106), (x, y, 1.074 + .016 * (abs(x) < .01))]
    for i in range(6):
        F += [(i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4)]; mi += [0, 0]
    ring = [(-.112, -.030), (-.108, .050), (-.060, .108), (0, .122), (.060, .108), (.108, .050), (.112, -.030)]; n = len(V); V += [(x * 1.02, y, z) for x, y in ring for z in (1.122, 1.098)]
    F += [(n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(6)]; mi += [1] * 6; m = len(V)
    for q in (-1, 1):                                       # two stitched, closed eyes
        k = len(V); arc = [(q * (.048 + .024 * math.cos(a)), 1.106 - .012 * math.sin(a)) for a in [j * math.pi / 5 for j in range(6)]]
        for x, z in arc:
            y = -.134 + 9 * max(0, abs(x) - .02) ** 2; V += [(x, y - .006, z + .0035), (x, y - .006, z - .0035)]
        F += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2) for j in range(5)]; mi += [1] * 5
    me = bpy.data.meshes.new('mask6'); me.from_pydata(V, [], F); me.polygons.foreach_set('material_index', mi); o = buff.skin('mask6', me, [buff.flat_material('pink6', (.90, .03, .24), .14), buff.flat_material('ink6', (.03, .01, .03))], [{'head': 1}] * len(V), rig, coll)
    o.shape_key_add(name='Basis'); k = o.shape_key_add(name='up'); k.value = 0
    for i, (x, y, z) in enumerate(V):
        k.data[i].co = (x * .93, y + (.020 if y < 0 else 0), z + (.084 if y < 0 else .036)) if i < n + 14 or i >= m else (x, y, z)
    return o


def build():
    sc = bpy.context.scene; sc.name = 'MidnightCat'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES; sc.eevee.taa_render_samples = 3; r.use_motion_blur = True; r.motion_blur_shutter = .32; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'; sc.world = None
    for k, v in (('fog_color', [.05, .06, .095]), ('fog_near', 7.), ('fog_far', 60.), ('ambient', [.17, .18, .23]), ('flash', 0.), ('flash_color', [1., 1, 1])):
        sc[k] = v
    S = build_town(); rnd = random.Random(9); sky = bursts(); rockets = fireworks(sky, rnd); K = lambda o, p, f, v=None: (setattr(o, p, v) if v is not None else None, o.keyframe_insert(p, frame=f)); box, dark = ps1.box, bpy.data.materials['dark']
    # ---- the clock gets real hands
    old = bpy.data.objects['town_clock']; S['town'].remove(old); face = old.location.copy(); bpy.data.objects.remove(old); V, F = ps1.loft([(0, .66, .66), (.05, .66, .66)], 16, axis='-Y'); P = [(V, F, 0)] + [(*box(.05, .03, .10, (math.sin(k * math.pi / 6) * .56, -.07, math.cos(k * math.pi / 6) * .56)), 1) for k in range(12)]
    S['town'].append(ps1.obj('town_clock6', P, [bpy.data.materials['clock'], dark], loc=face)); hands = [ps1.obj(f'town_hand{i}', [box(w, .03, h, (0, -.09 - .02 * i, h / 2 - .05))], dark, loc=face) for i, (w, h) in enumerate(((.075, .38), (.05, .54)))]; S['town'] += hands
    # ---- cats
    live = lambda b: shot(b, CUTS, BEATS); who = {}
    def cam_at(b):
        c, u = live(b); return c, SHOTS[c][-1](u)[0]
    for name in ('hero', 'skinny', 'j0', 'j1', 'j2', 'j3'):
        kind = 'skinny' if name in ('hero', 'skinny') else 'jacked'; c = buff.build(kind, sc.collection) if name in ('hero', 'j0') else None
        if c and 'shades' in c:                             # no glasses in this town
            bpy.data.objects.remove(c.pop('shades'))
        if c is None:                                       # same body, own dance
            src = who['hero' if kind == 'skinny' else 'j0']; c = {'rig': src['rig'].copy()}; sc.collection.objects.link(c['rig']); c['rig'].animation_data_clear()
            for n, o in src.items():
                if n != 'rig':
                    q = o.copy(); sc.collection.objects.link(q); q.parent = c['rig']; q.modifiers['Armature'].object = c['rig']; c[n] = q
        d = Townie(name)
        def gaze(b, name=name):
            c_, p = cam_at(b)
            if name == 'hero':
                if c_ == 11.75:                             # looks left, looks right, looks at you
                    return R(-52 if b < 12.4 else 52 if b < 13.05 else 0)
                return R(50) if 34.9 <= b < 35.55 else 0. if c_ == 8 else math.atan2(p[0] - (SHOTS[c_][1] or (0, 0))[0], -p[1])
            return {'j0': R(48), 'j1': R(-48), 'j2': R(30), 'j3': R(-30)}.get(name, 0.) if c_ == 11.75 else R(-62) if c_ == 34 and b > FLOP + .3 else math.atan2(p[0], -p[1] + .4)
        d.gaze = gaze; d.armover = 0; check(d, FRAMES); d.bake(c['rig'], FPS, FRAMES); who[name] = c
    mask = sleep_mask(who['hero']['rig'], sc.collection)
    def twin(name):                                         # another cat with the same moves
        src = who[name]; c = {'rig': src['rig'].copy()}; sc.collection.objects.link(c['rig'])
        for n, o in src.items():
            if n != 'rig':
                q = o.copy(); sc.collection.objects.link(q); q.parent = c['rig']; q.modifiers['Armature'].object = c['rig']; c[n] = q
        return c
    def rooted(c, n):
        e = ps1.empty(n); c['rig'].parent = e; return e, [o for k, o in c.items() if k != 'rig']
    hero = rooted(who['hero'], 'root_hero'); hero[1].append(mask); small = [rooted(who['skinny'] if i == 0 else twin('skinny'), f'root_s{i}') for i in range(len(CROWD))]; big = [rooted(who[f'j{i}'] if i < 4 else twin(f'j{i % 4}'), f'root_j{i}') for i in range(len(ARMY))]
    puffs = [ps1.obj(f'puff{i}', [ps1.sphere(rnd.uniform(.04, .075), 6, 4, (math.cos(a) * rnd.uniform(.30, .42), .10 + math.sin(a) * .12, rnd.uniform(.08, 1.15))) for a in [k * .7 for k in range(9)]], ps1.mat('puff6', None, (.6, .6, .62), emit=(.50, .48, .52), fog=0)) for i in range(len(CROWD))]
    bowl = ps1.obj('bowl', [(*ps1.loft([(0, .128, .128), (.012, .134, .134), (.066, .112, .112), (.070, .098, .098), (.022, .080, .080), (.018, .02, .02)], 14), 0)], bpy.data.materials['red']); mat6 = ps1.obj('mat6', [box(.86, 1.42, .03, (.02, .62, .012))], ps1.mat('card6', None, (.17, .115, .065)), rot=(0, 0, R(3)))
    conf = []                                               # paper snow
    for i in range(4):
        P = []
        for _ in range(60):
            x, y, z, a, t = rnd.uniform(-2.4, 2.4), rnd.uniform(-1.3, 3.4), rnd.uniform(0, 4.2), rnd.uniform(0, 6.3), rnd.uniform(-1, 1); u, v = V3((math.cos(a), math.sin(a), t)).normalized() * .020, V3((-math.sin(a), math.cos(a), rnd.uniform(-1, 1))).normalized() * .032
            for zz in (z, z + 4.2):
                c0 = V3((x, y, zz)); P.append(([tuple(c0 - u - v), tuple(c0 + u - v), tuple(c0 + u + v), tuple(c0 - u + v)], [(0, 1, 2, 3)]))
        conf.append(ps1.obj(f'confetti{i}', P, ps1.mat(f'paper{i}', None, HUES[i], emit=[q * .55 for q in HUES[i]], fog=0)))
    key = light('key', (-.9, -2.3, 2.7), (0, 0, .62), 200, .08, 74, True); fill = light('fill', (1.4, -2.6, .7), (0, 0, .5), 40, .5, 70, False); rims = [light(f'rim{s}', (s * 1.35, 1.3, 1.5), (0, 0, .7), 200, .1, 70, False) for s in (-1, 1)]; L0 = {x.name: x.location.copy() for x in (key, fill, *rims)}
    tower = light('tower6', (-3.2, 9.5, 2.0), (-.6, 15, 5.2), 0, .2, 60, False)
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cam.rotation_mode = 'QUATERNION'; cuts = {frame_of(c): c for c in CUTS}; pq = None
    flop, up, kb = who['hero']['body'].data.shape_keys.key_blocks['flop'], mask.data.shape_keys.key_blocks['up'], who['j0']['body'].data.shape_keys.key_blocks; sign = bpy.data.objects['town_sign']; home = (sign.location.copy(), sign.rotation_euler.copy())
    for f in range(1, FRAMES + 2):
        b = min(beat(f), beat(FRAMES)); c, u = live(b); sett, h, crew, bw, (lx, ly, spread), ke, re, camf = SHOTS[c]; q = b - DROP; dance = 0 <= q < 20; k = thump(q) if dance and not (6.667 <= q < 7 or 18.667 <= q < 19) else 0
        pos, tgt, lens, roll = camf(u); pos, tgt = V3(pos), V3(tgt); pos = tgt + (pos - tgt) * (1 - .055 * k); bang_ = max(0, 1 - abs(b - POP - .6) / .7) if c == 2.625 else math.exp(-3 * (b - 6.3)) if c == 5.625 and b >= 6.3 else 0; sh = V3((math.sin(b * 71), 0, math.sin(b * 93 + 1))) * (.010 * k + .014 * bang_); pos += sh; tgt += sh
        qn = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion(); qn = -qn if pq and pq.dot(qn) < 0 else qn; pq = qn; K(cam, 'location', f, pos); K(cam, 'rotation_quaternion', f, qn); K(cd, 'lens', f, lens)
        t0, hue = max(((s[0], s[4]) for s in sky if s[0] <= f), default=(-99, HUES[0])); glow = math.exp(-max(0, f - t0 - 2) / 6); rc = [lerp(a, e, .55 * glow) for a, e in zip((.62, .76, 1), hue)]
        sc['flash'] = .16 * glow; sc['flash_color'] = [float(x) for x in hue]; sc.keyframe_insert('["flash"]', frame=f); sc.keyframe_insert('["flash_color"]', frame=f)
        for o, e, col in ((key, ke * 1.45 * (1 + .25 * k), (1, .93, .82) if sett == 'market' else (.98, .97, 1)), (fill, ke * .34, (.96, .97, 1)), *((x, re * (1 + .6 * k + .5 * glow), rc) for x in rims)):
            K(o.data, 'energy', f, e * spread ** 2); K(o.data, 'color', f, col)
        K(tower.data, 'energy', f, 900 * (1 + glow) if c == 5.625 else 0); K(hands[1], 'rotation_euler', f, (0, -R(28 * (1 - smooth((b - 5.7) / .6))), 0)); K(hands[0], 'rotation_euler', f, (0, -R(3 * (1 - smooth((b - 5.7) / .6))), 0))
        K(flop, 'value', f, smooth((b - FLOP) / .35) * (1 + .6 * math.exp(-(b - FLOP) * 1.2) * math.sin((b - FLOP) * 12)) if FLOP < b < 37.5 else 0); K(up, 'value', f, smooth((b - 11.95) / .30) if b > 9 else 0); K(kb['pump'], 'value', f, .30 + .75 * k if b > 8 else 1.0)
        side = int((b - 12.2) * 3) % 2 if 12.2 < b < 13.9 else -1; pop = max(0, math.sin(math.pi * ((b - 12.2) * 3 % 1)))
        for i, n in enumerate(('pecL', 'pecR')):
            K(kb[n], 'value', f, 1.3 * pop if side == i else .5 * k)
        for i, o in enumerate(conf):
            o.location = (.25 * math.sin(b * .5 + i * 2), .1 * math.sin(b * .4 + i), -((b * (.34 + .05 * i) + i * 1.1) % 4.2)); K(o, 'location', f); K(o, 'hide_render', f, not (b >= POP and c != 8 and c != 37.5))
        if f in cuts:
            K(bowl, 'location', f, (*(bw or (0, 0)), 0)); K(bowl, 'hide_render', f, bw is None); K(mat6, 'hide_render', f, c != 8); lying = c == 8
            K(hero[0], 'location', f, (h[0], h[1], .135 if lying else 0) if h else (0, 0, 0)); K(hero[0], 'rotation_euler', f, (R(-90) if lying else 0, 0, R(2) if lying else 0))
            for x in (key, fill, *rims):
                p = L0[x.name] * spread; K(x, 'location', f, (p.x + lx, p.y + ly, p.z))
            K(sign, 'location', f, (.47, .03, .07) if lying else home[0]); K(sign, 'rotation_euler', f, (R(-90), 0, R(-9)) if lying else home[1]); K(sign, 'scale', f, (.74 if lying else 1,) * 3)
            for n, obs in S.items():
                for o in obs:
                    K(o, 'hide_render', f, n != sett or (('sign' in o.name or 'say' in o.name) and not lying))
            for o in hero[1]:
                K(o, 'hide_render', f, h is None)
            for i, (e, obs) in enumerate(big):
                on = crew and crew[0] == 'J' and i < len(crew[1]); K(e, 'location', f, (*crew[1][i], 0) if on else (0, 0, 0)); K(e, 'scale', f, (HUGE,) * 3)
                for o in obs:
                    K(o, 'hide_render', f, not on)
            for i, (e, obs) in enumerate(small):
                on = crew and crew[0] == 'S'; K(e, 'location', f, (*CROWD[i], 0))
                for o in obs:
                    K(o, 'hide_render', f, not on)
            for o in puffs:
                K(o, 'hide_render', f, True)
        if c == 2.625:                                      # the crowd inflates, front to back
            for i, (x, y) in enumerate(CROWD):
                age = b - POP - .085 * i; done = age >= 0; z = (1 + .28 * max(0, 1 - age / .5)) * lerp(.70, 1, smooth((age + .05) / .16)) * HUGE
                for o in small[i][1]:
                    K(o, 'hide_render', f, done)
                K(big[i][0], 'location', f, (x, y, 0)); K(big[i][0], 'scale', f, (z,) * 3)
                for o in big[i][1]:
                    K(o, 'hide_render', f, not done)
                g = .5 + 1.1 * smooth((age + .08) / .5); puffs[i].location = (x, y - .1, .12 * age); K(puffs[i], 'location', f); K(puffs[i], 'scale', f, (g * max(.02, 1 - max(0, age - .05) / .45),) * 3); K(puffs[i], 'hide_render', f, not -.05 <= age < .48)
    held = {c - 1 for c in cuts} | {FRAMES}; free = {cam, cd, *rockets, *conf, flop.id_data, up.id_data, who['j0']['body'].data.shape_keys, *hands, *(c['rig'] for c in who.values())}
    for idb in {*bpy.data.objects, *bpy.data.lights, *bpy.data.shape_keys, cd, sc}:                      # hold the last frame before each cut: nothing smears across an edit
        if idb.animation_data and idb.animation_data.action:
            for lay in idb.animation_data.action.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            if fc.data_path == 'hide_render' or idb not in free:
                                for kp in fc.keyframe_points:
                                    kp.interpolation = 'CONSTANT'
                            else:
                                pts = fc.keyframe_points
                                for a, kp in enumerate(pts):
                                    jump = idb in conf and a + 1 < len(pts) and abs(pts[a + 1].co.y - kp.co.y) > 2; kp.interpolation = 'CONSTANT' if round(kp.co.x) in held or jump else 'LINEAR'


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
