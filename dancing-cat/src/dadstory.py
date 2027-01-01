"""Eighth choreography: "Dad said cats don't dance. He danced anyway." 160 BPM, 72 beats: 0-44 the story, 44-64 the drop, 64-72 the ending.
Roles: son (kid, teen and grown-up are the same moves at another size), dad, judge, fan0-3."""
import math
import bpy                           # must load before mathutils
from dance import R, smooth
from truedance import snap, check
from groove import lerp, swing, strut
from hungry import Hungry, SIDES, mixp, rest, thump, tekk, cossack, bang, runman, spin, star, sad, shimmy
from lastcat import floss, griddy

BEATS, FRAMES, DROP, END = 72, 810, 44, 64; PI, sn, cs = math.pi, math.sin, math.cos
CUTS = [0, 4, 7, 9.5, 12.5, 16, 19, 21.5, 25, 28, 31, 33, 34.625, 36.25, 38, 41, 44, 48, 51, 52, 55, 56, 58, 60, 64, 68]
RIP = 13.75
both = lambda x, y, z, e=.6: dict(pL=(x, y, z, e), pR=(-x, y, z, e))


def son(b):
    if b < 4 or 9.5 <= b < 12.5:                            # the drawing over his head, on tiptoe
        h = abs(sn(PI * b)); return rest(z=.430 + .022 * h, face=-22, lean=-3, look=-8, L=(.075, 0, 0, -18 * h, 14), R=(.075, 0, 0, -18 * h, 14), **both(.120, -.045, .340, .1))
    if b < 7: return dict(floss(b), face=-16, look=-4)
    if b < 19:                                              # the shoulders go down
        t = smooth((b - 16.9) / .8); return rest(z=lerp(.440, .418, t), lean=lerp(4, 15, t), look=lerp(4, 24, t), **both(lerp(.14, .115, t), -.05, -.10, .5))
    if b < 21.5:
        t = smooth((b - 20.3) / .25); return rest(face=180, look=-12, lean=-2, **both(.135, lerp(-.05, -.15, t), lerp(-.10, .03, t), .7))
    if b < 25:                                              # a brave spin, a banana of a landing
        q = b - 21.5
        if q < 1: return griddy(q)
        if q < 1.9: return spin((q - 1) * .9)
        t = smooth((q - 1.9) / .3); w = sn(b * 9) * (1 - smooth((q - 2.4) / .5)); return rest(z=.42, lean=-16 * t, L=(.12, .24 * t, .06 * t, 30 * t, 30), R=(.13, .20 * t, .10 * t, 20 * t, 34), flare=.9, **both(.235, -.02 + .03 * w, .12 + .10 * w, .3))
    if b < 28: return tekk(b - 25)
    if b < 31:
        t = smooth((b - 30.3) / .4); return rest(face=180, lean=lerp(0, 14, t), look=lerp(-4, 22, t), z=lerp(.44, .42, t), **both(.13, -.06, -.10, .5))
    if b < 33:
        t = smooth((b - 31.7) / .3); return rest(look=lerp(22, -3, t), lean=lerp(10, 2, t), z=.44, pL=(.13, -.10, -.02, .7), pR=mixp((-.13, -.06, -.10, .5), (-.150, -.165, .10, .8), t))
    if b < 34.625: return spin((b - 33.1) * .95) if b < 34.05 and b > 33.1 else star(.15)
    if b < 36.25: return cossack(b)
    if b < 38: return runman(b)
    if b < 41: return strut((b - 38) % 4)
    if b < DROP:
        t = smooth((b - 42.3) / .5); return rest(look=lerp(18, -3, t), lean=lerp(9, 0, t), z=.44 + .006 * sn(PI * b), **both(.14, -.07, -.08, .5))
    if b >= END:
        if b >= 68: return rest(face=180, look=-10, z=.44 + .004 * sn(PI * b / 2), **both(.13, -.05, -.10, .5))
        k = abs(sn(PI * b * .5)); return rest(z=.436 + .012 * k, lean=-2, look=-2, hr=4, pL=(.13, -.06, -.10, .5), pR=(-.130, -.05, -.10, .5))
    q = b - DROP
    for g in (6.667, 18.667):                               # the music stops dead for a third of a beat: so do they
        q = g if g < q < g + .333 - 1e-6 else q
    if q < 4: return tekk(q)
    if q < 7: return floss(q)
    if q < 8: return bang(q)
    if q < 14: return griddy(q)
    if q < 16: return rest(look=8, lean=6, z=.44, **both(.16, -.13, .02 + .06 * smooth((q - 14.6) / .3), .6))      # he sees somebody in the crowd
    return floss(q) if q < 19 else star(q - 19)


