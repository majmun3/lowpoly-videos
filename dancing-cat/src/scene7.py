"""Seventh video: the town by day, 24 cats, and one goes with every scroll. Usage: python scene7.py out.blend"""
import math, os, random, sys
import bpy
from mathutils import Vector as V3, Matrix
import scene4
from scene4 import orb, ps1, backdrop, light, shot, lerp, smooth, R, FONT
from scene6 import sleep_mask, HUES
from hungry import thump
from truedance import check
from cat import build_cat
from lastcat import LastCat, BEATS, FRAMES, DROP, END, CUTS, CATS, GONE, left

FPS = 30; beat, frame_of = (lambda f: (f - .5) * BEATS / FRAMES), (lambda b: math.ceil(b * FRAMES / BEATS + .5 - 1e-6))
rnd = random.Random(12); TOWN = [(0, 0)] + [((k - (n - 1) / 2) * w + rnd.uniform(-.06, .06), y + rnd.uniform(-.05, .05)) for n, w, y in ((2, 1.46, .62), (3, 1.20, 1.25), (4, .95, 1.90), (5, .84, 2.55), (4, 1.0, 3.2), (5, .92, 3.85)) for k in range(n)]
FIVE, STACK, LINE = [(0, 0), (-.62, .42), (.62, .42), (-1.15, 1.05), (1.15, 1.05)], [(0, .40 * k) for k in range(5)], [(0, 0), (-.56, .10), (.56, .10), (-1.10, .34), (1.10, .34)]
HOME = (-.36, 0); SPOT = (.37, .02)                         # him, and the empty place beside him
# set, where the cats stand, camera
def reveal(u):
    t = smooth(u * 1.05); return (lerp(.04, -.35, t), lerp(-.50, -2.2, t), lerp(1.02, .70, t)), (0, lerp(0, .5, t), lerp(1.045, .78, t)), lerp(30, 26, t), lerp(0, -3, t)
SHOTS = {
    0:     ('town', TOWN, reveal),
    2:     ('town', TOWN, lambda u: orb(-10 + 9 * u, 2.45 - .10 * u, 1.15, .74, 26, -3 + 4 * u, 0, .2)),
    5.875: ('town', TOWN, lambda u: orb(9 - 12 * u, 2.10 + .25 * u, .34, .78, 24, 5 - 8 * u, 0, .2)),
    8.5:   ('town', TOWN, lambda u: ((.9 - .5 * u, -3.3 + .5 * u, 2.25 - .25 * u), (0, .35, .42), 27, 3 - 3 * u)),
    11.25: ('town', TOWN, lambda u: orb(3 - 3 * u, .98 - .30 * smooth(u), 1.06, .975 + .03 * u, 30, 0)),
    14:    ('town', FIVE, lambda u: orb(-8 + 14 * u, 1.80 + .30 * smooth(u * 1.5), .28, .66, 25, -4 + 7 * u)),
    18:    ('town', FIVE, lambda u: orb(12 - 19 * u, 1.95 - .12 * u, .24, .62, 25, 4 - 7 * u)),
    21:    ('town', FIVE, lambda u: orb(-6 + 8 * u, 1.00 - .20 * u, .74, .80, 24, -8 + 13 * u)),
    22:    ('fountain', STACK, lambda u: orb(3 - 6 * u, 3.45 - .25 * u, .62, .68, 50, -2 + 4 * u)),
    26:    ('market', LINE, lambda u: orb(-9 + 16 * u, 2.25 - .14 * u, .24, .72, 26, 3 - 5 * u)),
    30:    ('town', TOWN, lambda u: (lambda t: ((lerp(-.5, .5, u), lerp(-1.75, -2.9, t), lerp(.34, 1.75, t)), (0, lerp(0, .9, t), lerp(.66, .56, t)), 25, lerp(5, -2, t)))(smooth(u * 1.1))),
    34:    ('town', [HOME] + TOWN[1:], lambda u: orb(-5 + 5 * u, 2.05 - .18 * u, .62, .80, 28, 0, .03)),
    37:    ('town', [HOME] + TOWN[1:], lambda u: orb(2 - 3 * u, 1.98 - .12 * u, .72, .84, 28, 0, .06)),
}
assert list(SHOTS) == CUTS, 'cameras and poses must cut together'


