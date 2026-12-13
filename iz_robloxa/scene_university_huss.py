# "Huss University" - roblox-shorts-starter scene (Blender, built entirely from Python).
# Build check:   blender -b -P scene.py
# Test frames:   blender -b -P scene.py -- test <width> <samples> <outdir> <t1,t2,...>   (times in seconds)
# Full render:   blender -b -P scene.py -- <width> <first> <last> <samples> <step> <outdir>
import os, bpy, bmesh, math, random, sys, json
from mathutils import Vector, Matrix
random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
F = lambda s: int(round(s * FPS)) + 1
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
col = sc.collection
prefs = bpy.context.preferences.edit
def interp(t): prefs.keyframe_new_interpolation_type = t
interp('LINEAR')

TIM = json.load(open(os.path.join(HERE, 'voice', 'timing.json')))
END = TIM['total']
HUSS = [p['start'] for p in TIM['parts'] if p['kind'] == 'huss']          # 4 HUSS clips
_hp = os.path.join(HERE, 'voice', 'huss_hits.json')
HITS = json.load(open(_hp)) if os.path.exists(_hp) else [0.03, 0.25, 0.47]   # hit offsets inside the clip

# ---------------- set tagging (hide sets a shot doesn't need) ----------------
SET = ['all']
OBJSET = {}
ANIMVIS = set()   # objects with keyed visibility (show(), zap)
def tag(o):
    OBJSET[o.name] = SET[0]
    return o

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

MATS = {}
def mat(name, color, rough=0.7, emit=None, strength=0.0, metal=0.0):
    if isinstance(color, str): color = lin(color)
    if isinstance(emit, str): emit = lin(emit)
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    MATS[name] = m; return m

def obj_from_bm(name, bm, m, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if m: me.materials.append(m)
    o.location = loc; o.rotation_mode = 'XYZ'
    if parent: o.parent = parent
    return tag(o)

def box(name, size, loc, m, bevel=0.06, parent=None, off=(0, 0, 0), seg=2, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0] + off[0], v.co.y * size[1] + off[1], v.co.z * size[2] + off[2]))
    o = obj_from_bm(name, bm, m, parent, loc); o.rotation_euler = rot
    if bevel > 0:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = seg
        for p in o.data.polygons: p.use_smooth = True
    return o

def sphere(name, r, loc, m, parent=None, scale=(1, 1, 1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = obj_from_bm(name, bm, m, parent, loc); o.scale = scale
    for p in o.data.polygons: p.use_smooth = True
    return o

def cyl(name, r, h, loc, m, parent=None, rot=(0, 0, 0), r2=None, segs=24):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = obj_from_bm(name, bm, m, parent, loc); o.rotation_euler = rot
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o

def poly(name, pts, loc, m, parent=None, rot=(math.pi / 2, 0, 0), depth=0.08):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)])
    o = obj_from_bm(name, bm, m, parent, loc); o.rotation_euler = rot
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    if len(loc) == 2: loc = (loc[0], loc[1], 0)
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.location = loc; e.rotation_mode = 'XYZ'
    if parent: e.parent = parent
    return tag(e)

FONT = None
for fp in ('C:/Windows/Fonts/ariblk.ttf', 'C:/Windows/Fonts/arialbd.ttf'):
    if os.path.exists(fp): FONT = bpy.data.fonts.load(fp); break
def text(name, body, loc, size, m, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.04):
    fc = bpy.data.curves.new(name, 'FONT'); fc.body = body; fc.align_x = 'CENTER'; fc.align_y = 'CENTER'; fc.size = size; fc.extrude = extrude
    if FONT: fc.font = FONT
    o = bpy.data.objects.new(name, fc); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    fc.materials.append(m)
    return tag(o)

def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)

def show(o, t_on, t_off=None):
    """visible only between t_on and t_off (seconds), children too"""
    for x in [o] + list(o.children_recursive):
        if x.type == 'CAMERA': continue
        ANIMVIS.add(x.name)
        x.hide_render = True; x.keyframe_insert('hide_render', frame=1)
        x.hide_render = False; x.keyframe_insert('hide_render', frame=max(2, F(t_on)))
        if t_off is not None:
            x.hide_render = True; x.keyframe_insert('hide_render', frame=F(t_off))

