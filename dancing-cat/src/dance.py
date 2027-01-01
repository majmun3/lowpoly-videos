"""Jumpstyle choreography + solver for the cat rig. Pure function of musical time (beats).
Every step = (beat landed on, support leg, move of the free leg, body yaw, stage position).
Landings sit exactly on the kick drum; planted feet are locked to the floor; legs are two-bone IK."""
import bisect, math
import bpy                           # must load before mathutils
from mathutils import Vector as V3, Matrix, Quaternion
from cat import rest_bones, HIP_X, SH_X, SH_Z, THIGH, SHIN, UARM, FARM, FOOT_H, NTAIL, TAILSEG

BEATS = 32
BPM = 135.05
SPB = 60 / BPM                       # seconds per beat
R = math.radians

# beat, support, free move, yaw deg, (x, y) stage offset.  Support 'B' = both feet, move names the stance.
STEPS = [
    # --- A: the oldschool basic (narration)
    (0, 'L', 'F', 46, (0, 0)), (1, 'R', 'F', 46, (0, 0)), (2, 'L', 'F', 42, (0, 0)), (3, 'R', 'BK', 42, (0, 0)),
    (4, 'R', 'F', -20, (0, 0)), (5, 'L', 'F', -46, (0, 0)), (6, 'R', 'BK', -46, (0, 0)), (7, 'B', 'open', 0, (0, 0)),
    # --- B: the drop -- hard kicks, 80 degree direction changes, double kick, drum-fill side switch at 15.5
    (8, 'L', 'FH', 56, (0, 0)), (9, 'R', 'F', 56, (.03, 0)), (10, 'L', 'FH', 56, (.05, 0)), (10.5, 'L', 'F', 56, (.05, 0)), (11, 'R', 'BK', 56, (.04, 0)),
    (12, 'R', 'FH', -56, (0, 0)), (13, 'L', 'F', -56, (-.03, 0)), (13.5, 'L', 'K', -56, (-.03, 0)), (14, 'R', 'FH', -56, (-.05, 0)),
    (15, 'L', 'S', 0, (-.02, 0)), (15.5, 'R', 'S', 0, (.02, 0)),
    # --- C: footwork -- cross / open / cross, heel and toe taps, knee lifts, syncopated heel-click jump
    (16, 'B', 'crossL', 0, (0, 0)), (16.5, 'B', 'open', 0, (0, 0)), (17, 'B', 'crossR', 0, (0, 0)), (17.5, 'B', 'open', 0, (0, 0)),
    (18, 'L', 'H', 40, (0, 0)), (18.5, 'R', 'H', -40, (0, 0)), (19, 'L', 'H', 40, (0, 0)), (19.5, 'L', 'T', 40, (0, 0)),
    (20, 'R', 'K', 44, (0, 0)), (20.5, 'R', 'F', 44, (0, 0)), (21, 'L', 'K', -44, (0, 0)), (21.5, 'L', 'F', -44, (0, 0)),
    (22, 'B', 'squat', 0, (0, 0)), (22.75, 'B', 'crossL', 0, (0, 0)), (23.5, 'R', 'S', 0, (0, 0)),
    # --- D: finale -- double-time switches in profile, 180 flip, kicking 360, stomp back into the first pose
    (24, 'L', 'FH', 72, (0, 0)), (24.5, 'R', 'F', 72, (0, 0)), (25, 'L', 'F', 72, (0, 0)), (25.5, 'R', 'F', 72, (0, 0)), (26, 'L', 'FH', 72, (0, 0)), (26.5, 'R', 'BK', 72, (0, 0)),
    (27, 'R', 'FH', -72, (0, 0)), (27.5, 'L', 'F', -72, (0, 0)), (28, 'R', 'FH', -72, (0, 0)), (28.5, 'L', 'BK', -72, (0, 0)),
    (29, 'L', 'FH', -165, (0, 0)), (30, 'R', 'S', -270, (0, 0)), (31, 'B', 'crossR', -346, (0, 0)), (31.5, 'R', 'K', -330, (0, 0)),
]
YAW_LOOP = -360                      # net rotation after one loop

# free-leg ankle targets, body frame: (outward, forward, height), foot pitch (+ = toes up)
MOVES = {'F': ((-.012, .315, .215), 28), 'FH': ((-.018, .372, .375), 48), 'BK': ((.00, -.235, .285), -82), 'S': ((.285, .03, .235), 12),
         'K': ((-.01, .185, .345), -28), 'H': ((.00, .245, None), 42), 'T': ((-.115, -.150, None), -62)}
