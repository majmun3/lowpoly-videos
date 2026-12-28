"""Rave stage, camera edit, beat-synced lights, paw trails. Builds the .blend.
Usage: python scene.py out.blend"""
import math, os, random, sys
import bpy
from mathutils import Vector as V3, Matrix
from cat import build_cat
from dance import Dance, BEATS, STEPS, smooth, check
from crowd import add_crowd

FPS, FRAMES = 30, 427                       # 32 beats at 135 BPM = 14.23 s, seamless
beat = lambda f: (f - 1 + .5) * BEATS / FRAMES
frame_of = lambda b: math.ceil(b * FRAMES / BEATS + .5 - 1e-6)     # first frame whose sampled beat >= b
RED, GREEN, BLUE, WARM = (1.0, .07, .035), (.30, 1.0, .16), (.10, .22, 1.0), (1.0, .80, .58)
HITS = [b for b, *_ in STEPS if b >= 8] + [1, 3]                   # drum hits that get a visual accent
BIG = {8: 1.0, 12: .7, 15.5: .5, 16: .7, 22.75: 1.0, 24: .8, 27: .7, 29: .6, 31: .9}


def hit(b, k=3.2):
    """Decaying pulse after the latest danced drum hit."""
    prev = [h for h in HITS if h <= b]
    return math.exp(-k * (b - max(prev))) if prev else 0.0


def big(b, k=4.0):
    return max([a * math.exp(-k * (b - h)) for h, a in BIG.items() if b >= h] + [0])


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- the edit: (start beat, fn(b, u) -> az deg, dist, cam z, target z, lens, roll deg)
SHOTS = [
    (0, lambda b, u: (-7 + 5 * u, 4.15 - 1.05 * smooth(u) - .35 * max(0, (b - 4) / 3) ** 2, .50, .70 - .02 * u, 50, 1.6 * math.sin(b * 11) * max(0, (b - 5) / 2) ** 2)),
    (7, lambda b, u: (-2, lerp(2.5, 1.10, smooth(u * 2.0)) - .12 * u, lerp(.55, 1.05, smooth(u * 2)), lerp(.72, 1.00, smooth(u * 2)), 50, lerp(2, -5, u))),       # snap onto the deadpan face
    (8, lambda b, u: (-14 + 9 * u, 2.05 + .20 * u, .16, .57, 32, -4 + 3 * u)),                                                                  # drop: low and wide
    (12, lambda b, u: (16 - 12 * u, 2.25 - .1 * u, .24, .58, 35, 4 - 4 * u)),
    (16, lambda b, u: (-16 + 14 * u, 1.26, .16, .245, 37, -2)),                                                                                 # footwork close-up
    (18, lambda b, u: (13 - 8 * u, 1.38 + .05 * u, .13, .255, 37, 2)),
    (20, lambda b, u: (0, lerp(2.5, 2.3, u), .36, .59, 38, 0)),
    (22, lambda b, u: (3 * u, lerp(2.3, 1.85, smooth(u * 1.4)), lerp(.34, .20, u), lerp(.62, .70, smooth(u * 1.4)), 38, lerp(0, 6, smooth(u)))),    # speed-ramp jump
    (22.75, lambda b, u: (-3, lerp(2.05, 2.45, smooth(u * 3)), .24, .57, 35, -2 * (1 - u))),
    (24, lambda b, u: (-6 + 10 * u, 2.45 - .20 * u, .28, .57, 36, 0)),                                                                          # profile kicks
    (27, lambda b, u: (9 - 12 * u, 2.20, .15, .56, 32, 3.5 * (1 - u))),
    (29, lambda b, u: (lerp(-3, -7, smooth(u)), lerp(2.7, 4.15, smooth(u) ** 1.15), lerp(.22, .50, smooth(u)), lerp(.58, .70, smooth(u)), lerp(33, 50, smooth(u)), 0)),
]


def shot(b):
    b %= BEATS; i = max(k for k, s in enumerate(SHOTS) if s[0] <= b + 1e-9); b1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else BEATS
    return i, (b - SHOTS[i][0]) / (b1 - SHOTS[i][0])


def camera_state(b, dance=None):
    i, u = shot(b); az, dist, z, tz, lens, roll = SHOTS[i][1](b % BEATS, u)
    p = hit(b, 5) * (.05 if b >= 8 else .012) + big(b, 6) * .09                      # punch-in on the drum
    a = math.radians(az); s = (hit(b, 7) * .006 + big(b, 5) * .022) * (1 if b >= 7.99 else .3)
    sh = V3((math.sin(b * 61) * s, 0, math.sin(b * 83 + 1) * s))
    pos = V3((math.sin(a) * dist * (1 - p), -math.cos(a) * dist * (1 - p), z)) + sh
    if i == 1 and dance:                                                               # face shot: lock the camera to the head
        h = dance.pose(b % BEATS)['head'] @ V3((0, .06, 0)); k = smooth(u * 2.2); d = V3((h.x, 0, h.z - tz)) * k; pos += d; sh = sh + d * 2
    return pos, V3((0, 0, tz)) + sh * .5, lens, math.radians(roll)