# ---------------- characters ----------------
K = mat('black', (0.01, 0.01, 0.01), 0.3)
WHITE = mat('white', '#f4f4f4', 0.6)
def face(h, name, mouth='smile', brows=None, glasses=False):
    for s in (-1, 1):
        sphere(name + '_eye', 0.1, (s * 0.27, -0.645, 0.8), K, h, scale=(0.9, 0.25, 1.5), seg=12)
    if mouth in ('smile', 'frown', 'smirk', 'grin'):
        cu = bpy.data.curves.new(name + '_m', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.035
        sp = cu.splines.new('POLY'); N = 12; sp.points.add(N - 1)
        a0, a1, r, cz, cx = {'smile': (205, 335, 0.34, 0.68, 0), 'grin': (200, 340, 0.36, 0.7, 0),
                             'frown': (30, 150, 0.26, 0.3, 0), 'smirk': (240, 340, 0.3, 0.6, 0.1)}[mouth]
        for i in range(N):
            a = math.radians(a0 + i * ((a1 - a0) / (N - 1)))
            sp.points[i].co = (cx + r * math.cos(a), 0, r * math.sin(a), 1)
        mo = bpy.data.objects.new(name + '_mouth', cu); col.objects.link(mo); mo.parent = h; mo.location = (0, -0.655, cz)
        if mouth == 'smirk': mo.rotation_euler = (0, -0.18, 0)
        cu.materials.append(K); tag(mo)
    elif mouth == 'o':
        sphere(name + '_mouth', 0.13, (0, -0.645, 0.4), K, h, scale=(1, 0.25, 1.3), seg=12)
    if brows:
        for s in (-1, 1):
            r_ = {'angry': s * 0.35, 'up': -s * 0.2, 'sure': (0.25 if s > 0 else 0)}[brows]
            z = {'angry': 1.03, 'up': 1.13, 'sure': (1.1 if s > 0 else 1.05)}[brows]
            box(name + '_brow', (0.34, 0.06, 0.08), (s * 0.27, -0.66, z), K, 0.02, h, rot=(0, r_, 0))
    if glasses:
        for s in (-1, 1):
            for (sx, sz, x, z) in ((0.46, 0.05, 0, 0.21), (0.46, 0.05, 0, -0.21), (0.05, 0.46, -0.21, 0), (0.05, 0.46, 0.21, 0)):
                box(name + '_gl', (sx, 0.05, sz), (s * 0.27 + x, -0.68, 0.8 + z), K, 0.0, h)
        box(name + '_glb', (0.12, 0.05, 0.05), (0, -0.68, 0.85), K, 0.0, h)

def character(name, skin, shirt, pants, hair=None, hairstyle='cap', mouth='smile', brows=None, glasses=False, shoes='#2b2b2b'):
    S = mat('skin_%s' % name, skin, 0.6); T = mat('shirt_%s' % name, shirt, 0.75); P = mat('pants_%s' % name, pants, 0.75)
    SH = mat('shoe_%s' % name, shoes, 0.6)
    root = empty(name)
    c = {'root': root, 'name': name}
    c['torso'] = box(name + '_torso', (2, 1, 2), (0, 0, 3), T, 0.07, root)
    for s, n in ((-1, 'legL'), (1, 'legR')):
        l = box(name + '_' + n, (0.96, 0.96, 2), (s * 0.5, 0, 2), P, 0.07, root, off=(0, 0, -1))
        box(name + '_' + n + 's', (0.98, 1.02, 0.4), (0, -0.02, -1.8), SH, 0.06, l)
        c[n] = l
    for s, n in ((-1, 'armL'), (1, 'armR')):
        a = box(name + '_' + n, (0.96, 0.96, 2), (s * 1.5, 0, 3.9), T, 0.07, root, off=(0, 0, -0.9))
        box(name + '_' + n + 'h', (0.97, 0.97, 0.6), (0, 0, -1.6), S, 0.07, a)
        c[n] = a
    h = box(name + '_head', (1.3, 1.3, 1.25), (0, 0, 4.02), S, 0.22, root, off=(0, 0, 0.66), seg=4)
    c['head'] = h
    face(h, name, mouth, brows, glasses)
    if hair:
        H = mat('hair_%s' % name, hair, 0.85)
        if hairstyle in ('cap', 'spiky', 'pony', 'bun', 'side'):
            box(name + '_hair', (1.42, 1.42, 0.5), (0, 0.03, 1.15), H, 0.12, h)
            box(name + '_hairb', (1.42, 0.5, 1.0), (0, 0.5, 0.7), H, 0.12, h)
        if hairstyle == 'spiky':
            for i in range(9):
                x = (i % 3 - 1) * 0.42; y = (i // 3 - 1) * 0.42
                cyl(name + '_spk', 0.26, 0.7, (x, y, 1.55), H, h, rot=(random.uniform(-.5, .5), random.uniform(-.5, .5), 0), r2=0.0, segs=8)
        if hairstyle == 'pony': box(name + '_pony', (0.5, 0.5, 1.3), (0, 0.95, 0.6), H, 0.15, h)
        if hairstyle == 'bun': sphere(name + '_bun', 0.42, (0, 0.55, 1.35), H, h, seg=12)
        if hairstyle == 'side': box(name + '_fringe', (0.9, 0.3, 0.35), (-0.25, -0.6, 1.25), H, 0.1, h, rot=(0, 0.25, 0))
    return c

def mortarboard(c, color='#1c2340'):
    h = c['head']; M = mat('gradcap_' + color, color, 0.6)
    box(c['name'] + '_capb', (1.3, 1.3, 0.35), (0, 0, 1.38), M, 0.05, h)
    box(c['name'] + '_capt', (1.9, 1.9, 0.1), (0, 0, 1.6), M, 0.02, h, rot=(0, 0, math.radians(8)))
    box(c['name'] + '_tas', (0.07, 0.07, 0.7), (0.75, -0.75, 1.3), mat('tassel', '#ffcc2a', 0.5), 0.0, h)

def free_cap(loc, color='#1c2340'):
    e = empty('flycap', loc); M = mat('gradcap_' + color, color, 0.6)
    box('fcb', (1.3, 1.3, 0.35), (0, 0, 0), M, 0.05, e); box('fct', (1.9, 1.9, 0.1), (0, 0, 0.22), M, 0.02, e)
    box('fctas', (0.07, 0.07, 0.7), (0.75, -0.75, -0.1), mat('tassel', '#ffcc2a', 0.5), 0.0, e)
    return e

def backpack(c, color):
    box(c['name'] + '_bp', (1.6, 0.7, 1.7), (0, 0.85, 3.1), mat('bp_' + color, color, 0.7), 0.12, c['root'])

def diploma(parent, loc=(0, -0.2, -1.95), rot=(0, math.pi / 2, 0)):
    d = cyl('diploma', 0.22, 1.5, loc, mat('paper', '#f3ecd8', 0.8), parent, rot=rot, segs=12)
    cyl('ribbon', 0.24, 0.18, (0, 0, 0), mat('ribbon', '#c8202a', 0.5), d, segs=12)
    return d

def pose(c, f, **kw):
    for part, r in kw.items(): key(c[part], f, rot=r)

def walk(c, t0, t1, p0, p1, rz, period=0.62, amp=0.55):
    interp('LINEAR'); key(c['root'], F(t0), loc=p0, rot=(0, 0, rz)); key(c['root'], F(t1), loc=p1, rot=(0, 0, rz))
    interp('BEZIER'); t = t0; i = 0
    while t <= t1 + 1e-6:
        s = 1 if i % 2 == 0 else -1
        f = F(t)
        key(c['legL'], f, rot=(s * amp, 0, 0)); key(c['legR'], f, rot=(-s * amp, 0, 0))
        if 'nowalkarms' not in c:
            key(c['armL'], f, rot=(-s * amp * 0.8, 0, 0)); key(c['armR'], f, rot=(s * amp * 0.8, 0, 0))
        t += period / 2; i += 1
    f = F(t1) + 3
    for p in ('legL', 'legR'): key(c[p], f, rot=(0, 0, 0))
    if 'nowalkarms' not in c:
        for p in ('armL', 'armR'): key(c[p], f, rot=(0, 0, 0))
    interp('LINEAR')

def place(c, t, loc, rz=0.0):
    interp('CONSTANT'); key(c['root'], F(t), loc=loc, rot=(0, 0, rz)); interp('LINEAR')

def sit(c, seat=1.2):
    for p in ('legL', 'legR'): c[p].rotation_euler = (-math.pi / 2, 0, 0)
    c['root'].location.z = seat - 2.0

# ---------------- the hero: yellow hoodie, HUSS VALLEY, yellow beanie, ball ----------------
YEL, BLU = '#ffc61a', '#1f5fd1'
BALLM = mat('ball', '#e8721c', 0.55)
def hero(name):
    c = character(name, '#e9c29a', YEL, '#2f63b8', None, None, 'smirk', 'sure', shoes='#f4f4f4')
    h = c['head']; Y = mat('yellow', YEL, 0.75); B = mat('blue', BLU, 0.6)
    box(name + '_beanie', (1.44, 1.44, 0.62), (0, 0.0, 1.18), Y, 0.18, h, seg=3)
    box(name + '_cuff', (1.48, 1.48, 0.26), (0, 0, 0.95), Y, 0.1, h)
    cyl(name + '_badge', 0.26, 0.06, (0, -0.74, 1.12), B, h, rot=(math.pi / 2, 0, 0))
    poly(name + '_bolt', [(-0.05, 0.18), (0.1, 0.18), (0.02, 0.03), (0.11, 0.03), (-0.08, -0.2), (-0.01, -0.03), (-0.1, -0.03)], (0, -0.78, 1.12), Y, h, depth=0.03)
    box(name + '_hood', (1.7, 0.5, 0.7), (0, 0.55, 4.0), Y, 0.2, c['root'])
    t = c['torso']
    text(name + '_t1', 'HUSS', (0, -0.53, 0.32), 0.55, B, t, extrude=0.02)
    text(name + '_t2', 'VALLEY', (0, -0.53, -0.18), 0.36, B, t, extrude=0.02)
    for s in (-1, 1): box(name + '_str', (0.06, 0.04, 0.55), (s * 0.25, -0.53, 0.55), WHITE, 0.0, t)
    c['ball'] = sphere(name + '_ball', 0.62, (1.6, -0.9, 1.0), BALLM, c['root'], seg=20)
    for a in (0, math.pi / 2):
        box(name + '_bl', (1.26, 0.03, 0.03), (0, 0, 0), K, 0, c['ball'], rot=(0, 0, a))
    box(name + '_bl3', (0.03, 1.26, 0.03), (0, 0, 0), K, 0, c['ball'], rot=(math.pi / 2, 0, 0))
    zap = poly(name + '_zap', [(-0.3, 1.2), (0.5, 1.2), (0.1, 0.2), (0.6, 0.2), (-0.4, -1.2), (-0.05, -0.1), (-0.55, -0.1)],
               (2.6, -1.4, 2.6), mat('zap', '#ffe14a', 0.3, '#ffd21a', 6.0), c['root'], depth=0.1)
    c['zap'] = zap; zap.hide_render = True; zap.keyframe_insert('hide_render', frame=1); ANIMVIS.add(zap.name)
    return c

def dribble_times(t0, t1, period=0.42):
    """bounce contact times between t0..t1; HUSS hits snap to the HUSS sound"""
    out = []; t = t0
    while t < t1:
        hit = [h for h in HUSS if h - 0.3 <= t <= h + 0.8]
        if hit:
            h = hit[0]; out += [h + x for x in HITS if t0 <= h + x <= t1]; t = h + HITS[-1] + period
        else:
            out.append(t); t += period
    return sorted(set(round(x, 3) for x in out))

def dribble(c, t0, t1, period=0.42, walking=False):
    """ball bounces at the hero's right hand; keyed every 2 frames"""
    ct = dribble_times(t0, t1, period); b = c['ball']; interp('LINEAR')
    if len(ct) < 2: return
    f = F(ct[0])
    while f <= F(ct[-1]):
        t = (f - 1) / FPS
        i = max(k for k in range(len(ct)) if ct[k] <= t + 1e-6) if t >= ct[0] else 0
        a, bb = ct[i], ct[min(i + 1, len(ct) - 1)]
        ph = 0 if bb <= a else (t - a) / (bb - a)
        y = 0.62 + math.sin(math.pi * ph) * 1.35
        key(b, f, loc=(1.6, -0.9, y))
        if not walking: key(c['armR'], f, rot=(-0.35 - 0.3 * (y - 0.62) / 1.35, 0.15, 0))
        f += 2

def huss_fx(c, h0):
    """zap bolt + punch for each hit of a HUSS clip"""
    z = c['zap']
    for i, x in enumerate(HITS):
        z.hide_render = False; z.keyframe_insert('hide_render', frame=F(h0 + x))
        z.hide_render = True; z.keyframe_insert('hide_render', frame=F(h0 + x) + 4)
    interp('CONSTANT')
    for i, x in enumerate(HITS):
        key(z, F(h0 + x), rot=(math.pi / 2, (-1) ** i * 0.3, (-1) ** i * 0.2), scale=(1 + 0.15 * i,) * 3)
    interp('LINEAR')

# ---------------- world: bright day sky, night for the 5 AM court ----------------
w = bpy.data.worlds.new('W'); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); gr = nt.nodes.new('ShaderNodeValToRGB')
gr.color_ramp.elements[0].position = 0.0; gr.color_ramp.elements[0].color = (*lin('#bfe3ff'), 1)
gr.color_ramp.elements[1].position = 0.55; gr.color_ramp.elements[1].color = (*lin('#4f9cf0'), 1)
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], gr.inputs[0])
nt.links.new(gr.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
NIGHT0, NIGHT1 = 20.0, TIM['words'][[w_['w'] for w_ in TIM['words']].index('Then')]['start'] - 0.05
interp('CONSTANT')
for f, v in ((1, 1.0), (F(NIGHT0) - 1, 1.0), (F(NIGHT0), 0.06), (F(NIGHT1) - 1, 0.06), (F(NIGHT1), 1.0)):
    bg.inputs[1].default_value = v; bg.inputs[1].keyframe_insert('default_value', frame=f)
interp('LINEAR')

def light(name, kind, loc, energy, color=(1, 1, 1), rot=(0, 0, 0), size=1, parent=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    if kind == 'POINT': l.shadow_soft_size = 0.5
    if kind == 'SUN': l.angle = 0.06
    o = bpy.data.objects.new(name, l); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return tag(o)

sun = light('sun', 'SUN', (0, 0, 60), 4.2, lin('#fff1d6'), rot=(math.radians(52), math.radians(8), math.radians(-35)))
interp('CONSTANT')
for f, e, cl in ((1, 4.2, '#fff1d6'), (F(NIGHT0) - 1, 4.2, '#fff1d6'), (F(NIGHT0), 0.5, '#8fa6ff'), (F(NIGHT1) - 1, 0.5, '#8fa6ff'), (F(NIGHT1), 4.2, '#fff1d6')):
    sun.data.energy = e; sun.data.keyframe_insert('energy', frame=f)
    sun.data.color = lin(cl); sun.data.keyframe_insert('color', frame=f)
interp('LINEAR')

GRASS = mat('grass', '#5cbf4a', 0.9); PATH = mat('path', '#d9d2c3', 0.85); ROAD = mat('road', '#3a3d44', 0.8)
box('ground', (4200, 900, 1), (900, 0, -0.5), GRASS, 0)

def tree(loc, s=1.0):
    e = empty('tree', loc)
    cyl('trunk', 0.45 * s, 3.2 * s, (0, 0, 1.6 * s), mat('trunk', '#7a4b2a', 0.9), e, segs=8)
    G = mat('leaf', '#3f9e3a', 0.85)
    box('leaf1', (3.4 * s, 3.4 * s, 2.6 * s), (0, 0, 4.2 * s), G, 0.3, e)
    box('leaf2', (2.4 * s, 2.4 * s, 1.8 * s), (0, 0, 6.0 * s), G, 0.3, e)
    return e

def house(loc, w_=10, d_=9, h_=7, wall='#f2e6c9', roof='#c84b3c', rz=0.0):
    e = empty('house', loc); e.rotation_euler = (0, 0, rz)
    wm = mat('wall' + wall, wall, 0.85); rm = mat('roof' + roof, roof, 0.75)
    box('hw', (w_, d_, h_), (0, 0, h_ / 2), wm, 0.08, e)
    bm = bmesh.new(); rh = 3.5; ov = 0.6
    vs = [(-w_ / 2 - ov, -d_ / 2 - ov, 0), (w_ / 2 + ov, -d_ / 2 - ov, 0), (w_ / 2 + ov, d_ / 2 + ov, 0), (-w_ / 2 - ov, d_ / 2 + ov, 0), (-w_ / 2 - ov, 0, rh), (w_ / 2 + ov, 0, rh)]
    bv = [bm.verts.new(v) for v in vs]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)): bm.faces.new([bv[k] for k in f])
    obj_from_bm('roof', bm, rm, e, (0, 0, h_))
    box('door', (1.6, 0.2, 3.0), (0, -d_ / 2, 1.5), mat('door', '#6b3e22', 0.6), 0.04, e)
    WM = mat('winglass', '#9fd3ff', 0.2, '#bfe6ff', 0.4); WF = WHITE
    for x in (-w_ / 3, w_ / 3):
        box('winf', (1.9, 0.2, 1.9), (x, -d_ / 2, 3.4), WF, 0.03, e); box('wing', (1.6, 0.24, 1.6), (x, -d_ / 2, 3.4), WM, 0.0, e)
    return e

