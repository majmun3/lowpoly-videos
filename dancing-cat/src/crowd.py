"""Low-poly ravers behind the cat: near-black silhouettes with a coloured back-light edge, so they never compete with him.
They stand stunned (some filming) during the narration, throw their arms up on the riser and jump on every beat after the drop."""
import math, random
import bpy
from mathutils import Vector as V3


def tube(V, F, pts, rad, n=5, squash=1.0):
    """Closed low-poly tube through pts; radii per point."""
    b = len(V)
    for i, (p, r) in enumerate(zip(pts, rad)):
        d = (V3(pts[min(i + 1, len(pts) - 1)]) - V3(pts[max(i - 1, 0)])).normalized(); u = V3((1, 0, 0)); u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        V += [tuple(V3(p) + u * math.cos(2 * math.pi * k / n) * r + w * math.sin(2 * math.pi * k / n) * r * squash) for k in range(n)]
    for i in range(len(pts) - 1):
        F += [(b + i * n + k, b + i * n + (k + 1) % n, b + (i + 1) * n + (k + 1) % n, b + (i + 1) * n + k) for k in range(n)]
    F += [tuple(range(b + n - 1, b - 1, -1)), tuple(range(b + (len(pts) - 1) * n, b + len(pts) * n))]


def material():
    m = bpy.data.materials.new('crowd'); nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    oi, lw, ge, em, out = N('ShaderNodeObjectInfo'), N('ShaderNodeLayerWeight'), N('ShaderNodeNewGeometry'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial')
    def math_(op, a, b):
        x = N('ShaderNodeMath'); x.operation = op
        for s, v in zip(x.inputs, (a, b)):
            if isinstance(v, (int, float)):
                s.default_value = v
            else:
                L(v, s)
        return x.outputs[0]
    lw.inputs[0].default_value = .5; sp = N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'], sp.inputs[0])
    edge = math_('POWER', lw.outputs['Facing'], 5.5); top = math_('MULTIPLY', math_('MAXIMUM', sp.outputs['Z'], 0), .20)
    L(oi.outputs['Color'], em.inputs[0]); L(math_('MULTIPLY', oi.outputs['Alpha'], math_('ADD', math_('ADD', edge, top), .012)), em.inputs[1]); L(em.outputs[0], out.inputs[0]); return m


def add_crowd(beat, frames, section, hit, big, smooth, lerp):
    rnd = random.Random(12); col = bpy.data.collections.new('Crowd'); bpy.context.scene.collection.children.link(col); mat = material()
    scr = bpy.data.materials.new('phone'); nt = scr.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.85, .93, 1, 1); e.inputs[1].default_value = 1.6
    nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    def ob(name, V, F, parent=None, loc=(0, 0, 0), extra=None):
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat)
        if extra:
            me.materials.append(scr); me.polygons[len(F) - 1].material_index = 1
        o = bpy.data.objects.new(name, me); col.objects.link(o); o.parent = parent; o.location = loc; return o
    people = []; i = 0
    for rad, step, off in ((2.12, 11.5, 0), (2.55, 9.5, 5), (2.95, 8.5, 2)):          # three rows, all between the cat and the LED bars
        a = -62 + off
        while a < 64:
            az = math.radians(180 + a + rnd.uniform(-2, 2)); r = rad + rnd.uniform(-.09, .09); h = rnd.uniform(.88, 1.08); w = rnd.uniform(.9, 1.15); V, F = [], []
            for s in (-1, 1):
                tube(V, F, [(s * .085 * w, 0, 0), (s * .08 * w, .01, .40 * h), (s * .06 * w, 0, .80 * h)], [.05, .062, .085 * w])
            tube(V, F, [(0, 0, .74 * h), (0, 0, .92 * h), (0, 0, 1.18 * h), (0, 0, 1.30 * h), (0, 0, 1.36 * h)], [.135 * w, .125 * w, .185 * w, .165 * w, .055], 6, .62)
            hz = 1.49 * h; tube(V, F, [(0, 0, hz - .125), (0, -.01, hz - .07), (0, 0, hz + .02), (0, .01, hz + .085), (0, .01, hz + .115)], [.045, .075, .092, .07, .02], 6, 1.1)
            k = rnd.random()
            if k < .22:
                tube(V, F, [(0, .06, hz + .06), (0, .14, hz + .02), (0, .15, hz - .14)], [.03, .04, .015])                 # ponytail
            elif k < .42:
                tube(V, F, [(0, -.02, hz + .04), (0, -.02, hz + .115)], [.105, .085], 6, 1.25)                             # cap / bucket hat
            body = ob(f'raver{i:02d}', V, F, loc=(math.sin(az) * r, -math.cos(az) * r, 0)); body.rotation_euler = (0, 0, az + math.pi)
            phone = rnd.random() < .24; arms = []
            for s in (-1, 1):
                V, F = [], []; bend = rnd.uniform(.02, .09)
                tube(V, F, [(0, 0, 0), (s * bend, -.03, -.27 * h), (0, -.10, -.52 * h)], [.052, .042, .034])
                tube(V, F, [(0, -.10, -.50 * h), (0, -.12, -.60 * h)], [.042, .03])
                ph = phone and s == 1
                if ph:                                                                  # we see the back of the phone: just its little flash light
                    z = -.62 * h; q = len(V); V += [(-.015, -.15, z - .015), (.015, -.15, z - .015), (.015, -.15, z + .015), (-.015, -.15, z + .015)]; F.append((q, q + 1, q + 2, q + 3))
                arms.append((s, ph, ob(f'arm{i:02d}{"LR"[s > 0]}', V, F, body, (s * .185 * w, 0, 1.25 * h), ph)))
            people.append((body, arms, rnd.uniform(-.05, .07), rnd.uniform(.45, 1.0), rnd.random(), rnd.choice((0, 1, 1, 2)))); a += step + rnd.uniform(-1.5, 1.5); i += 1
    n_ = 32
    for f in range(0, frames + 2):
        b = beat(f) % n_; c, _ = section(b); out = smooth((b - 31.1) / .85); wild = (0 if b < 7.95 else smooth((b - 7.95) / .12)) * (1 - out); rise = smooth((b - 5.6) / 2.2) * (b < 8) if b < 8 else 0
        spot = (1 - rise) if b < 8 else out; c = tuple(lerp(x, y, spot) for x, y in zip(c, (1, .78, .56)))      # neutral under the lone spotlight, then the rave colour
        glow = lerp(.10 + .35 * rise, .40 + .75 * hit(b) + .5 * big(b), wild)
        for body, arms, late, amp, ph, style in people:
            t = (b - late) % 1.0; jump = 4 * t * (1 - t); dip = max(0, 1 - 6 * min(t, 1 - t))      # lands (almost) on the drum, everyone slightly different
            sway = math.sin(2 * math.pi * (b / 8 + ph))
            body.location.z = lerp(.006 * math.sin(math.pi * b + ph * 6) - .01, .17 * amp * jump - .035 * dip, wild); body.keyframe_insert('location', index=2, frame=f)
            body.rotation_euler.x = lerp(.02, .10 * dip - .05 * jump, wild); body.rotation_euler.y = lerp(.03, .07, wild) * sway; body.keyframe_insert('rotation_euler', frame=f)
            for s, phone, arm in arms:
                up = 2.75 + .22 * math.sin(2 * math.pi * (b / 2 + ph)); pump = (.55 * (1 - jump) if style else 1.1 * (1 - t) ** 2)
                raised = style == 1 or (style == 2 and s > 0) or (style == 0 and wild and int(b) % 2 == (s > 0))
                rest = 1.95 + .05 * sway if phone else .10
                wildx = 2.05 + .10 * jump if phone else (up - pump if raised else 1.0 + .5 * jump)
                calm = rest if phone else lerp(rest, 1.4 if raised else .5, rise)
                arm.rotation_euler = (-lerp(calm, wildx, wild), -s * lerp(.10, .22 if raised else .5, wild), 0); arm.keyframe_insert('rotation_euler', frame=f)
                arm.color = (*c, glow); arm.keyframe_insert('color', frame=f)
            body.color = (*c, glow); body.keyframe_insert('color', frame=f)
    return len(people)
