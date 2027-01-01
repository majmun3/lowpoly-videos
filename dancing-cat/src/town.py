"""Sixth choreography: "in this town, everyone gets jacked at midnight. this cat fell asleep". 160 BPM, 40 beats: 0-14 story, 14-34 drop, 34-40 punch line.
`who`: 'hero' (skinny, sleep mask), 'skinny' (the crowd before midnight), 'j0'..'j3' (jacked, four variations)."""
import math
import bpy                           # must load before mathutils
from dance import R, smooth
from glowup import Poser, POSE, P, blend, hit, HANG
from hungry import rest, thump, tekk, cossack, cancan, bang, runman, star, wacky

BEATS, FRAMES, DROP, END = 40, 450, 14, 34; SPB = 60 / 160; PI, sn = math.pi, math.sin
CUTS = [0, 2.625, 5.625, 8, 11.75, 14, 18, 21, 22, 26, 30, 34, 37.5]
POP = 4.75                                                  # "jacked" is said here: the crowd inflates, one after the other
FLOP = 35.6                                                 # his biceps gives up
SLEEP = P(((.85, .05, -.50), (.45, .35, .80), (.2, .5, .8)), ((.70, .08, .62), (-.55, .25, .75), (-.6, .4, .6)), z=.45, lean=0, look=-4, roll=5, head=7, L=(.13, .02, 0, 0, 40), R=(.10, .10, .10, -20, 50), flare=1.2)


def seq(q, names, kind):
    """One pose per beat, each hitting on the drum."""
    i = int(q); a, b = POSE[names[max(0, i - 1)]], POSE[names[i]]; t = hit((q - i + .25) / .8); return {k: blend(a[k], b[k], t) for k in b}


def params(b, who):
    hero, small = who == 'hero', who in ('hero', 'skinny'); v = 0 if small else int(who[1]); m = -1 if v in (1, 3) else 1
    if b < 8:
        if small:
            d = dict(POSE['slouch']); d.update(lean=4, look=-14 if b > 2.6 else -2, z=.450 + .006 * sn(PI * b + v)); return d
        d = dict(POSE[('double', 'zyzz', 'zyzzR', 'double')[v]]); h = .10 * max(0, sn(PI * min(1, max(0, (b - POP) / 1.2)))); d['z'] += h; d.update({k: (*d[k][:2], d[k][2] + h, *d[k][3:]) for k in 'LR'}); return d
    if b < 11.75:
        d = dict(SLEEP); d['z'] = .45 + .010 * sn(PI * b / 1.6); return d
    if b < DROP:
        return dict(POSE['slouch'], look=-10, lean=5) if small else dict(POSE['chest'], lean=6, look=16)
    if b >= END:
        if not small:
            return POSE['double'] if b < 36 else dict(POSE['chest'], look=8)
        q = b - END; t = hit((q - .25) / .9); d = {k: blend(POSE['slouch'][k], POSE['both'][k], t) for k in POSE['both']}; t = hit((q - 2.3) / 1.0); return {k: blend(d[k], POSE['sigh'][k], t) for k in d} if b < 37.5 else dict(POSE['slouch'], look=2, lean=4)
    q = b - DROP
    for g in (6.667, 18.667):                               # the music stops dead for a third of a beat: so do they
        q = g if g < q < g + .333 - 1e-6 else q
    if q < 4: d = tekk(q, m)
    elif q < 7: d = cossack(q, m)
    elif q < 8: d = bang(q)
    elif q < 12: d = cancan(q - 8)
    elif q < 16: return seq(q - 12, (('both', 'zyzz', 'zyzzR', 'both'), ('double', 'zyzzR', 'zyzz', 'double'), ('zyzz', 'double', 'double', 'zyzzR'), ('zyzzR', 'zyzz', 'double', 'double'), ('double', 'zyzz', 'zyzzR', 'chest'))[0 if small else 1 + v], who)
    elif q < 19: d = wacky(q) if hero else runman(q, m) if v < 2 else tekk(q, m)
    else: d = star(q - 19)
    if not small:
        d['z'] += .012
    return d


class Townie(Poser):
    beats, spb = BEATS, SPB

    def __init__(s, who):
        super().__init__('skinny' if who in ('hero', 'skinny') else 'jacked'); s.params = lambda b: params(b, who); s.cuts = CUTS

    def simulate(s, per_beat=96):
        super(Poser, s).simulate(per_beat)


if __name__ == '__main__':
    from truedance import check
    for who in ('hero', 'skinny', 'j0', 'j1', 'j2', 'j3'):
        d = Townie(who); d.armover = 0; check(d, FRAMES)