def dad(b):
    if b < 12.5:                                            # in his armchair, behind the paper
        t = smooth((b - 7.7) / .35) * (b < 9.5); return rest(z=.300, y=.02, lean=-5, hp=-10, look=lerp(7, 0, t), L=(.095, .265, 0, 0, 12), R=(.095, .265, 0, 0, 12), flare=.7, **both(.155, -.185, lerp(.060, -.055, t), .75))
    if b < 16:
        t = smooth((b - RIP) / .10); s = .012 * sn(b * 60) * smooth((b - RIP + .5) / .3) * (1 - t); d = smooth((b - 14.9) / .25); z = lerp(.095, .125, t); return rest(z=.435, lean=7, look=5, chest=3 * t, **both(lerp(.066 + s, .215, t), lerp(-.190, -.130, t), lerp(z, -.08, d), .8))
    q = b - DROP
    if b < DROP or q < 11:                                  # arms folded; then he looks at his own foot
        t = smooth((q - 9.5) / .2) * (1 - smooth((q - 10.5) / .2)); return rest(z=.440, look=17 if b < 19 else lerp(-4, 27, t), lean=lerp(2, 7, t), L=(.085, .03, 0, 26 * max(0, sn(2 * PI * q)) * smooth((q - 9.2) / .2), 20), pL=(-.030, -.160, .100, .2), pR=(.030, -.178, .070, .2))
    if q < 12: return rest(z=.44, L=(.085, .03, 0, 30 * max(0, sn(2 * PI * q + .6)), 20), pL=(-.030, -.160, .100, .2), pR=(.030, -.178, .070, .2))
    if q < 16:                                              # it's spreading
        d = swing(q % 4); w = snap(2 * PI * q, 1.3); d.update(chest=14 * w, look=0, z=d['z'] + .012); return d
    for g in (18.667,):
        q = g if g < q < g + .333 - 1e-6 else q
    if q < 20: return floss(q) if q < 19 else star(q - 19)
    if b >= 68: return rest(face=180, look=-10, z=.44, pL=(.13, -.05, -.10, .5), pR=(-.13, -.05, -.10, .5))
    return rest(z=.436 + .010 * abs(sn(PI * b * .5 + 1)), lean=2, look=0, pL=(.13, -.06, -.10, .5), pR=(-.235, -.05, .035, .4))


def fan(b, i):
    if b < DROP: return rest(z=.440 + .008 * sn(PI * b + i), **both(.15, -.12, .03, .7))
    k = thump(b + i * .5); a = sn(PI * b + i); d = rest(z=.435 - .03 * k, x=.03 * a, roll=5 * a, lean=-2, **both(.165, -.06, .320 - .05 * k, .05)); h = .07 * (1 - k); d['z'] += h
    d.update({s: (.085, 0, h, -18 * (1 - k), 16) for s in 'LR'}); return d


def params(b, who):
    return son(b) if who == 'son' else dad(b) if who == 'dad' else fan(b, int(who[3])) if who[:3] == 'fan' else rest(z=.440, look=3, pL=(.14, -.10, -.05, .6), pR=(-.120, -.145, .215, .5))


class Actor(Hungry):
    beats = BEATS

    def __init__(s, who):
        super().__init__(0, CUTS); s.params = lambda b: params(b, who)


if __name__ == '__main__':
    for who in ('son', 'dad', 'judge', 'fan0', 'fan1'):
        check(Actor(who), FRAMES)
