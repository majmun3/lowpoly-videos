"""Fifth choreography: posing, not dancing. 2026: slouch, sad flex. 2027: Zyzz poses that hit on the kick. Time unit = one kick = 11 frames; the drop is at frame 105.
Arms are given as directions (out, front, up) for upper arm, forearm and paw, so poses read like a list of poses."""
import math
import bpy                           # must load before mathutils
from mathutils import Vector as V3, Matrix
from dance import R, smooth
from groove import Groove, lerp
from hungry import rest, thump, tekk
from buff import SPEC, bones

FRAMES, FPB, BEATS = 418, 11, 38; DROP = 105 / FPB; PI, sn = math.pi, math.sin
CUTF = [0, 46, 78, 105] + [105 + round(q * FPB) for q in (2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 26)]                 # frames elapsed at each cut
CUTS = [f / FPB for f in CUTF]

HANG = ((.16, .02, -1), (.05, .16, -1), (0, .25, -1)); FLEXED = ((1, .12, .16), (-.22, .10, 1), (-.75, .15, .45)); HIGH = ((.72, .10, .72), (-.10, .04, 1), (-.85, .12, .35)); OUT = ((1, -.05, .12), (1, .02, .42), (1, .05, .0)); LATS = ((.62, .02, -.78), (.22, .30, -.93), (-.2, .4, -.9)); CRAB = ((.66, .42, -.62), (-.80, .58, -.12), (-.9, .3, -.2)); HIPS = ((.80, -.12, -.60), (-.62, .30, -.72), (-.8, .2, -.4))
P = lambda aL, aR, **k: rest(aL=aL, aR=aR, **{**dict(z=.462, L=(.085, .0, 0, 0, 22), R=(.085, 0, 0, 0, 22), lean=-2, look=-3), **k})
POSE = {
    'slouch': P(HANG, HANG, lean=15, hp=-7, look=11, z=.447, L=(.055, 0, 0, 0, 8), R=(.055, 0, 0, 0, 8)), 'sigh': P(HANG, HANG, lean=21, hp=-9, look=22, z=.436, L=(.055, 0, 0, 0, 8), R=(.055, 0, 0, 0, 8)),
    'try': P(FLEXED, HANG, lean=8, hp=-4, look=4, z=.450, head=-7, chest=-8, L=(.055, 0, 0, 0, 8), R=(.055, 0, 0, 0, 8)), 'both': P(FLEXED, FLEXED, lean=6, hp=-4, look=2, z=.45, L=(.055, 0, 0, 0, 8), R=(.055, 0, 0, 0, 8)),
    'double': P(FLEXED, FLEXED, lean=-5, chest=0, look=2), 'zyzz': P(HIGH, FLEXED, x=-.030, hr=9, roll=-9, chest=-15, hip=9, head=2, lean=-6, look=-4, L=(.10, .05, 0, 0, 30)), 'zyzzR': P(FLEXED, HIGH, x=.030, hr=-9, roll=9, chest=15, hip=-9, head=-2, lean=-6, look=-4, R=(.10, .05, 0, 0, 30)),
    'chest': P(LATS, LATS, lean=-7, look=6), 'crab': P(CRAB, CRAB, lean=15, look=-9, z=.440, flare=.8, L=(.12, 0, 0, 0, 26), R=(.12, 0, 0, 0, 26)), 'down': P(HIPS, HIPS, lean=5, look=30, chest=6),
    'back': P(FLEXED, FLEXED, face=180, lean=-3), 'stretch': P(FLEXED, OUT, face=172, lean=-3, roll=7, hr=-7, x=.025, chest=-8),
}
# (frame, pose): a pose hits exactly on its frame and settles with a little overshoot
SKINNY = [(0, 'slouch'), (28, 'sigh'), (42, 'slouch'), (52, 'try'), (72, 'slouch'), (79, 'sigh'), (97, 'slouch'), (105 + 220, 'slouch'), (105 + 236, 'both')]
JACKED = [(0, 'double')] + [(105 + round(q * FPB), p) for q, p in ((0, 'double'), (1, 'zyzz'), (2, 'chest'), (4, 'zyzz'), (6, 'zyzzR'), (8, 'back'), (10, 'stretch'), (12, 'double'), (14, 'down'), (15, 'chest'), (20, 'double'), (22, 'zyzzR'), (24, 'crab'), (25, 'double'), (26, 'zyzz'))]


