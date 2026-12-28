"""Low-poly tabby built from the reference sheet: one skinned mesh, one armature, photo-derived low-res textures.
Upright rest pose, faces -Y, floor at z=0. The cat's left is +X."""
import math, os
import bpy
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
from landmarks import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = ROOT + '/textures/'
V3 = Vector

# ---------------------------------------------------------------- skeleton (rest joints)
HIP_Z = 0.50
J = dict(hips=(0, 0, 0.50), spine=(0, 0, 0.60), chest=(0, 0, 0.735), neck=(0, 0, 0.93), head=(0, 0.0, 1.015))
THIGH, SHIN, FOOT_H = 0.215, 0.22, 0.062          # joint-to-joint lengths, ankle height above the sole
HIP_X, SH_X, SH_Z = 0.066, 0.096, 0.885
UARM, FARM = 0.135, 0.125
NTAIL, TAILSEG = 8, 0.062
HEAD_C = (0, -0.128, 1.075)                        # nose tip in rest pose


def rest_bones():
    """name -> (parent, head, tail)."""
    b = {'hips': (None, J['hips'], J['spine']), 'spine': ('hips', J['spine'], J['chest']), 'chest': ('spine', J['chest'], J['neck']),
         'neck': ('chest', J['neck'], J['head']), 'head': ('neck', J['head'], (0, 0, 1.17))}
    for s, sx in (('L', 1), ('R', -1)):
        h = V3((sx * HIP_X, 0.005, HIP_Z - 0.003)); k = h + V3((0, 0, -THIGH)); a = k + V3((0, 0, -SHIN))
        b['thigh_' + s] = ('hips', h, k); b['shin_' + s] = ('thigh_' + s, k, a); b['foot_' + s] = ('shin_' + s, a, a + V3((0, -0.10, 0)))
        sh = V3((sx * SH_X, 0, SH_Z)); e = sh + V3((0, 0, -UARM)); w = e + V3((0, 0, -FARM))
        b['uarm_' + s] = ('chest', sh, e); b['farm_' + s] = ('uarm_' + s, e, w); b['paw_' + s] = ('farm_' + s, w, w + V3((0, 0, -0.045)))
        eb = V3((sx * 0.076, 0.0, 1.175)); b['ear_' + s] = ('head', eb, eb + V3((sx * 0.02, 0, 0.08)))
    p, h = 'hips', V3((0, 0.075, HIP_Z - 0.01))
    for i in range(NTAIL):
        t = h + V3((0, TAILSEG, 0)); b[f'tail{i}'] = (p, h, t); p, h = f'tail{i}', t
    return b


# ---------------------------------------------------------------- mesh accumulator
class Mesh:
    def __init__(s):
        s.v, s.w, s.f, s.uv, s.uv2, s.uv3, s.mask, s.m = [], [], [], [], [], [], [], []

    def vert(s, p, w):
        s.v.append(tuple(p)); s.w.append(w); return len(s.v) - 1

    def face(s, idx, uv, m, uv2=None, uv3=None, mask=None):
        s.f.append(tuple(idx)); s.uv.append(uv); s.uv2.append(uv2 or uv); s.uv3.append(uv3 or uv)
        s.mask.append(mask or [(1, 0, 0)] * len(idx)); s.m.append(m)

    def tube(s, rings, mat, n=10, cap0=True, cap1=True, phase=0.5):
        """rings: (centre, axis_u (toward u=.5, i.e. 'front'), axis_side, r_front, r_back, r_side, v, weights)."""
        R = []
        for c, af, asd, rf, rb, rs, v, w in rings:
            c, af, asd = V3(c), V3(af), V3(asd); row = []
            for i in range(n):
                a = 2 * math.pi * (i + phase) / n; cs, sn = math.cos(a), math.sin(a)   # a=0 front, pi back
                row.append(s.vert(c + af * cs * (rf if cs > 0 else rb) + asd * sn * rs, w))
            R.append((row, v))
        for (r0, v0), (r1, v1) in zip(R, R[1:]):
            for i in range(n):
                j = (i + 1) % n; u0 = 0.5 + (i + phase) / n; u1 = u0 + 1 / n
                s.face((r0[i], r0[j], r1[j], r1[i]), [(u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1)], mat)
        for flag, (row, v) in ((cap0, R[0]), (cap1, R[-1])):
            if flag:
                c = sum((V3(s.v[i]) for i in row), V3()) / n; k = s.vert(c, s.w[row[0]])
                for i in range(n):
                    j = (i + 1) % n; u0 = 0.5 + (i + phase) / n
                    s.face((row[i], row[j], k), [(u0, 1 - v), (u0 + 1 / n, 1 - v), (u0 + .5 / n, 1 - v)], mat)
        return R


