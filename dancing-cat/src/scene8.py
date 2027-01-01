"""Eighth video: dad, son and a torn drawing. Living room, bedroom, rain, a contest, a stage. Usage: python scene8.py out.blend"""
import math, os, random, sys
import bpy
from mathutils import Vector as V3, Matrix
import scene4
from scene4 import orb, ps1, shot, lerp, smooth, R, FONT
from scene5 import front
from scene6 import sleep_mask, HUES
from scene7 import hats
from buff import skin
from cat import build_cat
from hungry import thump
from truedance import check
from dadstory import Actor, BEATS, FRAMES, DROP, END, CUTS, RIP

FPS = 30; beat, frame_of = (lambda f: (f - .5) * BEATS / FRAMES), (lambda b: math.ceil(b * FRAMES / BEATS + .5 - 1e-6)); PICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'story') + os.sep
WARM, COOL, LAMP, RED, VIOLET = (1, .86, .66), (.55, .70, 1), (1, .62, .28), (1, .22, .20), (.60, .30, 1)
KID, TEEN, MAN, DAD = (.60, 1.30), (.80, 1.14), (1, 1), 1.26          # size of the body, size of the head
# set; son (x, y, size); dad (x, y, z, turn); lights; ambient; camera(u)
evening, night = front(95, WARM, 90, LAMP, 1.0, .30), front(85, COOL, 90, COOL, 1.0, .25); show = lambda a, b: front(190, (1, .96, .9), 420, a, 1.1, .2, b)
SHOTS = {
    0:      ('home', (.40, -.26, KID), (-.46, .20, 0, 16), evening, (.24, .19, .15), lambda u: orb(4 - 4 * u, 2.10 - .12 * u, .74, .76, 29, 0, .03)),
    4:      ('home', (.44, -.22, KID), (-.50, .20, 0, 16), evening, (.24, .19, .15), lambda u: orb(-7 + 4 * u, 2.10 - .10 * u, .46, .68, 29, -1, .06)),
    7:      ('home', (.44, -.22, KID), (-.50, .20, 0, 16), evening, (.24, .19, .15), lambda u: orb(12 - 3 * u, 1.12 - .16 * u, .95, .98, 32, 0, -.44, .0)),
    9.5:    ('home', (.44, -.22, KID), None, evening, (.24, .19, .15), lambda u: orb(-6 + 4 * u, 1.02 - .14 * u, .80, .84, 30, 2 - 2 * u, .44, -.22)),
    12.5:   ('home', None, (0, 0, 0, 0), evening, (.24, .19, .15), lambda u: orb(3 - 3 * u, 1.86 - .16 * u, 1.00, 1.10, 30, 0)),
    16:     ('home', (.10, -.30, KID), (-.22, .78, 0, 6), front(78, (.86, .84, .95), 60, COOL, .9, .2), (.15, .15, .18), lambda u: orb(6 - 6 * u, 1.55 - .34 * smooth(u), .44, .62, 30, 0, .06, -.30)),
    19:     ('bed', (-.05, 1.35, KID), None, front(120, COOL, 150, LAMP, 1.0, .3), (.20, .22, .30), lambda u: ((.42 - .1 * u, -.20 + .25 * u, .74), (.06, 2.4, .84), 30, 0)),
    21.5:   ('bed', (.25, .35, KID), None, night, (.13, .15, .22), lambda u: orb(-8 + 6 * u, 1.42 - .10 * u, .46, .40, 30, 0, .24, .3)),
    25:     ('town', (0, 0, TEEN), None, front(135, (.80, .88, 1), 300, COOL, 1.0, .2), (.15, .17, .24), lambda u: orb(-9 + 12 * u, 1.90 - .12 * u, .30, .58, 27, -2 + 3 * u)),
    28:     ('contest', (-.34, -.85, TEEN), None, front(170, (1, .95, .85), 160, VIOLET, 1.2, .2), (.20, .17, .24), lambda u: ((.06 - .05 * u, -2.75 + .16 * u, 1.10), (.10, .6, .86), 30, 0)),
    31:     ('town', (0, 0, TEEN), None, front(135, (.80, .88, 1), 300, COOL, 1.0, .2), (.15, .17, .24), lambda u: orb(3 - 3 * u, .86 - .16 * u, .80, .84, 30, 0)),
    33:     ('bed', (.10, .25, TEEN), None, front(110, COOL, 160, LAMP), (.17, .18, .25), lambda u: orb(10 - 12 * u, 1.80, .30, .58, 27, 3 - 5 * u, .1, .2)),
    34.625: ('town', (0, 0, (.90, 1.06)), None, front(160, (.85, .9, 1), 330, COOL, 1.0, .2), (.16, .18, .25), lambda u: orb(-12 + 14 * u, 1.85, .24, .52, 26, -3 + 5 * u)),
    36.25:  ('roof', (0, 0, MAN), None, front(95, (.9, .93, 1), 480, COOL, 1.1, .2), (.13, .14, .22), lambda u: orb(8 - 14 * u, 2.05, .22, .76, 26, 3 - 4 * u)),
    38:     ('stage', (0, .55, MAN), (-.02, -2.55, -.55, 180), [((0, -4.2, 3.2), (0, .4, .7), 900, (1, .95, .85)), ((-1.6, 2.4, 2.2), (0, .2, .7), 75, VIOLET), ((-2.4, -3.0, 2.6), (0, -2, .2), 260, VIOLET), ((2.4, -3.0, 2.6), (0, -2, .2), 260, RED)], (.10, .08, .15), lambda u: ((.30 - .25 * u, min(3.328, 3.35 - .75 * u), 1.05), (0, -1.2, .92), 30, 0)),
    41:     ('stage', (0, 0, MAN), None, front(120, (1, .95, .88), 240, VIOLET, 1, .15), (.12, .10, .17), lambda u: orb(4 - 4 * u, .98 - .26 * u, .98, 1.00, 31, 0)),
    44:     ('stage', (0, 0, MAN), None, show(VIOLET, RED), (.17, .14, .22), lambda u: orb(-6 + 11 * u, 3.05 - .22 * u, .50, .70, 35, -3 + 5 * u)),
    48:     ('stage', (0, 0, MAN), None, show(RED, VIOLET), (.17, .14, .22), lambda u: orb(13 - 20 * u, 1.70 - .10 * u, .30, .64, 26, 4 - 7 * u)),
    51:     ('stage', (0, 0, MAN), None, show(VIOLET, RED), (.17, .14, .22), lambda u: orb(-6 + 8 * u, 1.00 - .20 * u, .74, .78, 24, -8 + 13 * u)),
    52:     ('stage', None, (0, -2.55, -.55, 180), [((-1.0, -.4, 2.2), (0, -2.5, .5), 235, (1, .95, .9)), ((1.3, -.3, .9), (0, -2.5, .5), 60, VIOLET), ((-1.8, -4.3, 1.6), (0, -2.5, .5), 420, VIOLET), ((1.8, -4.3, 1.6), (0, -2.5, .5), 420, RED)], (.20, .16, .26), lambda u: ((.25 - .2 * u, -.55 - .25 * u, .78), (0, -2.55, .56), 30, 2 - 3 * u)),
    55:     ('stage', None, (0, -2.55, -.55, 180), [((-1.0, -1.1, 1.2), (0, -2.5, -.4), 170, (1, .95, .9)), ((1.3, -1.0, .6), (0, -2.5, -.4), 22, VIOLET), ((-1.4, -3.6, .8), (0, -2.5, -.4), 160, VIOLET), ((1.4, -3.6, .8), (0, -2.5, -.4), 160, RED)], (.15, .12, .20), lambda u: ((.18, -1.62 - .05 * u, -.12), (.05, -2.5, -.42), 30, 0)),
    56:     ('stage', None, (0, -2.55, -.55, 180), [((-1.0, -.4, 2.2), (0, -2.5, .5), 235, (1, .95, .9)), ((1.3, -.3, .9), (0, -2.5, .5), 60, VIOLET), ((-1.8, -4.3, 1.6), (0, -2.5, .5), 420, VIOLET), ((1.8, -4.3, 1.6), (0, -2.5, .5), 420, RED)], (.20, .16, .26), lambda u: ((-.35 + .6 * u, -.45, .62), (0, -2.55, .44), 28, -4 + 7 * u)),
    58:     ('stage', (0, 0, MAN), None, show(RED, VIOLET), (.17, .14, .22), lambda u: orb(-10 + 6 * u, 1.05 - .15 * u, .96, .97, 30, 0)),
    60:     ('stage', (-.44, 0, MAN), (.48, .10, 0, 0), show(VIOLET, RED), (.20, .16, .25), lambda u: orb(-6 + 11 * u, 3.15 - .26 * u, .52, .78, 35, -3 + 5 * u)),
    64:     ('stage', (-.30, 0, MAN), (.28, .06, 0, 0), show(VIOLET, RED), (.20, .16, .25), lambda u: orb(4 - 6 * u, 1.86 - .18 * u, .84, .96, 29, 0)),
    68:     ('bed', None, None, front(90, WARM, 60, LAMP, 1.0, .5), (.52, .46, .42), lambda u: ((-.24, lerp(.72, 1.42, smooth(u * 1.1)), lerp(1.52, 1.24, smooth(u * 1.1))), (-.24, 2.7, lerp(1.50, 1.20, smooth(u * 1.1))), 30, 0)),
}
assert list(SHOTS) == CUTS, 'cameras and acting must cut together'