def hats():
    """name -> (parts with colour index, colours); z = 0 is the top of the head."""
    L, B, S = ps1.loft, ps1.box, ps1.sphere; ring = lambda r, z, n, s, h: [B(s, s, h, (math.cos(k * 2 * math.pi / n) * r, math.sin(k * 2 * math.pi / n) * r, z)) for k in range(n)]
    return [([(L([(0, .115, .115), (.012, .115, .115)], 12), 0), (L([(.01, .068, .068), (.13, .074, .074)], 12), 0), (L([(.014, .071, .071), (.036, .072, .072)], 12), 1)], ((.03, .03, .04), (.75, .03, .05))),                     # top hat
            ([(ps1.cone(.072, .17, 9), 0), (S(.022, 6, 4, (0, 0, .175)), 1), (L([(.045, .056, .056), (.062, .049, .049)], 9), 1)], ((.95, .12, .45), (1, .85, .10))),                                                            # party hat
            ([(L([(0, .070, .070), (.05, .078, .078)], 10), 0)] + [(q, 0) for q in ring(.072, .068, 7, .020, .045)] + [(q, 1) for q in ring(.076, .028, 7, .016, .016)], ((1, .68, .06), (.85, .03, .10))),                       # crown
            ([(L([(0, .066, .066), (.06, .066, .066)], 10), 0), (S(.088, 9, 6, (0, 0, .095), 1, .62), 0)], ((.93, .93, .90),)),                                                                                                  # chef
            ([(L([(0, .145, .100), (.012, .150, .104)], 12), 0), (L([(.01, .070, .066), (.075, .060, .052), (.085, .036, .030)], 10), 0), (L([(.012, .072, .068), (.028, .070, .065)], 10), 1)], ((.48, .25, .10), (.20, .08, .03))),      # cowboy
            ([(L([(-.01, .080, .080), (.025, .082, .082)], 10), 1), (S(.078, 9, 6, (0, 0, .022), 1, .85), 0), (S(.026, 6, 4, (0, 0, .098)), 1)], ((.05, .42, .90), (.95, .95, .95))),                                              # beanie
            ([(B(.17, .17, .014, (0, 0, .007)), 0), (ps1.cone(.064, .20, 10, r2=.012), 0), (L([(.07, .046, .046), (.11, .036, .036)], 10), 1)], ((1, .32, .02), (.95, .95, .95))),                                                # traffic cone
            ([(L([(0, .060, .060), (.07, .078, .078)], 9), 0), (S(.030, 6, 4, (.02, 0, .13)), 1), (S(.026, 6, 4, (-.03, .01, .115)), 1), (S(.024, 6, 4, (0, -.03, .105)), 2)], ((.62, .24, .12), (1, .25, .45), (.20, .62, .16)))]    # flower pot


def tint(name, albedo=None, emit=None):
    """Repaint a night material for the day."""
    g = next(n for n in bpy.data.materials[name].node_tree.nodes if n.type == 'GROUP')
    if albedo:
        s = g.inputs['Albedo']; s = s.links[0].from_node.inputs['B'] if s.links else s; s.default_value = (*albedo, 1)
    if emit is not None:
        g.inputs['Emission'].default_value = (*emit, 1)