def face_uvs(p):
    """Front / side / back projection UVs of a head-space point p = (x, depth behind nose, height above nose)."""
    x, d, z = p
    fu = (FX + x * FS - 980) / 264; fv = 1 - (FY - z * FS - 0) / 276
    px, py = [sum(c * q for c, q in zip(row, (d, z, 1))) for row in _PROF]
    su, sv = (px - 975) / 269, 1 - (py - 460) / 177
    bu = (BX - x * BS - 585) / 116; bv = 1 - (BY + (0.129 - z) * BS - 20) / 130
    return (fu, fv), (su, sv), (bu, bv)


def _fit_profile():
    import numpy as np
    A = np.array([[d, z, 1] for _, (d, z) in PROFILE]); P = np.array([p for p, _ in PROFILE], float)
    sol = np.linalg.lstsq(A, P, rcond=None)[0]
    return [tuple(sol[:, 0]), tuple(sol[:, 1])]


_PROF = _fit_profile()

# half-face control points (dx px, dz px, depth): nose, muzzle, eye sockets, brow, cheeks
FACE = [(0, 6, 0.0), (0, 30, 0.020), (0, 52, 0.038), (0, 82, 0.058), (0, 105, 0.080), (0, -10, 0.007), (0, -30, 0.012), (0, -40, 0.017), (0, -57, 0.028),
        (17, 3, 0.010), (16, 30, 0.030), (24, -14, 0.010), (47, -16, 0.026), (30, -38, 0.020), (24, -52, 0.034), (54, -33, 0.052),
        (25, 44, 0.051), (32, 63, 0.054), (45, 67, 0.058), (57, 61, 0.066), (63, 47, 0.076), (56, 34, 0.068), (44, 28, 0.058), (31, 33, 0.052), (44, 47, 0.053),
        (30, 86, 0.061), (62, 82, 0.082), (44, 104, 0.090), (66, 14, 0.060), (80, 40, 0.095), (76, -8, 0.082)]
SIL_D = 0.120


