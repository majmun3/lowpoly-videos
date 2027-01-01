"""Second choreography: planted-stance Hardtekk meme dance (squat knees, forearm rolls, arm sweeps, shoulder shimmy, head-hold sway).
Same cat, same solver as dance.py. Time is in beats of 0.6 s; the 200 BPM kick hits on every half beat."""
import math
import bpy                           # must load before mathutils
from mathutils import Vector as V3, Matrix
from dance import Dance, R, rz, planted, smooth, FOOT_H
from cat import SH_X, SH_Z, UARM, FARM

BEATS, SPB = 22, .6
PI = math.pi
# a new move starts at each of these beats (the camera cuts there too)
CUTS = [0, 2, 4, 6, 7, 8, 12, 16, 20]


def snap(x, k=2.4):
    """Sine with squared-off tops: poses hit and hold instead of floating."""
    return math.tanh(k * math.sin(x)) / math.tanh(k)


def kick(b):
    """1 on every kick drum, fast decay: drives the drop of the hips."""
    u = (b * 2) % 1; return math.exp(-3.2 * u) + smooth((u - .82) / .18)


def pose_params(b):
    """Everything the body does at beat b. Feet: (out, fwd, lift, pitch, turnout deg). Paws: chest-space xyz for the left side sign."""
    k = kick(b); d = dict(x=0, y=0, z=.41 - .035 * k, yaw=0, lean=4, roll=0, hip=0, chest=0, flare=.5, head=0, L=(.14, 0, 0, 0, 24), R=(.14, 0, 0, 0, 24))
    def roll_arms(speed, r=.055, y=-.185, z=.055):
        a = 2 * PI * speed * b
        for s, sx, ph in (('pL', 1, 0), ('pR', -1, PI)):
            d[s] = (sx * .015, y + r * math.cos(a + ph), z + r * math.sin(a + ph), 1.0)
    if b < 2:                                            # knees clap open and shut, forearms rolling
        o = .5 + .5 * snap(2 * PI * b + PI / 2, 2.0)
        d.update(z=.425 - .125 * o, flare=.05 + 2.3 * o, lean=2 + 5 * o, L=(.135, .02, 0, 0, 8 + 34 * o), R=(.135, .02, 0, 0, 8 + 34 * o), roll=3 * snap(PI * b)); roll_arms(2)
    elif b < 4:                                          # side lunges, both paws thrown to the bent side
        w = snap(PI * b + PI / 2, 2.6)
        d.update(x=.095 * w, z=.365 - .03 * k, yaw=16 * w, roll=-7 * w, chest=26 * w, hip=8 * w, lean=8, flare=.9)
        for s, sx in (('L', 1), ('R', -1)):
            q = max(0, -sx * w); d[s] = (.205, .02, 0, 16 * q, 30); hi = sx * w > 0; pump = .035 * k
            d['p' + s] = (sx * (.215 if hi else .02), -.13 if hi else -.17, .01 + pump + (.06 if hi else 0), .9)
    elif b < 6:                                          # arms up and out, floppy paws, swaying
        w = snap(2 * PI * b, 1.6)
        d.update(x=.045 * w, z=.375 - .045 * k, roll=9 * w, chest=-14 * w, lean=3, flare=1.0, head=-5 * w, L=(.165, 0, .03 * max(0, w) , -18 * max(0, w), 30), R=(.165, 0, .03 * max(0, -w), -18 * max(0, -w), 30))
        for s, sx in (('pL', 1), ('pR', -1)):
            d[s] = (sx * .245, -.075, .19 + .075 * sx * w, .15)
    elif b < 8:                                          # hunched double fist pump; frozen in slow motion from beat 7
        t = b if b < 7 else 7 + (b - 7) * .10; k = kick(t); w = snap(2 * PI * t, 2.2)
        d.update(z=.335 - .05 * k, lean=24 + 8 * k, chest=9 * w, flare=1.3, y=.02, L=(.17, .02, 0, 0, 36), R=(.17, .02, 0, 0, 36))
        for s, sx in (('pL', 1), ('pR', -1)):
            d[s] = (sx * .105, -.185, .03 + .075 * sx * w, .7)
    elif b < 12:                                         # the drop: swaggering stomp, kicking out from beat 10
        w = snap(2 * PI * b + PI / 2, 1.7); d.update(z=.385 - .04 * k, x=.045 * w, yaw=15 * w, hip=-9 * w, chest=24 * w, roll=5 * w, lean=9, flare=.85)
        for s, sx in (('L', 1), ('R', -1)):
            u = (b + (0 if sx > 0 else .5)) % 1          # this foot lands at u=0, stands to .5, flies .5..1
            f = max(0, (u - .5) * 2); up = math.sin(PI * f); K = smooth((b - 9.9) / .2)
            # flying leg: knee lift first, straight kick-out later
            d[s] = (.135 - .02 * up * K, .02 + (.06 + .26 * K) * up, (.125 + .075 * K) * up, (-26 + 58 * K) * up, 22)
            sw = -sx * w; d['p' + s] = (sx * (.13 + .03 * abs(w)), -.10 - .10 * sw, -.05 + .10 * max(0, sw), .6)
    elif b < 13:                                         # arms sweep up overhead and circle back down
        u = b - 12; a = smooth(u / .42) if u < .5 else 1 - smooth((u - .5) / .42)
        d.update(z=.40 + .035 * a - .03 * k, lean=5 - 11 * a, yaw=-14, flare=.7, roll=-3, L=(.165, .11, 0, 24 * (1 - k), 26), head=0)
        out = .20 + .10 * math.sin(PI * a)
        for s, sx in (('pL', 1), ('pR', -1)):
            d[s] = (sx * out * (1 - .45 * a), -.09, -.08 + .46 * a, .25)
    elif b < 16:                                         # forearm rolls, heel tapping out; double speed on the drum break
        fast = 15 <= b < 15.62; w = snap(2 * PI * b, 1.8)
        d.update(z=.39 - .035 * k, yaw=-14 + 5 * w, lean=2, roll=5 * w, chest=13 * w, hip=-7 * w, flare=.65, x=-.02, L=(.165, .11, 0, 30 * (1 - k), 26)); roll_arms(4 if fast else 2, .062, -.18, .075 + .03 * w)
    elif b < 20:                                         # shoulder shimmy: chest whips at kick speed, arms hang and follow late
        w, late = snap(2 * PI * b, 1.9), snap(2 * PI * (b - .10), 1.3)
        d.update(z=.365 - .045 * k, chest=40 * w, hip=-15 * w, roll=4 * w, lean=11 + 3 * k, flare=1.0, x=.02 * w, yaw=10 * math.sin(PI * b / 4), head=0, L=(.175, .02, 0, 0, 32), R=(.175, -.02, 0, 0, 32))
        for s, sx in (('pL', 1), ('pR', -1)):
            d[s] = (sx * (.155 + .035 * sx * late), -.075 - .085 * sx * late, -.085 + .03 * abs(late), .55)
    else:                                                # paws on the head, hips swinging
        w = snap(2 * PI * b, 1.5); d.update(x=.082 * w, z=.380 - .035 * k, roll=-13 * w, hip=12 * w, chest=-6 * w, lean=2, flare=.75, head=9 * w, L=(.135, .01, 0, 0, 26), R=(.135, .01, 0, 0, 26))
        for s, sx in (('L', 1), ('R', -1)):
            q = max(0, -sx * w); d[s] = (.135, .01, .0, -26 * q, 26); d['p' + s] = (sx * .128, -.045, .325, .0)
    return d