def build():
    sc = bpy.context.scene; sc.name = 'LastCat'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES; sc.eevee.taa_render_samples = 3; r.use_motion_blur = True; r.motion_blur_shutter = .32; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'; sc.world = None
    for k, v in (('fog_color', [.66, .84, 1.]), ('fog_near', 9.), ('fog_far', 85.), ('ambient', [.36, .40, .47]), ('flash', 0.), ('flash_color', [1., 1, 1])):
        sc[k] = v
    scene4.backdrop = lambda name, top, bottom, stars=0: backdrop(name, (.07, .30, .88), (.62, .86, 1.0)); S = scene4.build_town(); K = lambda o, p, f, v=None: (setattr(o, p, v) if v is not None else None, o.keyframe_insert(p, frame=f)); mat, obj, box = ps1.mat, ps1.obj, ps1.box
    for n, a, e in (('moon4', None, (1, .93, .62)), ('cloud4', (.5, .5, .5), (.62, .66, .70)), ('w_cream', (.92, .62, .16), None), ('w_slate', (.16, .46, .78), None), ('w_wood', (1.7, .62, .50), None), ('w_white', (.90, .86, .78), None), ('trim', (.92, .92, .90), None), ('dark', (.05, .09, .16), None), ('roof', (.60, .13, .07), None), ('win', (.10, .20, .30), (.16, .30, .42)),
                    ('flag0', (.30, .255, .21), None), ('flag1', (.35, .30, .25), None), ('flag2', (.40, .35, .29), None), ('grout', (.18, .15, .12), None), ('brick', (1.0, .45, .33), None), ('bulb', None, (.9, .85, .7)), ('red', (.80, .03, .03), (.05, 0, 0)), ('cream', (.95, .90, .75), (.05, .05, .04)), ('water', (.1, .4, .6), (.20, .55, .75)), ('goldfish', (1, .62, .08), (.15, .08, .0)), ('stall', None, (.30, .20, .10)), ('clock', None, (.95, .92, .85))):
        tint(n, a, e)
    for o in [o for o in S['town'] if 'sign' in o.name or 'say' in o.name or o.name[:7] in [f'town_h{i}' for i in range(6)]]:        # the houses behind the camera only cast shadows
        S['town'].remove(o); bpy.data.objects.remove(o)
    leaf, trunk = mat('leaf7', None, (.10, .40, .09)), mat('trunk7', None, (.28, .15, .07))
    for i, (x, y, s) in enumerate(((-2.35, 4.6, 1.0), (2.45, 5.6, 1.15), (-2.5, 8.2, 1.2), (2.4, 9.4, 1.0), (-2.3, 12, 1.1))):
        S['town'] += [obj(f'tree7_{i}', [(*ps1.loft([(0, .10, .10), (1.1, .07, .07)], 6), 1), (*ps1.sphere(.62, 8, 6, (0, 0, 1.55)), 0), (*ps1.sphere(.44, 8, 5, (.30, -.1, 1.95)), 0), (*ps1.sphere(.40, 8, 5, (-.28, .05, 1.90)), 0)], [leaf, trunk], loc=(x, y, 0), scale=(s,) * 3)]
    # ---- cats and hats
    mats = {}; H = hats()
    def hat_mesh(i, z):
        parts, cols = H[i]; V, F, M = [], [], []; G = 1.22 if z else 1.45
        for (v, f), c in parts:
            M += [c] * len(f); F += [tuple(q + len(V) for q in g) for g in f]; V += [(x * G, y * G + (.005 if z else 0), q * G + z) for x, y, q in v]
        me = bpy.data.meshes.new(f'hat{i}'); me.from_pydata(V, [], F); me.polygons.foreach_set('material_index', M)
        for c in cols:
            me.materials.append(mat(f'hat_{c}', None, c, emit=[x * .10 for x in c]))
        return me
    worn, loose = [hat_mesh(i, 1.176) for i in range(8)], [hat_mesh(i, 0) for i in range(8)]; cats = []
    live = lambda b: shot(b, CUTS, BEATS)
    for i in range(CATS):
        if i < 5:
            ob, rig = build_cat(sc.collection); d = LastCat(i)
            def gaze(b, i=i):
                c, u = live(b); p = SHOTS[c][-1](u)[0]; x, y = SHOTS[c][1][i]
                if i == 0 and 5.0 <= b < 8.5:               # he looks for the others
                    return R(-58 if b < 6.1 else 58 if b < 7.2 else -40 if b < 7.9 else 0)
                if i == 0 and 8.5 <= b < 11.25:
                    return R(-48 if b < 9.5 else 48 if b < 10.5 else 0)
                return math.atan2(p[0] - x, y - p[1])
            d.gaze = gaze; d.armover = 0; d.check = check(d, FRAMES); d.bake(rig, FPS, FRAMES)
        else:
            o0, r0 = cats[1 + i % 4][:2]; ob, rig = o0.copy(), r0.copy(); sc.collection.objects.link(ob); sc.collection.objects.link(rig); ob.parent = rig; ob.modifiers['Armature'].object = rig
        root = ps1.empty(f'root{i}'); rig.parent = root; hat = None; fallen = None
        if i:
            h = (i * 3 + i // 8) % 8; hat = bpy.data.objects.new(f'worn{i}', worn[h]); sc.collection.objects.link(hat); g = hat.vertex_groups.new(name='head'); g.add(range(len(worn[h].vertices)), 1, 'REPLACE'); hat.parent = rig; hat.modifiers.new('Armature', 'ARMATURE').object = rig
            fallen = bpy.data.objects.new(f'fallen{i}', loose[h]); sc.collection.objects.link(fallen)
        cats.append((ob, rig, root, hat, fallen))
    for m in [m for m in bpy.data.materials if m.name.startswith('cat_') and any(n.type == 'BSDF_DIFFUSE' for n in m.node_tree.nodes)]:        # daylight on the fur
        nt = m.node_tree; d = next(n for n in nt.nodes if n.type == 'BSDF_DIFFUSE'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.clamp_result = False; x.inputs[0].default_value = 1; x.inputs['B'].default_value = (1.95, 1.85, 1.75, 1); nt.links.new(d.inputs[0].links[0].from_socket, x.inputs['A']); nt.links.new(x.outputs['Result'], d.inputs[0])
    mask = sleep_mask(cats[0][1], sc.collection); mask.data.shape_keys.key_blocks['up'].value = 1
    puffs = [obj(f'puff{i}', [ps1.sphere(rnd.uniform(.035, .075), 6, 4, (math.cos(a) * rnd.uniform(.08, .30), math.sin(a) * .18 - .05, rnd.uniform(.15, 1.15))) for a in [k * .7 for k in range(16)]], mat('puff7', None, (.8, .8, .8), emit=(.35, .35, .36), fog=0)) for i in range(CATS)]
    # ---- your spot
    ring = [(math.cos(a) * q, math.sin(a) * q, .006) for q in (.23, .28) for a in [k * math.pi / 14 for k in range(28)]]; spot = [obj('ring7', [(ring, [(k, (k + 1) % 28, 28 + (k + 1) % 28, 28 + k) for k in range(28)])], mat('ring7', None, (1, .8, .1), emit=(1, .72, .05), fog=0), loc=(*SPOT, 0))]
    board = obj('board7', [(*box(.05, .04, .66, (0, .03, .33)), 1), (*box(.60, .025, .42, (0, 0, .74)), 0)], [mat('card7', None, (.72, .48, .24)), trunk], loc=(SPOT[0] + .02, SPOT[1] + .30, 0), rot=(R(-5), 0, R(-6))); spot.append(board)
    for i, (s, z, q) in enumerate((('YOUR', .835, .155), ('SPOT', .665, .185))):
        cu = bpy.data.curves.new(f'say7{i}', 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = q; cu.align_x = cu.align_y = 'CENTER'; cu.extrude = .008; cu.materials.append(mat('ink7', None, (.10, .02, .02))); o = bpy.data.objects.new(f'say7{i}', cu); sc.collection.objects.link(o); o.location = (0, -.022, z); o.rotation_euler = (R(90), 0, 0); o.parent = board; spot.append(o)
    conf = []
    for i in range(4):                                      # confetti, once everybody is home
        P = []
        for _ in range(60):
            x, y, z, a, t = rnd.uniform(-2.4, 2.4), rnd.uniform(-1.3, 3.4), rnd.uniform(0, 4.2), rnd.uniform(0, 6.3), rnd.uniform(-1, 1); u, v = V3((math.cos(a), math.sin(a), t)).normalized() * .020, V3((-math.sin(a), math.cos(a), rnd.uniform(-1, 1))).normalized() * .032
            for zz in (z, z + 4.2):
                c0 = V3((x, y, zz)); P.append(([tuple(c0 - u - v), tuple(c0 + u - v), tuple(c0 + u + v), tuple(c0 - u + v)], [(0, 1, 2, 3)]))
        conf.append(obj(f'confetti{i}', P, mat(f'paper{i}', None, HUES[i], emit=[q * .55 for q in HUES[i]], fog=0)))
    # ---- sun, camera, action
    for n, e, a, c, sh in (('sun', 3.3, (48, 0, -34), (1, .94, .82), True), ('sky', .9, (62, 0, 48), (.80, .90, 1), False), ('back', 1.3, (58, 0, 165), (1, .97, .9), False)):
        l = bpy.data.lights.new(n, 'SUN'); l.energy, l.color, l.use_shadow, l.angle, l.specular_factor = e, c, sh, .02, 0; o = bpy.data.objects.new(n, l); o.rotation_euler = [R(x) for x in a]; sc.collection.objects.link(o)
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cam.rotation_mode = 'QUATERNION'; cuts = {frame_of(c): c for c in CUTS}; pq = None
    back_ = {1: 1, 2: 1, 3: 2, 4: 2}                        # the first four come home on these drums, in front of our eyes
    for f in range(1, FRAMES + 2):
        b = min(beat(f), beat(FRAMES)); c, u = live(b); sett, form, camf = SHOTS[c]; q = b - DROP; k = thump(q) if 0 <= q < 20 and not (6.667 <= q < 7 or 18.667 <= q < 19) else 0
        pos, tgt, lens, roll = camf(u); pos, tgt = V3(pos), V3(tgt); pos = tgt + (pos - tgt) * (1 - .055 * k); sh = V3((math.sin(b * 71), 0, math.sin(b * 93 + 1))) * .010 * k; pos += sh; tgt += sh
        qn = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion(); qn = -qn if pq and pq.dot(qn) < 0 else qn; pq = qn; K(cam, 'location', f, pos); K(cam, 'rotation_quaternion', f, qn); K(cd, 'lens', f, lens)
        for i, o in enumerate(conf):
            o.location = (.25 * math.sin(b * .5 + i * 2), .1 * math.sin(b * .4 + i), -((b * (.34 + .05 * i) + i * 1.1) % 4.2)); K(o, 'location', f)
        if f in cuts:
            for n, obs in S.items():
                for o in obs:
                    K(o, 'hide_render', f, n != sett)
            for o in spot:
                K(o, 'hide_render', f, c < END)
            for o in conf:
                K(o, 'hide_render', f, c < 26)
        for i, (ob, rig, root, hat, fallen) in enumerate(cats):
            here = i < len(form); x, y = form[i] if here else (0, 0); z = 1.; age = -9
            if i and b < DROP:                              # gone: a blink too big, then nothing but the hat
                age = b - GONE[i]; z = 1 + .16 * smooth((age + .25) / .25) if age < 0 else 0
            elif i in back_ and c == DROP:                         # and back again, on the drum
                age = q - back_[i]; z = smooth((age + .05) / .16) * (1 + .22 * max(0, 1 - age / .4)) if age >= 0 else 0
            on = here and z > 0; K(root, 'location', f, (x, y, 0)) if f in cuts else None; K(root, 'scale', f, (max(z, .01),) * 3)
            for o in (ob, hat):
                if o:
                    K(o, 'hide_render', f, not on)
            p = puffs[i]; blow = here and i > 0 and -.02 <= age < .75 and (b < DROP or c == DROP); K(p, 'hide_render', f, not blow)
            if blow:
                g = .6 + .9 * smooth(age / .5); p.location = (x, y - .05, .10 * age); K(p, 'location', f); K(p, 'scale', f, (g * max(.02, 1 - max(0, age - .12) / .6),) * 3)
            if fallen:                                      # the hat drops, bounces, lies there
                down = b < DROP and age >= 0; K(fallen, 'hide_render', f, not down); t = age * .375
                if down:
                    h = 1.18 - 4.9 * t * t; t1 = math.sqrt(1.18 / 4.9); h = max(0, h) if t < t1 else max(0, .9 * (t - t1) - 4.9 * (t - t1) ** 2); fallen.location = (x + .05 * math.sin(i * 5) * min(1, t * 2), y - .02, h); fallen.rotation_euler = (R(11 * math.sin(i * 3)) * min(1, t * 2), R(9 * math.cos(i * 7)) * min(1, t * 2), i); K(fallen, 'location', f); K(fallen, 'rotation_euler', f)
        K(spot[0], 'scale', f, (1 + .07 * math.sin(b * math.pi),) * 2 + (1,))
    held = {c - 1 for c in cuts} | {FRAMES}; free = {cam, cd, *conf, *(c[1] for c in cats), *(c[4] for c in cats if c[4])}
    for idb in {*bpy.data.objects, cd, sc}:                 # hold the last frame before each cut: nothing smears across an edit
        if idb.animation_data and idb.animation_data.action:
            for lay in idb.animation_data.action.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            pts = fc.keyframe_points
                            for a, kp in enumerate(pts):
                                jump = idb in conf and a + 1 < len(pts) and abs(pts[a + 1].co.y - kp.co.y) > 2; kp.interpolation = 'LINEAR' if idb in free and fc.data_path != 'hide_render' and round(kp.co.x) not in held and not jump else 'CONSTANT'


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
