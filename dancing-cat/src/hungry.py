"""Fourth choreography: "this cat has to dance for food". 160 BPM Hardtekk for one cat and his clones.
48 beats: 0-12 story, 12-44 the drop, 44-48 punch line. Same solver as groove.py; `i` is the clone (0 = the lead)."""
import math
import bpy                           # must load before mathutils
from mathutils import Vector as V3
from dance import R, smooth
from truedance import snap, check
from groove import Groove, base, lerp

BEATS, SPB, FRAMES, DROP, END = 48, 60 / 160, 540, 12, 44
PI, sn, cs = math.pi, math.sin, math.cos
SIDES = (('L', 1), ('R', -1))


def thump(p):
    """1 on the drum, gone by the next one, rising again just before it."""
    u = p % 1; return math.exp(-3.4 * u) + smooth((u - .84) / .16)


def rest(**k):
    d = dict(x=0, y=0, z=.440, yaw=0, lean=3, hr=0, hp=2, hip=0, roll=0, chest=0, flare=.4, head=0, face=0, tx=0, look=0, L=(.075, 0, 0, 0, 14), R=(.075, 0, 0, 0, 14), pL=(.135, -.05, -.10, .5), pR=(-.135, -.05, -.10, .5)); d.update(k); return d


def mixp(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def tekk(p, m=1):                                           # the signature: kick on every drum, paw to the chin, coil back; jump-switch every 2 beats
    n = math.floor(p / 2); q = p - 2 * n; m = m * (1 if n % 2 == 0 else -1); t = smooth((q - 1.72) / .28); c = .5 + .5 * snap(2 * PI * p + PI / 2, 1.7)
    d = rest(face=lerp(34 * m, -34 * m, t), z=lerp(.385, .452, c) + .05 * sn(PI * t), lean=lerp(20, -13, c), hp=lerp(12, -8, c), chest=lerp(16, -16, c) * m, x=0)
    k, s = ('R', 'L') if m > 0 else ('L', 'R'); hop = .030 * sn(2 * PI * p) ** 2 * (p % 1 > .5)
    d[k] = mixp((.055, -.17, .115, -58, 8), (.015, .345, .235, 40, 6), c); d[s] = (.050, .015, hop, -14 * (hop > .004), 12)
    if t > 0:                                               # both feet pass under the body during the switch
        d[k], d[s] = mixp(d[k], (.050, .015, .02, 0, 12), t), mixp(d[s], (.055, -.17, .115, -58, 8), t * .55)
    for sd, sx in SIDES:
        chin, back = (sx * .035, -.165, .235, .75), (sx * .185, .045, -.075, .5); d['p' + sd] = mixp(back, chin, c if sd == s else 1 - c)
    return d


def cossack(p, m=1):                                        # squat kicks, twice per beat, arms folded, face of stone
    w = m * snap(2 * PI * p + PI / 2, 1.6); h = .5 + .5 * cs(4 * PI * p); d = rest(z=.292 - .020 * h, lean=-3, hp=6, flare=1.5, roll=4 * w, chest=9 * w, x=-.020 * w)
    for sd, sx in SIDES:
        e = .5 + .5 * sx * w; d[sd] = mixp((.075, -.03, 0, -30, 34), (.105, .285, .075, 34, 10), e)
    d['pL'], d['pR'] = (-.045, -.165, .105, .15), (.045, -.180, .070, .15); return d


def cancan(p, i=0):                                         # line dance: huge kick on every drum, legs alternate, paws on the neighbours' shoulders
    n = math.floor(p + .5); u = p - n; up = math.exp(-(u / .23) ** 2); d = rest(z=.405 + .055 * up, lean=lerp(9, -15, up), hp=lerp(8, -10, up), flare=.35); sd, o = ('L', 'R') if n % 2 == 0 else ('R', 'L'); sx = 1 if sd == 'L' else -1
    d[sd] = mixp((.060, .02, 0, 0, 12), (.000, .360, .335, 48, 4), up); d[o] = (.055, -.005, 0, 0, 12); d['roll'] = -5 * sx * up; d['chest'] = 8 * sx * up
    for s, q in SIDES:
        d['p' + s] = (q * .245, .01, .165 + .02 * up, .15)
    return d


def bang(p):                                                # hunched double fist pump with the whole head in it
    k = thump(p); w = snap(2 * PI * p, 2.0); d = rest(z=.345 - .055 * k, lean=20 + 13 * k, hp=16, y=.03, look=-20 + 30 * k, chest=10 * w, flare=1.25, L=(.165, .02, 0, 0, 34), R=(.165, .02, 0, 0, 34))
    for s, sx in SIDES:
        d['p' + s] = (sx * .110, -.185, .045 + .085 * sx * w, .7)
    return d


def circle(p, i):                                           # five cats behind each other, one circle, each a step late; then the arms fan out
    a = PI * p - i * 2 * PI / 5; f = smooth((p - 1.75) / .35); w = sn(a) * (1 - .55 * f); d = rest(x=.125 * w, z=.395 + .050 * cs(a) - .02 * thump(p), roll=25 * w, hr=-6 * w, lean=3 - 5 * cs(a), head=2 * w, flare=.85, L=(.135, 0, 0, 0, 26), R=(.135, 0, 0, 0, 26))
    e = R(-52 + 34 * i + 16 * f * snap(2 * PI * p, 1.5)); r = .245
    for s, sx in SIDES:
        d['p' + s] = mixp((sx * .135, -.035, -.115, .35), (sx * (.096 + r * cs(e) * .93), -.055, .150 + r * sn(e) * .93, .2), f)
    return d


def shimmy(p):                                              # drum roll: chest whips four times per beat
    w = snap(8 * PI * p, 1.2); d = rest(z=.365, chest=30 * w, hip=-16 * w, lean=13, x=.018 * w, flare=1.0, L=(.165, .02, 0, 0, 32), R=(.165, -.02, 0, 0, 32))
    for s, sx in SIDES:
        d['p' + s] = (sx * .235, -.10 - .05 * sx * w, .10 + .05 * sx * w, .3)
    return d


def wacky(p, i=0):                                          # inflatable tube man: no bones above the hips
    a = PI * p + i * 2.1; w, v = snap(a, 1.3), sn(2 * PI * p + i * 1.7); k = thump(p); d = rest(x=.085 * w, z=.395 - .045 * k, roll=25 * w, hr=-14 * w, lean=4 + 15 * v, chest=22 * v, flare=.8, head=5 * v, L=(.125, 0, 0, 0, 24), R=(.125, 0, 0, 0, 24))
    for s, sx in SIDES:
        q = sn(2 * PI * p + sx * 1.1 + i); g = cs(3 * PI * p + sx * .8 + i); d[s] = (.125, 0, .05 * max(0, -sx * w), -25 * max(0, -sx * w), 24); d['p' + s] = (sx * (.150 + .085 * q), -.04 - .07 * g, .305 + .07 * g - .05 * q, .05)
    return d


def runman(p, m=1):                                         # running man: knee up on the drum, the other foot slides back
    w = m * snap(PI * p + PI / 2, 1.8); k = thump(p); d = rest(face=22 * m, z=.445 - .042 * k, lean=9, hp=8, chest=-15 * w, hip=8 * w, roll=3 * w)
    for sd, sx in SIDES:
        e = .5 + .5 * sx * w; d[sd] = mixp((.060, -.150, 0, -24, 10), (.045, .185, .215, -18, 8), e); a = -sx * w; d['p' + sd] = (sx * (.145 + .02 * a), -.105 - .085 * a, .02 + .11 * a, .6)
    return d


def spin(p, m=1):                                           # one beat: jump, full turn, land
    t = smooth(p / .80); h = sn(PI * min(1, p / .80)); d = rest(face=360 * m * t, z=.405 + .165 * h, lean=2, flare=.6, L=(.045, .02, .150 * h, -48 * h, 10), R=(.055, -.05, .185 * h, -58 * h, 10))
    for s, sx in SIDES:
        d['p' + s] = mixp((sx * .20, -.08, .06, .4), (sx * .045, -.150, .115, .7), h)
    return d


def star(p):                                                # last beat: everybody airborne, hanging in the air
    h = smooth(p / .30); k = 1 - .12 * p; d = rest(z=.40 + .235 * h * k, lean=-6 * h, hp=-4 * h, flare=1.0, L=(lerp(.10, .215, h), .03, .265 * h * k, -22 * h, 30), R=(lerp(.10, .215, h), .03, .265 * h * k, -22 * h, 30))
    for s, sx in SIDES:
        d['p' + s] = mixp((sx * .12, -.15, 0, .6), (sx * .235, -.04, .315, .05), h)
    return d


def sad(p):                                                 # two steps of the least enthusiastic dance in town
    w = sn(PI * p); d = base(p, .42 * w, .06, .438, 9, .085); d.update(look=9, lean=7)
    for s, sx in SIDES:
        d['p' + s] = (sx * .105, -.155, .015 + .035 * sx * w, .75)
    return d


def params(b, i=0):
    if b < DROP:
        return sad(b) if 4.625 <= b < 7.375 else rest(look=24 if 7.375 <= b < 10.125 else 5, lean=6, z=.440 + .003 * sn(PI * b / 3))
    if b >= END:
        return rest(look=26 * (1 - smooth((b - 46.25) / .35)), lean=7, z=.438 + .006 * sn(2 * PI * b / 1.33), pL=(.135, -.05, -.10, .5), pR=(-.135, -.05, -.10, .5))
    q = b - DROP
    for g in (6.667, 22.667):                               # the music stops dead for a third of a beat: so do they
        q = g if g < q < g + .333 - 1e-6 else q
    if q < 4: return tekk(q)
    if q < 7: return cossack(q)
    if q < 8: return bang(q)
    if q < 12: return circle(q - 8, i)
    if q < 15: return cancan(q)
    if q < 16: return shimmy(q)
    if q < 20: return tekk(q, -1 if i in (1, 3) else 1)
    if q < 23: return wacky(q, i)
    if q < 24: return spin(q - 23, -1 if i == 2 else 1)
    if q < 28: return runman(q)
    if q < 31: return cossack(q, -1 if i in (1, 3) else 1)
    return star(q - 31)


class Hungry(Groove):
    beats, spb = BEATS, SPB

    def __init__(s, i=0, cuts=()):
        super().__init__(); s.params = lambda b: params(b, i); s.cuts = cuts

    def sample(s, b):
        S = super().sample(b); S['hp'] += R(s.at(b).get('look', 0)); return S


if __name__ == '__main__':
    for i in range(5):
        check(Hungry(i), FRAMES)
