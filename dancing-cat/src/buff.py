"""Two new bodies for the same cat: `skinny` and `jacked`. Muscles are ellipsoids, fused into one skin, creased where they meet and wrapped in his own fur.
Head, ears, whiskers, feet and tail are the originals from cat.py. Test: python buff.py out_prefix"""
import math
import bpy, bmesh
from mathutils import Vector as V3, Matrix
from cat import build_mesh, rest_bones, image_material, flat_material, HIP_X, HIP_Z, THIGH, SHIN

SPEC = {'skinny': dict(shx=.088, shz=.872, ua=.140, fa=.130), 'jacked': dict(shx=.158, shz=.885, ua=.150, fa=.138)}
ARM_DOWN = math.radians(20)                                 # rest arms point sideways, 20 degrees below level
KEEP = ('face', 'whisker', 'pads', 'tail', 'foot')


def bones(kind):
    """Rest skeleton; for arms the bone's Z axis is the biceps side."""
    p = SPEC[kind]; B = rest_bones(); Z = {n: V3((0, -1, 0)) if abs((V3(t) - V3(h)).normalized().y) < .7 else V3((0, 0, 1)) for n, (_, h, t) in B.items()}
    for s, sx in (('L', 1), ('R', -1)):
        u = V3((sx * math.cos(ARM_DOWN), 0, -math.sin(ARM_DOWN))); S = V3((sx * p['shx'], 0, p['shz'])); E = S + u * p['ua']; W = E + u * p['fa']; up = V3((sx * math.sin(ARM_DOWN), 0, math.cos(ARM_DOWN)))
        for n, h, t in (('uarm_', S, E), ('farm_', E, W), ('paw_', W, W + u * .05)):
            B[n + s] = (B[n + s][0], h, t); Z[n + s] = up
    return B, Z


