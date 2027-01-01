"""Third choreography: a smooth 140 BPM groove led by the hips. 16 parts of 4 beats, a white flash between them.
Same solver as truedance.py, plus a pelvis that sways, tilts, circles and rolls on its own while the chest counters it."""
import math
import bpy                           # must load before mathutils
from mathutils import Vector as V3, Matrix
from dance import R, rz, planted, smooth
from truedance import TrueDance, snap, check

BEATS, SPB = 64, 60 / 140
CUTS = list(range(0, BEATS, 4))
PI = math.pi
sn, cs = math.sin, math.cos


def bump(x, a, b, e=.35):
    """0 -> 1 -> 0 plateau between a and b."""
    return smooth((x - a) / e) * smooth((b - x) / e)


def base(p, w, x=.080, z=.425, tilt=17, out=.105):
    """Hip sway shared by every move. w = -1..1, positive = hips to the cat's left. Free-side heel lifts, knees follow, chest counters."""
    bob = .5 + .5 * cs(2 * PI * p)                          # lowest exactly on the drum
    d = dict(x=1.2 * x * w, y=0, z=z - .030 * bob, yaw=0, lean=2, hr=-1.2 * tilt * w, hp=4, hip=-9 * w, roll=5.5 * w, chest=9 * w, flare=.45, head=-4 * w, face=0, tx=0)
    for s, sx in (('L', 1), ('R', -1)):
        q = max(0, -sx * w); d[s] = (out, .015 * q, 0, -30 * q, 16); d['p' + s] = (sx * (.17 + .02 * q), -.10, -.05 + .02 * bob, .6)
    return d


def strut(p, m=1):                                          # catwalk on the spot: crossing knees, paw slicks back past the ear
    w = snap(PI * p + PI / 2, 1.3); d = base(p, w, .090, .432, 19, .07)
    for s, sx in (('L', 1), ('R', -1)):
        u = ((p + (0 if sx > 0 else 1)) / 2) % 1; fly = max(0, (u - .5) * 2); up = sn(PI * fly)     # lands on its beat, carries the hip, then swings through
        d[s] = (.075 - .055 * up, .02 + .10 * sn(PI * fly) + .03 * fly, .115 * up, -34 * up, 12); a = -sx * w
        d['p' + s] = (sx * .165, -.10 - .085 * a, -.055 + .06 * max(0, a), .6)
    k = bump(p, .2, 1.9) if m > 0 else bump(p, 2.0, 3.9); s, sx = ('R', -1) if m > 0 else ('L', 1); lo = V3(d['p' + s][:3]); hi = V3((sx * .150, -.075, .315))
    d['p' + s] = (*lo.lerp(hi, k), lerp(.6, .1, k)); return d


def lerp(a, b, t):
    return a + (b - a) * t


def wave(p, m=1):                                           # hips draw circles while both arms float from waist to sky, paws flicking
    a = PI * p * m; w = sn(a); d = base(p, w, .085, .405, 18, .155); d['y'] = -.045 * cs(a); d['hp'] = 5 + 13 * cs(a); d['flare'] = .8; h = smooth(p / 3.4); f = .028 * cs(2 * PI * p)
    for s, sx in (('pL', 1), ('pR', -1)):
        d[s] = (sx * (.235 - .035 * h), -.10, -.045 + .32 * h + f, .55 * (1 - h))
    return d


def swing(p, m=1, fast=False):                              # big side-to-side hips, one paw across the belly, the other up by the shoulder
    w = m * snap(PI * p * (2 if fast and p > 2 else 1) + PI / 2, 1.5); d = base(p, w, .105, .412, 23, .13); d['chest'] = 17 * w; d['roll'] = 8 * w; d['flare'] = .7
    for s, sx in (('pL', 1), ('pR', -1)):
        t = .5 + .5 * sx * w; d[s] = (sx * lerp(-.01, .205, t), lerp(-.165, -.10, t), lerp(-.045, .215, t), lerp(.8, .2, t))
    return d


def hula(p, m=1, turns=1.0, arms='hips'):                   # paws on the waist (or overhead), pure hip circles
    a = 2 * PI * turns * p / 4 * 2 * m; w = sn(a); d = base(p, w, .100, .405, 20, .145); d['y'] = -.065 * cs(a); d['hp'] = 4 + 20 * cs(a); d['lean'] = 2 - 7 * cs(a); d['flare'] = .8; d['hip'] = 0; d['chest'] = 0; d['z'] = .400 + .012 * sn(2 * a)
    for s, sx in (('pL', 1), ('pR', -1)):
        d[s] = (sx * .135, -.035, -.115, .35) if arms == 'hips' else (sx * (.075 + .03 * sn(2 * PI * p + sx)), -.05, .375 + .015 * cs(2 * PI * p), .0)
    return d