class TrueDance(Dance):
    beats, spb, warp, params = BEATS, SPB, staticmethod(lambda b: b), staticmethod(pose_params)

    def __init__(s):
        super().__init__(); s.sim = None; s.memo = {}
        s.hz = lambda b: s.at(b)['z']; s.roll = lambda b: s.at(b)['roll'] + s.at(b)['head'] * 2.5; s.yaw = lambda b: R(s.at(b)['yaw'])
        s.F = {sd: dict(pos=lambda b, sd=sd: s.foot(b, sd)[0], pitch=lambda b, sd=sd: s.foot(b, sd)[1], yaw=lambda b, sd=sd: s.foot(b, sd)[2]) for sd in 'LR'}

    def at(s, b):
        b %= s.beats
        if b not in s.memo:
            s.memo[b] = s.params(b)
        return s.memo[b]

    def foot(s, b, sd):
        out, fwd, lift, pitch, turn = s.at(b)[sd]; sx = 1 if sd == 'L' else -1; yaw = sx * R(turn)
        p = planted((sx * out, -fwd), yaw, pitch); p.z += lift; return p, pitch, yaw

    def core(s, b):
        d = s.at(b); eu = lambda y, pt, r: rz(R(y)) @ Matrix.Rotation(R(pt), 3, 'X') @ Matrix.Rotation(R(r), 3, 'Y'); y, ln, rl = d['yaw'], d['lean'], d['roll']
        return R(y), V3((d['x'], d['y'], d['z'])), eu(y + d['hip'], ln * .6, rl * .7), eu(y + d['chest'] * .4, ln * .9, rl), eu(y + d['chest'], ln, rl * .9)

    def pole(s, b, sd, sx, yw, fy):
        return rz(yw * .5) @ V3((sx * s.at(b)['flare'], -1, .1))

    def arm(s, b, sd, sx, Rc, c0, S, M):
        """Two-bone IK: the wrist goes to a chest-space target, 4th value pushes the elbow outward (0 = up/out, 1 = down/out)."""
        x, y, z, down = s.at(b)['p' + sd]; sh = c0 + Rc @ V3((sx * SH_X, 0, SH_Z - .735)); w = c0 + Rc @ V3((x, y, z)); v = w - sh; L = min(v.length, (UARM + FARM) * .995)
        s.armover = max(getattr(s, 'armover', 0), v.length - L); n = v.normalized(); w = sh + n * L
        pole = Rc @ V3((sx, .35, .25 - 1.0 * down)); pole = (pole - n * pole.dot(n)).normalized()
        ca = max(-1, min(1, (UARM ** 2 + L * L - FARM ** 2) / (2 * UARM * L))); el = sh + n * (UARM * ca) + pole * (UARM * math.sqrt(1 - ca * ca))
        f = (w - el).normalized(); front = Rc @ V3((0, -1, .2)); flop = V3((0, 0, -.55 if z > .1 and abs(x) > .2 else 0)) + front * .25
        M['uarm_' + sd] = s.frame(sh, el - sh, -pole); M['farm_' + sd] = s.frame(el, w - el, -pole); M['paw_' + sd] = s.frame(w, f + flop, front + f * .01)


def check(d, n=396):
    sink = 0
    for f in range(n):
        M = d.pose((f + .5) * d.beats / n)
        for sd in 'LR':
            sink = min(sink, min((M['foot_' + sd] @ V3((0, y, z))).z for y, z in ((.133, -.05), (-.035, -.058), (.10, -.06))))
    print(f'legs over-reach {d.clamped:.3f}  arms over-reach {d.armover:.3f}  deepest sink {sink:.3f}'); assert sink > -.03 and d.clamped < .03 and d.armover < .08


if __name__ == '__main__':
    check(TrueDance())