def blend(a, b, t):
    if isinstance(a, tuple):
        return tuple(blend(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def hit(x):
    """0 -> 1 with a snap and a small overshoot."""
    x = min(1, max(0, x)); return 1 - math.exp(-6.5 * x) * math.cos(7.5 * x) * (1 - x)


def params(b, keys, jacked):
    f = b * FPB; i = max(k for k, (g, _) in enumerate(keys) if g - (0 if g in CUTF else 2) <= f or k == 0); g, p = keys[i]; q = b - DROP; prev = keys[max(0, i - 1)]; cut = any(abs(g - c) < 1 for c in CUTF)      # a pose that starts on a cut is already there
    t = hit((f - g + 3.0) / (9 if jacked else 13)); t = lerp(.80, 1, hit((f - g + 1.0) / 8)) if cut and jacked else 1 if cut else t; d = {k: blend(POSE[prev[1]][k], POSE[p][k], t) for k in POSE[p]}
    if jacked and 16 <= q < 20:
        d = tekk(q - 16); d.pop('aL', None); d['z'] += .012; return d
    if jacked:                                              # stands proud, every kick goes through him
        k = thump(q) if DROP <= b else 0; d['z'] -= .012 * k; d['lean'] -= 2.5 * k; d['tx'] = .012 * sn(PI * q / 2)
    else:
        d['z'] += .004 * sn(2 * PI * f / 50); d['lean'] += 1.2 * sn(2 * PI * f / 50)
    return d


class Poser(Groove):
    beats, spb = BEATS, FPB / 30

    def __init__(s, kind):
        super().__init__(); s.kind, s.dim = kind, SPEC[kind]; keys = JACKED if kind == 'jacked' else SKINNY; s.params = lambda b: params(b, keys, kind == 'jacked'); s.cuts = [round(c * FPB) * 8 / 88 for c in CUTS]
        B, Z = bones(kind); s.parent = {n: p for n, (p, _, _) in B.items()}; s.rest = {n: s.frame(V3(h), V3(t) - V3(h), Z[n]) for n, (p, h, t) in B.items()}

    def simulate(s, per_beat=88):
        super().simulate(per_beat)

    def sample(s, b):
        S = super().sample(b); S['hp'] += R(s.at(b).get('look', 0)); return S

    def arm(s, b, sd, sx, Rc, c0, S, M):
        d, D = s.at(b), s.dim; sh = c0 + Rc @ V3((sx * D['shx'], 0, D['shz'] - .735)); vec = lambda q: (Rc @ V3((sx * q[0], -q[1], q[2]))).normalized()
        if 'a' + sd in d:
            u, f, p = map(vec, d['a' + sd])
        else:                                               # dance moves give a paw target instead: two-bone IK
            x, y, z, down = d['p' + sd]; w = c0 + Rc @ V3((x + sx * (.055 if s.kind == 'jacked' else -.008), y * (1.15 if s.kind == 'jacked' else 1), z)); v = w - sh; L = min(v.length, (D['ua'] + D['fa']) * .99); n = v.normalized(); pole = Rc @ V3((sx, .35, .25 - down)); pole = (pole - n * pole.dot(n)).normalized()
            ca = max(-1, min(1, (D['ua'] ** 2 + L * L - D['fa'] ** 2) / (2 * D['ua'] * L))); u = n * ca + pole * math.sqrt(1 - ca * ca); f = (n * L - u * D['ua']).normalized(); p = f
        n = u.cross(f) + u.cross(Rc @ V3((0, -.6, .8))) * .15; el = sh + u * D['ua']; wr = el + f * D['fa']
        M['uarm_' + sd] = s.frame(sh, u, n.cross(u)); M['farm_' + sd] = s.frame(el, f, n.cross(f)); M['paw_' + sd] = s.frame(wr, p, n.cross(p))


if __name__ == '__main__':
    from truedance import check
    for kind in SPEC:
        d = Poser(kind); d.armover = 0; check(d, FRAMES)