STANCE = {'open': ((.065, .0), (.065, .0)), 'squat': ((.050, .0), (.050, .0)), 'crossL': ((-.050, .075), (-.050, -.070)), 'crossR': ((-.050, -.070), (-.050, .075))}
JUMP = {0.5: .042, 0.75: .230, 1.0: .118}


def smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


class Curve:
    """Hermite curve over scalar/vector keys (t, value, stop). stop keys have zero velocity; holds stay exactly constant."""
    def __init__(s, keys):
        keys.sort(key=lambda k: k[0]); s.k = keys; s.t = [k[0] for k in keys]; n = len(keys); s.m = []
        for i, (t, v, stop) in enumerate(keys):
            if stop or i in (0, n - 1):
                s.m.append(v * 0)
            else:
                (t0, v0, _), (t1, v1, _) = keys[i - 1], keys[i + 1]; s.m.append((v1 - v0) * (1 / (t1 - t0)))

    def __call__(s, t):
        i = min(max(bisect.bisect_right(s.t, t) - 1, 0), len(s.t) - 2)
        (t0, a, _), (t1, b, _) = s.k[i], s.k[i + 1]; h = t1 - t0; u = min(1, max(0, (t - t0) / h)); u2, u3 = u * u, u * u * u
        return a * (2 * u3 - 3 * u2 + 1) + s.m[i] * ((u3 - 2 * u2 + u) * h) + b * (3 * u2 - 2 * u3) + s.m[i + 1] * ((u3 - u2) * h)


def warp(b, A=.72, b0=22.12, b1=22.75):
    """Speed ramp: the heel-click jump hangs in the air at ~1/4 speed, then slams down exactly on the drum."""
    c = b % BEATS
    if not b0 < c < b1:
        return b
    u = (c - b0) / (b1 - b0); return b - c + b0 + (b1 - b0) * (u + A * math.sin(2 * math.pi * u) / (2 * math.pi))


def rz(a):
    return Matrix.Rotation(a, 3, 'Z')


def planted(pos2, yaw, pitch):
    """Ankle position when the foot touches the floor at pos2 (its flat-footed ankle xy): rolls over toe ball or heel."""
    piv = (.098, -.058) if pitch < 0 else (-.030, -.058)
    c, s = math.cos(R(pitch)), math.sin(R(pitch))
    fx, z = piv[0] - (piv[0] * c - piv[1] * s), .004 - (piv[0] * s + piv[1] * c)
    f = rz(yaw) @ V3((0, -1, 0))
    return V3((pos2[0], pos2[1], 0)) + f * fx + V3((0, 0, z))