# ---------------------------------------------------------------- helpers
def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def mesh_obj(name, V, F, mat, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat)
    if uv:
        me.uv_layers.new(name='uv').data.foreach_set('uv', [c for f in uv for q in f for c in q])
    return link(bpy.data.objects.new(name, me))


def additive(name, falloff=None):
    """Emission added over the background; colour and strength come from the object's colour (keyed)."""
    m = bpy.data.materials.new(name); m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    oi = N('ShaderNodeObjectInfo'); em = N('ShaderNodeEmission'); L(oi.outputs['Color'], em.inputs[0])
    st = N('ShaderNodeMath'); st.operation = 'MULTIPLY'; L(oi.outputs['Alpha'], st.inputs[0]); st.inputs[1].default_value = 1
    if falloff:
        L(falloff(nt), st.inputs[1])
    L(st.outputs[0], em.inputs[1]); tr = N('ShaderNodeBsdfTransparent'); ad = N('ShaderNodeAddShader')
    L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); o = N('ShaderNodeOutputMaterial'); L(ad.outputs[0], o.inputs[0])
    return m


def uv_fade(axis, power):
    def f(nt):
        u = nt.nodes.new('ShaderNodeUVMap'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'
        nt.links.new(u.outputs[0], s.inputs[0]); nt.links.new(s.outputs[axis], p.inputs[0]); p.inputs[1].default_value = power; return p.outputs[0]
    return f


def soft_cone(nt):
    """Beam brightness: fades toward the floor and toward the cone's silhouette, so no hard edge shows."""
    v = uv_fade('Y', 1.5)(nt); w = nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; a.inputs[0].default_value = 1; nt.links.new(w.outputs['Facing'], a.inputs[1])
    p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; nt.links.new(a.outputs[0], p.inputs[0]); p.inputs[1].default_value = 2.4
    m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; nt.links.new(v, m.inputs[0]); nt.links.new(p.outputs[0], m.inputs[1]); return m.outputs[0]


def section(b):
    """Light colour of the current section, plus rave level 0..1."""
    if b < 8:
        return RED, 0.0
    return (RED if b < 16 else GREEN if b < 24 else BLUE), 1.0


# ---------------------------------------------------------------- set
def floor():
    n = 64; rnd = random.Random(4); px = []
    for y in range(n):
        for x in range(n):
            v = .052 + .018 * rnd.random() + (.05 if x % 32 == 0 or y % 32 == 0 else 0); px += [v, v, v * 1.06, 1]
    im = bpy.data.images.new('floor_tiles', n, n); im.pixels.foreach_set(px); im.pack()
    m = bpy.data.materials.new('floor'); m.surface_render_method = 'BLENDED'; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    b = nt.nodes['Principled BSDF']; out = nt.nodes['Material Output']; b.inputs['Roughness'].default_value = .38
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1); L(tc.outputs['Object'], mp.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'; L(mp.outputs[0], t.inputs[0]); L(t.outputs[0], b.inputs['Base Color'])
    # shortcut: reflection is mirrored geometry under a slightly see-through floor, use ray tracing if a GPU is available
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .30; mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .07; mr.inputs['To Max'].default_value = .34; L(lw.outputs['Facing'], mr.inputs[0])
    tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(mr.outputs[0], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    s = 14; o = mesh_obj('floor', [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 1, 2, 3)], m); o.visible_shadow = False
    return o


def light(name, kind, loc, target, color, energy, size=.15, angle=40, shadow=True, blend=.6):
    ld = bpy.data.lights.new(name, kind); ld.color = color; ld.energy = energy; ld.use_shadow = shadow; ld.shadow_soft_size = size
    if kind == 'SPOT':
        ld.spot_size = math.radians(angle); ld.spot_blend = blend
    o = link(bpy.data.objects.new(name, ld)); o.location = loc; o.rotation_euler = (V3(target) - V3(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def build():
    sc = bpy.context.scene; sc.name = 'DancingCat'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES
    sc.eevee.taa_render_samples = 4; r.use_motion_blur = True; r.motion_blur_shutter = .30; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'
    bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.0022, .0024, .0040, 1); bg.inputs[1].default_value = 1
    # ---- cat
    cat, rig = build_cat(sc.collection); dance = Dance()
    # the cat stares at whichever camera is live
    dance.gaze = lambda b: math.radians(SHOTS[shot(b)[0]][1](b % BEATS, shot(b)[1])[0])
    check(dance); dance.bake(rig, FPS, FRAMES)
    mir = cat.modifiers.new('FloorReflection', 'MIRROR'); mir.use_axis = (False, False, True); mir.use_mirror_merge = False
    floor()
    # ---- LED bars behind the cat (run below the floor so they reflect)
    bars = []; bm = additive('led')
    for i in range(23):
        a = math.radians(180 + (i - 11) * 8.4); c = V3((math.sin(a) * 3.3, -math.cos(a) * 3.3, 0)); sd = V3((math.cos(a), math.sin(a), 0)) * .011
        o = mesh_obj(f'led{i:02d}', [tuple(c - sd + V3((0, 0, z0))) for z0 in (.006, 2.7)] + [tuple(c + sd + V3((0, 0, z0))) for z0 in (2.7, .006)] +
                     [tuple(c - sd + V3((0, 0, z0))) for z0 in (-.006, -2.7)] + [tuple(c + sd + V3((0, 0, z0))) for z0 in (-2.7, -.006)], [(0, 1, 2, 3), (4, 5, 6, 7)], bm); bars.append(o)
    # ---- overhead beam
    n = 40; cone = mesh_obj('beam', [(math.cos(2 * math.pi * k / n) * q, math.sin(2 * math.pi * k / n) * q - .1, z) for q, z in ((.07, 3.4), (.80, .01)) for k in range(n)],
                            [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], additive('beam', soft_cone), [[(0, 1), (1, 1), (1, 0.05), (0, 0.05)]] * n)
    cone.data.polygons.foreach_set('use_smooth', [True] * n)
    key = light('key', 'SPOT', (-.5, -2.1, 3.3), (0, 0, .55), WARM, 260, .10, 34)
    fill = light('fill', 'AREA', (1.6, -3.2, 1.3), (0, 0, .5), (.75, .85, 1), 16, 1, shadow=False); fill.data.size = 1.6
    rimL = light('rimL', 'SPOT', (-1.5, 1.15, 1.5), (0, 0, .55), RED, 0, .08, 50, shadow=False); rimR = light('rimR', 'SPOT', (1.5, 1.15, 1.35), (0, 0, .55), (.8, .9, 1), 0, .08, 50, shadow=False)
    legs = light('legs', 'SPOT', (0, -1.9, .35), (0, 0, .28), (.9, .95, 1), 0, .2, 38, shadow=False)          # keeps the footwork readable
    for o in (rimL, rimR, fill, legs):
        o.data.specular_factor = 0                                  # no coloured hot-spots on the floor
    # ---- stomp rings
    ring_m = additive('ring', uv_fade('Y', 1.0)); rings = []
    for h in BIG:
        n = 28; o = mesh_obj(f'ring{h}', [(math.cos(2 * math.pi * k / n) * q, math.sin(2 * math.pi * k / n) * q, .006) for q in (.94, 1.0) for k in range(n)],
                             [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], ring_m, [[(0, 0), (1, 0), (1, 1), (0, 1)]] * n); rings.append((h, o))
    # ---- paw trails: a ribbon skinned to bones that replay the toe position a few hundredths of a beat late
    nt_, lag = 13, .030; trails = []
    ta = bpy.data.armatures.new('TrailRig'); tr = link(bpy.data.objects.new('TrailRig', ta)); bpy.context.view_layer.objects.active = tr; bpy.ops.object.mode_set(mode='EDIT')
    for sd in 'LR':
        for k in range(nt_):
            e = ta.edit_bones.new(f'{sd}{k}'); e.head = (0, 0, 0); e.tail = (0, 0, .05)
    bpy.ops.object.mode_set(mode='OBJECT'); tm = additive('trail', uv_fade('Y', 1.7))
    for sd in 'LR':
        V, F, U = [], [], []
        for ax in ((1, 0, 0), (0, 0, 1)):
            b0 = len(V)
            for k in range(nt_):
                w = .017 * (1 - k / (nt_ - 1)) ** .7 + .001; V += [tuple(-w * c for c in ax), tuple(w * c for c in ax)]
            for k in range(nt_ - 1):
                q = b0 + 2 * k; F.append((q, q + 1, q + 3, q + 2)); v0, v1 = 1 - k / (nt_ - 1), 1 - (k + 1) / (nt_ - 1); U.append([(0, v0), (1, v0), (1, v1), (0, v1)])
        o = mesh_obj('trail' + sd, V, F, tm, U); trails.append((sd, o)); o.parent = tr; o.visible_shadow = False
        for k in range(nt_):
            o.vertex_groups.new(name=f'{sd}{k}').add([2 * k, 2 * k + 1, 2 * nt_ + 2 * k, 2 * nt_ + 2 * k + 1], 1, 'REPLACE')
        o.modifiers.new('Armature', 'ARMATURE').object = tr
    toe = {sd: [(dance.pose(j * BEATS / (FRAMES * 4))['foot_' + sd] @ V3((0, .115, -.035))) for j in range(FRAMES * 4)] for sd in 'LR'}
    at = lambda sd, b: toe[sd][round((b % BEATS) / BEATS * FRAMES * 4) % (FRAMES * 4)]
    # ---- camera
    cd = bpy.data.cameras.new('cam'); cam = link(bpy.data.objects.new('cam', cd)); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cam.rotation_mode = 'QUATERNION'; cd.clip_start = .05
    rest_inv = {pb.name: pb.bone.matrix_local.inverted() for pb in tr.pose.bones}
    pq = None
    for f in range(0, FRAMES + 2):
        b = beat(f) % BEATS; col, rave = section(b); pulse, bg_ = hit(b), big(b); rise = max(0, (b - 4) / 4) if b < 8 else 0; out = smooth((b - 31.2) / .8)      # `out`: lights fall back to the opening look
        pos, tgt, lens, roll = camera_state(b, dance); q = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(roll, 3, 'Z').to_quaternion()
        if pq and pq.dot(q) < 0:
            q.negate()
        pq = q; cam.location, cam.rotation_quaternion, cd.lens = pos, q, lens
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
        def en(o, e, c=None):
            o.data.energy = e; o.data.keyframe_insert('energy', frame=f)
            if c:
                o.data.color = c; o.data.keyframe_insert('color', frame=f)
        lv = rave * (1 - out); strobe = 1.0 if b < 24 else (.72 + .28 * (int(b * 4) % 2))
        en(key, lerp(560 * (1 - .35 * rise), 430 + 200 * pulse, lv), tuple(lerp(x, y, lv * .75) for x, y in zip(WARM, (1, .97, .93))))
        en(fill, lerp(12, 34, lv)); en(legs, lerp(12, 34 + 20 * pulse, lv))
        en(rimL, lerp(45 + 420 * rise ** 3, (420 + 520 * pulse) * strobe, lv), col); en(rimR, lerp(60 + 160 * rise ** 3, 200 + 300 * pulse, lv), tuple(lerp(1, c, .35) for c in col))
        def tint(o, c, a):
            o.color = (*c, a); o.keyframe_insert('color', frame=f)
        tint(cone, tuple(lerp(x, y, lv) for x, y in zip(WARM, col)), lerp(.30 * max(0, 1 - 1.15 * rise), .10 + .16 * pulse, lv))
        for i, o in enumerate(bars):
            j = abs(i - 11)
            if b < 8:
                a = .02 + (1.6 * rise ** 2 if j > 11 * (1 - rise) else 0)
            elif b < 16:
                a = .10 + 2.2 * pulse * ((i + int(b)) % 2 == 0) + 1.4 * bg_
            elif b < 24:
                a = .08 + 2.4 * math.exp(-1.1 * ((b * 6 - j) % 12)) + 1.2 * bg_
            else:
                a = .10 + 2.0 * pulse * ((j + int(b * 2)) % 3 == 0) + 1.8 * bg_
            tint(o, col, lerp(a, .02, out))
        for h, o in rings:
            u = (b - h) / 1.1; on = 0 <= u < 1; s = .12 + 1.25 * (1 - (1 - max(0, min(1, u))) ** 3); o.scale = (s, s, 1); o.keyframe_insert('scale', frame=f)
            tint(o, tuple(lerp(1, c, .7) for c in col), 1.5 * BIG[h] * (1 - u) ** 2 if on else 0)
        for sd, o in trails:
            sp = (at(sd, b) - at(sd, b - .06)).length / .06
            tint(o, tuple(lerp(1, c, .72) for c in col), 1.5 * lv * smooth((sp - .7) / 1.8))
            for k in range(nt_):
                pb = tr.pose.bones[f'{sd}{k}']; pb.location = rest_inv[pb.name].to_3x3() @ at(sd, b - k * lag); pb.keyframe_insert('location', frame=f)
    print('ravers:', add_crowd(beat, FRAMES, section, hit, big, smooth, lerp))
    # hard cuts: hold the last frame of each shot so motion blur never smears across an edit
    cuts = {frame_of(s[0]) - 1 for s in SHOTS[1:]}
    for idb in (cam, cd):
        for lay in idb.animation_data.action.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'CONSTANT' if round(kp.co.x) in cuts else 'LINEAR'
    return sc


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