def lamp_post(loc, night_light=True):
    e = empty('lamp', loc); P = mat('pole', '#2a2d33', 0.4, metal=0.6)
    cyl('lpole', 0.14, 7, (0, 0, 3.5), P, e, segs=10)
    sphere('lbulb', 0.42, (0, 0, 7.2), mat('bulb', '#fff2c8', 0.3, '#ffd690', 3.0), e, seg=12)
    if night_light: light('lampL', 'POINT', (0, 0, 6.6), 900, lin('#ffcf8a'), parent=e)
    return e

# ====================== SET: CAMPUS (x=0) ======================
SET[0] = 'campus'
CREAM, COLW = mat('uniwall', '#efe4cc', 0.85), mat('column', '#fbf8f0', 0.7)
box('uni', (42, 16, 18), (0, 38, 9), CREAM, 0.15)
box('uniwing', (60, 12, 11), (0, 42, 5.5), CREAM, 0.1)
for i in range(8):
    x = -15.75 + i * 4.5
    cyl('col', 0.75, 13.5, (x, 29, 7.25), COLW, segs=16)
box('entab', (36, 3, 2.6), (0, 29, 15.3), COLW, 0.08)
bm = bmesh.new(); vs = [(-19, -1.6, 0), (19, -1.6, 0), (0, -1.6, 5.5), (-19, 1.6, 0), (19, 1.6, 0), (0, 1.6, 5.5)]; bv = [bm.verts.new(v) for v in vs]
for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)): bm.faces.new([bv[k] for k in f])
obj_from_bm('pedi', bm, COLW, None, (0, 29, 16.6))
sphere('dome', 8, (0, 40, 18), mat('dome', '#5b8fd9', 0.5), scale=(1, 1, 0.8), seg=32)
for i in range(4): box('step', (30 - i * 1.5, 1.4, 0.4), (0, 27.6 - (3 - i) * 1.4 + 1.4, 0.2 + i * 0.4), COLW, 0.03)
box('unidoor', (5, 0.4, 7.5), (0, 30.2, 3.75), mat('unidoorm', '#5a3a22', 0.6), 0.05)
NAVY = mat('navytext', '#1f3fa8', 0.5)
signU = text('signU', 'HUSS UNIVERSITY', (0, 27.4, 15.3), 2.1, NAVY)
signC = text('signC', 'HUSS COURT', (0, 27.35, 15.3), 2.5, mat('yeltext', YEL, 0.5, YEL, 0.6))
for x in range(-28, 29, 4):
    if abs(x) > 18:
        for z in (3.5, 7.5): box('uwin', (2, 0.3, 2.4), (x, 35.9, z), mat('winglass', '#9fd3ff', 0.2, '#bfe6ff', 0.4), 0.03)
box('campuspath', (8, 60, 0.1), (0, 0, 0.05), PATH, 0)
for y in range(-28, 26, 9):
    for x in (-13, 13): tree((x + random.uniform(-1, 1), y), random.uniform(0.9, 1.15))
for x in (-30, -40, 30, 40):
    for y in (-10, 10, 25): tree((x + random.uniform(-2, 2), y + random.uniform(-2, 2)), 1.2)
for y in (-20, 0, 18): lamp_post((-5.5, y), False); lamp_post((5.5, y + 6), False)
# court that replaces the campus lawn at the end
court = empty('court', (0, 9, 0))
CB = mat('courtblue', BLU, 0.6)
box('cs', (26, 36, 0.14), (0, 0, 0.07), CB, 0, court)
cyl('cc', 3.2, 0.16, (0, 0, 0.08), mat('courtyel', YEL, 0.6), court, segs=40); cyl('cc2', 2.8, 0.18, (0, 0, 0.08), CB, court, segs=40)
for (sx, sy, x, y) in ((26, 0.25, 0, 18), (26, 0.25, 0, -18), (0.25, 36, 13, 0), (0.25, 36, -13, 0), (26, 0.25, 0, 0)):
    box('cline', (sx, sy, 0.17), (x, y, 0.08), WHITE, 0, court)
def hoop(parent, y, face):
    P = mat('pole', '#2a2d33', 0.4, metal=0.6)
    cyl('hpole', 0.2, 9, (0, y, 4.5), P, parent, segs=10)
    box('hboard', (4.2, 0.2, 2.6), (0, y - face * 1.2, 9.2), WHITE, 0.05, parent)
    box('hsq', (1.4, 0.22, 1.0), (0, y - face * 1.22, 8.8), mat('orange', '#e8721c', 0.5), 0.0, parent)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        box('rim', (0.4, 0.08, 0.08), (0.75 * math.cos(a), y - face * 2.1 + 0.75 * math.sin(a), 8.3), mat('orange', '#e8721c', 0.5), 0, parent, rot=(0, 0, a + math.pi / 2))
hoop(court, -19, -1); hoop(court, 17.5, 1)
REVEAL = 38.6
show(court, REVEAL); show(signC, REVEAL); show(signU, 0, REVEAL)

H = hero('heroC')
HC = H['root']
place(H, 0, (6, 0, 0))
place(H, 12.0, (6, 13, 0))
walk(H, 13.56, 15.62, (6, 13, 0), (6, 3, 0), 0.0, period=0.56, amp=0.45)
place(H, 15.65, (6, 3, 0))
dribble(H, 0.05, 3.55)
dribble(H, 13.56, 15.62, walking=True)
dribble(H, 15.66, 16.5)
dribble(H, 38.7, END)
interp('CONSTANT'); key(H['ball'], F(16.55), loc=(1.3, -0.95, 1.7)); key(H['ball'], F(38.65), loc=(1.3, -0.95, 1.7)); interp('LINEAR')
for t in (16.55, 38.6): pose(H, F(t), armR=(-0.25, 0.1, 0))
for h0 in HUSS:
    if h0 < 17 or h0 > 39: huss_fx(H, h0)
# cheering on the new court: arms up at the end
interp('BEZIER')
for t in (41.4, 41.8, 42.2): pose(H, F(t), armL=(-0.3 if t != 41.8 else -2.7, -0.2, 0))
interp('LINEAR')