def picture(name, file, w, h, pts=None):
    """A flat drawing facing -Y, lit like everything else. pts: outline in 0..1 (for torn halves)."""
    pts = pts or [(0, 0), (1, 0), (1, 1), (0, 1)]; me = bpy.data.meshes.new(name); me.from_pydata([((x - .5) * w, 0, (y - .5) * h) for x, y in pts], [], [tuple(range(len(pts)))]); me.uv_layers.new().data.foreach_set('uv', [c for p in pts for c in p])
    m = bpy.data.materials.get('pic_' + file) or bpy.data.materials.new('pic_' + file)
    if not me.materials:
        nt = m.node_tree; nt.nodes.clear(); g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = ps1.ps1_group(); g.inputs['FogMult'].default_value = .3; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(PICS + file + '.png', check_existing=True); t.image.pack(); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], g.inputs['Albedo']); nt.links.new(g.outputs[0], o.inputs[0]); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def build_sets(rnd):
    sc = bpy.context.scene; S = scene4.build_town(); mat, obj, box, loft, sph = ps1.mat, ps1.obj, ps1.box, ps1.loft, ps1.sphere; glow = lambda n, c, s, fog=.3: mat(n, None, (0, 0, 0), emit=c, emit_strength=s, fog=fog)
    for k in ('market', 'fountain'):
        for o in S.pop(k):
            bpy.data.objects.remove(o)
    for o in [o for o in S['town'] if 'sign' in o.name or 'say' in o.name or o.name[:7] in [f'town_h{i}' for i in range(6)]]:
        S['town'].remove(o); bpy.data.objects.remove(o)
    def group(name, fn):
        before = set(sc.objects); fn(); S[name] = S.get(name, []) + [o for o in sc.objects if o not in before]
    white, wood, dark = mat('w8', None, (.66, .62, .56)), mat('wood8', 'wood', (.60, .40, .28), scale=1.0), mat('dark8', None, (.05, .045, .05))
    def room(n, wall, x0, glass):
        w = mat(n + '_wall', None, wall); obj(n + '_floor', [box(4.2, 5.2, .1, (0, .6, -.05))], wood); obj(n + '_walls', [box(.1, 5.2, 2.9, (sx * 2.05, .6, 1.45)) for sx in (-1, 1)] + [box(4.2, .1, 2.9, (0, 2.75, 1.45)), box(4.2, 5.2, .1, (0, .6, 2.92))], w); obj(n + '_skirt', [box(4.1, .04, .14, (0, 2.68, .07))], white)
        obj(n + '_window', [box(.84, .03, 1.0, (x0, 2.69, 1.62))], glow(n + '_glass', glass, .8)); obj(n + '_bars', [box(.96, .06, .06, (x0, 2.67, z)) for z in (1.10, 1.62, 2.14)] + [box(.06, .06, 1.1, (x0 + x, 2.67, 1.62)) for x in (-.45, 0, .45)], white)
    def home():
        room('h8', (.34, .20, .15), .98, (.95, .42, .16)); obj('h8_rug', [loft([(0, 1.15, .85), (.012, 1.15, .85)], 16)], mat('rug8', None, (.42, .08, .08)), loc=(0, .05, 0))
        c = mat('chair8', None, (.13, .22, .18)); P = [box(.74, .66, .30, (0, .06, .15)), box(.74, .16, 1.12, (0, .42, .56)), box(.14, .70, .54, (-.42, .06, .27)), box(.14, .70, .54, (.42, .06, .27))]; ch = obj('h8_chair', P, c, loc=(-.50, .24, 0), rot=(0, 0, R(16)))
        obj('h8_lamp', [(*loft([(0, .16, .16), (.03, .14, .14)], 10), 0), (*loft([(0, .018, .018), (1.50, .018, .018)], 6), 0), (*loft([(1.42, .20, .20), (1.74, .11, .11)], 10), 1)], [dark, glow('shade8', (1, .66, .30), 1.0)], loc=(-1.25, .75, 0)); obj('h8_shelf', [box(.9, .3, .04, (-1.25, 2.55, z)) for z in (1.1, 1.5, 1.9)] + [box(rnd.uniform(.04, .09), .2, rnd.uniform(.18, .30), (-1.62 + k * .095, 2.55, z + .15)) for z in (1.1, 1.5, 1.9) for k in range(8)], mat('books8', None, (.30, .20, .12)))
        for k, (x, z) in enumerate(((-.28, 1.72), (.22, 1.60))):
            obj(f'h8_frame{k}', [(*box(.36, .03, .44, (x, 2.68, z)), 0), (*box(.28, .04, .36, (x, 2.67, z)), 1)], [dark, mat('photo8', None, (.50, .46, .38))])
    def bed():
        room('b8', (.13, .19, .33), .98, (.12, .22, .50)); obj('b8_bed', [(*box(1.0, 1.7, .32, (-1.45, 1.75, .16)), 0), (*box(.96, 1.66, .16, (-1.45, 1.75, .40)), 1), (*box(.98, 1.05, .05, (-1.45, 1.42, .50)), 2), (*box(.6, .34, .14, (-1.45, 2.38, .54)), 1)], [wood, white, mat('blanket8', None, (.55, .10, .28))])
        obj('b8_rug', [loft([(0, .8, .6), (.012, .8, .6)], 14)], mat('rug8b', None, (.10, .16, .36)), loc=(.15, .35, 0)); obj('b8_desk', [box(.8, .42, .05, (1.35, 2.42, .62)), box(.05, .38, .6, (1.0, 2.42, .30)), box(.05, .38, .6, (1.7, 2.42, .30))], wood)
    def contest():
        obj('c8_floor', [box(8, 8, .1, (0, 1, -.05))], wood); obj('c8_back', [box(8, .1, 4, (0, 2.9, 2))], mat('c8_wall', None, (.20, .09, .26))); obj('c8_table', [(*box(2.5, .55, .06, (0, .52, .66)), 0), (*box(2.5, .04, .66, (0, .26, .33)), 1)], [wood, mat('cloth8', None, (.50, .05, .10))])
        cu = bpy.data.curves.new('c8_say', 'FONT'); cu.body = 'DANCE CONTEST'; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = .42; cu.align_x = cu.align_y = 'CENTER'; cu.materials.append(glow('neon8', (1, .80, .25), 1.1)); o = bpy.data.objects.new('c8_say', cu); sc.collection.objects.link(o); o.location = (0, 2.82, 1.95); o.rotation_euler = (R(90), 0, 0)
    def stage():
        obj('s8_floor', [box(7, 4.4, .6, (0, 1.35, -.30))], mat('s8_wood', 'wood', (.72, .46, .30), scale=.8)); obj('s8_pit', [box(14, 9, .1, (0, -5, -.62))], dark); obj('s8_back', [box(9, .1, 5, (0, 3.35, 2.2))], mat('s8_wall', None, (.07, .05, .14))); red = mat('curtain8', None, (.50, .03, .05), emit=(.06, 0, 0))
        obj('s8_curtain', [loft([(0, .13, .11), (3.6, .11, .09)], 7)[0:2] if False else (ps1.xf(loft([(0, .13, .11), (3.6, .11, .09)], 7)[0], (sx * (1.45 + k * .2), 2.2 - .06 * (k % 2), 0)), loft([(0, .13, .11), (3.6, .11, .09)], 7)[1]) for sx in (-1, 1) for k in range(7)] + [(ps1.xf(loft([(0, .16, .12), (.55, .12, .10)], 7)[0], (x * .24, 2.0, 2.75)), loft([(0, .16, .12), (.55, .12, .10)], 7)[1]) for x in range(-12, 13)], red)
        obj('s8_bulbs', [sph(.05, 6, 4, (x * .42, 3.22, z)) for x in range(-9, 10) for z in (.5, 1.1, 1.7, 2.3)], glow('s8_bulb', (1, .78, .36), 1.3)); obj('s8_hall', [box(14, .1, 7, (0, -6.4, 2))], mat('s8_hallwall', None, (.12, .07, .20), emit=(.022, .010, .045))); obj('s8_far', [sph(.07, 6, 4, (x * .62 + (.3 if z > 1 else 0), -6.25, z)) for x in range(-10, 11) for z in (.55, 1.15, 1.75, 2.35, 2.95)], mat('s8_farb', None, (0, 0, 0), emit=(.75, .40, .95), emit_strength=.9, fog=0)); obj('s8_edge', [sph(.045, 6, 4, (x * .30, -.88, .02)) for x in range(-11, 12)], glow('s8_bulb', (1, .78, .36), 1.3))
    for n, f in (('home', home), ('bed', bed), ('contest', contest), ('stage', stage)):
        group(n, f)
    return S