def head_mesh(M):
    W = {'head': 1.0}
    o = V3(HEAD_C)
    pts, dep = [], []
    for s in (1, -1):
        for dx, dz, d in FACE:
            if s < 0 and dx == 0:
                continue
            pts.append((s * dx / FS, dz / FS)); dep.append(d)
    n_in = len(pts)
    ring = [(dx, dz) for dx, dz in OUTLINE] + [(-dx, dz) for dx, dz in OUTLINE[-2:0:-1]]
    sil = [(dx / FS, dz / FS) for dx, dz in ring]
    n = len(sil); pts += sil; dep += [SIL_D - (0.052 if dz < -55 else 0.030 if dz < -40 else 0.010 if dz < 0 else 0) for _, dz in ring]    # jaw tucks in gently, no steep facets
    res = delaunay_2d_cdt([V3(p) for p in pts], [(n_in + i, n_in + (i + 1) % n) for i in range(n)], [], 1, 1e-6)
    vs, faces, orig = res[0], res[2], res[3]
    P = [(v.x, dep[orig[i][0]], v.y) for i, v in enumerate(vs)]
    sil_i = [next(i for i, q in enumerate(orig) if n_in + k in q) for k in range(n)]
    mid = 0.030                                                     # height the skull closes around
    rows = [sil_i]
    for d, k in ((0.160, 1.0), (0.200, 0.86), (0.228, 0.55)):
        rows.append([len(P) + i for i in range(n)])
        P += [(P[i][0] * k, d, mid + (P[i][2] - mid) * k) for i in sil_i]
    P.append((0, 0.238, mid)); last = len(P) - 1
    F = [tuple(f) for f in faces]
    for a, b in zip(rows, rows[1:]):
        F += [(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]
    F += [(rows[-1][i], rows[-1][(i + 1) % n], last) for i in range(n)]
    # projection weights per vertex: front -> side -> back, by depth and how far out the point sits
    def mask(p):
        x, d, z = p
        out = min(1, abs(x) / 0.075)
        fr = 1 - min(1, max(0, (d - 0.095) / 0.035)); bk = min(1, max(0, (d - 0.165) / 0.045))
        top = min(1, max(0, (z - 0.095) / 0.03)) * (1 - fr)
        sd = max(0, 1 - fr - bk) * out * (1 - top); bk = 1 - fr - sd
        return fr, sd, bk
    base = [M.vert(o + V3((p[0], p[1], p[2])), W) for p in P]
    def put(f, P, base, m=None):
        U = [face_uvs(P[i]) for i in f]
        M.face([base[i] for i in f], [u[0] for u in U], 'face', [u[1] for u in U], [u[2] for u in U], m or [mask(P[i]) for i in f])
    for f in F:
        put(f, P, base)
    # ears: cupped front (front photo), furry back (back photo)
    for s, sd in ((1, 'L'), (-1, 'R')):
        e = [(s * dx / FS, dd, dz / FS) for (dx, dz), dd in zip(EAR, (0.098, 0.108, 0.124, 0.132, 0.140))]
        cup = (s * 78 / FS, 0.127, 110 / FS); bk = (s * 80 / FS, 0.178, 92 / FS); bm = (s * 90 / FS, 0.150, 138 / FS)
        EP = e + [cup, bk, bm]
        wb, wt = {'head': 0.7, 'ear_' + sd: 0.3}, {'ear_' + sd: 1.0}
        eb = [M.vert(o + V3(p), w) for p, w in zip(EP, (wb, wt, wt, wt, wb, wb, wb, wt))]
        for f in ((0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)):
            put(f, EP, eb, [(1, 0, 0)] * 3)
        for f in ((1, 0, 6), (1, 6, 7), (2, 1, 7), (3, 2, 7), (3, 7, 6), (4, 3, 6)):
            put(f, EP, eb, [(0, 0, 1)] * 3)
        # whiskers: long, white, thin -- as in the sheet
        for k, (dx, dz, ang, L) in enumerate(((44, -8, 6, .135), (47, -14, -4, .150), (46, -20, -14, .150), (42, -26, -26, .135), (36, -30, -40, .115))):
            r = V3((s * dx / FS, 0.028, dz / FS)); a = math.radians(ang)
            t = r + V3((s * math.cos(a) * L, 0.035, math.sin(a) * L)); m_ = r.lerp(t, .5) + V3((0, 0, .010))
            q = [M.vert(o + p, W) for p in (r + V3((0, 0, .0009)), r - V3((0, 0, .0009)), m_ + V3((0, 0, .0007)), m_ - V3((0, 0, .0007)), t)]
            for f in ((q[0], q[1], q[3], q[2]), (q[2], q[3], q[4])):
                M.face(f, [(0, 0)] * len(f), 'whisker')


def build_mesh():
    M = Mesh()
    F, X, Z = (0, -1, 0), (1, 0, 0), (0, 0, 1)
    # ---- torso + neck
    T = [(0.415, .050, .050, .055, 1.0, {'hips': 1}), (0.450, .080, .080, .095, .96, {'hips': 1}), (0.500, .100, .096, .124, .86, {'hips': 1}),
         (0.565, .104, .098, .126, .74, {'hips': .55, 'spine': .45}), (0.645, .101, .096, .117, .60, {'spine': .75, 'chest': .25}),
         (0.725, .098, .094, .110, .46, {'spine': .4, 'chest': .6}), (0.810, .098, .092, .110, .32, {'chest': 1}),
         (0.880, .094, .090, .110, .20, {'chest': 1}), (0.930, .088, .088, .104, .12, {'chest': .5, 'neck': .5}),
         (0.980, .078, .086, .096, .05, {'neck': 1}), (1.030, .058, .080, .084, .0, {'neck': .4, 'head': .6})]
    M.tube([((0, 0.004, z), F, X, rf, rb, rs, v, w) for z, rf, rb, rs, v, w in T], 'torso', n=12)
    for s, sx in (('L', 1), ('R', -1)):
        S = (sx, 0, 0)
        # ---- hind legs: big haunch, slim striped shin
        hx, ky, ay = sx * HIP_X, HIP_Z - .003 - THIGH, HIP_Z - .003 - THIGH - SHIN
        th, sh, ft = 'thigh_' + s, 'shin_' + s, 'foot_' + s
        L = [(HIP_Z + .045, .040, .045, .034, 0, {'hips': .6, th: .4}), (HIP_Z + .010, .074, .078, .060, .08, {'hips': .25, th: .75}), (HIP_Z - .055, .078, .080, .064, .22, {th: 1}),
             (HIP_Z - .125, .063, .062, .053, .36, {th: 1}), (ky + .032, .049, .046, .042, .48, {th: .85, sh: .15}), (ky, .045, .039, .038, .55, {th: .5, sh: .5}),
             (ky - .040, .038, .040, .035, .64, {th: .1, sh: .9}), (ky - .110, .031, .034, .030, .78, {sh: 1}), (ay + .040, .024, .026, .024, .90, {sh: 1}),
             (ay, .023, .027, .024, .97, {sh: .5, ft: .5}), (ay - .030, .022, .024, .024, 1.0, {ft: 1})]
        M.tube([((hx, .005, z), F, S, rf, rb, rs, v, w) for z, rf, rb, rs, v, w in L], 'hindleg', n=8)
        # long hind foot along -Y (this is what kicks): rings perpendicular to the foot
        zc = ay - .030
        O = [(.040, .018, .022, .020, 0), (.022, .032, .030, .029, .10), (-.020, .030, .030, .029, .35), (-.062, .026, .030, .032, .60), (-.096, .025, .030, .039, .80), (-.122, .020, .028, .036, .92), (-.138, .009, .016, .022, 1.0)]
        M.tube([((hx, y + .005, zc), Z, (-sx, 0, 0), rf, rb, rs, v, {ft: 1}) for y, rf, rb, rs, v in O], 'foot', n=8)
        for dx, dy, r in ((0, -.070, .019), (-.022, -.108, .0095), (-.008, -.118, .010), (.008, -.118, .010), (.022, -.108, .0095)):   # toe beans
            c = V3((hx + dx, dy, zc - .0305)); q = [M.vert(c + V3((math.cos(a) * r, math.sin(a) * r * .9, .004)), {ft: 1}) for a in [k * math.pi / 3 for k in range(6)]]
            t = M.vert(c - V3((0, 0, .003)), {ft: 1})
            for k in range(6):
                M.face((q[k], t, q[(k + 1) % 6]), [(0, 0)] * 3, 'pads')
        # ---- forelegs as arms
        ax = sx * SH_X; ez, wz = SH_Z - UARM, SH_Z - UARM - FARM
        ua, fa, pw = 'uarm_' + s, 'farm_' + s, 'paw_' + s
        A = [(SH_Z + .030, .026, .028, .022, 0, {'chest': .5, ua: .5}), (SH_Z, .042, .044, .032, .08, {'chest': .2, ua: .8}), (SH_Z - .065, .037, .040, .030, .25, {ua: 1}),
             (ez + .020, .029, .030, .027, .42, {ua: .85, fa: .15}), (ez, .027, .030, .026, .48, {ua: .5, fa: .5}), (ez - .035, .026, .027, .025, .57, {fa: 1}),
             (wz + .020, .021, .022, .022, .78, {fa: 1}), (wz, .021, .021, .022, .84, {fa: .5, pw: .5}), (wz - .022, .030, .022, .029, .91, {pw: 1}),
             (wz - .042, .031, .021, .029, .97, {pw: 1}), (wz - .055, .017, .012, .018, 1.0, {pw: 1})]
        M.tube([((ax, 0, z), F, S, rf, rb, rs, v, w) for z, rf, rb, rs, v, w in A], 'foreleg', n=8)
    # ---- tail along +Y in rest
    rr = [.024, .024, .023, .023, .022, .022, .021, .020, .012]
    rings = []
    for i, r in enumerate(rr):
        w = {'hips': .6, 'tail0': .4} if i == 0 else {f'tail{i - 1}': .5, f'tail{i}': .5} if i < NTAIL else {f'tail{NTAIL - 1}': 1}
        rings.append(((0, .075 + i * TAILSEG, HIP_Z - .01), Z, X, r, r, r, i / NTAIL, w))
    M.tube(rings, 'tail', n=7)
    head_mesh(M)
    return M


# ---------------------------------------------------------------- blender data
def image_material(name, files):
    m = bpy.data.materials.new('cat_' + name); nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    d = N('ShaderNodeBsdfDiffuse'); out = N('ShaderNodeOutputMaterial'); L(d.outputs[0], out.inputs[0])
    cols = []
    for fn, uv in files:
        im = bpy.data.images.load(TEX + fn + '.png', check_existing=True); im.pack()
        t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'
        u = N('ShaderNodeUVMap'); u.uv_map = uv; L(u.outputs[0], t.inputs[0]); cols.append(t.outputs[0])
    c = cols[0]
    if len(cols) == 3:
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; s = N('ShaderNodeSeparateColor'); L(a.outputs['Color'], s.inputs[0])
        for k in (1, 2):
            x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(s.outputs[k], x.inputs[0]); L(c, x.inputs['A']); L(cols[k], x.inputs['B']); c = x.outputs['Result']
    L(c, d.inputs[0])
    return m


def flat_material(name, rgb, emit=0.0):
    m = bpy.data.materials.new('cat_' + name); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = .8
    b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def build_cat(coll):
    M = build_mesh()
    me = bpy.data.meshes.new('LowPolyTabby'); me.from_pydata(M.v, [], M.f)
    mats = {n: image_material(n, [(n, 'uv')]) for n in ('torso', 'foreleg', 'hindleg', 'foot', 'tail')}
    mats['face'] = image_material('face', [('face_front', 'uv'), ('face_side', 'uv_side'), ('face_back', 'uv_back')])
    mats['pads'] = flat_material('pads', (.36, .15, .11)); mats['whisker'] = flat_material('whisker', (.9, .88, .84), .25)
    order = list(mats)
    for n in order:
        me.materials.append(mats[n])
    me.polygons.foreach_set('material_index', [order.index(m) for m in M.m])
    for nm, data in (('uv', M.uv), ('uv_side', M.uv2), ('uv_back', M.uv3)):
        me.uv_layers.new(name=nm).data.foreach_set('uv', [c for f in data for q in f for c in q])
    ca = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', [c for f in M.mask for q in f for c in (*q, 1)])
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('LowPolyTabby', me); coll.objects.link(ob)
    B = rest_bones()
    arm = bpy.data.armatures.new('CatRig'); rig = bpy.data.objects.new('CatRig', arm); coll.objects.link(rig)
    vl = bpy.context.view_layer; vl.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h, t) in B.items():
        e = arm.edit_bones.new(n); e.head, e.tail = h, t; e.parent = arm.edit_bones[p] if p else None
        d = (V3(t) - V3(h)).normalized(); e.align_roll(V3((0, -1, 0)) if abs(d.y) < .7 else V3((0, 0, 1)))    # bone Z = front / up
    bpy.ops.object.mode_set(mode='OBJECT')
    for n in B:
        g = ob.vertex_groups.new(name=n)
        for i, w in enumerate(M.w):
            if n in w:
                g.add([i], w[n], 'REPLACE')
    ob.parent = rig; mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
    return ob, rig


if __name__ == '__main__':     # lookdev turntable of the rest pose
    import sys
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    ob, rig = build_cat(sc.collection)
    print('faces', len(ob.data.polygons), 'verts', len(ob.data.vertices))
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 4; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 400, 640
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.06, .06, .07, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1
    for e, r in ((3.2, (50, 0, 25)), (1.2, (60, 0, 200))):
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = e; l.rotation_euler = [math.radians(a) for a in r]; sc.collection.objects.link(l)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70
    for k, (az, zt, dist) in enumerate(((0, .64, 4.2), (40, .64, 4.2), (90, .64, 4.2), (180, .64, 4.2), (0, 1.07, 1.3), (35, 1.07, 1.3), (80, 1.07, 1.3), (150, 1.07, 1.3))):
        a = math.radians(az); cam.location = (math.sin(a) * dist, -math.cos(a) * dist, zt + .1 * (dist > 2)); cam.rotation_euler = (V3((0, 0, zt)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{sys.argv[1]}_{k}.png'; bpy.ops.render.render(write_still=True)