def disco(p):                                               # paws together, burst up into a side lunge, sweep down, cross-kick
    w = snap(PI * p + PI / 2, 1.3); d = base(p, w, .070, .425, 15); o = bump(p, .85, 2.25, .3); c = smooth((p - 2.6) / .25)
    d['x'] = lerp(d['x'], .085, o); d['z'] -= .055 * o; d['hr'] = lerp(d['hr'], -20, o); d['flare'] = .45 + .6 * o; d['lean'] = 2 - 8 * o
    d['L'] = (lerp(.09, .19, o), 0, 0, 0, 22); q = c * sn(PI * min(1, max(0, (p - 2.75) / 1.05))); d['R'] = (lerp(.09, .20, o) - .17 * q, .22 * q, .16 * q, 30 * q + 14 * o, 14)
    for s, sx in (('pL', 1), ('pR', -1)):
        near = V3((sx * .03, -.185, .06 + .02 * cs(2 * PI * p))); sky = V3((sx * .235, -.06, .325)); low = V3((sx * .20, -.08, -.08 + .05 * sx * w)); d[s] = (*near.lerp(sky, o).lerp(low, smooth((p - 2.0) / .5)), lerp(.7, .1, o))
    return d


def profile(p, m=1, slow=False):                            # side-on: hips push back and forth, back leg flicks up, then a double-time wiggle with paws up
    a = PI * p + PI / 2; w = snap(a, 1.3); d = base(p, 0, 0, .415, 0, .085); d['face'] = 62 * m; wig = 0 if slow else smooth((p - 2) / .3)
    v = lerp(w, snap(2 * PI * p, 1.4), wig); d['y'] = .075 * v; d['hp'] = 6 + 25 * v; d['lean'] = 3 - 7 * v; d['x'] = .030 * snap(2 * PI * p, 1.2) * wig; d['hr'] = -14 * snap(2 * PI * p, 1.2) * wig; d['z'] -= .02 * wig; d['roll'] = 0; d['hip'] = 0; d['chest'] = -12 * m
    f = (1 - wig) * max(0, sn(PI * (p - .45))) if not slow else 0; far = 'R' if m > 0 else 'L'; near = 'L' if m > 0 else 'R'
    d[far] = (.075, -.03 - .20 * f, .17 * f, -72 * f, 8); d[near] = (.085, .03, 0, -24 * max(0, v) * wig, 10)
    for s, sx in (('pL', 1), ('pR', -1)):
        lo = V3((sx * .16, -.10 - .09 * sx * w, -.04)); hi = V3((sx * .16, -.13, .25 + .02 * sn(2 * PI * p + sx))); d[s] = (*lo.lerp(hi, wig), lerp(.6, .2, wig))
    return d


def roll(p, m=-1):                                          # break: one slow body roll per two beats, chest first, hips after
    d = profile(p, m, True); a = PI * p; d['lean'] = 9 * sn(a + 1.3) + 2; d['y'] = .070 * sn(a - .9); d['hp'] = 6 + 26 * sn(a - .9); d['z'] = .405 - .028 * sn(a - .2); d['L'] = (.09, .035, 0, 0, 12); d['R'] = (.09, -.035, 0, 0, 12)
    for s, sx in (('pL', 1), ('pR', -1)):
        d[s] = (sx * .125, -.08 - .03 * sn(a), .06 + .20 * (.5 - .5 * cs(PI * p / 2)), .35)
    return d


def grapevine(p, m=1):                                      # cross-steps across the floor and back, hips rolling over every step
    w = snap(PI * p + PI / 2, 1.2); d = base(p, w, .070, .418, 20, .10); go = lambda q: .17 * m * (sn(PI * (q - 1) / 2)); d['tx'] = go(p); d['chest'] = 14 * w; d['yaw'] = 12 * m * cs(PI * p / 2)
    for s, sx in (('L', 1), ('R', -1)):
        q = p + (0 if sx > 0 else 1); n = math.floor(q / 2) * 2; u = q - n; st = smooth(max(0, u - 1.0)); up = sn(PI * max(0, u - 1.0))      # stands one beat, steps one beat
        o0, o1 = n - (0 if sx > 0 else 1), n + 2 - (0 if sx > 0 else 1); X = lerp(go(o0 + .5), go(o1 + .5), st) - go(p); cross = .075 * sx * m
        d[s] = (sx * X + .085 - (.05 * (1 if (n / 2) % 2 else 0)), .03 + .05 * up - cross * .6, .075 * up, -26 * up, 14)
        hi = max(0, sx * w); d['p' + s] = (sx * (.17 + .05 * hi), -.09, -.05 + .33 * hi, .6 - .45 * hi)
    return d