def muscles(kind):
    """(centre, radii, x-axis direction or None, bone, tag)"""
    p = SPEC[kind]; J = kind == 'jacked'; M = []; e = lambda c, r, b, d=None, t='': M.append((V3(c), r, d, b, t))
    if J:
        e((0, .008, .80), (.120, .078, .130), 'chest'); e((0, .002, .63), (.080, .058, .13), 'spine'); e((0, .004, .50), (.098, .074, .075), 'hips'); e((0, .012, .965), (.074, .066, .075), 'neck')
    else:
        e((0, .006, .80), (.083, .062, .115), 'chest'); e((0, .004, .64), (.058, .046, .13), 'spine'); e((0, -.012, .585), (.056, .050, .050), 'spine'); e((0, .004, .50), (.074, .058, .065), 'hips'); e((0, .010, .955), (.050, .050, .085), 'neck')
        for k in range(5):                                  # ribs
            for q in (-1, 1):
                e((q * .046, -.046 + .003 * abs(k - 2), .855 - k * .027), (.040, .0165, .0066), 'chest', V3((1, q * .55, -q * .28)))
    for s, q in (('L', 1), ('R', -1)):
        u = V3((q * math.cos(ARM_DOWN), 0, -math.sin(ARM_DOWN))); up = V3((q * math.sin(ARM_DOWN), 0, math.cos(ARM_DOWN))); S = V3((q * p['shx'], 0, p['shz'])); E = S + u * p['ua']; W = E + u * p['fa']; f = V3((0, -1, 0))
        ua, fa, pw, th, sh = ('uarm_' + s, 'farm_' + s, 'paw_' + s, 'thigh_' + s, 'shin_' + s); H = V3((q * HIP_X, .005, HIP_Z)); K = V3((q * HIP_X, .005, HIP_Z - .003 - THIGH)); A = K - V3((0, 0, SHIN))
        if J:
            e((q * .066, -.052, .848), (.076, .034, .047), 'chest', V3((1, 0, q * .10)), 'pec' + s); e((q * .060, -.046, .880), (.074, .034, .040), 'chest', V3((1, 0, q * .22)), 'pec' + s); e((q * .092, -.040, .862), (.062, .036, .046), 'chest', V3((1, 0, q * .35)), 'pec' + s)
            e((q * .055, .050, .860), (.064, .036, .062), 'chest', V3((1, 0, q * .5))); e((q * .060, .014, .945), (.066, .038, .034), 'chest', V3((1, 0, -q * .62)))                       # upper back, traps
            e((q * .116, .026, .775), (.046, .054, .120), 'chest', V3((1, 0, -q * .42)), 'lat')
            for k in range(3):
                e((q * (.106 - .008 * k), -.036, .762 - .032 * k), (.026, .026, .0125), 'chest', V3((1, 0, q * .5)))
            for k, (z, w) in enumerate(((.757, .027), (.713, .027), (.668, .026), (.617, .025))):
                e((q * w, -.054 + .002 * k, z), (.0245, .021, .0205 if k < 3 else .030), 'spine' if k > 1 else 'chest', None, 'abs')
            e((q * .064, -.022, .620), (.026, .040, .072), 'spine', V3((1, 0, -q * .15))); e((q * .026, .048, .66), (.024, .024, .12), 'spine')
            e(S + u * .012 + up * .014, (.064, .046, .050), ua, u, 'arm'); e(S + u * .006 + f * .027 + up * .002, (.060, .036, .046), ua, u, 'arm'); e(S + u * .006 - f * .026 + up * .002, (.060, .036, .046), ua, u, 'arm')
            e(S + u * .092 + up * .021, (.062, .036, .040), ua, u, 'bi'); e(S + u * .076 - up * .022, (.080, .037, .038), ua, u, 'arm'); e(S + u * .104 - up * .014 - f * .014, (.056, .028, .032), ua, u, 'arm')
            e(S + u * .075, (.10, .032, .032), ua, u); e(E, (.040, .030, .030), fa, u); e(E + u * .046 + f * .011 + up * .006, (.068, .029, .035), fa, u); e(E + u * .044 - f * .013, (.066, .028, .032), fa, u); e(W - u * .03, (.060, .024, .024), fa, u)
            P = (.034, .034, .031)
            e(H + V3((0, .040, -.03)), (.056, .055, .062), 'hips'); e(H + V3((q * .020, -.016, -.085)), (.046, .050, .108), th); e(H + V3((-q * .014, -.014, -.09)), (.042, .046, .100), th); e(H + V3((0, .030, -.10)), (.046, .042, .095), th)
            e(K + V3((q * .024, -.022, .040)), (.020, .022, .034), th); e(K + V3((-q * .022, -.024, .034)), (.021, .023, .034), th); e(K, (.036, .036, .038), sh); e(K + V3((q * .010, .020, -.068)), (.030, .034, .058), sh); e(K + V3((-q * .012, .020, -.075)), (.028, .033, .058), sh)
        else:
            e((q * .044, -.004, .905), (.050, .010, .010), 'chest', V3((1, 0, -q * .28)))                                  # collarbone
            e(S, (.032, .025, .024), ua, u); e(S + u * .070, (.095, .0185, .0185), ua, u, 'bi'); e(E, (.026, .0195, .0195), fa, u); e(E + u * .062, (.088, .0175, .0175), fa, u); P = (.030, .029, .026)
            e(H + V3((0, .012, -.02)), (.040, .042, .055), 'hips'); e(H + V3((0, 0, -.10)), (.032, .034, .150), th); e(K, (.027, .028, .034), sh); e(K + V3((0, .006, -.07)), (.023, .027, .095), sh)
        e(W + u * .026, P, pw, u)
        for k in range(4):
            e(W + u * .050 + up * .006 + f * (-.024 + .016 * k), (.014, .010, .012), pw, u)
        e(A + V3((0, 0, .06)), (.022, .024, .085), sh); e(A, (.024, .026, .026), 'foot_' + s)
    return M


def fuse(parts, voxel, faces, rounds=2):
    """Union of ellipsoids -> one closed skin with about `faces` triangles."""
    bm = bmesh.new()
    for c, r, d, *_ in parts:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=frame(c, r, d))
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m = ob.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = rounds; n = len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, faces / (2 * n)); out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); return out


def frame(c, r, d):
    x = (d or V3((1, 0, 0))).normalized(); y = V3((0, 1, 0)); y = (y - x * y.dot(x)).normalized(); z = x.cross(y); return Matrix(((x.x * r[0], y.x * r[1], z.x * r[2], c.x), (x.y * r[0], y.y * r[1], z.y * r[2], c.y), (x.z * r[0], y.z * r[1], z.z * r[2], c.z), (0, 0, 0, 1)))