# the crowd walking into the university
CROWD = []
SKINS = ['#f1c9a5', '#e0ac7e', '#c68a5e', '#8d5a3c', '#f6d6bc', '#b9774f']
SHIRTS = ['#e64a4a', '#4a8fe6', '#53c26b', '#a35be0', '#f08a2c', '#e05ba6', '#2fb8b0', '#6b6bd6']
HAIRS = ['#2a1a10', '#5a3418', '#d9b25a', '#1a1a1a', '#8a3a1a']
for i in range(18):
    c = character('st%d' % i, random.choice(SKINS), random.choice(SHIRTS), random.choice(['#2f4a7a', '#3a3a3a', '#6b4a2a', '#24324f']),
                  random.choice(HAIRS), random.choice(['cap', 'spiky', 'pony', 'bun', 'side']), random.choice(['smile', 'frown', 'smile']))
    backpack(c, random.choice(['#c03a3a', '#2a5fb0', '#3a9a4a', '#d6a12a', '#7a3aa8']))
    CROWD.append(c)
    x = random.choice([-2.2, 0, 2.2]) + random.uniform(-0.4, 0.4)
    y0 = -44 + i * 4.0 + random.uniform(-1, 1)
    sp = random.uniform(1.6, 2.0)
    y1 = y0 + sp * 16.0
    tend = 16.0
    if y1 > 28.5:
        tend = (28.5 - y0) / sp; y1 = 28.5
    walk(c, 0, tend, (x, y0, 0), (x, y1, 0), math.pi, period=0.6)
    show(c['root'], 0, tend if y1 >= 28.5 else 16.4)