def point(p, m=1):                                          # disco point: up and out, down across to the other hip, hips always opposite
    w = -m * snap(PI * p + PI / 2, 1.8); d = base(p, w, .100, .410, 22, .135); d['flare'] = .7; t = .5 - .5 * m * w; s, o, sx = ('L', 'R', 1) if m > 0 else ('R', 'L', -1)
    d['chest'] = -16 * w; d['p' + s] = (sx * lerp(-.035, .195, t), lerp(-.17, -.06, t), lerp(-.055, .36, t), lerp(.8, .05, t)); d['p' + o] = (-sx * .135, -.035, -.115, .35); return d


def twist(p):                                               # sixties twist: swivelling feet, sinking down and coming back up
    w = snap(2 * PI * p, 1.4); low = bump(p, .8, 3.3, 1.0); d = base(p, 0, 0, .425 - .085 * low, 0, .075); d['hip'] = 34 * w; d['chest'] = -24 * w; d['x'] = .040 * w; d['hr'] = -11 * w; d['lean'] = 4 + 9 * low; d['flare'] = .15
    for s, sx in (('L', 1), ('R', -1)):
        d[s] = (.070, .01, 0, -13, 8 + sx * 34 * w); d['p' + s] = (sx * .135, -.115 + .085 * sx * w, .02, .7)
    return d


def back(p, m=1):                                           # break: turned away, hips swaying, tail doing the talking, looking over the shoulder
    w = snap(PI * p + PI / 2, 1.2); d = base(p, w, .110, .418, 25, .12); d['face'] = 158 * m; d['roll'] = 9 * w; d['lean'] = 5
    for s, sx in (('pL', 1), ('pR', -1)):
        d[s] = (sx * .135, -.035, -.115, .35)
    return d


def finale(p):                                              # spin with a trailing kick, land, hip-pop, hold the pose
    d = base(p, snap(PI * p + PI / 2, 1.4), .075, .425, 16, .09); t = smooth(p / 1.9); d['face'] = 360 * t; q = sn(PI * min(1, p / 1.7)); d['R'] = (.09 + .04 * q, -.13 * q, .16 * q, -50 * q, 10); d['z'] += .025 * q
    e = smooth((p - 1.9) / .22); h = {'x': .115, 'hr': -27, 'roll': 9, 'hip': -10, 'chest': 14, 'lean': -4, 'hp': 8, 'z': .420 - .018 * (.5 + .5 * cs(2 * PI * p))}
    for k, v in h.items():
        d[k] = lerp(d[k], v, e)
    if p > 1.7:
        d['R'] = (.17, .05, 0, -30 * e, 30); d['L'] = (.085, 0, 0, 0, 14)
    d['pL'] = (*V3((.12, -.15, .02)).lerp(V3((.135, -.035, -.115)), e), .4); d['pR'] = (*V3((-.12, -.15, .02)).lerp(V3((-.120, -.05, .345)), e), lerp(.6, .05, e)); return d


# one entry per 4 beats; every 4th falls on the break in the music and is slower
PARTS = [strut, wave, swing, hula, disco, profile, grapevine, roll, point, twist, lambda p: strut(p, -1), back,
         lambda p: swing(p, -1, True), lambda p: profile(p, -1), lambda p: hula(p, -1, 2.0, 'up'), finale]


def params(b):
    i = int(b // 4) % len(PARTS); return PARTS[i](b - 4 * i)


class Groove(TrueDance):
    beats, spb, params, cuts = BEATS, SPB, staticmethod(params), CUTS

    def __init__(s):
        super().__init__(); s.yaw = lambda b: R(s.at(b)['face'] + s.at(b)['yaw'])

    def spin(s, d):
        return rz(R(d['face']))

    def foot(s, b, sd):
        d = s.at(b); out, fwd, lift, pitch, turn = d[sd]; sx = 1 if sd == 'L' else -1; q = s.spin(d) @ V3((sx * out, -fwd, 0)); yaw = R(d['face']) + sx * R(turn)
        p = planted((q.x + d['tx'], q.y), yaw, pitch); p.z += lift; return p, pitch, yaw

    def core(s, b):
        d = s.at(b); eu = lambda y, pt, r: rz(R(y)) @ Matrix.Rotation(R(pt), 3, 'X') @ Matrix.Rotation(R(r), 3, 'Y'); y, ln, rl = d['face'] + d['yaw'], d['lean'], d['roll']; q = s.spin(d) @ V3((d['x'], d['y'], 0))
        # pelvis moves by itself, the spine bends back over the feet, the chest counters
        return R(y), V3((q.x + d['tx'], q.y, d['z'])), eu(y + d['hip'], d['hp'], d['hr']), eu(y + d['chest'] * .3, ln * .7 - d['hp'] * .25, rl * .4 - d['x'] * 95), eu(y + d['chest'], ln - d['hp'] * .15, rl - d['x'] * 40)


if __name__ == '__main__':
    check(Groove(), 823)