def build():
    sc = bpy.context.scene; sc.name = 'DadStory'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, FPS; sc.frame_start, sc.frame_end = 1, FRAMES; sc.eevee.taa_render_samples = 3; r.use_motion_blur = True; r.motion_blur_shutter = .32; r.motion_blur_position = 'START'; sc.view_settings.view_transform = 'Standard'; sc.world = None
    for k, v in (('fog_color', [.05, .06, .095]), ('fog_near', 7.), ('fog_far', 60.), ('ambient', [.1, .1, .1]), ('flash', 0.), ('flash_color', [1., 1, 1])):
        sc[k] = v
    rnd = random.Random(5); S = build_sets(rnd); K = lambda o, p, f, v=None: (setattr(o, p, v) if v is not None else None, o.keyframe_insert(p, frame=f)); mat, obj, box, sph = ps1.mat, ps1.obj, ps1.box, ps1.sphere; live = lambda b: shot(b, CUTS, BEATS); empty = ps1.empty
    # ---- the cast
    def actor(who, tint=None):
        known = set(bpy.data.materials); ob, rig = build_cat(sc.collection)
        if tint:
            for m in set(bpy.data.materials) - known:
                d = next((n for n in m.node_tree.nodes if n.type == 'BSDF_DIFFUSE'), None)
                if d:
                    x = m.node_tree.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs['B'].default_value = (*tint, 1); h = m.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .25; m.node_tree.links.new(d.inputs[0].links[0].from_socket, h.inputs['Color']); m.node_tree.links.new(h.outputs[0], x.inputs['A']); m.node_tree.links.new(x.outputs['Result'], d.inputs[0])
        d = Actor(who)
        def gaze(b):
            c, _ = live(b)
            if who == 'son':
                return R({0: -58, 4: -46, 9.5: -8, 19: 180, 28: 180, 38: 8, 58: -24, 68: 168}.get(c, 0)) if not (64 <= b < 66.2) else R(52)
            if who == 'dad':
                return R(-10 if b < 7.9 else 30 if b < 8.9 else 0) if c in (0, 4, 7) else R(0 if b < 66 else -46) if c == 64 else R(190) if c == 68 else 0.
            return 0.
        d.gaze = gaze; d.armover = 0; check(d, FRAMES); d.bake(rig, FPS, FRAMES); root = empty('root_' + who); rig.parent = root; return dict(ob=[ob], rig=rig, root=root, d=d)
    son, dad = actor('son'), actor('dad', (.92, .95, 1.05)); mask = sleep_mask(son['rig'], sc.collection); mask.data.shape_keys.key_blocks['up'].value = 1; son['ob'].append(mask)
    tie = bpy.data.meshes.new('tie'); tie.from_pydata([(-.020, -.098, .925), (.020, -.098, .925), (.012, -.104, .895), (-.012, -.104, .895), (.034, -.112, .74), (0, -.116, .70), (-.034, -.112, .74)], [], [(0, 1, 2, 3), (3, 2, 4, 5, 6)]); dad['ob'].append(skin('tie8', tie, [mat('tie8m', None, (.60, .03, .04), emit=(.06, 0, 0))], [{'chest': 1}] * 7, dad['rig'], sc.collection))
    V = []; F = []                                          # eyebrows that do most of the acting
    for q in (-1, 1):
        n = len(V); V += [(q * .014, -.112, 1.128), (q * .078, -.092, 1.156), (q * .080, -.090, 1.140), (q * .016, -.114, 1.108)]; F.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new('brows'); me.from_pydata(V, [], F); brows = skin('brows8', me, [mat('brow8', None, (.035, .035, .04))], [{'head': 1}] * 8, dad['rig'], sc.collection); brows.shape_key_add(name='Basis'); soft = brows.shape_key_add(name='soft'); soft.value = 0
    for q, n in ((-1, 0), (1, 4)):
        for i, (x, z) in enumerate(((.022, 1.164), (.078, 1.142), (.078, 1.127), (.022, 1.146))):
            soft.data[n + i].co = (q * x, V[n + i][1], z)
    dad['ob'].append(brows); H = hats()
    def hat(rig, i):
        parts, cols = H[i]; V, F, M = [], [], []
        for (v, f), c in parts:
            M += [c] * len(f); F += [tuple(q + len(V) for q in g) for g in f]; V += [(x * 1.22, y * 1.22 + .005, q * 1.22 + 1.176) for x, y, q in v]
        me = bpy.data.meshes.get(f'hat8_{i}')
        if not me:
            me = bpy.data.meshes.new(f'hat8_{i}'); me.from_pydata(V, [], F); me.polygons.foreach_set('material_index', M); [me.materials.append(mat(f'hat_{c}', None, c)) for c in cols]
        return skin(f'hat8_{i}', me, [], [{'head': 1}] * len(V), rig, sc.collection)
    def twin(a):
        ob, rig = a['ob'][0].copy(), a['rig'].copy(); sc.collection.objects.link(ob); sc.collection.objects.link(rig); ob.parent = rig; ob.modifiers['Armature'].object = rig; root = empty('root_x'); rig.parent = root; return dict(ob=[ob], rig=rig, root=root)
    judges = [actor('judge')]; judges += [twin(judges[0]) for _ in range(2)]; cards = []
    for j, (x, n, i) in enumerate(((-.38, '1', 0), (.26, '0', 3), (.90, '2', 4))):
        judges[j]['ob'].append(hat(judges[j]['rig'], i)); judges[j]['root'].location = (x, .98, 0); card = obj(f'card{j}', [(*box(.30, .015, .36, (0, 0, 0)), 0)], mat('card8', None, (.92, .90, .84))); cu = bpy.data.curves.new(f'digit{j}', 'FONT'); cu.body = n; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = .34; cu.align_x = cu.align_y = 'CENTER'; cu.materials.append(mat('digit8', None, (.62, .02, .03), emit=(.12, 0, 0))); o = bpy.data.objects.new(f'digit{j}', cu); sc.collection.objects.link(o); o.location = (0, -.02, 0); o.rotation_euler = (R(90), 0, 0); o.parent = card; cards.append((card, o, x))
    fans = [actor(f'fan{i}') for i in range(4)]; seats = [(x * .62 + (.31 if row % 2 else 0) + rnd.uniform(-.05, .05), -1.45 - row * .55) for row in range(4) for x in range(-3, 4)]; seats = [p for p in seats if not (abs(p[0]) < .45 and p[1] < -1.3)]      # room for dad
    fans += [twin(fans[i % 4]) for i in range(len(seats) - 4)]
    for i, (f, (x, y)) in enumerate(zip(fans, seats)):
        f['ob'].append(hat(f['rig'], (i * 3 + i // 8) % 8)); f['root'].location = (x, y, -.56); f['root'].rotation_euler = (0, 0, R(180)); f['root'].scale = (.92,) * 3
    # ---- props
    sheet = picture('sheet', 'me', .56, .42); jag = [(.5 + (.022 if k % 2 else -.022) + .012 * math.sin(k * 2.1), k / 9) for k in range(10)]; halves = [picture('half0', 'me', .56, .42, [(0, 0)] + jag + [(0, 1)]), picture('half1', 'me', .56, .42, [(1, 1)] + jag[::-1] + [(1, 0)])]; news = picture('news', 'news', .66, .48)
    for n, f, x, z in (('taped', 'taped', .04, 1.02), ('medad', 'medad', .04, 1.02)):
        o = picture(n, f, .62, .465); o.location = (x, 2.69, z); S['bed'].append(o)
    bits = [obj(f'bit{i}', [ps1.quad(.030, .022)], mat('bit8', None, (.9, .88, .8), emit=(.1, .1, .09))) for i in range(18)]
    P = [ps1.quad(.006, rnd.uniform(.14, .26), (rnd.uniform(-2.2, 2.2), rnd.uniform(-1.2, 3.5), rnd.uniform(0, 4))) for _ in range(330)]; P = [p for p in P if math.hypot(p[0][0][0], p[0][0][1] + .8) > .5]      # no drops in front of the close-up's lens
    rain = obj('rain8', P + [([(x, y, z + 4) for x, y, z in v], f) for v, f in P], mat('rain8', None, (.5, .6, .7), emit=(.34, .42, .55), fog=0))
    lamp = obj('post8', [(*ps1.loft([(0, .07, .07), (2.5, .04, .04)], 6), 0), (*box(.5, .05, .05, (.22, 0, 2.5)), 0), (*sph(.11, 7, 5, (.44, 0, 2.42)), 1)], [bpy.data.materials['dark8'], mat('post8g', None, (0, 0, 0), emit=(1, .86, .6), emit_strength=1.5, fog=0)], loc=(-1.05, 1.1, 0)); S['town'].append(lamp)
    m = bpy.data.materials.new('beam8'); nt = m.node_tree; nt.nodes.clear(); oi, em, tp, ad, o = (nt.nodes.new(n) for n in ('ShaderNodeObjectInfo', 'ShaderNodeEmission', 'ShaderNodeBsdfTransparent', 'ShaderNodeAddShader', 'ShaderNodeOutputMaterial')); em.inputs[1].default_value = .11; nt.links.new(oi.outputs['Color'], em.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tp.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_backface_culling = True      # one wall per cone is enough and renders much faster
    beams = [obj(f'beam{i}', [ps1.loft([(-4.6, .62, .62), (0, .05, .05)], 8, cap=(False, False))], m, loc=(x, 2.6, 3.4)) for i, x in enumerate((-1.3, 0, 1.3))]; S['stage'] += beams
    conf = []
    for i in range(4):
        P = []
        for _ in range(60):
            x, y, z, a, t = rnd.uniform(-2.2, 2.2), rnd.uniform(-1.4, 2.0), rnd.uniform(0, 4.2), rnd.uniform(0, 6.3), rnd.uniform(-1, 1); u, v = V3((math.cos(a), math.sin(a), t)).normalized() * .020, V3((-math.sin(a), math.cos(a), rnd.uniform(-1, 1))).normalized() * .032
            for zz in (z, z + 4.2):
                c0 = V3((x, y, zz)); P.append(([tuple(c0 - u - v), tuple(c0 + u - v), tuple(c0 + u + v), tuple(c0 - u + v)], [(0, 1, 2, 3)]))
        conf.append(obj(f'confetti{i}', P, mat(f'paper{i}', None, HUES[i], emit=[q * .55 for q in HUES[i]], fog=0)))
    lamps = []
    for i in range(4):
        ld = bpy.data.lights.new(f'light{i}', 'SPOT'); ld.spot_size = R(70); ld.spot_blend = .8; ld.shadow_soft_size = (.10, .4, .10, .10)[i]; ld.use_shadow = i == 0; ld.specular_factor = 0; o = bpy.data.objects.new(f'light{i}', ld); sc.collection.objects.link(o); lamps.append(o)
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cam.rotation_mode = 'QUATERNION'; cuts = {frame_of(c): c for c in CUTS}; pq = None
    def paws(a, b):
        M = a['d'].pose(b); W = Matrix.LocRotScale(a['root'].location, a['root'].rotation_euler, a['root'].scale); return [W @ (M['paw_' + s] @ V3((0, .03, 0))) for s in 'LR']
    for f in range(1, FRAMES + 2):
        b = min(beat(f), beat(FRAMES)); c, u = live(b); sett, sn_, dd, rig4, amb, camf = SHOTS[c]; q = b - DROP; dance = 0 <= q < 20; k = thump(q) if dance and not (6.667 <= q < 7 or 18.667 <= q < 19) else 0
        pos, tgt, lens, roll = camf(u); pos, tgt = V3(pos), V3(tgt); pos = tgt + (pos - tgt) * (1 - .050 * k); thud = math.exp(-5 * (b - 23.75)) if 23.75 <= b < 25 else math.exp(-4 * (b - RIP)) if RIP <= b < 16 else 0; sh = V3((math.sin(b * 71), 0, math.sin(b * 93 + 1))) * (.009 * k + .016 * thud) + (V3() if dance else V3((math.sin(b * .9), 0, math.sin(b * 1.2 + 1))) * .004); pos += sh; tgt += sh
        qn = (tgt - pos).to_track_quat('-Z', 'Y') @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion(); qn = -qn if pq and pq.dot(qn) < 0 else qn; pq = qn; K(cam, 'location', f, pos); K(cam, 'rotation_quaternion', f, qn); K(cd, 'lens', f, lens)
        hue = HUES[int(b) % 5] if dance else None
        for i, (o, (p, g, e, col)) in enumerate(zip(lamps, rig4)):
            K(o.data, 'energy', f, e * 1.3 * (1 + .35 * k)); K(o.data, 'color', f, [lerp(x, y, .55) for x, y in zip(col, hue)] if hue and i > 1 else col)
            if f in cuts:
                K(o, 'location', f, p); K(o, 'rotation_euler', f, (V3(g) - V3(p)).to_track_quat('-Z', 'Y').to_euler())
        for i, o in enumerate(beams):
            K(o, 'rotation_euler', f, (R(-24 + 9 * math.sin(b * .8 + i)), R(22 * math.sin(b * math.pi / 4 + i * 1.3)), 0)); o.color = (*HUES[(i + int(max(0, q))) % 5], 1) if dance or b >= END else (.9, .85, 1, 1); K(o, 'color', f)
        for i, o in enumerate(conf):
            o.location = (.2 * math.sin(b * .5 + i * 2), 0, -((b * (.34 + .05 * i) + i * 1.1) % 4.2)); K(o, 'location', f)
        K(rain, 'location', f, (0, 0, -((b * 1.9) % 4)))
        if f in cuts:
            K(sc, '["ambient"]', f) if False else None; sc['ambient'] = [float(x) for x in amb]; sc.keyframe_insert('["ambient"]', frame=f); stagey = c >= DROP and sett == 'stage'
            for n, obs in S.items():
                for o in obs:
                    K(o, 'hide_render', f, n != sett or o.name == 'medad' or (o.name.startswith('beam') and not dance and c < END) or (o.name.startswith('h8_chair') and c >= 12.5))
            for o in S['bed']:
                if o.name == 'taped':                       # at the end it hangs a bit to the left, next to the new one
                    K(o, 'location', f, (.04, 2.69, 1.02) if c < END else (-.24, 2.69, 1.78))
                if o.name == 'medad':
                    K(o, 'location', f, (-.24, 2.685, 1.20)); K(o, 'hide_render', f, c != 68)
            for o in conf:
                K(o, 'hide_render', f, c not in (60, 64))
            K(rain, 'hide_render', f, sett != 'town'); K(sheet, 'hide_render', f, c not in (0, 4, 9.5)); K(news, 'hide_render', f, c not in (0, 4, 7)); [K(h, 'hide_render', f, c not in (12.5, 16)) for h in halves]; [K(o, 'hide_render', f, True) for o in bits]
            for a, place in ((son, sn_), (dad, dd)):
                for o in a['ob']:
                    K(o, 'hide_render', f, place is None)
            if sn_:
                size, head = sn_[2]; K(son['root'], 'scale', f, (size,) * 3); h = son['rig'].pose.bones['head']; h.scale = (head,) * 3; h.keyframe_insert('scale', frame=f)
            if dd:
                K(dad['root'], 'location', f, dd[:3]); K(dad['root'], 'rotation_euler', f, (0, 0, R(dd[3]))); K(dad['root'], 'scale', f, (DAD,) * 3)
            for a in judges:
                [K(o, 'hide_render', f, sett != 'contest') for o in a['ob']]
            for a, (x, y), sx in zip(fans, seats, (-1, 1)):   # two heads in front of the stage
                K(a['root'], 'location', f, (sx * .36, -1.50, -.86) if c in (44, 60) else (x, y, -.56))
            for a, (x, y) in zip(fans, seats):
                away = c in (41, 48, 51, 55, 58, 64) or (c in (44, 60) and a not in fans[:2]) or (c in (52, 56) and y > -2.3 and abs(x) < .9); [K(o, 'hide_render', f, sett != 'stage' or away) for o in a['ob']]
        # ---- things that move
        if sn_: K(son['root'], 'location', f, (sn_[0], sn_[1], 0))
        if c == 38: K(son['root'], 'location', f, (0, lerp(.75, .10, u), 0))
        fall = smooth((b - 23.35) / .40) ** 1.6 if c == 21.5 else 0; K(son['root'], 'rotation_euler', f, (R(-84 * fall + 7 * math.sin(max(0, b - 23.75) * 9) * math.exp(-5 * max(0, b - 23.75)) * (b > 23.75)), 0, 0))
        if c == 21.5: K(son['root'], 'location', f, (.25, .35 - .10 * fall, .07 * fall + .05 * math.sin(math.pi * fall)))
        if c in (0, 4, 9.5):
            a, z = paws(son, b); K(sheet, 'location', f, (a + z) / 2 + V3((0, -.02, .17))) if c != 4 else K(sheet, 'location', f, (.02, .02, .27)); K(sheet, 'rotation_euler', f, (R(4), R(3 * math.sin(b * 3)) if c != 4 else R(14), R(-10) if c != 4 else R(-4)))
        if c in (0, 4, 7):
            a, z = paws(dad, b); K(news, 'location', f, (a + z) / 2 + V3((0, -.03, .07))); K(news, 'rotation_euler', f, (R(-14), 0, R(16)))
        if c in (12.5, 16):
            a, z = paws(dad, b) if c == 12.5 else (None, None); t = b - RIP; d = max(0, b - 15.0)
            for i, h in enumerate(halves):
                sx = -1 if i == 0 else 1
                if c == 12.5:
                    p = z if i == 0 else a; near = (a + z) / 2 + V3((0, -.035, .03)); o = near if t < 0 else V3((p.x + sx * .02, p.y - .035, p.z + .03)); ang = 0 if t < 0 else sx * (14 + 5 * math.sin(t * 7) * math.exp(-t * 2)); K(h, 'location', f, o if d <= 0 else V3((sx * .36, -.34, 1.02 - 1.1 * d * d))); K(h, 'rotation_euler', f, (R(4) + d * 1.2, R(ang + sx * 60 * d), 0))
                else:                                       # they sail down beside him
                    s_ = smooth((b - 16) / 1.5); K(h, 'location', f, (sx * (.34 + .05 * math.sin(b * 4) * (1 - s_)), -.34 - .1 * i, lerp(.95, .012, s_))); K(h, 'rotation_euler', f, (R(lerp(10, -88, s_)), R(sx * 30 * math.sin(b * 4) * (1 - s_)), R(sx * 18)))
            for i, o in enumerate(bits):
                on = c == 12.5 and 0 <= t < 1.6; K(o, 'hide_render', f, not on)
                if on:
                    w = t * .375; K(o, 'location', f, (((i % 6) - 2.5) * .16 * w * 3, -.30 - .05 * (i % 3), 1.05 + (.5 + .16 * (i % 5)) * w * 2 - 3.2 * w * w + (i % 4) * .04)); K(o, 'rotation_euler', f, (i + t * 5, i * 2 + t * 4, i))
        if c == 28:
            for j, (card, o, x) in enumerate(cards):
                t = smooth((b - 28.7 - j * .55) / .18); K(card, 'location', f, (x - .13, .62, lerp(.45, 1.02, t) + .03 * math.sin(math.pi * min(1, max(0, (b - 28.7 - j * .55) / .5))))); K(card, 'rotation_euler', f, (R(-4), R(4 - 4 * j), 0))
        for card, o, _ in cards:
            if f in cuts: K(card, 'hide_render', f, c != 28); K(o, 'hide_render', f, c != 28)
        K(soft, 'value', f, smooth((b - 56.0) / .6)) if b >= 50 else K(soft, 'value', f, 0)
    held = {c - 1 for c in cuts} | {FRAMES}; free = {cam, cd, *conf, rain, *beams, sheet, news, *halves, *bits, *(c[0] for c in cards), son['root'], soft.id_data, *(a['rig'] for a in (son, dad, *judges, *fans))}
    for idb in {*bpy.data.objects, *bpy.data.lights, *bpy.data.shape_keys, cd, sc}:                      # hold the last frame before each cut: nothing smears across an edit
        if idb.animation_data and idb.animation_data.action:
            for lay in idb.animation_data.action.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            pts = fc.keyframe_points
                            for a, kp in enumerate(pts):
                                jump = (idb in conf or idb is rain) and a + 1 < len(pts) and abs(pts[a + 1].co.y - kp.co.y) > 2; kp.interpolation = 'LINEAR' if idb in free and not fc.data_path.endswith(('hide_render', 'scale')) and round(kp.co.x) not in held and not jump else 'CONSTANT'


if __name__ == '__main__':
    build(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print('saved', sys.argv[1])