def fur(name, tex, flat):
    """The cat's own fur, calmed down a little so the muscles read, times the painted creases."""
    m = image_material(name, [(tex, 'uv')]); nt = m.node_tree; d = next(n for n in nt.nodes if n.type == 'BSDF_DIFFUSE'); src = d.inputs[0].links[0].from_socket; N, L = nt.nodes.new, nt.links.new
    a = N('ShaderNodeMix'); a.data_type = 'RGBA'; a.inputs[0].default_value = flat; L(src, a.inputs['A']); a.inputs['B'].default_value = (.36, .235, .135, 1); b = N('ShaderNodeMix'); b.data_type = 'RGBA'; b.blend_type = 'MULTIPLY'; b.clamp_result = False; b.inputs[0].default_value = 1
    t = N('ShaderNodeAttribute'); t.attribute_name = 'crease'; L(a.outputs['Result'], b.inputs['A']); L(t.outputs['Color'], b.inputs['B']); L(b.outputs['Result'], d.inputs[0]); return m


def skin(name, me, mats, W, rig, coll):
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    for i, w in enumerate(W):
        for b, x in w.items():
            (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], x, 'REPLACE')
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig; return ob


def build(kind, coll):
    """-> dict(rig, body, head, shorts, shades, chain). Body shape keys: pecL, pecR, pump (jacked) / flop (skinny)."""
    J = kind == 'jacked'; B, Z = bones(kind); arm = bpy.data.armatures.new(kind + 'Rig'); rig = bpy.data.objects.new(kind + 'Rig', arm); coll.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h, t) in B.items():
        e = arm.edit_bones.new(n); e.head, e.tail = h, t; e.parent = arm.edit_bones[p] if p else None; e.align_roll(Z[n])
    bpy.ops.object.mode_set(mode='OBJECT'); P = muscles(kind); inv = [(frame(c, r, d).inverted(), min(r), b, t) for c, r, d, b, t in P]
    # ---- body skin
    me = fuse(P, .0060 if J else .0052, 9000 if J else 5200, 7); W, crease, near = [], [], []
    for v in me.vertices:
        D = sorted(((((q @ v.co).length - 1) * r, b, t) for q, r, b, t in inv), key=lambda x: x[0]); w = {}
        for d, b, _ in D[:8]:
            w[b] = w.get(b, 0) + math.exp(-max(0, d - D[0][0]) / .011)
        s = sum(w.values()); W.append({b: x / s for b, x in w.items() if x / s > .02}); gap = D[1][0]; crease.append(max(.22, min(1.26, 1.28 - (1.18 if J else .60) * math.exp(-max(0, gap) / .0055)))); near.append(D[0][2] if D[0][0] < .012 else '')
    for _ in range(1):                                      # soften the painted lines by one ring
        acc = [[c, 1] for c in crease]
        for a, b in (e.vertices for e in me.edges):
            acc[a][0] += crease[b] * .30; acc[a][1] += .30; acc[b][0] += crease[a] * .30; acc[b][1] += .30
        crease = [a / n for a, n in acc]
    S = SPEC[kind]
    bm = bmesh.new(); bm.from_mesh(me); hid = [f for f in bm.faces if all(.350 < v.co.z < .535 and abs(v.co.x) < .20 for v in f.verts)]; bmesh.ops.delete(bm, geom=hid, context='FACES_ONLY'); bm.to_mesh(me); bm.free()      # what the shorts cover can't poke through
    uv = me.uv_layers.new(name='uv'); ca = me.color_attributes.new('crease', 'FLOAT_COLOR', 'CORNER'); mi = []
    for f in me.polygons:
        c = f.center; w = {}
        for i in f.vertices:
            for b, x in W[i].items():
                k = 1 if b.startswith(('uarm', 'farm', 'paw')) else 2 if b.startswith(('thigh', 'shin', 'foot')) else 0; w[k] = w.get(k, 0) + x
        k = max(w, key=w.get); mi.append(k); uvs = []; q = 1 if c.x > 0 else -1
        for i in f.vertices:
            p = me.vertices[i].co
            if k == 0:
                a = math.atan2(p.x, -p.y); v = (1.03 - p.z) / .615
            elif k == 2:
                a = math.atan2(q * (p.x - q * HIP_X), -(p.y - .005)); v = .08 + (HIP_Z - p.z) / (THIGH + SHIN) * .89
            else:
                u = V3((q * math.cos(ARM_DOWN), 0, -math.sin(ARM_DOWN))); r = p - V3((q * S['shx'], 0, S['shz'])); t = r.dot(u); r = r - u * t; a = math.atan2(r.z, -r.y); v = .08 + t / (S['ua'] + S['fa']) * .76
            uvs.append([.5 + a / (2 * math.pi), 1 - min(.99, max(.01, v))])
        if max(x for x, _ in uvs) - min(x for x, _ in uvs) > .5:
            uvs = [[x + (1 if x < .5 else 0), y] for x, y in uvs]
        for li, i, t in zip(f.loop_indices, f.vertices, uvs):
            uv.data[li].uv = t; ca.data[li].color = (*([crease[i]] * 3), 1)
    for f, k in zip(me.polygons, mi):
        f.material_index = k; f.use_smooth = False
    flat = .26 if J else .15; body = skin(kind + 'Body', me, [fur(kind + n, n, flat) for n in ('torso', 'foreleg', 'hindleg')], W, rig, coll); body.shape_key_add(name='Basis')
    nrm = [v.normal.copy() for v in me.vertices]
    def key(name, fn):
        k = body.shape_key_add(name=name); k.value = 0
        for i, v in enumerate(me.vertices):
            o = fn(i, v.co)
            if o:
                k.data[i].co = v.co + o
    if J:
        for s in 'LR':
            key('pec' + s, lambda i, c, s=s: V3((0, -.015, .017)) if near[i] == 'pec' + s else None)
        key('pump', lambda i, c: nrm[i] * {'bi': .017, 'arm': .009, 'lat': .006}.get(near[i], 0) if near[i] in ('bi', 'arm', 'lat') else None)
    else:
        def flop(i, c):                                     # the biceps that isn't there hangs off the arm
            for s, q in (('L', 1), ('R', -1)):
                if W[i].get('uarm_' + s, 0) > .5:
                    u = V3((q * math.cos(ARM_DOWN), 0, -math.sin(ARM_DOWN))); r = c - V3((q * S['shx'], 0, S['shz'])); t = r.dot(u) / S['ua']; r = r - u * r.dot(u); return V3((0, 0, -.085)) * max(0, math.sin(math.pi * min(1, max(0, t)))) ** 1.5 if r.z < .003 else None
        key('flop', flop)
    # ---- original head, whiskers, tail and feet
    M = build_mesh(); order = [k for k in KEEP]; F = [(f, u, u2, u3, k, m) for f, u, u2, u3, k, m in zip(M.f, M.uv, M.uv2, M.uv3, M.mask, M.m) if m in KEEP]; used = sorted({i for f, *_ in F for i in f}); ix = {j: i for i, j in enumerate(used)}
    hm = bpy.data.meshes.new(kind + 'Head'); hm.from_pydata([M.v[i] for i in used], [], [[ix[i] for i in f] for f, *_ in F]); hm.polygons.foreach_set('material_index', [order.index(x[5]) for x in F])
    for nm, c in (('uv', 1), ('uv_side', 2), ('uv_back', 3)):
        hm.uv_layers.new(name=nm).data.foreach_set('uv', [c_ for x in F for q in x[c] for c_ in q])
    hm.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', [c for x in F for q in x[4] for c in (*q, 1)])
    mats = [image_material(kind + 'face', [('face_front', 'uv'), ('face_side', 'uv_side'), ('face_back', 'uv_back')]), flat_material(kind + 'whisker', (.9, .88, .84), .25), flat_material(kind + 'pads', (.36, .15, .11)), image_material(kind + 'tail', [('tail', 'uv')]), image_material(kind + 'foot', [('foot', 'uv')])]
    bm = bmesh.new(); bm.from_mesh(hm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(hm); bm.free(); head = skin(kind + 'Head', hm, mats, [M.w[i] for i in used], rig, coll)
    # ---- gym shorts, chain, shades
    e = []
    e += [(V3((0, .008, .512)), (.112, .092, .066) if J else (.088, .076, .064), None, 'hips', ''), (V3((0, .024, .468)), (.098, .098, .046) if J else (.076, .078, .044), None, 'hips', ''), (V3((0, .010, .432)), (.050, .066, .040), None, 'hips', '')]
    for s, q in (('L', 1), ('R', -1)):
        for z, r in ((.46, .076), (.41, .079), (.365, .080)) if J else ((.46, .058), (.41, .061), (.355, .064)):
            e.append((V3((q * (HIP_X + (.018 if J else .010)), .010, z)), (r, r * 1.08, .058), None, 'thigh_' + s, ''))
    sm = fuse(e, .010, 900, 24); ii = [(frame(c, r, d).inverted(), min(r), b) for c, r, d, b, _ in e]; SW = []
    for v in sm.vertices:
        w = {}
        for q, r, b in ii:
            w[b] = w.get(b, 0) + math.exp(-max(0, ((q @ v.co).length - 1) * r) / .016)
        t = sum(w.values()); SW.append({b: x / t for b, x in w.items() if x / t > .02})
    for f in sm.polygons:
        f.material_index = 1 if f.center.z > (.548 if J else .545) else 0
    blk = flat_material(kind + 'black', (.016, .016, .020)); shorts = skin(kind + 'Shorts', sm, [blk, flat_material(kind + 'band', (.55, .02, .02), .15)], SW, rig, coll); out = dict(rig=rig, body=body, head=head, shorts=shorts)
    if J:
        import scene2; ps1 = scene2.ps1                     # small shape helpers
        pts = [(math.sin(a) * .088, -.030 - .078 * max(0, math.cos(a)) ** .7 + .062 * max(0, -math.cos(a)), .935 - .055 * max(0, math.cos(a)) ** 1.5) for a in [k * math.pi / 10 for k in range(21)]]
        V, Fc = ps1.tube(pts, .0042, 4); D = ps1.loft([(-.016, .002, .002), (-.004, .009, .004), (.010, .004, .003)], 5); V += [(x, y - .112, z + .866) for x, y, z in D[0]]; Fc += [tuple(i + len(V) - len(D[0]) for i in f) for f in D[1]]
        cm = bpy.data.meshes.new('chain'); cm.from_pydata(V, [], Fc); out['chain'] = skin('jackedChain', cm, [flat_material('gold5', (.90, .62, .18), .25)], [{'chest': 1}] * len(V), rig, coll)
        X = [(-.118, -.040), (-.092, -.098), (-.048, -.124), (0, -.132), (.048, -.124), (.092, -.098), (.118, -.040)]; V, Fs, mi = [], [], []       # one wraparound visor
        for x, y in X:
            V += [(x, y, 1.128 - .010 * (abs(x) < .01)), (x * 1.01, y - .006, 1.105), (x, y, 1.078 + .010 * (abs(x) < .01)), (x, y + .004, 1.139)]
        for i in range(6):
            a, b = i * 4, i * 4 + 4; Fs += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 3, a, b, b + 3)]; mi += [0, 1, 2]
        for q in (0, 24):                                   # temples
            n = len(V); s = -1 if q == 0 else 1; V += [(s * .118, -.040, 1.135), (s * .118, -.040, 1.108), (s * .112, .055, 1.112), (s * .112, .055, 1.126)]; Fs.append((n, n + 1, n + 2, n + 3)); mi.append(2)
        gm = bpy.data.meshes.new('shades'); gm.from_pydata(V, [], Fs); gm.polygons.foreach_set('material_index', mi); out['shades'] = skin('jackedShades', gm, [flat_material('lensA', (.95, .10, .015), .50), flat_material('lensB', (.55, .006, .03), .50), blk], [{'head': 1}] * len(V), rig, coll); out['shades'].shape_key_add(name='Basis'); k = out['shades'].shape_key_add(name='slip'); k.value = 0
        for i, v in enumerate(V):
            k.data[i].co = V3(v) + V3((0, -.012 if v[1] < 0 else 0, -.050 if v[1] < -.05 else -.012))
    return out


if __name__ == '__main__':
    import sys
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for kind, x in (('skinny', -.75), ('jacked', .55)):
        c = build(kind, sc.collection); c['rig'].location.x = x; print(kind, len(c['body'].data.polygons), 'triangles'); assert all(abs(sum(g.weight for g in v.groups) - 1) < .15 for v in c['body'].data.vertices)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 6; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1200, 900; bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.05, .05, .07, 1)
    for en, r in ((3.4, (52, 0, 35)), (1.6, (60, 0, -140))):
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = en; l.rotation_euler = [math.radians(a) for a in r]; sc.collection.objects.link(l)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    for k, az in enumerate((0, 180)):
        a = math.radians(az); cam.location = (math.sin(a) * 3.6, -math.cos(a) * 3.6, .75); cam.rotation_euler = (V3((0, 0, .68)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{sys.argv[1]}_{k}.png'; bpy.ops.render.render(write_still=True)