class Dance:
    beats, spb, warp = BEATS, SPB, staticmethod(warp)
    cuts = ()                        # beats with a hidden pose change: head and tail springs restart there

    def __init__(s):
        st = []
        for k in (-1, 0, 1):          # three loops so every curve is periodic across the cut
            st += [(b + k * BEATS, sup, mv, R(y + k * YAW_LOOP), xy) for b, sup, mv, y, xy in STEPS]
        s.st = st; s.contacts = {'L': [], 'R': []}
        F = {sd: dict(pos=[], pitch=[], yaw=[]) for sd in 'LR'}
        hz, hx, yaw, lean, roll, twist, armL, armR, tuck = [], [], [], [], [], [], [], [], []

        def local(xy, yw, side, out, fwd, z):
            sx = 1 if side == 'L' else -1
            v = rz(yw) @ V3((sx * (HIP_X + out), -fwd, 0)); return V3((xy[0] + v.x, xy[1] + v.y, z))

        def role(i, sd):
            return 'sup' if st[i][1] in (sd, 'B') else 'free'

        def spot(i, sd):
            """Flat-footed ankle (x, y) + yaw of a supporting foot at step i."""
            _, sup, mv, yw, xy = st[i]
            if sup == 'B':
                o, f = STANCE[mv][0 if sd == 'L' else 1]; p = local(xy, yw, sd, o - HIP_X, f, 0)
                return (p.x, p.y), yw + (1 if sd == 'L' else -1) * R(14 if mv in ('open', 'squat') else -4)
            p = local(xy, yw, sd, -.040, .0, 0); return (p.x, p.y), yw + (1 if sd == 'L' else -1) * R(10)

        for i in range(len(st) - 1):
            t, sup, mv, yw, xy = st[i]; t1, sup1, mv1, yw1, xy1 = st[i + 1]; d = t1 - t; J = JUMP[d]
            air = .46 if d > .9 else .42 if d < .6 else .24                 # fraction of the step spent on the floor
            for sd in 'LR':
                sx = 1 if sd == 'L' else -1; K = F[sd]; yf = yw + sx * R(8)
                stop = True
                if role(i, sd) == 'sup':
                    p2, y2 = spot(i, sd); lift = t + air * d
                    K['pos'] += [(t - .015, planted(p2, y2, -14), 0), (t + .05 * d, planted(p2, y2, 0), stop), (lift - .10 * d, planted(p2, y2, 0), stop), (lift + .02 * d, planted(p2, y2, -38), 0)]
                    K['pitch'] += [(t - .015, -14., 0), (t + .05 * d, 0., stop), (lift - .10 * d, 0., stop), (lift + .02 * d, -38., 0)]
                    K['yaw'] += [(t - .015, y2, stop), (lift, y2, stop)]
                    s.contacts[sd].append((t + .05 * d, lift - .10 * d, p2))
                else:
                    (o, f, z), pt = MOVES[mv]
                    if z is None:                                             # heel / toe tap: touches the floor
                        v = local(xy, yw, sd, o, f, 0); p = planted((v.x, v.y), yf, pt)
                    else:
                        p = local(xy, yw, sd, o, f, z)
                    e = .16 if d > .9 else .10
                    back = local(xy, yw, sd, o, f * .93, z * .97 if z else 0) if z else p
                    K['pos'] += [(t + .01, p, stop), (t + e, back, 0)]; K['pitch'] += [(t + .01, float(pt), stop), (t + e, pt * .92, 0)]; K['yaw'] += [(t, yf, stop)]
                # mid-air chamber toward the next role
                tm = t + (air + (1 - air) * .52) * d; ym = yw + (yw1 - yw) * .55; xm = V3(xy).lerp(V3(xy1), .55)
                nxt = role(i + 1, sd); hop = J * .75
                if nxt == 'sup':
                    if mv == 'squat':                                         # hi-tic: heels clicked together at the top of the jump
                        K['pos'].append((tm, local(xm, ym, sd, -.048, -.115, .235 + hop * .5), 0)); K['pitch'].append((tm, -48., 0))
                    else:
                        q, _ = spot(i + 1, sd); base = local(xm, ym, sd, -.03, .03, 0).lerp(V3((q[0], q[1], 0)), .6); base.z = FOOT_H + (.070 if role(i, sd) == 'sup' else .100) * (1 if d > .6 else .62) + hop * .55
                        K['pos'].append((tm, base, 0)); K['pitch'].append((tm, -24., 0))
                elif mv1 in ('BK', 'T'):
                    K['pos'].append((tm, local(xm, ym, sd, -.01, -.03, .165 + hop * .5), 0)); K['pitch'].append((tm, -40., 0))
                else:                                                         # knee up, shin folded, ready to snap the kick
                    K['pos'].append((tm, local(xm, ym, sd, -.012, -.045 if d > .6 else .02, .225 + hop * .5), 0)); K['pitch'].append((tm, -46., 0))
            # hips: land -> compress -> push -> fly
            deep = {'squat': .100, 'open': .055 if d > .9 else .03}.get(mv, .032 if d > .9 else .018)
            hz += [(t, .462, 0), (t + .17 * d, .458 - deep, stop), (t + air * d, .478, 0), (t + (air + (1 - air) * .5) * d, .476 + J, stop)]
            if sup == 'B':
                cx = V3((xy[0], xy[1], 0))
            else:
                (px, py), _ = spot(i, sup); k = {'F': .055, 'FH': .075, 'BK': -.05, 'S': 0, 'K': .02, 'H': .035, 'T': -.02}[mv]
                cx = V3((xy[0], xy[1], 0)).lerp(V3((px, py, 0)), .62) + rz(yw) @ V3((0, k, 0))   # counterweight the kick
            hx += [(t + .04 * d, cx, 0), (t + .36 * d, cx, 0)]
            yaw += [(t, yw, 0), (t + .40 * d, yw, 0)]
            fs = 0 if sup == 'B' else (1 if sup == 'R' else -1)                # +1 = left leg is free
            lean += [(t + .02, {'F': -8., 'FH': -18., 'BK': 17., 'S': 2., 'K': -3., 'H': -6., 'T': 9., 'squat': 20., 'open': 9.}.get(mv, 5.), stop), (t + (air + (1 - air) * .5) * d, 3., 0)]
            roll += [(t + .03, fs * (15. if mv == 'S' else 5.5), stop)]
            twist += [(t + .02, fs * {'F': -13., 'FH': -18., 'BK': 15., 'K': -10., 'H': -11., 'T': 12.}.get(mv, 0.), stop)]
            sw = {'F': 1., 'FH': 1.25, 'BK': -1., 'K': .9, 'H': .6, 'T': -.6}.get(mv, 0.) * fs
            armL += [(t + .06, -sw, stop)]; armR += [(t + .06, sw, stop)]
        s.F = {sd: {k: Curve(v) for k, v in F[sd].items()} for sd in 'LR'}
        s.hz, s.hx, s.yaw, s.lean, s.roll, s.twist, s.aL, s.aR = map(Curve, (hz, hx, yaw, lean, roll, twist, armL, armR))
        s.gaze = lambda b: 0.0        # world yaw (rad) the cat stares at; set by the shot list
        s.clamped = 0
        B = rest_bones(); s.parent = {n: p for n, (p, _, _) in B.items()}
        s.rest = {n: s.frame(V3(h), V3(t) - V3(h), V3((0, -1, 0)) if abs((V3(t) - V3(h)).normalized().y) < .7 else V3((0, 0, 1))) for n, (p, h, t) in B.items()}
        s.sim = None

    @staticmethod
    def frame(o, y, z):
        y = y.normalized(); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
        return Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))

    # ---------------------------------------------------------------- primary pose
    def core(s, b):
        b = s.warp(b); yw = s.yaw(b); ln, rl, tw = R(s.lean(b)), R(s.roll(b)), R(s.twist(b)); p = s.hx(b); p.z = s.hz(b)
        eu = lambda y, pt, r: rz(y) @ Matrix.Rotation(pt, 3, 'X') @ Matrix.Rotation(r, 3, 'Y')
        hips = eu(yw + tw, ln * .55, rl * .8); spine = eu(yw + tw * .3, ln * .85, rl * .2); chest = eu(yw - tw * .75, ln * .9, -rl * .35)
        return yw, p, hips, spine, chest

    def pose(s, b):
        """dict bone -> 4x4 armature-space matrix at beat b (0..BEATS)."""
        yw, p, Rh, Rs, Rc = s.core(b); S = s.sample(b); b = s.warp(b); M = {}
        up, fr = V3((0, 0, 1)), V3((0, -1, 0))
        M['hips'] = s.frame(p, Rh @ up, Rh @ fr); q = p + Rh @ V3((0, 0, .10))
        M['spine'] = s.frame(q, Rs @ up, Rs @ fr); q = q + Rs @ V3((0, 0, .135))
        M['chest'] = s.frame(q, Rc @ up, Rc @ fr); c0 = q
        nb = q + Rc @ V3((0, 0, .195)); Rn = rz(yw * .5 + S['hy'] * .5) if abs(yw - S['hy']) < 3 else Rc
        nd = (Rc @ up) * .55 + up * .45 + (Rn @ fr) * .10
        M['neck'] = s.frame(nb, nd, Rn @ fr); hb = nb + nd.normalized() * .085
        Rhd = rz(S['hy']) @ Matrix.Rotation(S['hp'], 3, 'X') @ Matrix.Rotation(S['hr'], 3, 'Y')
        M['head'] = s.frame(hb, Rhd @ up, Rhd @ fr)
        for sd, sx in (('L', 1), ('R', -1)):
            e = Rhd @ (V3((sx * .076, 0, .160))); a = S['ear' + sd]
            d = Rhd @ (Matrix.Rotation(a, 3, 'X') @ Matrix.Rotation(sx * abs(a) * .35, 3, 'Y') @ V3((sx * .02, 0, .08)))
            M['ear_' + sd] = s.frame(hb + e, d, Rhd @ fr)
            # leg
            K = s.F[sd]; ank = K['pos'](b); pt, fy = R(K['pitch'](b)), K['yaw'](b)
            H = p + Rh @ V3((sx * HIP_X, .005, -.003)); v = ank - H; L = v.length; mx = (THIGH + SHIN) * .9985
            if L > mx:
                s.clamped = max(s.clamped, L - mx); v *= mx / L; ank = H + v; L = mx
            n = v / L; pole = s.pole(b, sd, sx, yw, fy); pole = (pole - n * pole.dot(n)).normalized()
            ca = max(-1, min(1, (THIGH ** 2 + L * L - SHIN ** 2) / (2 * THIGH * L))); kn = H + n * (THIGH * ca) + pole * (THIGH * math.sqrt(1 - ca * ca))
            M['thigh_' + sd] = s.frame(H, kn - H, pole + n * .001); M['shin_' + sd] = s.frame(kn, ank - kn, pole)
            Rf = rz(fy); fd = Rf @ V3((0, -math.cos(pt), math.sin(pt))); M['foot_' + sd] = s.frame(ank, fd, Rf @ V3((0, math.sin(pt), math.cos(pt))))
            s.arm(b, sd, sx, Rc, c0, S, M)
        T = S['tail']; ref = Rh @ up
        for i in range(NTAIL):
            d = T[i + 1] - T[i]; M[f'tail{i}'] = s.frame(T[i], d, ref if abs(d.normalized().dot(ref)) < .92 else Rh @ fr); ref = M[f'tail{i}'].col[2].xyz
        return M

    def pole(s, b, sd, sx, yw, fy):
        """Direction the knee points."""
        return rz(yw * .35 + fy * .65) @ V3((sx * .16, -1, .15))

    def arm(s, b, sd, sx, Rc, c0, S, M):
        up, fr = V3((0, 0, 1)), V3((0, -1, 0))
        # arm: loose, elbows bent, small opposite swing -- never waving
        sw = (s.aL if sd == 'L' else s.aR)(b); fl = S['arm']
        ua = Rc @ Matrix.Rotation(sx * -(R(17) + fl * .9), 3, 'Y') @ Matrix.Rotation(-(R(4) + R(22) * sw), 3, 'X')
        sh = c0 + Rc @ V3((sx * SH_X, 0, SH_Z - .735)); el = sh + ua @ V3((0, 0, -UARM))
        fa = ua @ Matrix.Rotation(-(R(82) + R(14) * sw + fl * .8), 3, 'X') @ Matrix.Rotation(sx * R(16), 3, 'Y')
        wr = el + fa @ V3((0, 0, -FARM)); pw = fa @ Matrix.Rotation(R(34) + fl * 1.3, 3, 'X')
        M['uarm_' + sd] = s.frame(sh, ua @ -up, ua @ fr); M['farm_' + sd] = s.frame(el, fa @ -up, fa @ fr); M['paw_' + sd] = s.frame(wr, pw @ -up, pw @ fr)

    # ---------------------------------------------------------------- springs: tail, ears, arms, head (two loops -> periodic)
    def tail_target(s, b):
        yw, p, Rh, _, _ = s.core(b); a = V3(p) + Rh @ V3((0, .075, -.01)); out = [a]
        sway = math.sin(b * math.pi) * .34; ang = [28, 52, 70, 80, 84, 74, 52, 24]   # tail carried high with a hooked tip
        for i in range(NTAIL):
            e = R(ang[i]); k = (i / NTAIL) ** 1.2
            out.append(out[-1] + Rh @ V3((math.sin(sway * k * 1.6), math.cos(e), math.sin(e))).normalized() * TAILSEG)
        return out

    def simulate(s, per_beat=96):
        dt = s.spb / per_beat; n = s.beats * per_beat
        T = s.tail_target(0); old = [q.copy() for q in T]; st = dict(earL=0., earR=0., arm=0., hp=0., hr=0.); vel = {k: 0. for k in st}
        hy, hv = s.gaze(0), 0.; pz = [s.hz(-2 / per_beat), s.hz(-1 / per_beat)]; rec = []
        for j in range(2 * n):
            b = (j % n) / per_beat; tg = s.tail_target(b); new = [tg[0]]; fresh = b in s.cuts
            if fresh:
                T, old = [q.copy() for q in tg], [q.copy() for q in tg]
            for i in range(1, NTAIL + 1):
                k = 260 * (1 - i / (NTAIL + 1)) ** 1.5 + 34
                a = (tg[i] - T[i]) * k; q = T[i] + (T[i] - old[i]) * math.exp(-5.5 * dt) + a * dt * dt; new.append(q)
            for _ in range(5):
                for i in range(1, NTAIL + 1):
                    d = new[i] - new[i - 1]; new[i] = new[i - 1] + d * (TAILSEG / d.length)
            old, T = T, new
            z = s.hz(s.warp(b)); acc = (z - 2 * pz[1] + pz[0]) / dt ** 2; pz = [pz[1], z]; acc = max(-14, min(14, acc))
            for key, k, c, g in (('earL', 420, 13, .55), ('earR', 380, 12, .55), ('arm', 230, 13, -.42), ('hp', 260, 17, .30), ('hr', 200, 14, 0)):
                tgt = R(s.roll(b)) * .35 if key == 'hr' else 0
                vel[key] += (-k * (st[key] - tgt) - c * vel[key] + acc * g) * dt; st[key] += vel[key] * dt
            # deadpan stare: head stays on the viewer, whips round when the body turns too far ("spotting")
            yw = s.yaw(b); g = s.gaze(b); g += round((yw - g) / (2 * math.pi)) * 2 * math.pi; g = max(yw - 1.45, min(yw + 1.45, g))
            g += round((hy - g) / (2 * math.pi)) * 2 * math.pi if abs(hy - g) > math.pi + .4 else 0
            hv += (520 * (g - hy) - 40 * hv) * dt; hy += hv * dt
            if fresh:
                hy, hv = g, 0.
            if j >= n:
                rec.append(dict(st, hy=hy, tail=[q.copy() for q in T]))
        s.sim, s.pb = rec, per_beat

    def sample(s, b):
        if s.sim is None:
            s.simulate()
        x = (b % s.beats) * s.pb; i = int(x); f = x - i; A = s.sim[i % len(s.sim)]; B = s.sim[(i + 1) % len(s.sim)]
        out = {k: A[k] + (B[k] - A[k]) * f for k in ('earL', 'earR', 'arm', 'hp', 'hr')}
        dh = B['hy'] - A['hy']; dh -= round(dh / (2 * math.pi)) * 2 * math.pi
        out['hy'] = A['hy'] + dh * f; out['tail'] = [p.lerp(q, f) for p, q in zip(A['tail'], B['tail'])]
        return out

    # ---------------------------------------------------------------- bake to the armature
    def bake(s, rig, fps, frames, first=1):
        """Key every bone on every frame; frame f shows beat (f-first+.5)*s.beats/frames, so frame first+frames == first."""
        prev = {}
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        for f in range(-1, frames + 2):
            M = s.pose((f + .5) * s.beats / frames)                     # half-frame lead: the hit frame is on screen when the drum sounds
            for pb in rig.pose.bones:
                n = pb.name; pa = s.parent[n]
                m = (s.rest[pa].inverted() @ s.rest[n]).inverted() @ M[pa].inverted() @ M[n] if pa else s.rest[n].inverted() @ M[n]
                q = m.to_quaternion()
                if n in prev and prev[n].dot(q) < 0:
                    q.negate()
                prev[n] = q; pb.location = m.translation; pb.rotation_quaternion = q
                pb.keyframe_insert('location', frame=first + f); pb.keyframe_insert('rotation_quaternion', frame=first + f)


def check(d, n=427):
    """Self-test: planted feet never slide, nothing sinks through the floor, loop closes."""
    slide = sink = 0
    for sd in 'LR':
        for t0, t1, p in d.contacts[sd]:
            if 0 <= t0 and t1 <= BEATS:
                for k in range(6):
                    q = d.pose(t0 + (t1 - t0) * k / 5)['foot_' + sd].translation; slide = max(slide, math.hypot(q.x - p[0], q.y - p[1]), abs(q.z - FOOT_H))
    for f in range(n):
        M = d.pose(f * BEATS / n)
        for sd in 'LR':
            m = M['foot_' + sd]
            for y, z in ((.133, -.05), (-.035, -.058), (.10, -.06)):
                sink = min(sink, (m @ V3((0, y, z))).z)
    a, b = d.pose(0), d.pose(BEATS - 1e-6); gap = max((a[k].translation - b[k].translation).length for k in a)
    print(f'max slide {slide:.4f}  deepest sink {sink:.4f}  leg over-reach {d.clamped:.4f}  loop gap {gap:.5f}')
    assert slide < .012 and sink > -.03 and gap < .01


if __name__ == '__main__':
    check(Dance())
