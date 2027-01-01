"""Seventh choreography: "in this town, every time you scroll, a cat disappears". 160 BPM, 40 beats: 0-14 story, 14-34 drop, 34-40 "your spot".
Cat 0 is the hero, 1-23 the town. Floss and Griddy are new, the rest comes from the other dances."""
import math
import bpy                           # must load before mathutils
from dance import R, smooth
from truedance import snap, check
from groove import base, lerp, swing, strut
from hungry import Hungry, SIDES, mixp, rest, thump, tekk, cossack, cancan, bang, circle, runman, wacky, star

from headcount import *

PI, sn, cs = math.pi, math.sin, math.cos


def floss(p, m=1):                                          # straight arms to one side, hips to the other, twice per beat; the crossing arm goes in front, then behind
    w = m * snap(2 * PI * p + PI / 2, 1.5); d = rest(x=.105 * w, z=.425 - .020 * thump(2 * p), hr=-20 * w, hip=-8 * w, roll=5 * w, chest=6 * w, lean=4, flare=.5, L=(.095, 0, 0, 0, 16), R=(.095, 0, 0, 0, 16)); back = int(2 * p + .25) % 4 >= 2
    for s, sx in SIDES:
        cross = max(0, sx * w); d['p' + s] = (-.205 * w * (1 - .42 * cross) + sx * .050, lerp(-.060, .050 if back else -.150, cross), -.060 + .045 * cross, .25)
    return d


def griddy(p):                                              # heels tapping out, arms swinging together; every 4th beat the goggles
    n = int(p + .5); w = 1 if n % 2 == 0 else -1; u = .5 + .5 * cs(2 * PI * p); g = smooth((p % 4 - 2.75) / .2) * smooth((4.05 - p % 4) / .1); d = rest(z=.410 + .020 * u, lean=lerp(12, -6, max(u * .5, g)), hp=6, x=.030 * w * u, chest=10 * w * u, flare=.5, yaw=8 * w * u)
    tap, stand = ('L', 'R') if w > 0 else ('R', 'L'); d[tap] = mixp((.075, .0, .035, -14, 16), (.120, .170, 0, 30, 26), u); d[stand] = (.070, -.01, 0, 0, 12); a = cs(2 * PI * p)
    for s, sx in SIDES:
        d['p' + s] = mixp((sx * .165, -.045 - .125 * a, -.045 + .05 * abs(a), .5), (sx * .060, -.172, .300, .9), g)
    return d


def params(b, i=0):
    if b < 8.5 and i:                                       # a happy town
        return [lambda: swing(b * .5 % 4), lambda: strut(b * .5 % 4), lambda: swing(b * .5 % 4, -1), lambda: cossack(b * .5), lambda: runman(b * .5)][i % 5]()
    if b < 2:
        d = base(b, .5 * snap(PI * b + PI / 2, 1.2), .05, .440, 9); d.update(look=-4); return d
    if b < 5.0:
        return dict(swing(b * .5 % 4), look=-3)
    if b < 8.5:                                             # he notices
        return rest(z=.440, lean=-3, look=4, pL=(.150, -.13, .05, .7), pR=(-.150, -.13, .05, .7), x=.012 * sn(5 * b))
    if b < 11.25:
        return rest(look=16, lean=9, z=.434 + .004 * sn(PI * b / 2))
    if b < DROP:                                            # paws together: please
        k = abs(sn(PI * (b - 11.25) * .9)); return rest(z=.440 + .010 * k, lean=5, look=-9, head=5, pL=(.016, -.175, .150 + .022 * k, .8), pR=(-.016, -.175, .150 + .022 * k, .8))
    if b >= END:
        if i:
            return [lambda: swing((b - END) * .5 % 4), lambda: floss(b * .5), lambda: strut(b * .5 % 4), lambda: cancan(b * .5), lambda: swing(b * .5 % 4, -1)][i % 5]()
        k = .5 + .5 * snap(PI * b, 1.4); t = smooth((b - 37) / .3); d = rest(z=.430 + .012 * k, lean=-1, hr=6, x=-.025, head=-3, look=-2, pR=(-.135, -.035, -.115, .35)); d['pL'] = mixp((.245, -.10 - .03 * k, .035 + .03 * k, .15), (.085, -.235, .165 + .015 * k, .35), t if b < 38.6 else 1 - smooth((b - 38.6) / .25)); return d      # your spot; you; your spot
    q = b - DROP
    for g in (6.667, 18.667):                               # the music stops dead for a third of a beat: so do they
        q = g if g < q < g + .333 - 1e-6 else q
    if q < 4: return tekk(q)
    if q < 7: return floss(q)
    if q < 8: return bang(q)
    if q < 12: return circle(q - 8, i % 5)
    if q < 16: return griddy(q - 12)
    if q < 19: return [tekk, floss, lambda p: cancan(p), lambda p: wacky(p, 1), cossack][i % 5](q)
    return star(q - 19)


class LastCat(Hungry):
    beats = BEATS

    def __init__(s, i=0):
        super().__init__(0, CUTS); s.params = lambda b: params(b, i)


if __name__ == '__main__':
    assert left(0) == 24 and left(8.5) == 1 and left(DROP) == 1 and left(END) == 24 and sorted(GONE) == list(range(1, CATS))
    for i in range(5):
        check(LastCat(i), FRAMES)