# cheering crowd on the sidelines at the end
CHEER = []
for i in range(14):
    c = character('fan%d' % i, random.choice(SKINS), random.choice(SHIRTS), random.choice(['#2f4a7a', '#3a3a3a', '#24324f']),
                  random.choice(HAIRS), random.choice(['cap', 'spiky', 'pony', 'bun', 'side']), 'grin', 'up')
    s = -1 if i % 2 else 1
    x = s * random.uniform(15.5, 19); y = -6 + (i // 2) * 4.2 + random.uniform(-0.6, 0.6)
    c['root'].location = (x, y, 0); c['root'].rotation_euler = (0, 0, s * math.pi / 2 + random.uniform(-0.3, 0.3))
    interp('BEZIER')
    t = REVEAL; k = random.random() * 0.3
    while t < END:
        up = int((t - REVEAL) / 0.3) % 2 == 0
        f = F(t + k)
        key(c['root'], f, loc=(x, y, 0.6 if up else 0))
        pose(c, f, armL=(-2.8 if up else -2.2, -0.3, 0), armR=(-2.8 if up else -2.2, 0.3, 0))
        t += 0.3
    interp('LINEAR')
    show(c['root'], REVEAL)
# the nerd: "Bro, without a degree, you'll be broke."
N = character('nerd', '#f1c9a5', '#7fb3e6', '#3a3a3a', '#5a3418', 'side', 'o', 'up', glasses=True)
backpack(N, '#c03a3a')
N['root'].location = (6.2, -1.4, 0); N['root'].rotation_euler = (0, 0, math.pi)
interp('BEZIER')
for t, r in ((16.5, -0.2), (17.0, -1.3), (17.5, -0.6), (18.0, -1.4), (18.6, -0.3)):
    pose(N, F(t), armR=(r, 0.3, 0))
interp('LINEAR')
show(N['root'], 16.2, 18.95)

# ====================== SET: STREET (x=300..380) ======================
SET[0] = 'street'
box('swalk', (120, 6, 0.2), (340, -6, 0.1), PATH, 0)
box('sroad', (120, 10, 0.1), (340, -14, 0.05), ROAD, 0)
for x, wl, rf in ((300, '#f2e6c9', '#c84b3c'), (340, '#cfe3f2', '#3e5a8a'), (380, '#f5d0d6', '#7a4a8a'), (320, '#e8f0d0', '#a8552a'), (360, '#f3dcb5', '#555a66')):
    house((x, 14 if x % 40 == 20 else 12), 11, 9, 7, wl, rf)
for x in range(285, 400, 9): tree((x, 26), 1.0)
for x in range(288, 395, 24): lamp_post((x, -8.5), False)
# mailman
MM = character('mailman', '#c68a5e', '#3d6fc4', '#24324f', '#1a1a1a', 'cap', 'grin', 'up')
MMH = MM['head']; MB = mat('mailcap', '#24427e', 0.7)
mortarboard(MM)
box('mailbag', (0.5, 1.3, 1.5), (-1.3, 0, 2.6), mat('bag', '#8a5a2a', 0.8), 0.1, MM['root'])
MM['root'].location = (300, 0, 0)
d1 = diploma(MM['armR'])
pose(MM, 1, armR=(-2.7, 0.1, 0)); pose(MM, 1, armL=(0.1, -0.1, 0))
interp('BEZIER'); pose(MM, F(4.2), armR=(-2.9, 0.2, 0)); pose(MM, F(4.9), armR=(-2.6, 0.0, 0)); interp('LINEAR')
mbox = empty('mailbox', (296.2, 1.5, 0))
cyl('mbpost', 0.15, 3, (0, 0, 1.5), mat('pole', '#2a2d33', 0.4, metal=0.6), mbox, segs=8)
box('mbbox', (1.0, 1.8, 1.0), (0, 0, 3.3), mat('mbblue', '#2a5fb0', 0.5), 0.2, mbox)
for i in range(5): box('letter', (0.9, 0.05, 0.6), (300 + random.uniform(-3, 3), -3 + random.uniform(-1, 1), 0.25), WHITE, 0.0, None, rot=(math.pi / 2, 0, random.uniform(0, 3)))
# grandma on the porch
box('porch', (8, 5, 0.6), (340, 5.5, 0.3), mat('porchw', '#9a6a3a', 0.7), 0.05)
GM = character('grandma', '#f6d6bc', '#c9a6d9', '#8a6a9a', '#d8d8d8', 'bun', 'smile', None, glasses=True)
mortarboard(GM)
sit(GM, 1.8)
GM['root'].location = (340, 5.6, -0.2)
chair = empty('rchair', (340, 5.9, 0.6))
CW = mat('chairw', '#7a4b2a', 0.7)
box('rseat', (2.4, 2.2, 0.25), (0, -0.3, 1.0), CW, 0.05, chair); box('rback', (2.4, 0.25, 3.2), (0, 0.8, 2.5), CW, 0.05, chair)
for s in (-1, 1): box('rrock', (0.15, 3.2, 0.2), (s * 1.1, -0.2, 0.15), CW, 0.05, chair, rot=(0.0, 0, 0))
for s in (-1, 1): box('rleg', (0.2, 0.2, 0.9), (s * 1.1, -0.2, 0.6), CW, 0.03, chair)
yarn = sphere('yarn', 0.55, (338.0, 3.2, 1.25), mat('yarn', '#e8507a', 0.95), seg=14)
knit = box('knit', (1.6, 0.15, 1.0), (340, 3.75, 3.6), mat('knitm', '#e8507a', 0.95), 0.2)
for s in (-1, 1): cyl('needle', 0.05, 1.8, (340 + s * 0.35, 3.6, 4.0), mat('needle', '#d8d8d8', 0.3, metal=0.8), None, rot=(0.4, s * 0.5, 0), segs=6)
interp('BEZIER')
t = 5.5
while t < 7.7:
    for part, s in (('armL', 1), ('armR', -1)):
        key(GM[part], F(t), rot=(-1.15 + 0.12 * s, -s * 0.35, 0)); key(GM[part], F(t + 0.2), rot=(-1.15 - 0.12 * s, -s * 0.35, 0))
    key(GM['root'], F(t), rot=(0.04, 0, 0)); key(GM['root'], F(t + 0.4), rot=(-0.04, 0, 0))
    t += 0.4
interp('LINEAR')
# dogs with grad caps
def dog(name, loc, rz, color):
    e = empty(name, loc); e.rotation_euler = (0, 0, rz); M = mat('dog' + color, color, 0.8); D = mat('dogdark', '#4a2e1c', 0.8)
    box('dbody', (1.5, 2.8, 1.4), (0, 0.3, 1.7), M, 0.2, e)
    hd = box('dhead', (1.3, 1.3, 1.2), (0, -1.6, 2.7), M, 0.25, e)
    box('dsnout', (0.7, 0.6, 0.5), (0, -0.85, -0.2), M, 0.12, hd); box('dnose', (0.3, 0.12, 0.2), (0, -1.15, -0.05), K, 0.04, hd)
    for s in (-1, 1):
        sphere('deye', 0.1, (s * 0.3, -0.64, 0.2), K, hd, scale=(0.9, 0.3, 1.3), seg=10)
        box('dear', (0.35, 0.3, 0.8), (s * 0.7, 0.1, 0.1), D, 0.1, hd, rot=(0, s * 0.3, 0))
    box('dtongue', (0.25, 0.1, 0.3), (0.05, -1.12, -0.45), mat('tongue', '#e85a6a', 0.6), 0.05, hd)
    for sx in (-0.5, 0.5):
        for sy in (-0.7, 1.2): box('dleg', (0.45, 0.45, 1.1), (sx, sy, 0.55), M, 0.08, e)
    tail = box('dtail', (0.25, 0.25, 1.0), (0, 1.8, 2.3), M, 0.08, e, off=(0, 0, 0.45), rot=(-0.6, 0, 0))
    capd = {'name': name, 'head': hd}
    b2 = box(name + '_capb', (1.1, 1.1, 0.3), (0, 0, 0.72), mat('gradcap_#1c2340', '#1c2340', 0.6), 0.05, hd)
    box(name + '_capt', (1.6, 1.6, 0.1), (0, 0, 0.92), mat('gradcap_#1c2340', '#1c2340', 0.6), 0.02, hd, rot=(0, 0, 0.15))
    box(name + '_tas', (0.07, 0.07, 0.6), (0.65, -0.65, 0.65), mat('tassel', '#ffcc2a', 0.5), 0.0, hd)
    interp('BEZIER'); t = 7.0
    while t < 9.6:
        key(tail, F(t), rot=(-0.6, 0.5, 0)); key(tail, F(t + 0.12), rot=(-0.6, -0.5, 0)); t += 0.24
    interp('LINEAR')
    return e
box('fence', (24, 0.3, 1.6), (380, 7.5, 0.8), WHITE, 0.03)
for x in range(369, 392, 2): box('fpost', (0.3, 0.35, 2.0), (x, 7.5, 1.0), WHITE, 0.03)
dog('dog1', (377.5, 1.5, 0), 0.25, '#c8945a'); dog('dog2', (382.5, 2.0, 0), -0.3, '#f2f0ea')

# ====================== SET: CLASSROOM (x=600) ======================
SET[0] = 'class'
box('cfloor', (30, 26, 0.3), (600, 0, 0.15), mat('cfloorm', '#b98a5a', 0.6), 0)
WALLC = mat('cwall', '#f3ead7', 0.9)
box('cwallb', (30, 0.5, 12), (600, 13, 6), WALLC, 0); box('cwalll', (0.5, 26, 12), (585, 0, 6), WALLC, 0); box('cwallr', (0.5, 26, 12), (615, 0, 6), WALLC, 0)
box('cboard', (14, 0.3, 5), (600, 12.7, 6.5), mat('board', '#2f5a3a', 0.8), 0.05)
box('cbframe', (14.6, 0.25, 5.6), (600, 12.75, 6.5), mat('chairw', '#7a4b2a', 0.7), 0.05)
text('chalk', 'HUSS 101', (600, 12.5, 7.4), 1.4, mat('chalkm', '#f4f4f4', 0.9, '#ffffff', 0.3), extrude=0.01)
text('chalk2', 'how to pay debt', (600, 12.5, 5.6), 0.8, mat('chalkm', '#f4f4f4', 0.9, '#ffffff', 0.3), extrude=0.01)
for x in (588, 612):
    for y in (-6, 3): box('cwin', (0.3, 4, 3.6), (x + (-3.2 if x > 600 else 3.2) * 0 + (2.9 if x < 600 else -2.9) * 0 + (0.0), y, 6), mat('winglass', '#9fd3ff', 0.2, '#bfe6ff', 0.4), 0.0)
light('cfill', 'AREA', (600, 0, 14), 9000, lin('#fff3e0'), size=22)
for r, y in enumerate((5.5, 0, -5.5)):
    for i, x in enumerate((591, 597, 603, 609)):
        box('desk', (3.6, 2.0, 0.25), (x, y + 1.3, 2.6), mat('deskm', '#c9a06a', 0.6), 0.04)
        for sx in (-1.6, 1.6): box('dleg', (0.2, 1.6, 2.5), (x + sx, y + 1.3, 1.3), mat('pole', '#2a2d33', 0.4, metal=0.6), 0.02)
        box('chairs', (2.0, 1.8, 0.25), (x, y - 0.6, 1.25), mat('chairpl', '#3a6ab8', 0.6), 0.05)
        c = character('cs%d%d' % (r, i), random.choice(SKINS), random.choice(SHIRTS), '#2f4a7a', random.choice(HAIRS),
                      random.choice(['cap', 'spiky', 'pony', 'bun', 'side']), random.choice(['frown', 'o', 'frown']), 'up')
        sit(c, 1.4); c['root'].location = (x, y - 0.4, c['root'].location.z); c['root'].rotation_euler = (0, 0, math.pi)
        sleepy = (r + i) % 3 == 0
        pose(c, 1, armL=(-1.3, 0, 0), armR=(-1.3, 0, 0), head=((0.45 if sleepy else 0.15), 0, random.uniform(-0.2, 0.2)))
        interp('BEZIER')
        if not sleepy:
            for t in (18.9, 19.5, 20.1): pose(c, F(t), head=(0.15 + random.uniform(-0.1, 0.15), 0, random.uniform(-0.25, 0.25)))
        interp('LINEAR')
PROF0 = character('teacher', '#f1c9a5', '#7a5a3a', '#3a3a3a', '#c8c8c8', 'cap', 'o', 'angry', glasses=True)
PROF0['root'].location = (607, 10.5, 0); PROF0['root'].rotation_euler = (0, 0, math.radians(-160))
pose(PROF0, 1, armR=(-2.2, 0.6, 0))

# ====================== SET: NIGHT COURT (x=900) ======================
SET[0] = 'court'
CN = empty('ncourt', (900, 6, 0))
box('ncs', (26, 36, 0.14), (0, 0, 0.07), CB, 0, CN)
cyl('ncc', 3.2, 0.16, (0, 0, 0.08), mat('courtyel', YEL, 0.6), CN, segs=40); cyl('ncc2', 2.8, 0.18, (0, 0, 0.08), CB, CN, segs=40)
for (sx, sy, x, y) in ((26, 0.25, 0, 18), (26, 0.25, 0, -18), (0.25, 36, 13, 0), (0.25, 36, -13, 0), (26, 0.25, 0, 0)):
    box('ncline', (sx, sy, 0.17), (x, y, 0.08), WHITE, 0, CN)
hoop(CN, 17.5, 1)
for x in (-14.5, 14.5):
    box('nfence', (0.15, 40, 4.5), (x, 0, 2.25), mat('fencem', '#5a6270', 0.5, metal=0.4), 0, CN)
for (x, y) in ((-13.5, -10), (13.5, -10), (-13.5, 12), (13.5, 12)): lamp_post((900 + x, 6 + y), True)
for x in range(860, 941, 14): house((x, 40), 10, 9, 7, random.choice(['#f2e6c9', '#cfe3f2', '#f5d0d6']), random.choice(['#c84b3c', '#3e5a8a']))
WINL = mat('win_lit', '#ffd37a', 0.4, '#ffb347', 4.0)
for x in range(860, 941, 14):
    for wx in (-3.3, 3.3): box('nwin', (1.7, 0.3, 1.7), (x + wx, 35.4, 3.4), WINL, 0.02)
sphere('moon', 9, (880, 320, 120), mat('moonm', '#ffffff', 1, '#f0f4ff', 2.5), seg=24)
HN = hero('heroN')
HN['root'].location = (900, 4, 0)
dribble(HN, 20.0, 23.1, period=0.38)
interp('BEZIER')
key(HN['root'], F(23.15), loc=(900, 4, 0)); key(HN['root'], F(23.45), loc=(900, 4, 1.4)); key(HN['root'], F(23.8), loc=(900, 4, 0))
pose(HN, F(23.15), armL=(0, -0.1, 0), armR=(-0.4, 0.1, 0))
pose(HN, F(23.4), armL=(-2.9, -0.3, 0), armR=(-2.9, 0.3, 0)); pose(HN, F(24.3), armL=(-2.7, -0.3, 0), armR=(-2.8, 0.3, 0))
key(HN['ball'], F(23.15), loc=(1.6, -0.9, 1.2)); key(HN['ball'], F(23.6), loc=(0.6, -0.6, 9.0)); key(HN['ball'], F(24.3), loc=(0.4, -0.5, 11.0))
interp('LINEAR')
# phone on a tripod filming
tri = empty('tripod', (897.4, -2.4, 0)); tri.rotation_euler = (0, 0, math.radians(25))
for a in (0, 2.1, 4.2): cyl('tleg', 0.06, 3.6, (0.5 * math.cos(a), 0.5 * math.sin(a), 1.7), K, tri, rot=(0.28 * math.sin(a), -0.28 * math.cos(a), 0), segs=6)
ph = box('phone', (0.75, 0.1, 1.35), (0, 0, 3.75), K, 0.06, tri)
box('pscr', (0.65, 0.04, 1.2), (0, -0.05, 0), mat('screen', '#1a2a4a', 0.3, '#3a6aff', 1.2), 0.0, ph)
sphere('rec', 0.07, (0.22, -0.09, 0.48), mat('recm', '#ff2020', 0.3, '#ff2020', 6), ph, seg=8)
box('pscr2', (0.65, 0.04, 1.2), (0, 0.05, 0), mat('screen', '#1a2a4a', 0.3, '#3a6aff', 1.2), 0.0, ph)

# ====================== SET: GRADUATION (x=1200) ======================
SET[0] = 'grad'
box('stage', (30, 8, 1.6), (1200, 16, 0.8), mat('stagem', '#8a5a3a', 0.6), 0.05)
box('banner', (24, 0.3, 4.5), (1200, 21, 8), mat('bannerm', '#1f3fa8', 0.7), 0.05)
text('bannert', 'GRADUATION DAY', (1200, 20.8, 8), 2.0, mat('yeltext', YEL, 0.5, YEL, 0.6))
for x in (1187, 1213): cyl('bpole', 0.2, 10.5, (x, 21, 5.25), mat('pole', '#2a2d33', 0.4, metal=0.6), segs=8)
for i in range(8): sphere('balloon', 0.9, (1186 + (i % 2) * 28 * (1 if i < 4 else 1) - (28 if i % 2 else 0) * 0 + (i // 2) * 0.8, 20.5, 10.5 + (i % 4) * 0.9), mat('bal%d' % (i % 3), ['#e64a4a', '#ffc61a', '#4a8fe6'][i % 3], 0.4), seg=14)
for x in range(1170, 1231, 10): tree((x, 32), 1.2)
GOWN = '#1c2340'
GRADS = []; CAPS = []
for r, y in enumerate((6, 2, -2)):
    for i in range(7):
        x = 1200 + (i - 3) * 3.4 + (r % 2) * 1.2
        c = character('gr%d%d' % (r, i), random.choice(SKINS), GOWN, GOWN, random.choice(HAIRS), random.choice(['cap', 'spiky', 'pony', 'bun', 'side']), 'grin', 'up')
        c['root'].location = (x, y, 0); GRADS.append(c)
        cap = free_cap((x, y, 6.15)); CAPS.append(cap)
        tthrow = 25.9 + random.uniform(0, 0.25)
        interp('CONSTANT'); key(cap, 1, loc=(x, y, 6.15), rot=(0, 0, 0.14)); interp('BEZIER')
        key(cap, F(tthrow), loc=(x, y, 6.15), rot=(0, 0, 0.14))
        key(cap, F(tthrow + 0.9), loc=(x + random.uniform(-2, 2), y + random.uniform(-1, 1), random.uniform(14, 19)), rot=(random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(-3, 3)))
        key(cap, F(tthrow + 1.6), loc=(x + random.uniform(-3, 3), y + random.uniform(-1, 1), random.uniform(16, 21)), rot=(random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(-4, 4)))
        pose(c, F(tthrow - 0.25), armL=(0, -0.1, 0), armR=(0, 0.1, 0))
        pose(c, F(tthrow + 0.15), armL=(-2.9, -0.25, 0), armR=(-2.9, 0.25, 0))
        pose(c, F(tthrow + 1.2), armL=(-2.6, -0.4, 0), armR=(-2.6, 0.4, 0))
        key(c['root'], F(tthrow - 0.2), loc=(x, y, 0)); key(c['root'], F(tthrow + 0.15), loc=(x, y, 0.9)); key(c['root'], F(tthrow + 0.5), loc=(x, y, 0))
        interp('LINEAR')

# ====================== SET: JOB STREET (x=1500) + HUSS VALLEY (x=1560) ======================
SET[0] = 'jobs'
box('jwalk', (130, 8, 0.2), (1530, 2, 0.1), PATH, 0)
box('jroad', (130, 10, 0.1), (1530, -8, 0.05), ROAD, 0)
def shop(x, name, color, sign2, sign2col):
    e = empty('shop', (x, 11, 0)); W_ = mat('shopw' + color, color, 0.8)
    box('sw', (12, 8, 9), (0, 0, 4.5), W_, 0.08, e)
    box('sawn', (12.4, 2.4, 0.4), (0, -4.6, 6.2), mat('awn' + color, '#ffffff', 0.7), 0.05, e, rot=(0.25, 0, 0))
    box('sglass', (8, 0.3, 4), (0, -4.05, 2.8), mat('winglass', '#9fd3ff', 0.2, '#bfe6ff', 0.4), 0.02, e)
    text('sname', name, (0, -4.2, 7.7), 1.1, mat('navytext', '#1f3fa8', 0.5), e)
    sg = box('ssign', (4.2, 0.15, 1.6), (0, -4.3, 2.8), WHITE, 0.03, e)
    text('ssign2', sign2, (0, -4.42, 2.8), 0.62, mat('red' + sign2col, sign2col, 0.5), e)
    return e
shop(1478, 'HUSS MART', '#f2c6b5', 'NO JOBS', '#d02a2a'); shop(1492, 'HUSS BANK', '#cfd8e6', 'CLOSED', '#d02a2a')
shop(1506, 'HUSS CAFE', '#d9e8d2', 'NO JOBS', '#d02a2a'); shop(1520, 'HUSS BOOKS', '#e8d0dc', 'NOT HIRING', '#d02a2a')
# HUSS VALLEY HQ
box('hqb', (26, 12, 22), (1560, 14, 11), mat('hqblue', BLU, 0.6), 0.1)
box('hqtop', (27, 13, 1.2), (1560, 14, 22.6), mat('yellow', YEL, 0.75), 0.1)
for x in range(-10, 11, 4):
    for z in (8, 12.5, 17): box('hqwin', (2.6, 0.3, 3), (1560 + x, 7.9, z), mat('hqglass', '#bfe6ff', 0.15, '#d6f0ff', 0.6), 0.03)
text('hqname', 'HUSS VALLEY', (1560, 7.6, 20.2), 2.6, mat('yeltext', YEL, 0.5, YEL, 0.6))
box('hqdoor', (5, 0.4, 5.5), (1560, 7.9, 2.75), mat('hqglass', '#bfe6ff', 0.15, '#d6f0ff', 0.6), 0.05)
hs = box('hiring', (6, 0.2, 2.2), (1567, 7.6, 3.4), mat('yellow', YEL, 0.75), 0.05)
text('hiringt', 'NOW HIRING', (1567, 7.45, 3.4), 0.8, mat('navytext', '#1f3fa8', 0.5))
poly('hqbolt', [(-1.2, 4), (2, 4), (0.4, 0.8), (2.4, 0.8), (-1.6, -4.5), (-0.2, -0.4), (-2.2, -0.4)], (1560, 7.6, 13.5), mat('zap', '#ffe14a', 0.3, '#ffd21a', 6.0), depth=0.2)
for x in range(1535, 1590, 10): tree((x, 26), 1.1)
# graduates looking for jobs (walking, sad) and the line at HUSS VALLEY
for i in range(6):
    c = character('jg%d' % i, random.choice(SKINS), GOWN, GOWN, random.choice(HAIRS), random.choice(['cap', 'side', 'bun', 'spiky']), 'frown', 'up')
    mortarboard(c)
    c['nowalkarms'] = True
    pose(c, 1, armR=(-1.0, 0.1, 0))
    box('resume', (0.9, 0.05, 1.2), (0, -0.55, -1.9), WHITE, 0.0, c['armR'], rot=(1.0, 0, 0))
    x0 = 1468 + i * 9 + random.uniform(-1, 1); y = 2 + random.uniform(-1.5, 1.5)
    walk(c, 27.0, 29.6, (x0, y, 0), (x0 + 4.5, y, 0), math.pi / 2 if i % 2 else -math.pi / 2 + math.pi, period=0.7, amp=0.35)
    if i % 2 == 0:
        c['root'].rotation_euler.z = -math.pi / 2
LINE = []
for i in range(9):
    c = character('ln%d' % i, random.choice(SKINS), GOWN, GOWN, random.choice(HAIRS), random.choice(['cap', 'side', 'bun', 'spiky', 'pony']), 'frown', 'up')
    mortarboard(c)
    box('resume', (0.9, 0.05, 1.2), (0, -0.55, -1.9), WHITE, 0.0, c['armR'], rot=(1.0, 0, 0))
    pose(c, 1, armR=(-1.0, 0.1, 0))
    c['root'].location = (1560 - 2.2 - (i % 2) * 0.3, 4.2 - i * 2.5, 0); c['root'].rotation_euler = (0, 0, math.pi)
    LINE.append(c)

# ====================== SET: OFFICE (x=1800) ======================
SET[0] = 'office'
box('ofloor', (34, 24, 0.3), (1805, 2, 0.15), mat('ofloorm', '#d8d8d2', 0.5), 0)
OW = mat('owall', '#f4f1ea', 0.9)
box('owallb', (34, 0.5, 13), (1805, 14, 6.5), OW, 0); box('owalll', (0.5, 24, 13), (1788, 2, 6.5), OW, 0); box('owallr', (0.5, 24, 13), (1822, 2, 6.5), OW, 0)
box('obigwin', (14, 0.3, 7), (1812, 13.7, 7), mat('hqglass', '#bfe6ff', 0.15, '#d6f0ff', 0.6), 0.03)
box('ostripe', (34, 0.35, 1.2), (1805, 13.6, 11.6), mat('yellow', YEL, 0.75), 0)
text('ologo', 'HUSS VALLEY', (1798, 13.5, 8.2), 1.6, mat('bluet', BLU, 0.5))
poly('obolt', [(-0.4, 1.3), (0.6, 1.3), (0.1, 0.25), (0.8, 0.25), (-0.5, -1.5), (-0.07, -0.13), (-0.7, -0.13)], (1798, 13.5, 5.6), mat('zap', '#ffe14a', 0.3, '#ffd21a', 6.0), depth=0.1)
box('odoor', (0.4, 3, 6), (1788.2, -3, 3), mat('door', '#6b3e22', 0.6), 0.04)
light('ofill', 'AREA', (1805, 0, 15), 12000, lin('#fff6e8'), size=26)
box('odesk', (6.5, 2.8, 0.35), (1800, 2.2, 2.9), mat('deskw', '#3a2a1e', 0.5), 0.05)
box('odeskf', (6.5, 0.3, 2.7), (1800, 0.9, 1.45), mat('deskw', '#3a2a1e', 0.5), 0.05)
box('mon', (2.2, 0.15, 1.4), (1801.6, 2.6, 4.0), K, 0.05); box('monscr', (2.0, 0.05, 1.2), (1801.6, 2.51, 4.0), mat('screen', '#1a2a4a', 0.3, '#3a6aff', 1.2), 0)
box('nameplate', (2.2, 0.5, 0.5), (1799.0, 1.3, 3.3), mat('yellow', YEL, 0.75), 0.04)
text('nplt', 'CEO', (1799.0, 1.03, 3.3), 0.36, K, extrude=0.01)
HO = hero('heroO')
HO['root'].location = (1800, 4.2, 0)
pose(HO, 1, armR=(-3.0, 0.0, 0))
HO['ball'].parent = HO['armR']; HO['ball'].location = (0, 0, -2.55)
interp('LINEAR')
for t in range(0, 46, 1): key(HO['ball'], F(t), rot=(0, 0, t * 9.0))
interp('BEZIER'); pose(HO, F(35.0), head=(0, 0, 0)); pose(HO, F(35.4), head=(0, 0, -0.25)); pose(HO, F(36.2), head=(0, 0, 0.1)); interp('LINEAR')
MY = character('mayor', '#f1c9a5', '#22252e', '#22252e', '#8a8a8a', 'cap', 'o', 'up')
box('mstache', (0.6, 0.1, 0.16), (0, -0.7, 0.55), mat('stache', '#5a5a5a', 0.8), 0.04, MY['head'])
cyl('hatt', 0.55, 1.2, (0, 0, 1.85), K, MY['head'], segs=20); cyl('hatb', 0.95, 0.08, (0, 0, 1.28), K, MY['head'], segs=20)
cyl('hatband', 0.57, 0.22, (0, 0, 1.45), mat('ribbon', '#c8202a', 0.5), MY['head'], segs=20)
box('sash', (0.45, 1.06, 2.6), (0, 0, 0), mat('sashm', '#c8202a', 0.6), 0.02, MY['torso'], rot=(0, 0.65, 0))
diploma(MY['armR'])
MY['nowalkarms'] = True
pose(MY, 1, armR=(-1.4, 0.1, 0))
walk(MY, 31.3, 32.9, (1789.5, -3, 0), (1797.0, -1.2, 0), math.pi / 2, period=0.6, amp=0.5)
interp('BEZIER')
key(MY['root'], F(33.1), rot=(0, 0, math.pi / 2)); key(MY['root'], F(33.5), rot=(0, 0, math.pi * 0.85))
pose(MY, F(33.3), armR=(-1.4, 0.1, 0)); pose(MY, F(33.8), armR=(-2.2, 0.2, 0)); pose(MY, F(34.4), armR=(-1.6, 0.1, 0))
pose(MY, F(33.6), armL=(0, 0, 0)); pose(MY, F(34.0), armL=(-1.0, -0.6, 0)); pose(MY, F(34.6), armL=(-0.8, -0.5, 0))
interp('LINEAR')
show(MY['root'], 31.2)
# professors working for me
for i, x in enumerate((1810.5, 1816.5)):
    for j, y in enumerate((5.0, -1.0)):
        box('pdesk', (4.2, 2.2, 0.25), (x, y - 1.6, 2.6), mat('deskm', '#c9a06a', 0.6), 0.04)
        box('pmon', (1.6, 0.12, 1.1), (x, y - 1.2, 3.4), K, 0.04)
        box('pmonscr', (1.45, 0.05, 0.95), (x, y - 1.13, 3.4), mat('screen', '#1a2a4a', 0.3, '#3a6aff', 1.2), 0)
        box('pchair', (2.0, 1.8, 0.25), (x, y + 0.5, 1.25), mat('chairpl', '#3a6ab8', 0.6), 0.05)
        c = character('pr%d%d' % (i, j), random.choice(['#f1c9a5', '#e0ac7e', '#c68a5e']), '#7a5a3a', '#3a3a3a', random.choice(['#c8c8c8', '#9a9a9a']),
                      random.choice(['cap', 'bun']), random.choice(['smile', 'grin']), None, glasses=True)
        box('pcap', (1.5, 1.5, 0.35), (0, 0.0, 1.38), mat('yellow', YEL, 0.75), 0.1, c['head'])
        box('pcapv', (1.4, 0.9, 0.12), (0, -0.95, 1.25), mat('yellow', YEL, 0.75), 0.05, c['head'])
        sit(c, 1.4); c['root'].location = (x, y + 0.5, c['root'].location.z)
        interp('BEZIER'); t = 36.0
        while t < 38.0:
            key(c['armL'], F(t), rot=(-1.35, 0, 0)); key(c['armR'], F(t), rot=(-1.2, 0, 0))
            key(c['armL'], F(t + 0.12), rot=(-1.2, 0, 0)); key(c['armR'], F(t + 0.12), rot=(-1.35, 0, 0))
            t += 0.24
        interp('LINEAR')

# ====================== CAMERAS (one per shot, cut on narration beats) ======================
SET[0] = 'cams'
SHOTS = []
def cam(name, lens, t0, t1, setname, a, b, dof=None, fstop=2.8, punch=None):
    """a/b = (loc, target) at shot start/end, slow eased move between"""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 2000
    o = bpy.data.objects.new(name, cd); col.objects.link(o); o.rotation_mode = 'QUATERNION'
    if dof: cd.dof.use_dof = True; cd.dof.focus_distance = dof; cd.dof.aperture_fstop = fstop
    f0 = F(t0) if not SHOTS else max(F(t0), SHOTS[-1][1] + 1)
    m = sc.timeline_markers.new(name, frame=f0); m.camera = o
    interp('BEZIER')
    for f, (loc, tgt) in ((f0, a), (max(f0 + 1, F(t1)), b)):
        o.location = loc; o.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    if punch is not None:   # HUSS zoom punch on every hit
        cd.lens = lens; cd.keyframe_insert('lens', frame=f0)
        for x in HITS:
            fh = F(punch + x)
            cd.lens = lens; cd.keyframe_insert('lens', frame=fh - 1)
            cd.lens = lens * 1.1; cd.keyframe_insert('lens', frame=fh + 2)
            cd.lens = lens; cd.keyframe_insert('lens', frame=fh + 5)
    interp('LINEAR')
    SHOTS.append((f0, F(t1), setname, name))
    return o

W_ = {w_['w'].strip('.,?!"').lower() + ('2' if False else ''): w_['start'] for w_ in reversed(TIM['words'])}
def at(word, n=1):
    ws = [w_['start'] for w_ in TIM['words'] if w_['w'].strip('.,?!"').lower() == word]
    return ws[n - 1]
H1, H2, H3, H4 = HUSS
cam('c01', 35, 0.0, at('everybody'), 'campus', ((10.5, -10, 4.6), (6.5, 0, 3.9)), ((9.6, -8.4, 4.4), (6.4, 0, 3.9)), dof=9, fstop=4)
cam('c02', 28, at('everybody'), at('except'), 'campus', ((-3, -36, 13), (0, 18, 8)), ((-2, -31, 11), (0, 20, 8)))
cam('c03', 55, at('except'), H1, 'campus', ((7.4, -6.2, 4.9), (6.1, 0, 4.6)), ((7.1, -5.6, 4.8), (6.1, 0, 4.65)), dof=6, fstop=2.8)
cam('c04', 26, H1, at('you'), 'campus', ((9.8, -6.5, 1.2), (6.8, 0, 3.0)), ((9.6, -6.0, 1.3), (6.8, 0, 3.1)), punch=H1)
cam('c05', 32, at('you'), at('degree'), 'street', ((303.5, -10.5, 4.2), (299.6, 1, 4.0)), ((303, -9.3, 4.3), (299.6, 1, 4.1)))
cam('c06', 40, at('degree'), at('grandma'), 'street', ((302.2, -7.5, 5.4), (300.4, 0, 5.6)), ((302.0, -6.8, 5.5), (300.4, 0, 5.7)), dof=7.5, fstop=2.8)
cam('c07', 32, at('grandma'), at('in', 3), 'street', ((343.5, -9.5, 5.2), (340, 4.5, 3.2)), ((343, -8.5, 5.0), (340, 4.5, 3.3)))
cam('c08', 55, at('in', 3), at('even'), 'street', ((341.2, -1.4, 4.6), (340, 4, 3.9)), ((340.9, -1.0, 4.5), (340, 4, 3.9)), dof=5.5, fstop=2.8)
cam('c09', 30, at('even'), at('graduation'), 'street', ((376, -11, 3.6), (380, 2, 2.4)), ((377, -10, 3.3), (380, 2, 2.4)))
cam('c10', 45, at('graduation'), at('every', 1), 'street', ((375.6, -6.8, 2.4), (377.6, 0, 2.7)), ((375.9, -6.2, 2.4), (377.6, 0, 2.7)), dof=6.8, fstop=2.0)
cam('c11', 26, at('every', 1), at('huss'), 'campus', ((-11, -6, 1.6), (0, 10, 4)), ((-10.5, -3, 1.8), (0, 14, 4)))
cam('c12', 20, at('huss'), at('forty') if 'forty' in [w_['w'] for w_ in TIM['words']] else 12.0, 'campus', ((0, 6, 12.0), (0, 28, 14.8)), ((0, 7.5, 12.5), (0, 28, 15.0)))
cam('c13', 38, 12.0, at('and'), 'campus', ((1.5, 26.5, 4.8), (0.5, 14, 4.2)), ((1.2, 25.5, 4.7), (0.5, 13, 4.2)), dof=8, fstop=2.8)
cam('c14', 30, at('and'), H2, 'campus', ((8.5, 4, 4.4), (6, 14, 3.8)), ((8.5, -2.5, 4.4), (6, 6, 3.6)))
cam('c15', 24, H2, at('they'), 'campus', ((8.8, -3.0, 1.0), (6.8, 3, 2.6)), ((8.6, -2.6, 1.1), (6.8, 3, 2.7)), punch=H2)
cam('c16', 45, at('they'), at('degree', 2), 'campus', ((9.2, 7.0, 5.8), (6.2, -1.4, 4.6)), ((9.0, 6.4, 5.7), (6.2, -1.4, 4.6)), dof=9.5, fstop=2.8)
cam('c17', 22, at('degree', 2), at('so'), 'campus', ((10.8, 0.6, 4.4), (6.1, 0.8, 4.0)), ((10.4, 0.8, 4.4), (6.1, 0.8, 4.0)))
cam('c18', 28, at('so'), at('i', 2) if len([1 for w_ in TIM['words'] if w_['w'].strip('.,') == 'I']) > 1 else 20.1, 'class', ((600, 11.5, 8.5), (600, -1, 2.5)), ((600, 10.5, 8.0), (600, -1, 2.5)))
cam('c19', 26, 20.1, at('5') if '5' in [w_['w'] for w_ in TIM['words']] else 20.88, 'court', ((900, -24, 13), (900, 6, 1.5)), ((901, -21, 11), (900, 6, 1.5)))
cam('c20', 35, 20.88, at('one'), 'court', ((903.5, -6.5, 3.6), (900.4, 4, 3.6)), ((903, -5.6, 3.7), (900.4, 4, 3.7)))
cam('c21', 40, at('one'), at('10') if '10' in [w_['w'] for w_ in TIM['words']] else 22.38, 'court', ((896.6, -4.8, 4.0), (899.8, 4, 3.4)), ((896.7, -4.5, 4.0), (899.8, 4, 3.4)), dof=9.0, fstop=2.0)
cam('c22', 30, 22.38, 23.16, 'court', ((908.5, 1.0, 2.6), (900.5, 4.5, 3.8)), ((908, 2.2, 2.8), (900.5, 4.5, 3.8)))
cam('c23', 24, 23.16, at('then'), 'court', ((900.6, -5.5, 1.4), (900, 4, 6.0)), ((900.6, -6.5, 1.5), (900, 4, 6.5)))
cam('c24', 26, at('then'), at('everybody', 2), 'grad', ((1200, -30, 10), (1200, 8, 5.5)), ((1200, -26, 9), (1200, 8, 5.5)))
cam('c25', 22, at('everybody', 2), at('went'), 'grad', ((1201, -9, 1.6), (1200, 3, 9)), ((1201, -8.5, 1.8), (1200, 3, 11)))
cam('c26', 30, at('went'), at('zero'), 'jobs', ((1500, -18, 6), (1498, 8, 3.5)), ((1502, -16, 5.5), (1500, 8, 3.5)))
cam('c27', 40, at('zero'), at('only'), 'jobs', ((1503.2, -5.5, 3.6), (1506.2, 7, 3.0)), ((1503.4, -4.8, 3.6), (1506.2, 7, 3.0)))
cam('c28', 26, at('only'), at('mine'), 'jobs', ((1572, -18, 3.5), (1558, 6, 9)), ((1571, -16, 3.8), (1558, 6, 10)))
cam('c29', 55, at('mine'), at('the', 7) if False else at('mayor') - 0.02, 'office', ((1800.6, -1.2, 5.4), (1800, 4.2, 4.9)), ((1800.5, -0.9, 5.4), (1800, 4.2, 4.95)), dof=5.4, fstop=2.0)
cam('c30', 26, at('mayor') - 0.02, at('bro', 2), 'office', ((1803.5, -8.5, 6.0), (1795.5, 0, 3.8)), ((1803, -7.8, 5.8), (1796.5, 0, 3.8)))
cam('c31', 45, at('bro', 2), at('nah'), 'office', ((1799.6, 5.8, 5.6), (1797, -1.2, 4.7)), ((1799.4, 5.2, 5.5), (1797, -1.2, 4.7)), dof=7.4, fstop=2.8)
cam('c32', 50, at('nah'), at('now'), 'office', ((1798.4, -2.0, 5.0), (1800, 4.2, 4.8)), ((1798.6, -1.6, 5.0), (1800, 4.2, 4.85)), dof=6.4, fstop=2.0)
cam('c33', 30, at('now'), at('and', 3), 'office', ((1806.5, -7.5, 8.0), (1813.5, 2, 3.2)), ((1807, -6.8, 7.6), (1813.5, 2, 3.2)))
cam('c34', 20, at('and', 3), at('it\'s') if "It's" in [w_['w'] for w_ in TIM['words']] else 38.66, 'campus', ((0, 6, 12.0), (0, 28, 14.8)), ((0, 7.5, 12.5), (0, 28, 15.0)))
cam('c35', 26, 38.66, H3, 'campus', ((-2, -34, 16), (0, 12, 4)), ((-1.5, -30, 14), (0, 12, 4)))
cam('c36', 24, H3, at('because'), 'campus', ((9.8, -3.2, 1.1), (6.8, 3, 2.8)), ((9.6, -2.8, 1.2), (6.8, 3, 2.9)), punch=H3)
cam('c37', 30, at('because'), at('everybody', 3), 'jobs', ((1551, -10, 4.5), (1557, 2, 4)), ((1551.5, -9, 4.5), (1557, 2, 4)))
cam('c38', 24, at('everybody', 3), at('except', 2), 'campus', ((0, -26, 20), (0, 8, 1)), ((0, -23, 18), (0, 8, 1)))
cam('c39', 55, at('except', 2), H4, 'campus', ((7.3, -3.1, 4.95), (6.1, 3, 4.65)), ((7.1, -2.6, 4.9), (6.1, 3, 4.65)), dof=6.2, fstop=2.8)
cam('c40', 26, H4, END, 'campus', ((10, -3.5, 1.0), (6.8, 3, 2.9)), ((9.8, -3.0, 1.1), (6.8, 3, 3.0)), punch=H4)
sc.frame_start, sc.frame_end = 1, F(END)

# ---------------- render settings (starter kit) ----------------
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'
try:
    cp = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            cp.compute_device_type = kind; cp.get_devices()
            gpus = [d for d in cp.devices if d.type == kind]
            if gpus:
                for d in cp.devices: d.use = (d.type == kind)
                cy.device = 'GPU'; print('GPU render:', kind, [d.name for d in gpus]); break
        except Exception as e: print('no', kind, e)
except Exception as e: print('CPU render', e)
cy.samples = 16
cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08
cy.use_denoising = True; cy.denoising_prefilter = 'NONE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
try: cy.denoising_quality = 'FAST'
except Exception as e: print(e)
cy.max_bounces = 2; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.transmission_bounces = 1; cy.volume_bounces = 0
cy.sample_clamp_indirect = 4; cy.caustics_reflective = False; cy.caustics_refractive = False
r.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception as e: print(e)
sc.view_settings.exposure = 0.0
r.image_settings.file_format = 'PNG'; r.film_transparent = False

def shot_at(f):
    s = [x for x in SHOTS if x[0] <= f]
    return s[-1] if s else SHOTS[0]
def apply_sets(setname):
    for o in bpy.data.objects:
        st = OBJSET.get(o.name, 'all')
        if o.type == 'CAMERA' or st in ('all', 'cams'): continue
        want = st == setname
        # keep animated visibility (show()) intact: only force-hide other sets
        if not want: o.hide_render = True
        elif o.name not in ANIMVIS:
            o.hide_render = False

if '--' in sys.argv:
    import time
    a = sys.argv[sys.argv.index('--') + 1:]
    print('shots', len(SHOTS), 'frames', sc.frame_end)
    if a[0] == 'test':
        W = int(a[1]); cy.samples = int(a[2]); outdir = a[3]; times = [float(x) for x in a[4].split(',')]
        jobs = [(i, F(t)) for i, t in enumerate(times)]
    elif a[0] == 'shots':   # one test frame from the middle of every shot
        W = int(a[1]); cy.samples = int(a[2]); outdir = a[3]
        jobs = [(i, (s[0] + s[1]) // 2) for i, s in enumerate(SHOTS)]
    else:
        W = int(a[0]); f0 = int(a[1]); f1 = int(a[2]); cy.samples = int(a[3]); step = int(a[4]) if len(a) > 4 else 1; outdir = a[5] if len(a) > 5 else 'frames'
        jobs = [(None, f) for f in range(f0, f1 + 1, step)]
    r.resolution_x = W; r.resolution_y = W * 16 // 9; r.resolution_percentage = 100
    outdir = outdir if os.path.isabs(outdir) else os.path.join(HERE, outdir)
    os.makedirs(outdir, exist_ok=True)
    cur = None
    for i, f in jobs:
        p = f'{outdir}/t_{i:03d}.png' if i is not None else f'{outdir}/f_{f:04d}.png'
        if os.path.exists(p): continue
        sh = shot_at(f)
        sc.frame_set(f)
        if sh[2] != cur:
            cur = sh[2]
        apply_sets(sh[2])
        r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True)
        print('FRAME', f, sh[3], round(time.time() - t, 1), flush=True)

