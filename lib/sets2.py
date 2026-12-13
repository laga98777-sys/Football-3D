"""sets2 - realne scenografije napravljene po ChatGPT skicama (lib\\ai_slike\\<ime>.png + plan_<ime>.md).
Koordinate: kao u sets.py (S.p), lik gleda prema -Y. Prostorija: zadnji zid na y=0, soba ide prema -Y (prema kameri).
"""
import bpy, bmesh, math, random
import f3d
from f3d import box, cyl, empty, mat

PI = math.pi


def hx(h, k=1.0):
    """hex (sRGB) -> linearna boja za Blender"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(k * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


_M = {}


def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes, nt.links, nt.nodes.get('Principled BSDF')


def _coords(N, L, plane, scale=1.0, rot=0.0):
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    r = {'XY': (0, 0, rot), 'XZ': (PI / 2, 0, rot), 'YZ': (PI / 2, PI / 2, rot)}[plane]      # YZ: (0,y,z) -> (y,-z): u uz zid, v visina
    mp.inputs['Rotation'].default_value = r
    mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    return mp.outputs['Vector']


def tiles(name, c1, c2, mortar, w, h, gap, plane='XY', offset=0.0, rough=0.6, mrough=0.95, bump=0.25, var=0.5):
    """pločice / blokovi / plafonske ploče: Brick Texture u metrima"""
    k = ('tiles', name, plane)
    if k in _M:
        return _M[k]
    m, nt, N, L, b = _new(name)
    v = _coords(N, L, plane)
    br = N.new('ShaderNodeTexBrick')
    br.offset = offset; br.offset_frequency = 2; br.squash = 1.0; br.squash_frequency = 1
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = w; br.inputs['Row Height'].default_value = h
    br.inputs['Mortar Size'].default_value = gap; br.inputs['Mortar Smooth'].default_value = 0.15
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = tuple(c1) + (1,); br.inputs['Color2'].default_value = tuple(c2) + (1,)
    br.inputs['Mortar'].default_value = tuple(mortar) + (1,)
    L.new(v, br.inputs['Vector'])
    # sitna neravnina (mrlje, habanje) preko svega
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
    L.new(v, nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = 0.18 * var
    L.new(br.outputs['Color'], mx.inputs['A']); L.new(nz.outputs['Color'], mx.inputs['B'])
    L.new(mx.outputs['Result'], b.inputs['Base Color'])
    rm = N.new('ShaderNodeMapRange'); rm.inputs['To Min'].default_value = rough; rm.inputs['To Max'].default_value = mrough
    L.new(br.outputs['Fac'], rm.inputs['Value']); L.new(rm.outputs['Result'], b.inputs['Roughness'])
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.002
        bp.invert = True
        L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m.diffuse_color = tuple(c1) + (1,)
    _M[k] = m
    return m


def wood(name, base, plane='XZ', vertical=True, rough=0.42, scale=1.0):
    """hrastovina: talasi godova + šum, boja oko base (hex)"""
    k = ('wood', name, plane, vertical)
    if k in _M:
        return _M[k]
    m, nt, N, L, b = _new(name)
    v = _coords(N, L, plane, scale, 0.0 if vertical else PI / 2)
    sep = N.new('ShaderNodeMapping'); sep.inputs['Scale'].default_value = (55.0, 1.6, 55.0)   # vlakna duga uz dasku (lokalno Y)
    L.new(v, sep.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6
    nz.inputs['Distortion'].default_value = 0.6
    L.new(sep.outputs['Vector'], nz.inputs['Vector'])
    big = N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 2.5; big.inputs['Detail'].default_value = 2
    L.new(v, big.inputs['Vector'])
    c = hx(base)
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.3; cr.color_ramp.elements[1].position = 0.7
    cr.color_ramp.elements[0].color = tuple(x * 0.80 for x in c) + (1,)
    cr.color_ramp.elements[1].color = tuple(min(1, x * 1.10) for x in c) + (1,)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; mx.inputs['Factor'].default_value = 0.35
    L.new(nz.outputs['Fac'], mx.inputs['A']); L.new(big.outputs['Fac'], mx.inputs['B'])
    wv = nz
    L.new(mx.outputs['Result'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.25    # lak
    except Exception:
        pass
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08
    L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m.diffuse_color = c + (1,)
    _M[k] = m
    return m


def cloth(name, col, sheen=0.6, rough=0.75):
    k = ('cloth', name)
    if k in _M:
        return _M[k]
    m, nt, N, L, b = _new(name)
    b.inputs['Base Color'].default_value = tuple(col) + (1,)
    b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.4
    except Exception:
        pass
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60.0; nz.inputs['Detail'].default_value = 6
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m.diffuse_color = tuple(col) + (1,)
    _M[k] = m
    return m


# ----------------------------------------------------------------- rekviziti
def hanging_shirt(name, col, trim, parent, loc, seed=1):
    """dres na vješalici: mekan T oblik (subsurf + nabori), origin = kuka"""
    rnd = random.Random(seed)
    # obris u XZ (pola, pa preslikano): kragna, rame, rukav, pazuh, bok, dno
    half = [(0.0, -0.06), (0.09, -0.045), (0.21, -0.10), (0.30, -0.20), (0.255, -0.31), (0.20, -0.27),
            (0.215, -0.55), (0.225, -0.80)]
    pts = half + [(-x, z) for x, z in reversed(half)]
    pts = [p for i, p in enumerate(pts) if not (i > 0 and p == pts[i - 1])]

    def inside(px, pz):
        c = False
        for i in range(len(pts)):
            (x1, z1), (x2, z2) = pts[i], pts[i - 1]
            if (z1 > pz) != (z2 > pz) and px < (x2 - x1) * (pz - z1) / (z2 - z1 + 1e-9) + x1:
                c = not c
        return c
    nx, nz, st = 31, 41, 0.02
    bm = bmesh.new()
    G = {}
    for i in range(nx):
        for j in range(nz):
            x, z = -0.30 + i * st, -0.03 - j * st
            G[i, j] = (x, z)
    V = {}
    for i in range(nx - 1):
        for j in range(nz - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(inside(*G[k]) for k in q) or sum(inside(*G[k]) for k in q) >= 3:
                for k in q:
                    if k not in V:
                        V[k] = bm.verts.new((G[k][0], 0.0, G[k][1]))
                bm.faces.new([V[k] for k in q])
    def near(px, pz):                        # najbliža tačka na obrisu (glatka ivica umjesto stepenica)
        best, bd = (px, pz), 9.0
        for i in range(len(pts)):
            (x1, z1), (x2, z2) = pts[i - 1], pts[i]
            dx, dz = x2 - x1, z2 - z1
            t = max(0.0, min(1.0, ((px - x1) * dx + (pz - z1) * dz) / (dx * dx + dz * dz + 1e-12)))
            qx, qz = x1 + t * dx, z1 + t * dz
            d = (qx - px) ** 2 + (qz - pz) ** 2
            if d < bd:
                bd, best = d, (qx, qz)
        return best
    for v in bm.verts:
        if v.is_boundary:
            v.co.x, v.co.z = near(v.co.x, v.co.z)
    bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5, use_axis_x=True, use_axis_z=True)
    for f in bm.faces:                       # bijeli detalji: kragna, krajevi rukava, bočne trake
        c = f.calc_center_median()
        ax = abs(c.x)
        if (c.z > -0.085 and ax < 0.10) or ax > 0.262 or (0.175 < ax < 0.205 and c.z < -0.28):
            f.material_index = 1
    for v in bm.verts:                       # trbuh malo izbočen, nabori ispod ramena i pri dnu
        x, y, z = v.co
        bulge = 0.022 * math.cos(min(1, abs(x) / 0.24) * PI / 2) * math.sin(min(1, -z / 0.8) * PI)
        fold = 0.007 * math.sin(x * 26 + seed) * max(0, -z - 0.35) + 0.004 * math.sin(z * 31 + x * 9 + seed)
        v.co.y += -bulge + fold
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = f3d._obj(name, me, loc, cloth('shirt_%.3f' % col[0], col), parent)
    me.materials.append(cloth('trim', trim))
    o.rotation_euler = (rnd.uniform(-0.03, 0.03), 0, rnd.uniform(-0.05, 0.05))
    so = o.modifiers.new('debljina', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 0.0
    md = o.modifiers.new('glatko', 'SUBSURF'); md.levels = 1; md.render_levels = 1
    f3d._smooth(me)
    # vješalica: drvena prečka + metalna kuka
    hw = wood('hanger', 'C89A62', 'XZ', False, rough=0.4)
    for sx in (-1, 1):
        box(name + '_h%d' % sx, (0.23, 0.018, 0.016), (sx * 0.105, -0.035, -0.085), hw, o, bevel=0.006, rot=(0, -sx * 0.42, 0))
    cyl(name + '_hk', 0.003, 0.07, (0, -0.035, -0.015), mat('svl_hook', hx('B6BABD'), rough=0.28, metal=1.0), o, seg=6)
    return o


def towel_stack(name, parent, loc, n=2, col='E4DED0', seed=1):
    rnd = random.Random(seed)
    mt = cloth('towel', hx(col), sheen=0.9, rough=0.95)
    for i in range(n):
        o = box('%s_%d' % (name, i), (0.40 + rnd.uniform(-0.03, 0.02), 0.30, 0.065), (loc[0] + rnd.uniform(-0.03, 0.03), loc[1], loc[2] + 0.033 + i * 0.066),
                mt, parent, bevel=0.03)
        o.rotation_euler = (0, 0, rnd.uniform(-0.06, 0.06))


def bottle(name, parent, loc, seed=1):
    rnd = random.Random(seed)
    mb = mat('bottle_plastic', (0.82, 0.86, 0.9), rough=0.12, alpha=0.6)
    mc = mat('bottle_cap', hx(['1A4FA0', 'E8E8E8', '202020'][seed % 3]), rough=0.4)
    cyl(name, 0.034, 0.20, (loc[0], loc[1], loc[2] + 0.10), mb, parent, seg=16)
    cyl(name + 'c', 0.018, 0.035, (loc[0], loc[1], loc[2] + 0.217), mc, parent, seg=12)


def boots(name, parent, loc, rot=0.0, col='151515'):
    e = empty(name, loc, parent); e.rotation_euler = (0, 0, rot)
    mb = mat('boot_' + col, hx(col), rough=0.35)
    ms = mat('boot_sole', (0.75, 0.75, 0.72), rough=0.6)
    for sx in (-1, 1):
        box(name + 'u%d' % sx, (0.10, 0.27, 0.07), (sx * 0.065, 0, 0.045), mb, e, bevel=0.03)
        box(name + 's%d' % sx, (0.095, 0.28, 0.015), (sx * 0.065, 0, 0.008), ms, e, bevel=0.005)
    return e


# ----------------------------------------------------------------- STADION (plan_stadion.md)
def _mesh_boxes(name, items, mats, parent):
    """items: (cx,cy,cz,sx,sy,sz,mat_index) -> jedan mesh s više materijala (brzo za hiljade sjedišta)"""
    import numpy as np
    it = np.asarray(items, dtype=np.float32).reshape(-1, 7)
    n = len(it)
    cube = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], np.float32) * 0.5
    fq = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], np.int32)
    V = (cube[None] * it[:, None, 3:6] + it[:, None, 0:3]).reshape(-1, 3)
    F = (fq[None] + (np.arange(n, dtype=np.int32) * 8)[:, None, None]).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    try:
        me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32))
    except Exception:
        pass
    me.polygons.foreach_set('material_index', np.repeat(it[:, 6].astype(np.int32), 6))
    me.update(); me.validate()
    o = f3d._obj(name, me, (0, 0, 0), None, parent)
    for m in mats:
        me.materials.append(m)
    return o


def _fast(name, items, m, parent):
    """kao sets._many_boxes ali brzo za hiljade kutija"""
    return _mesh_boxes(name, [tuple(b) + (0,) for b in items], [m], parent)


def _beam(bm, a, b, w, h):
    """greda od tačke a do b (presjek w x h), u bmesh"""
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    d = b - a
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d.length, h), verts=g['verts'])
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q.to_matrix(), verts=g['verts'])
    bmesh.ops.translate(bm, vec=(a + b) / 2, verts=g['verts'])


def grass_mat(name='pitch', stripe=5.0, light='5E8A22', dark='4B7419', tile=2.0, axis=0):
    """trava: ChatGPT tekstura x pokošene pruge (svijetla/tamna) + sitan bump"""
    k = ('grass', name, stripe)
    if k in _M:
        return _M[k]
    import svijet
    m, nt, N, L, b = _new(name)
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0 / tile,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    tx = N.new('ShaderNodeTexImage'); tx.image = svijet.img('tex_trava_s')
    L.new(mp.outputs['Vector'], tx.inputs['Vector'])
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = stripe * 2
    L.new(sp.outputs[axis], dv.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(dv.outputs[0], fr.inputs[0])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
    L.new(fr.outputs[0], gt.inputs[0])
    st = N.new('ShaderNodeMix'); st.data_type = 'RGBA'
    st.inputs['A'].default_value = hx(light) + (1,); st.inputs['B'].default_value = hx(dark) + (1,)
    L.new(gt.outputs[0], st.inputs['Factor'])
    bw = N.new('ShaderNodeRGBToBW'); L.new(tx.outputs['Color'], bw.inputs[0])            # samo svjetlina teksture (detalj vlati)
    nr = N.new('ShaderNodeMath'); nr.operation = 'DIVIDE'; nr.inputs[1].default_value = 0.30
    L.new(bw.outputs[0], nr.inputs[0])
    mu = N.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'
    L.new(st.outputs['Result'], mu.inputs[0]); L.new(nr.outputs[0], mu.inputs['Scale'])
    L.new(mu.outputs['Vector'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    b.inputs['Specular IOR Level'].default_value = 0.25
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.003
    L.new(tx.outputs['Color'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m.diffuse_color = hx(light) + (1,)
    _M[k] = m
    return m


def crowd_cards(name, spots, parent, atlas='publika_01', seed=1):
    """spots: [(x, y, z, 'stand'|'sit')] -> jedan mesh kartica (lice prema -Y), UV u nasumičnu ćeliju atlasa 4x4.
    Atlas: lib\\ai_slike\\<atlas>_rgba.png + <atlas>.json (okviri ćelija, pravi ih alati\\publika.py)."""
    import json, os, svijet
    js = os.path.join(svijet.D, atlas + '.json')
    if not os.path.exists(js):
        return None
    cells = json.load(open(js))
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name)
    vs, fs, uvs = [], [], []
    for x, y, z, kind in spots:
        c = cells[rnd.randrange(len(cells))]
        u0, v0, u1, v1 = c['uv']
        h = rnd.uniform(1.60, 1.90)
        w = h * c['aspect']
        if kind == 'sit':                     # sjedi: ista kartica spuštena, noge nestanu iza reda ispred
            z -= 0.45
        a = rnd.uniform(-0.2, 0.2)
        dx, dy = math.cos(a) * w / 2, math.sin(a) * w / 2
        i = len(vs)
        vs += [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h)]
        fs.append((i, i + 1, i + 2, i + 3))
        if rnd.random() < 0.5:                # ogledalo radi raznolikosti
            u0, u1 = u1, u0
        uvs += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    me.from_pydata(vs, [], fs)
    ul = me.uv_layers.new()
    for li, lp in enumerate(me.loops):
        ul.data[li].uv = uvs[lp.vertex_index]
    o = f3d._obj(name, me, (0, 0, 0), None, parent)
    k = ('crowd', atlas)
    if k not in _M:
        m, nt, N, L, b = _new('crowd_' + atlas)
        tx = N.new('ShaderNodeTexImage'); tx.image = svijet.img(atlas + '_rgba'); tx.image.alpha_mode = 'STRAIGHT'
        L.new(tx.outputs['Color'], b.inputs['Base Color']); L.new(tx.outputs['Alpha'], b.inputs['Alpha'])
        b.inputs['Roughness'].default_value = 0.85; b.inputs['Specular IOR Level'].default_value = 0.15
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
        _M[k] = m
    me.materials.append(_M[k])
    return o


def sky(strength=0.2, sun_dir=(-0.86, -0.33, 0.39), sun_col='FFA75A', sun_strength=5.5, sun_obj=None):
    """Nishita nebo + sunce iz smjera sun_dir (vektor PREMA suncu)"""
    from mathutils import Vector
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new('World'); s.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    d = Vector(sun_dir).normalized()
    try:
        sk = nt.nodes.new('ShaderNodeTexSky')
        for t in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
            try:
                sk.sky_type = t; break
            except Exception:
                pass
        sk.sun_elevation = math.asin(d.z); sk.sun_rotation = math.atan2(d.x, d.y) % (2 * PI)
        try:
            sk.sun_disc = False
        except Exception:
            pass
        try:
            sk.dust_density = 1.5
        except Exception:
            pass
        nt.links.new(sk.outputs['Color'], bg.inputs['Color'])
    except Exception as ex:
        print('sky', ex)
    bg.inputs['Strength'].default_value = strength
    so = sun_obj
    if so is None:
        sd = bpy.data.lights.new('SunS', 'SUN'); so = bpy.data.objects.new('SunS', sd); s.collection.objects.link(so)
    so.data.energy = sun_strength; so.data.color = hx(sun_col); so.data.angle = math.radians(0.7)
    so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return so


def stadion(S, length=112.0, rows=32, crowd='publika_03', occupancy=0.96, seats='A5232C', hoard='14243D', seed=5,
            sun=True, cams=True, fans3d=None):
    """Tribina uz uzdužnu liniju + rub terena. X uz liniju (0 = centar), y=0 aut-linija, +Y u tribinu.
    Kamera sa skice: S.p(0, -7.5, 1.6), 35 mm (horizontalno), gleda u tribinu."""
    rnd = random.Random(seed)
    e = empty('std', (0, 0, 0), S.root)          # lokalno u odnosu na S.root (S.p bi dao duplo pomjeranje)
    RD, RR, Y0, Z0 = 0.80, 0.36, 5.80, 1.20
    conc = tiles('std_conc', hx('96938C'), hx('8E8B84'), hx('7A776F'), 8.0, 0.8, 0.01, 'XY', rough=0.88, mrough=0.95, bump=0.2, var=0.8)
    concw = tiles('std_concw', hx('AAA69E'), hx('A39F97'), hx('8E8A82'), 8.0, 1.2, 0.01, 'XZ', rough=0.82, mrough=0.95, bump=0.2, var=0.8)
    frontw = mat('std_frontw', hx('2A2E36'), rough=0.6)                                    # prednji zid taman kao reklame
    seat_m = mat('std_seat', hx(seats), rough=0.4); seat_m2 = mat('std_seat2', hx(seats, 0.82), rough=0.45)
    yel = mat('std_yellow', hx('E8BC28'), rough=0.72)
    galv = mat('std_galv', hx('A8AAAC'), rough=0.38, metal=1.0)
    steel = mat('std_steel', hx('45494D'), rough=0.55, metal=0.7)
    roofu = mat('std_roofu', hx('505152'), rough=0.75, metal=0.5)
    led = tiles('std_led', hx(hoard), hx(hoard, 0.92), hx(hoard, 0.55), 0.012, 0.012, 0.002, 'XZ', rough=0.45, mrough=0.6, bump=0.0, var=0.3)
    ledf = mat('std_ledf', hx('222426'), rough=0.65)
    asph = f3d.pbr('asphalt', tile=3.0, tint=(0.8, 0.8, 0.78))
    white = mat('std_line', hx('F1F2E8'), rough=0.7)
    glass = mat('std_glass', hx('C5D2D7'), rough=0.12, metal=0.3)

    # teren + linije + travnati pojas do reklama
    box('std_pitch', (140, 80, 0.1), (0, -34, -0.05), grass_mat('pitch'), e, bevel=0)
    box('std_runoff', (length, 3.0, 0.1), (0, 1.5, -0.05), grass_mat('pitch'), e, bevel=0)
    box('std_touch', (105, 0.12, 0.004), (0, -0.06, 0.002), white, e, bevel=0)
    box('std_half', (0.12, 68, 0.004), (0, -34, 0.002), white, e, bevel=0)
    box('std_walk', (length, 2.10, 0.1), (0, 4.25, -0.04), asph, e, bevel=0)
    # LED reklame (moduli 3 m)
    nmod = int(length / 3.0)
    for i in range(nmod):
        x = (i - (nmod - 1) / 2) * 3.0
        box('std_led%d' % i, (2.995, 0.02, 0.86), (x, 3.0, 0.47), led, e, bevel=0)
    box('std_ledbox', (length, 0.18, 0.90), (0, 3.11, 0.45), ledf, e, bevel=0.01)

    # terase + prednji zid
    ter = [(0, Y0 + r * RD, (Z0 + r * RR) / 2, length, RD, Z0 + r * RR) for r in range(rows)]
    _fast('std_terr', ter, conc, e)
    box('std_front', (length, 0.20, Z0), (0, Y0 - 0.42, Z0 / 2), frontw, e, bevel=0)
    zt = Z0 + rows * RR
    ytop = Y0 + rows * RD
    box('std_conc_top', (length, 4.0, 0.2), (0, ytop + 1.6, zt), conc, e, bevel=0)
    box('std_rear', (length, 0.25, 17.5), (0, ytop + 3.7, 8.75), concw, e, bevel=0)
    for sx in (-1, 1):
        box('std_end%d' % sx, (0.2, ytop + 4 - Y0, 15.0), (sx * (length / 2 + 0.1), (Y0 + ytop + 4) / 2, 7.5), concw, e, bevel=0)
    # prozori gore na zadnjem zidu
    _fast('std_win', [(x, ytop + 3.56, zt + 2.2, 2.8, 0.04, 1.8) for x in range(-54, 55, 4)], glass, e)

    # stepenice (prolazi) + sjedišta + publika
    AX = [-52, -39, -26, -13, 0, 13, 26, 39, 52]
    AW = 1.40
    steps, nos = [], []
    for ax in AX:
        for r in range(rows):
            y, z = Y0 + r * RD, Z0 + r * RR
            steps.append((ax, y + RD / 4, z + RR / 4, AW, RD / 2, RR / 2))             # međustepenik u zadnjoj polovini reda
            nos.append((ax, y - RD / 2 + 0.03, z + 0.003, AW, 0.055, 0.008))           # žuti rub: prednja ivica reda
            nos.append((ax, y + 0.03, z + RR / 2 + 0.003, AW, 0.055, 0.008))           # i međustepenika
    _fast('std_steps', steps, conc, e)
    _fast('std_nosing', nos, yel, e)
    seat_items, spots, fans = [], [], []
    n = int(length / 0.51)
    for r in range(rows):
        y, z = Y0 + r * RD, Z0 + r * RR
        for k in range(n):
            x = -length / 2 + 0.3 + k * 0.51
            if any(abs(x - ax) < AW / 2 + 0.2 for ax in AX):
                continue
            mi = 1 if rnd.random() < 0.05 else 0
            seat_items.append((x, y + 0.02, z + 0.43, 0.46, 0.42, 0.045, mi))
            seat_items.append((x, y + 0.24, z + 0.62, 0.46, 0.055, 0.37, mi))
            seat_items.append((x, y + 0.10, z + 0.21, 0.035, 0.30, 0.42, 2))
            if fans3d and fans3d[0] <= x <= fans3d[1] and r < fans3d[2]:          # mjesto za pravog 3D navijača (krupni kadar)
                fans.append((x + rnd.uniform(-0.05, 0.05), y - 0.05, z))       # lokalno u setu: actor.at(f, x, y, 0, z=z)
            elif rnd.random() < occupancy:
                spots.append((x + rnd.uniform(-0.06, 0.06), y - 0.12 + rnd.uniform(-0.04, 0.04), z,
                              'stand' if rnd.random() < 0.8 else 'sit'))
    _mesh_boxes('std_seats', seat_items, [seat_m, seat_m2, steel], e)
    cr = crowd_cards('std_crowd', spots, e, crowd, seed) if crowd else None
    if cr is None and crowd:
        print('stadion: nema atlasa', crowd, '-> bez publike')

    # ograda ispred prvog reda (stubovi svakih 1,6 m, dvije prečke)
    bm = bmesh.new()
    for i in range(int(length / 1.6) + 1):
        x = -length / 2 + i * 1.6
        _beam(bm, (x, Y0 - 0.38, Z0), (x, Y0 - 0.38, Z0 + 1.1), 0.042, 0.042)
    for zz in (1.55, 2.25):
        _beam(bm, (-length / 2, Y0 - 0.38, zz), (length / 2, Y0 - 0.38, zz), 0.042, 0.042)
    for ax in AX:                                      # rukohvati uz prolaze
        for sx in (-1, 1):
            _beam(bm, (ax + sx * AW / 2, Y0, Z0 + 1.0), (ax + sx * AW / 2, ytop, zt + 1.0), 0.042, 0.042)
    me = bpy.data.meshes.new('std_rail'); bm.to_mesh(me); bm.free()
    f3d._obj('std_rail', me, (0, 0, 0), galv, e)

    # krov (konzola): pokrov, rešetke svakih 8 m, stubovi pozadi, fasada, reflektori
    yf, zf, yb, zb = 3.0, 14.5, ytop + 3.6, 17.5
    rf = bpy.data.meshes.new('std_roof')
    rf.from_pydata([(-57, yf, zf), (57, yf, zf), (57, yb, zb), (-57, yb, zb)], [], [(0, 1, 2, 3)])
    ro = f3d._obj('std_roof', rf, (0, 0, 0), roofu, e)
    sm = ro.modifiers.new('deb', 'SOLIDIFY'); sm.thickness = 0.08
    bm = bmesh.new()
    for i in range(-7, 8):
        x = i * 8.0
        _beam(bm, (x, yf, zf - 0.3), (x, yb, zb - 0.3), 0.30, 0.30)                       # gornji pojas
        _beam(bm, (x, yb - 8, zb - 2.6), (x, yb, zb - 2.7), 0.30, 0.30)                    # donji pojas (pozadi dublje)
        _beam(bm, (x, yf + 6, zf - 0.6), (x, yb - 8, zb - 2.6), 0.30, 0.30)
        for t in range(1, 8):
            ya = yf + t * 4.0
            za = zf + (zb - zf) * (ya - yf) / (yb - yf) - 0.3
            dz = 0.3 + 2.3 * max(0.0, (ya - yf - 6) / (yb - yf - 6))
            _beam(bm, (x, ya, za), (x, ya + 2.0, za - dz), 0.15, 0.15)
        _beam(bm, (x, yb - 0.4, 0), (x, yb - 0.4, zb), 0.65, 0.65)                         # stub
    for t in range(int((yb - yf) / 2.0)):                                                  # podrožnice
        ya = yf + 0.5 + t * 2.0
        za = zf + (zb - zf) * (ya - yf) / (yb - yf) - 0.12
        _beam(bm, (-57, ya, za), (57, ya, za), 0.12, 0.20)
    me = bpy.data.meshes.new('std_truss'); bm.to_mesh(me); bm.free()
    f3d._obj('std_truss', me, (0, 0, 0), steel, e)
    box('std_fascia', (114, 0.15, 0.5), (0, yf, zf - 0.25), mat('std_fasc', hx('777D82'), rough=0.45, metal=0.8), e, bevel=0)
    fl = []
    for i in range(-7, 8):
        for j in range(4):
            fl.append((i * 8.0 - 0.75 + j * 0.5, yf + 0.2, zf - 0.75, 0.45, 0.30, 0.25))
    _fast('std_flood', fl, mat('std_floodm', (0.12, 0.12, 0.13), rough=0.5, metal=0.5), e)

    so = sky() if sun else None
    out = dict(sun=so, rows=(Y0, Z0, RD, RR), top=(ytop, zt), fans3d=fans)
    if cams:
        out['cams'] = [(S.p(-2.0, -4.0, 1.6), S.p(1.0, 12.0, 6.0), 50),
                       (S.p(-4.0, -3.0, 1.5), S.p(3.0, 12.0, 4.5), 50, 6.0, 2.8),
                       (S.p(8.0, -14.0, 1.7), S.p(-6.0, 10.0, 6.5), 24)]
    return out


# ----------------------------------------------------------------- SVLAČIONICA (plan_svlacionica.md)
def svlacionica(S, shirt='AF1C27', trim='ECE8DF', bays=12, empty_bays=(), side_benches=True, front_wall=True, seed=3):
    """Engleska svlačionica 2000-ih: 8,4 x 5,8 x 2,8 m. Zadnji zid na y=0, soba ide do y=-5,8.
    Kamera kao na skici: S.p(0, -3.4..-4.4, 1.6) gleda prema +Y, 35 mm.
    Vraća dict sa tačkama (sjedišta, sredina sobe) za postavljanje likova."""
    rnd = random.Random(seed)
    e = empty('svl', (0, 0, 0), S.root)
    W, D, H = 8.40, 5.80, 2.80
    Y = lambda y: -y                                                                    # skica: Y prema kameri
    floor = tiles('svl_floor', hx('746C64'), hx('6A625A'), hx('968E82'), 0.6, 0.6, 0.004, 'XY', rough=0.45, mrough=0.95, bump=0.3)
    walls = tiles('svl_block', hx('DED5C3'), hx('D6CDBA'), hx('CFC6B4'), 0.4, 0.2, 0.006, 'XZ', offset=0.5, rough=0.85, mrough=0.95, bump=0.5, var=0.6)
    wallsY = tiles('svl_blockY', hx('DED5C3'), hx('D6CDBA'), hx('CFC6B4'), 0.4, 0.2, 0.006, 'YZ', offset=0.5, rough=0.85, mrough=0.95, bump=0.5, var=0.6)
    ceil = tiles('svl_ceil', hx('E4DFD5'), hx('E0DBD0'), hx('B9B6B0'), 0.6, 0.6, 0.015, 'XY', rough=0.9, mrough=0.4, bump=0.2, var=0.2)
    oak = wood('svl_oak', 'AD7942', 'XZ', True)
    oak_s = wood('svl_oak_side', 'AD7942', 'YZ', True)
    seat = wood('svl_bench', 'BA8951', 'XY', False, rough=0.35)
    steel = mat('svl_steel', hx('929698'), rough=0.4, metal=1.0)
    hook = mat('svl_hook', hx('B6BABD'), rough=0.28, metal=1.0)
    rub = mat('svl_rubber', hx('302F2D'), rough=0.85)

    box('svl_floor', (W, D, 0.2), (0, Y(2.9), -0.10), floor, e, bevel=0)
    box('svl_wb', (W, 0.2, H), (0, Y(-0.10), H / 2), walls, e, bevel=0)
    for sx in (-1, 1):
        box('svl_ws%d' % sx, (0.2, D, H), (sx * 4.30, Y(2.9), H / 2), wallsY, e, bevel=0)
        box('svl_sks%d' % sx, (0.03, D, 0.12), (sx * 4.185, Y(2.9), 0.06), rub, e, bevel=0)
    box('svl_ceil', (W, D, 0.1), (0, Y(2.9), H + 0.05), ceil, e, bevel=0)
    box('svl_skb', (W, 0.03, 0.12), (0, Y(0.015), 0.06), rub, e, bevel=0)
    if front_wall:                          # zid iza kamere s vratima (za kontra kadrove)
        dx = 2.80
        box('svl_wf1', (dx - 0.5 + 4.2, 0.2, H), ((-4.2 + dx - 0.5) / 2, Y(5.9), H / 2), walls, e, bevel=0)
        box('svl_wf2', (4.2 - dx - 0.5, 0.2, H), ((dx + 0.5 + 4.2) / 2, Y(5.9), H / 2), walls, e, bevel=0)
        box('svl_wf3', (1.0, 0.2, H - 2.1), (dx, Y(5.9), 2.1 + (H - 2.1) / 2), walls, e, bevel=0)
        dr = box('svl_door', (0.96, 0.05, 2.08), (dx + 0.30, Y(5.80) - 0.30, 1.04), wood('svl_doorw', '946B42', 'XZ'), e, bevel=0.01)
        dr.rotation_euler = (0, 0, 0.6)                                                  # pritvorena vrata
        cyl('svl_handle', 0.012, 0.13, (dx - 0.1, Y(5.83), 1.05), hook, e, rot=(0, PI / 2, 0), seg=10)
        # hodnik iza vrata (da otvor nije crna rupa)
        box('svl_cor_f', (3.0, 3.0, 0.1), (dx, Y(7.5), -0.05), floor, e, bevel=0)
        box('svl_cor_b', (3.0, 0.2, H), (dx, Y(9.0), H / 2), walls, e, bevel=0)
        for sx in (-1, 1):
            box('svl_cor_s%d' % sx, (0.2, 3.0, H), (dx + sx * 1.5, Y(7.5), H / 2), wallsY, e, bevel=0)
        box('svl_cor_c', (3.0, 3.0, 0.1), (dx, Y(7.5), H + 0.05), ceil, e, bevel=0)
        f3d.area('svl_cor_l', S.p(dx, Y(7.5), H - 0.1), 60, 1.0, color=(1.0, 0.95, 0.88), target=S.p(dx, Y(7.5), 0))

    # ormarići (12 polja po 0,67 m)
    BAY = 0.67
    xs = [(i - (bays - 1) / 2) * BAY for i in range(bays)]
    sets_many = __import__('sets')._many_boxes
    sets_many('svl_panels', [(x, Y(0.025), 1.125, 0.67, 0.05, 2.25) for x in xs], oak, e)
    sets_many('svl_divs', [(x - 0.335, Y(0.24), 1.125, 0.025, 0.48, 2.25) for x in xs] + [(xs[-1] + 0.335, Y(0.24), 1.125, 0.025, 0.48, 2.25)], oak_s, e)
    for x in xs:                                                                       # police i vrh s malim zaobljenjem
        box('svl_shelf', (0.645, 0.48, 0.035), (x, Y(0.24), 1.90), oak, e, bevel=0.003)
    box('svl_cap', (bays * BAY + 0.03, 0.50, 0.035), (0, Y(0.25), 2.235), oak, e, bevel=0.004)
    box('svl_upper', (W, 0.02, H - 2.25), (0, Y(0.0), 2.25 + (H - 2.25) / 2), walls, e, bevel=0)
    sets_many('svl_plates', [(x, Y(0.058), 1.70, 0.09, 0.012, 0.045) for x in xs], hook, e)
    sets_many('svl_labels', [(x, Y(0.056), 1.80, 0.09, 0.01, 0.035) for x in xs], mat('svl_label', (0.62, 0.62, 0.6), rough=0.35, metal=0.8), e)
    for i, x in enumerate(xs):
        cyl('svl_hook%d' % i, 0.008, 0.08, (x, Y(0.10), 1.68), hook, e, rot=(PI / 2, 0, 0), seg=8)
        if i in empty_bays:
            continue
        hanging_shirt('svs%02d' % i, hx(shirt), hx(trim), e, (x + rnd.uniform(-0.01, 0.01), Y(0.16), 1.66), seed=i + seed)
        towel_stack('svt%02d' % i, e, (x, Y(0.24), 1.918), n=2, col=('E4DED0', shirt)[i % 2], seed=i)
        fs = box('svsh%02d' % i, (0.32, 0.26, 0.05), (x + rnd.uniform(-0.03, 0.03), Y(0.30), 0.485), cloth('shirt_%.3f' % hx(shirt)[0], hx(shirt)), e, bevel=0.018)
        fs.rotation_euler = (0, 0, rnd.uniform(-0.05, 0.05))
        box('svsh%02dt' % i, (0.33, 0.02, 0.052), (x, Y(0.30) + 0.12, 0.485), cloth('trim', hx(trim)), e, bevel=0.008)

    # klupa
    box('svl_seat', (bays * BAY, 0.64, 0.04), (0, Y(0.32), 0.44), seat, e, bevel=0.003)
    box('svl_shoe', (bays * BAY, 0.50, 0.035), (0, Y(0.27), 0.10), seat, e, bevel=0.003)
    box('svl_under', (bays * BAY, 0.03, 0.46), (0, Y(0.06), 0.23), oak, e, bevel=0)
    sets_many('svl_legs', [(x - 0.335, Y(0.52), 0.21, 0.05, 0.05, 0.42) for x in xs[::2]] + [(xs[-1] + 0.335, Y(0.52), 0.21, 0.05, 0.05, 0.42)], steel, e)
    if side_benches:
        for sx in (-1, 1):
            box('svl_sseat%d' % sx, (0.54, 3.50, 0.04), (sx * 3.93, Y(3.10), 0.44), seat, e, bevel=0.003)
            sets_many('svl_slegs%d' % sx, [(sx * 3.93, Y(1.5 + k * 1.1), 0.21, 0.05, 0.05, 0.42) for k in range(4)], steel, e)
            box('svl_sback%d' % sx, (0.03, 3.5, 0.7), (sx * 4.185, Y(3.10), 0.85), oak_s, e, bevel=0)
            for k in range(5):
                cyl('svl_shook%d_%d' % (sx, k), 0.008, 0.08, (sx * 4.15, Y(1.6 + k * 0.7), 1.68), hook, e, rot=(0, PI / 2, 0), seg=8)

    # detalji
    for k in range(4):
        boots('svb%d' % k, e, (xs[1 + k * 3] + rnd.uniform(-0.1, 0.1), Y(0.30), 0.118), rnd.uniform(-0.25, 0.25),
              col=('151515', 'F0F0F0', '151515', '1C2A6B')[k])
    for k in range(6):
        bottle('svbt%d' % k, e, (rnd.uniform(-3.6, 3.6), Y(rnd.uniform(0.45, 0.58)), 0.46), seed=k)
    for sx in (-1, 1):
        cyl('svl_bin%d' % sx, 0.15, 0.50, (sx * 3.75, Y(5.10), 0.25), mat('svl_bin', (0.06, 0.06, 0.065), rough=0.5), e, seg=24)
        box('svl_sock%d' % sx, (0.02, 0.08, 0.08), (sx * 4.19, Y(2.2), 0.45), mat('svl_socket', (0.85, 0.84, 0.8), rough=0.4), e, bevel=0.004)
    box('svl_vent', (0.60, 0.60, 0.02), (0.90, Y(2.10), H - 0.01), mat('svl_ventm', (0.7, 0.7, 0.68), rough=0.5, metal=0.6), e, bevel=0)
    sets_many('svl_ventslats', [(0.90 - 0.27 + k * 0.06, Y(2.10), H - 0.025, 0.02, 0.56, 0.01) for k in range(10)], mat('svl_ventd', (0.25, 0.25, 0.25), rough=0.6), e)
    cyl('svl_smoke', 0.05, 0.03, (0, Y(2.9), H - 0.015), mat('svl_smokem', (0.92, 0.92, 0.9), rough=0.5), e, seg=20)

    # svjetla: 4 plafonske ploče (vidljive) + key/fill/bounce
    diff = mat('svl_diffuser', hx('FFF1DC'), rough=0.3, emit=5.0)
    for sx in (-1, 1):
        for yy in (1.50, 4.20):
            box('svl_lamp', (1.20, 0.60, 0.03), (sx * 2.10, Y(yy), H - 0.015), diff, e, bevel=0)
            L_ = f3d.area('svl_ar', S.p(sx * 2.10, Y(yy), H - 0.05), 110, 1.0, color=(1.0, 0.80, 0.60), target=S.p(sx * 2.10, Y(yy), 0))
            L_.data.shape = 'RECTANGLE'; L_.data.size = 1.2; L_.data.size_y = 0.6
            f3d.area('svl_up', S.p(sx * 2.10, Y(yy), 1.2), 45, 2.5, color=(1.0, 0.84, 0.66), target=S.p(sx * 2.10, Y(yy), H))   # odbijeno s poda na plafon
    f3d.area('svl_key', S.p(-2.50, Y(3.50), 2.40), 190, 1.5, color=(1.0, 0.86, 0.70), target=S.p(0, Y(1.0), 1.3))
    f3d.area('svl_fill', S.p(2.50, Y(3.50), 2.20), 45, 1.5, color=(1.0, 0.93, 0.84), target=S.p(0, Y(1.0), 1.3))
    f3d.area('svl_bounce', S.p(0, Y(0.90), 2.55), 25, 2.0, color=(1.0, 0.84, 0.66), target=S.p(0, Y(0.2), 1.0))
    return dict(seat=[S.p(x, Y(0.42), 0.46) for x in xs], mid=S.p(0, Y(2.6), 0), cam=S.p(0, Y(3.4), 1.6))


# ----------------------------------------------------------------- zajedničko
class _Sub:
    """pod-set okrenut za 180° (za stadion koji se vidi kroz otvor): lokalno (x, y) -> S.p(ox - x, oy - y)"""
    def __init__(self, S, parent, ox, oy, name):
        self.root = empty(name, (ox, oy, 0), parent)
        self.root.rotation_euler = (0, 0, PI)
        self._S, self._o = S, (ox, oy)

    def p(self, x, y, z):
        return self._S.p(self._o[0] - x, self._o[1] - y, z)


def overcast(col='CDD2D7', strength=1.6):
    """oblačno nebo bez sunca (kancelarija, trening)"""
    w = bpy.context.scene.world
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
    bg.inputs['Color'].default_value = hx(col) + (1,); bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])


def tree(name, parent, loc, h, seed=1):
    """listopadno drvo za daljinu (kao na skici): deblo, 3-4 grane, krošnja od 6-9 grudvi"""
    rnd = random.Random(seed)
    trunk = mat('tr_bark', hx('3E342B'), rough=0.9)
    leaf = mat('tr_leaf%d' % (seed % 4), hx(('56603A', '4C5733', '626A42', '5A5E3E')[seed % 4]), rough=0.9)
    x, y, z = loc
    th = h * 0.42
    cyl(name + '_t', 0.06 + h * 0.018, th, (x, y, z + th / 2), trunk, parent, seg=7, r2=0.04 + h * 0.012)
    for k in range(rnd.randint(3, 4)):                                                   # grane koso gore
        a = rnd.uniform(0, 2 * PI); tilt = rnd.uniform(0.45, 0.8)
        bl = h * rnd.uniform(0.28, 0.38)
        cx, cy = math.sin(a) * math.sin(tilt) * bl / 2, -math.cos(a) * math.sin(tilt) * bl / 2
        cyl(name + '_b%d' % k, 0.03 + h * 0.006, bl, (x + cx, y + cy, z + th * 0.85 + math.cos(tilt) * bl / 2), trunk, parent,
            rot=(tilt, 0, a), seg=5, r2=0.02)
    cw = h * 0.34
    for k in range(rnd.randint(6, 9)):                                                   # nepravilna krošnja
        a = rnd.uniform(0, 2 * PI); d = rnd.uniform(0, cw * 0.65)
        r = cw * rnd.uniform(0.45, 0.70)
        f3d.sphere(name + '_c%d' % k, r, (x + math.cos(a) * d, y + math.sin(a) * d, z + h * rnd.uniform(0.62, 0.85)), leaf, parent,
                   scale=(1.0, 1.0, rnd.uniform(0.75, 0.95)), seg=8)


def lathe(name, prof, loc, m, parent, seg=40):
    """tijelo okretanja: prof = [(r, z), ...] odozdo prema gore"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for r, zz in prof:
        rings.append([bm.verts.new((r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg), zz)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return f3d._obj(name, me, loc, m, parent)


def arc_tube(name, R, r, a0, a1, loc, m, parent, rot=(0, 0, 0), seg=16, rs=8):
    """luk cijevi (ručka pehara): poluprečnik R, debljina r, ugao a0..a1 u ravni XZ"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg
        cx, cz = R * math.cos(a), R * math.sin(a)
        ring = []
        for j in range(rs):
            b = 2 * PI * j / rs
            ring.append(bm.verts.new((cx + r * math.cos(b) * math.cos(a), r * math.sin(b), cz + r * math.cos(b) * math.sin(a))))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        for j in range(rs):
            bm.faces.new((A[j], A[(j + 1) % rs], B[(j + 1) % rs], B[j]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = f3d._obj(name, me, loc, m, parent)
    o.rotation_euler = rot
    return o


# ----------------------------------------------------------------- TUNEL (plan_tunel_kancelarija.md, A)
def tunel(S, length=12.0, stadium=True, sun=True, cams=True):
    """Tunel za izlazak igrača: 3,2 x 12 x 2,6 m. Izlaz na teren na y=0, tunel ide prema +Y (prema kameri).
    Kamera sa skice: S.p(0, 10.5, 1.6) gleda prema -Y, 35 mm. Kroz otvor: teren + suprotna tribina (stadion modul)."""
    e = empty('tun', (0, 0, 0), S.root)
    W, H, L = 3.20, 2.60, length
    cream = tiles('tun_cream', hx('D5C6A7'), hx('D0C1A2'), hx('BFAF90'), 0.4, 0.2, 0.006, 'YZ', offset=0.5, rough=0.30, mrough=0.9, bump=0.5, var=0.6)
    red = tiles('tun_red', hx('862C28'), hx('802A26'), hx('6A221F'), 0.4, 0.2, 0.006, 'YZ', offset=0.5, rough=0.42, mrough=0.85, bump=0.5, var=0.5)
    creamX = tiles('tun_creamX', hx('D5C6A7'), hx('D0C1A2'), hx('BFAF90'), 0.4, 0.2, 0.006, 'XZ', offset=0.5, rough=0.48, mrough=0.9, bump=0.5, var=0.6)
    ceil = mat('tun_ceil', hx('9C7F55'), rough=0.6)
    rub = tiles('tun_floor', hx('242120'), hx('22201F'), hx('161514'), W + 0.6, 2.0, 0.003, 'XY', rough=0.26, mrough=0.9, bump=0.3, var=0.3)
    metal = mat('tun_metal', hx('A39E95'), rough=0.38, metal=0.9)
    frame = mat('tun_frame', hx('702520'), rough=0.45, metal=0.6)
    diff = mat('tun_diff', hx('FFB868'), rough=0.3, emit=2.2)
    conc = tiles('tun_apron', hx('9A968E'), hx('948F87'), hx('7D7972'), 2.5, 1.5, 0.008, 'XY', rough=0.85, mrough=0.95, bump=0.2, var=0.7)
    concw = tiles('tun_facade', hx('A8A49C'), hx('A29E96'), hx('8C8880'), 6.0, 1.2, 0.01, 'XZ', rough=0.82, mrough=0.95, bump=0.2, var=0.8)

    box('tun_floor', (W, L, 0.16), (0, L / 2, -0.075), rub, e, bevel=0)              # vrh 0,005 (iznad trave stadiona)
    for sx in (-1, 1):
        xw = sx * (W / 2 + 0.125)
        box('tun_wr%d' % sx, (0.25, L, 1.05), (xw, L / 2, 0.525), red, e, bevel=0)
        box('tun_wc%d' % sx, (0.25, L, 1.55), (xw, L / 2, 1.05 + 0.775), cream, e, bevel=0)
        box('tun_sk%d' % sx, (0.02, L, 0.10), (sx * 1.59, L / 2, 0.05), metal, e, bevel=0)
        box('tun_rail%d' % sx, (0.015, L, 0.03), (sx * 1.592, L / 2, 1.05), metal, e, bevel=0)      # lajsna između boja
        cyl('tun_cond%d' % sx, 0.0125, L, (sx * 1.48, L / 2, 2.48), metal, e, rot=(PI / 2, 0, 0), seg=8)
        box('tun_up%d' % sx, (0.16, 0.25, 2.50), (sx * 1.48, 0.10, 1.25), frame, e, bevel=0.01)
    box('tun_ceil', (W + 0.5, L, 0.20), (0, L / 2, H + 0.10), ceil, e, bevel=0)
    box('tun_head', (3.12, 0.25, 0.20), (0, 0.10, 2.50), frame, e, bevel=0.01)
    # zadnji zid iza kamere s dvokrilnim vratima
    box('tun_back', (W + 0.5, 0.2, H), (0, L + 0.10, H / 2), creamX, e, bevel=0)
    dw = wood('tun_door', '5E4430', 'XZ')
    for sx in (-1, 1):
        box('tun_dr%d' % sx, (0.78, 0.05, 2.05), (sx * 0.40, L - 0.02, 1.025), dw, e, bevel=0.01)
        box('tun_push%d' % sx, (0.03, 0.03, 0.45), (sx * 0.08, L - 0.06, 1.05), metal, e, bevel=0.005)
    # svjetla: 6 traka
    for i, ly in enumerate([1, 3, 5, 7, 9, 11]):
        if ly > L:
            continue
        box('tun_fix%d' % i, (1.20, 0.10, 0.08), (0, ly, 2.56), metal, e, bevel=0.005)
        box('tun_lamp%d' % i, (1.14, 0.08, 0.01), (0, ly, 2.515), diff, e, bevel=0)
        A_ = f3d.area('tun_al%d' % i, S.p(0, ly, 2.50), 120, 1.0, color=(1.0, 0.55, 0.26), target=S.p(0, ly, 0))
        A_.data.shape = 'RECTANGLE'; A_.data.size = 1.2; A_.data.size_y = 0.1
    for k, uy in enumerate((2.5, 6.0, 9.5)):                                             # toplo odbijeno svjetlo na plafon i zidove
        f3d.area('tun_up%d' % k, S.p(0, uy, 0.6), 55, 2.0, color=(1.0, 0.62, 0.32), target=S.p(0, uy, 2.6))
    f3d.area('tun_day', S.p(0, -1.5, 2.5), 90, 3.0, color=(1.0, 0.95, 0.85), target=S.p(0, 6.0, 0.8))     # dnevno svjetlo ulazi kroz otvor
    f3d.area('tun_fill', S.p(-0.8, 11.5, 2.2), 40, 1.0, color=(1.0, 0.80, 0.60), target=S.p(0, 6.0, 1.3))
    # vani: plato, fasada oko otvora, bliža aut-linija
    box('tun_apron', (5.0, 3.0, 0.10), (0, -1.5, -0.04), conc, e, bevel=0)                         # vrh 0,01
    box('tun_fac_l', (8.0, 0.4, 4.2), (-1.60 - 4.0, -0.20, 2.1), concw, e, bevel=0)
    box('tun_fac_r', (8.0, 0.4, 4.2), (1.60 + 4.0, -0.20, 2.1), concw, e, bevel=0)
    box('tun_fac_t', (3.2, 0.4, 1.6), (0, -0.20, 2.6 + 0.8), concw, e, bevel=0)
    out = {}
    if stadium:
        sub = _Sub(S, e, 0.0, -71.06, 'tun_std')                                                     # daleka aut-linija na y=-71
        stadion(sub, rows=26, sun=False, cams=False)
        box('tun_touch', (105, 0.12, 0.004), (0, -3.06, 0.002), mat('std_line', hx('F1F2E8'), rough=0.7), e, bevel=0)
    if sun:
        out['sun'] = sky(strength=0.3, sun_strength=3.5)
    if cams:
        out['cams'] = [(S.p(0, 10.5, 1.6), S.p(0, 0, 1.35), 35),
                       (S.p(0.55, 5.5, 1.45), S.p(-0.15, -12.0, 1.3), 50, 4.0, 2.8),
                       (S.p(0.6, -5.5, 1.6), S.p(0, 6.0, 1.4), 35)]
    out['exit'] = S.p(0, 0.3, 0); out['mid'] = S.p(0, 6.0, 0)
    return out


# ----------------------------------------------------------------- KANCELARIJA (plan_tunel_kancelarija.md, B)
def kancelarija(S, seed=4, exterior=True, sky_on=True, cams=True):
    """Kancelarija menadžera: 5,4 x 5,8 x 2,7 m. Zid s prozorom na y=0, soba ide prema +Y (prema kameri).
    Kamera sa skice: P(0, 4.8, 1.6) gleda prema -Y, 35 mm. Menadžer sjedi na P(0, 1.05, 0) licem prema +Y."""
    rnd = random.Random(seed)
    e = empty('off', (0, 0, 0), S.root)
    e.scale = (-1, 1, 1)                     # plan gleda iz kamere: +X plana je lijevo na slici -> preslikaj
    P = lambda x, y, z: S.p(-x, y, z)
    W, D, H = 5.40, 5.80, 2.70
    walnut = wood('off_walnut', '85542E', 'XZ', False, rough=0.50)
    walnutT = wood('off_walnutT', '85542E', 'XY', False, rough=0.48)
    leather = mat('off_leather', hx('292827'), rough=0.42)
    carpet = f3d.pbr('carpet', tile=1.2, tint=(0.40, 0.33, 0.26))
    wallm = mat('off_wall', hx('9A8463'), rough=0.85)
    ceil = tiles('off_ceil', hx('BDAE95'), hx('B8A990'), hx('8F8471'), 0.6, 0.6, 0.012, 'XY', rough=0.9, mrough=0.5, bump=0.2, var=0.2)
    blind = mat('off_blind', hx('85827B'), rough=0.45, metal=0.5)
    wframe = mat('off_wframe', hx('48453F'), rough=0.55, metal=0.4)
    board = mat('off_board', hx('EEECE5'), rough=0.22)
    brass = mat('off_brass', hx('B08A48'), rough=0.30, metal=1.0)
    silver = mat('off_silver', hx('D0CCC4'), rough=0.18, metal=1.0)
    blot = mat('off_blotter', hx('303538'), rough=0.72)
    black = mat('off_black', hx('1B1B1C'), rough=0.5, metal=0.3)
    paper = mat('off_paper', hx('F1EEE6'), rough=0.8)
    glass = mat('off_glass', hx('F0F5F6'), rough=0.04, alpha=0.03)

    # prostorija
    box('off_floor', (W, D, 0.10), (0, D / 2, -0.05), carpet, e, bevel=0)
    for sx in (-1, 1):
        box('off_ws%d' % sx, (0.20, D, H), (sx * 2.80, D / 2, H / 2), wallm, e, bevel=0)
        box('off_skirt%d' % sx, (0.02, D, 0.08), (sx * 2.69, D / 2, 0.04), walnut, e, bevel=0)
    box('off_ceil', (W, D, 0.10), (0, D / 2, H + 0.05), ceil, e, bevel=0)
    # zid s prozorom (pravi otvor 3,7 x 1,4, od 0,98 do 2,38)
    z0, z1, ow = 0.98, 2.38, 3.70
    box('off_ww_b', (W, 0.2, z0), (0, -0.10, z0 / 2), wallm, e, bevel=0)
    box('off_ww_t', (W, 0.2, H - z1), (0, -0.10, z1 + (H - z1) / 2), wallm, e, bevel=0)
    for sx in (-1, 1):
        box('off_ww_s%d' % sx, ((W - ow) / 2, 0.2, z1 - z0), (sx * (ow / 2 + (W - ow) / 4), -0.10, (z0 + z1) / 2), wallm, e, bevel=0)
        box('off_wf_s%d' % sx, (0.05, 0.10, z1 - z0), (sx * (ow / 2 - 0.025), 0.0, (z0 + z1) / 2), wframe, e, bevel=0)
    box('off_wf_t', (ow, 0.10, 0.05), (0, 0.0, z1 - 0.025), wframe, e, bevel=0)
    box('off_mull', (0.06, 0.08, z1 - z0), (0, 0.02, (z0 + z1) / 2), wframe, e, bevel=0)
    box('off_sill', (3.80, 0.32, 0.04), (0, 0.12, 0.96), walnut, e, bevel=0.003)
    box('off_glass', (ow, 0.01, z1 - z0), (0, -0.02, (z0 + z1) / 2), glass, e, bevel=0)
    # roletne: 16 lamela (gornja polovina) + 3 vrpce
    for i in range(16):
        z = 2.35 - i * 0.044
        box('off_slat%02d' % i, (3.60, 0.045, 0.0015), (0, 0.13, z), blind, e, bevel=0,
            rot=(math.radians(20 + rnd.uniform(-2.5, 2.5)), 0, rnd.uniform(-0.004, 0.004)))
    box('off_head', (3.66, 0.06, 0.05), (0, 0.13, 2.375), blind, e, bevel=0.004)
    for cx in (-1.2, 0.0, 1.2):
        cyl('off_cord', 0.0015, 0.70, (cx, 0.13, 2.02), mat('off_cordm', hx('D8D4CA'), rough=0.8), e, seg=6)
    # zadnji zid s vratima (iza kamere) + hodnik
    dx = 1.70
    box('off_wb1', (dx - 0.45 + 2.7, 0.2, H), ((-2.7 + dx - 0.45) / 2, D + 0.10, H / 2), wallm, e, bevel=0)
    box('off_wb2', (2.7 - dx - 0.45, 0.2, H), ((dx + 0.45 + 2.7) / 2, D + 0.10, H / 2), wallm, e, bevel=0)
    box('off_wb3', (0.9, 0.2, H - 2.1), (dx, D + 0.10, 2.1 + (H - 2.1) / 2), wallm, e, bevel=0)
    dr = box('off_door', (0.90, 0.05, 2.08), (dx - 0.30, D - 0.30, 1.04), wood('off_doorw', '6E4A2C', 'XZ'), e, bevel=0.01)
    dr.rotation_euler = (0, 0, -0.55)
    box('off_cor_f', (2.4, 3.0, 0.1), (dx, D + 1.7, -0.05), carpet, e, bevel=0)
    box('off_cor_b', (2.4, 0.2, H), (dx, D + 3.2, H / 2), wallm, e, bevel=0)
    for sx in (-1, 1):
        box('off_cor_s%d' % sx, (0.2, 3.0, H), (dx + sx * 1.2, D + 1.7, H / 2), wallm, e, bevel=0)
    box('off_cor_c', (2.4, 3.0, 0.1), (dx, D + 1.7, H + 0.05), ceil, e, bevel=0)
    f3d.area('off_cor_l', P(dx, D + 1.7, H - 0.1), 50, 1.0, color=(1.0, 0.92, 0.82), target=P(dx, D + 1.7, 0))

    # namještaj
    box('off_cab', (4.10, 0.55, 0.90), (0, 0.32, 0.45), walnut, e, bevel=0.003)
    for i in range(4):                                                                      # fronte ormarića
        box('off_cabd%d' % i, (0.98, 0.01, 0.80), (-1.53 + i * 1.02, 0.60, 0.45), walnut, e, bevel=0.002)
        box('off_cabk%d' % i, (0.10, 0.02, 0.012), (-1.53 + i * 1.02, 0.61, 0.78), brass, e, bevel=0.002)
    box('off_desk', (2.25, 0.90, 0.06), (0, 1.80, 0.75), walnutT, e, bevel=0.003)
    box('off_modesty', (2.13, 0.04, 0.68), (0, 2.17, 0.36), walnut, e, bevel=0.003)
    for sx in (-1, 1):
        box('off_dside%d' % sx, (0.05, 0.85, 0.72), (sx * 1.065, 1.80, 0.36), walnut, e, bevel=0.003)
    box('off_drawers', (0.45, 0.70, 0.55), (-0.78, 1.70, 0.43), walnut, e, bevel=0.003)
    # stolica (kožna, okrenuta prema kameri)
    cyl('off_ch_base', 0.30, 0.04, (0, 1.05, 0.07), black, e, seg=5)
    cyl('off_ch_pole', 0.03, 0.36, (0, 1.05, 0.27), black, e, seg=12)
    box('off_ch_seat', (0.56, 0.54, 0.12), (0, 1.07, 0.50), leather, e, bevel=0.045)
    box('off_ch_back', (0.54, 0.12, 0.78), (0, 0.80, 0.98), leather, e, bevel=0.05, rot=(-0.12, 0, 0))
    box('off_ch_head', (0.44, 0.10, 0.16), (0, 0.76, 1.40), leather, e, bevel=0.045, rot=(-0.12, 0, 0))
    for sx in (-1, 1):
        box('off_ch_arm%d' % sx, (0.08, 0.40, 0.05), (sx * 0.33, 1.05, 0.70), leather, e, bevel=0.02)
        box('off_ch_armp%d' % sx, (0.03, 0.04, 0.16), (sx * 0.33, 1.10, 0.60), black, e, bevel=0.005)
    # police s knjigama
    bx, by = -2.48, 0.75
    shelves = []
    for z in (0.02, 0.55, 1.10, 1.65, 2.18):
        shelves.append((bx, by, z, 0.38, 1.30, 0.03, 0))
    for sy in (-1, 1):
        shelves.append((bx, by + sy * 0.635, 1.10, 0.38, 0.03, 2.20, 0))
    shelves.append((bx - 0.18, by, 1.10, 0.02, 1.30, 2.20, 0))
    books_cols = [mat('off_bk%d' % i, hx(c), rough=0.6) for i, c in enumerate(('6E2420', '1F2D4A', '2E4A2E', '8A7A5A', '3A3A3A', 'A89C80', '5A3A22'))]
    for z in (0.035, 0.585, 1.135, 1.685):
        y = by - 0.60
        while y < by + 0.58:
            bw = rnd.uniform(0.025, 0.06); bh = rnd.uniform(0.20, 0.30)
            if rnd.random() < 0.08:
                y += rnd.uniform(0.05, 0.15); continue
            tilt = rnd.random() < 0.06
            shelves.append((bx + rnd.uniform(-0.02, 0.03), y + bw / 2, z + bh / 2, rnd.uniform(0.16, 0.24), bw, bh, 1 + rnd.randrange(len(books_cols))))
            y += bw + 0.002
    _mesh_boxes('off_shelf', shelves, [walnut] + books_cols, e)
    # taktička tabla (bez teksta): okvir, linije terena, 22 magneta, stalak
    tx, ty, tz = 2.15, 0.85, 1.50
    box('off_board', (0.95, 0.04, 1.25), (tx, ty, tz), board, e, bevel=0.004, rot=(0, 0, -0.25))
    ln = mat('off_ln', hx('1A1A1A'), rough=0.5)
    import mathutils
    R = mathutils.Matrix.Rotation(-0.25, 3, 'Z')
    def bp(x, z):
        v = R @ mathutils.Vector((x, 0.024, z)); return (tx + v.x, ty + v.y, tz + v.z)
    lines = [(0, 0.52, 0.78, 0.006), (0, -0.52, 0.78, 0.006), (-0.39, 0, 0.006, 1.04), (0.39, 0, 0.006, 1.04), (0, 0, 0.78, 0.005),
             (0, 0.42, 0.36, 0.005), (0, -0.42, 0.36, 0.005), (-0.18, 0.47, 0.005, 0.10), (0.18, 0.47, 0.005, 0.10),
             (-0.18, -0.47, 0.005, 0.10), (0.18, -0.47, 0.005, 0.10)]
    for i, (lx, lz, w_, h_) in enumerate(lines):
        box('off_tl%02d' % i, (w_, 0.003, h_), bp(lx, lz), ln, e, bevel=0, rot=(0, 0, -0.25))
    cyl('off_tcirc', 0.09, 0.003, bp(0, 0), ln, e, rot=(PI / 2, 0, -0.25), seg=24)
    cyl('off_tcirc_in', 0.085, 0.004, bp(0, 0), board, e, rot=(PI / 2, 0, -0.25), seg=24)
    red, blue = mat('off_mr', hx('B3231E'), rough=0.3), mat('off_mb', hx('1E3E9C'), rough=0.3)
    form = [(0, -0.47), (-0.27, -0.30), (-0.09, -0.32), (0.09, -0.32), (0.27, -0.30), (-0.27, -0.10), (-0.09, -0.13), (0.09, -0.13), (0.27, -0.10), (-0.10, 0.06), (0.10, 0.06)]
    for k, (fx, fz) in enumerate(form):
        cyl('off_mgr%d' % k, 0.009, 0.008, bp(fx, fz), red, e, rot=(PI / 2, 0, -0.25), seg=12)
        cyl('off_mgb%d' % k, 0.009, 0.008, bp(-fx * 0.9 + 0.02, -fz * 0.9 + 0.03), blue, e, rot=(PI / 2, 0, -0.25), seg=12)
    for sx in (-1, 1):
        v = R @ mathutils.Vector((sx * 0.40, 0.06, 0))
        box('off_easel%d' % sx, (0.03, 0.03, 1.75), (tx + v.x, ty + v.y, 0.875), black, e, bevel=0.004, rot=(0, 0, -0.25))
    box('off_tray', (0.95, 0.06, 0.02), bp(0, -0.64), black, e, bevel=0.003, rot=(0, 0, -0.25))
    # stvari na stolu
    box('off_blot', (0.60, 0.40, 0.004), (0, 1.80, 0.782), blot, e, bevel=0)
    for k in range(4):
        box('off_paper%d' % k, (0.21, 0.297, 0.004), (0.78 + rnd.uniform(-0.01, 0.01), 1.95 + rnd.uniform(-0.01, 0.01), 0.782 + k * 0.006), paper, e, bevel=0, rot=(0, 0, rnd.uniform(-0.06, 0.06)))
    box('off_fold1', (0.32, 0.24, 0.025), (0.80, 1.58, 0.793), black, e, bevel=0.003, rot=(0, 0, 0.05))
    box('off_fold2', (0.32, 0.24, 0.025), (0.81, 1.59, 0.819), black, e, bevel=0.003, rot=(0, 0, -0.04))
    cyl('off_pens', 0.04, 0.12, (-0.70, 1.85, 0.84), black, e, seg=16)
    for k in range(3):
        cyl('off_pen%d' % k, 0.004, 0.14, (-0.70 + rnd.uniform(-0.015, 0.015), 1.85 + rnd.uniform(-0.015, 0.015), 0.91), mat('off_penm', hx('2A3A6A'), rough=0.3), e, rot=(rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0), seg=6)
    # lampa (mesing)
    lx, ly = -0.91, 1.60
    cyl('off_lamp_b', 0.09, 0.025, (lx, ly, 0.79), brass, e, seg=24)
    cyl('off_lamp_s', 0.010, 0.36, (lx, ly - 0.03, 0.96), brass, e, rot=(0.25, 0, 0), seg=10)
    cyl('off_lamp_h', 0.11, 0.14, (lx, ly + 0.02, 1.16), mat('off_shade', hx('1E3A2A'), rough=0.4), e, rot=(0.9, 0, 0), seg=24, r2=0.05)
    cyl('off_lamp_bulb', 0.04, 0.02, (lx, ly + 0.07, 1.12), mat('off_bulb', hx('FFD08A'), emit=12.0), e, rot=(0.9, 0, 0), seg=12)
    # pehar (bez natpisa)
    px, py = -1.25, 0.30
    lathe('off_tr_base', [(0.075, 0.0), (0.075, 0.07), (0.060, 0.075), (0.060, 0.09)], (px, py, 0.90), mat('off_tr_wood', hx('2B1C12'), rough=0.35), e, seg=32)
    # srebrni pehar: noga, stalak, kupa s obodom (profil okretanja), dvije zaobljene ručke
    prof = [(0.055, 0.0), (0.050, 0.012), (0.022, 0.030), (0.012, 0.060), (0.010, 0.110), (0.020, 0.125), (0.014, 0.135),
            (0.040, 0.150), (0.070, 0.185), (0.088, 0.230), (0.094, 0.280), (0.098, 0.300), (0.100, 0.305)]
    lathe('off_tr_cup', prof, (px, py, 0.99), silver, e, seg=48)
    lathe('off_tr_in', [(0.002, 0.16), (0.060, 0.19), (0.090, 0.285), (0.095, 0.302)], (px, py, 0.99), mat('off_silver_in', hx('8C8880'), rough=0.25, metal=1.0), e, seg=48)
    for sx in (-1, 1):
        arc_tube('off_tr_h%d' % sx, 0.050, 0.007, -PI / 2, PI / 2, (px + sx * 0.088, py, 1.235), silver, e, rot=(0, 0, 0 if sx > 0 else PI), seg=18)
    for k, c in enumerate(('1F2D4A', '6E2420', '2A2A2A')):
        box('off_binder%d' % k, (0.075, 0.28, 0.32), (1.40 + k * 0.08, 0.30, 1.06), mat('off_bnd%d' % k, hx(c), rough=0.4), e, bevel=0.004)
    # biljka na polici
    cyl('off_pot', 0.09, 0.16, (-2.30, 0.45, 2.28), mat('off_potm', hx('3A3530'), rough=0.6), e, seg=16, r2=0.07)
    for k in range(9):
        a = k * 0.7
        box('off_leaf%d' % k, (0.03, 0.18, 0.005), (-2.30 + 0.07 * math.cos(a), 0.45 + 0.07 * math.sin(a), 2.42), mat('off_leafm', hx('3D5E2C'), rough=0.6), e, bevel=0,
            rot=(0.7 * math.cos(a), 0.7 * math.sin(a), a))

    # svjetla
    diff = mat('off_diff', hx('FFC888'), rough=0.3, emit=2.5)
    for sx in (-1, 1):
        box('off_lamp%d' % sx, (1.20, 0.60, 0.03), (sx * 1.35, 2.50, H - 0.015), diff, e, bevel=0)
        lv = [(sx * 1.35 + (i - 4.5) * 0.12, 2.50, H - 0.05, 0.006, 0.60, 0.05) for i in range(10)]
        lv += [(sx * 1.35, 2.50 + (j - 2) * 0.15, H - 0.05, 1.20, 0.006, 0.05) for j in range(5)]
        lv += [(sx * 1.35, 2.50 + s2 * 0.30, H - 0.05, 1.22, 0.02, 0.06) for s2 in (-1, 1)] + [(sx * 1.35 + s2 * 0.60, 2.50, H - 0.05, 0.02, 0.62, 0.06) for s2 in (-1, 1)]
        _fast('off_louv%d' % sx, lv, mat('off_louvm', hx('C9C4BA'), rough=0.3, metal=0.8), e)
        A_ = f3d.area('off_ar%d' % sx, P(sx * 1.35, 2.50, H - 0.05), 45, 1.0, color=(1.0, 0.70, 0.44), target=P(sx * 1.35, 2.50, 0))
        A_.data.shape = 'RECTANGLE'; A_.data.size = 1.2; A_.data.size_y = 0.6
    W_ = f3d.area('off_win', P(0, -0.35, 1.75), 140, 3.0, color=(0.92, 0.95, 1.0), target=P(0, 3.0, 1.2))
    W_.data.shape = 'RECTANGLE'; W_.data.size = 3.7; W_.data.size_y = 1.4
    f3d.area('off_desk_l', P(lx, ly + 0.10, 1.10), 55, 0.15, color=(1.0, 0.62, 0.32), target=P(0.3, 1.9, 0.78))
    f3d.area('off_key', P(-1.80, 3.60, 2.30), 55, 1.5, color=(1.0, 0.76, 0.52), target=P(0, 1.2, 1.2))
    f3d.area('off_fill', P(1.80, 3.60, 2.10), 12, 1.5, color=(1.0, 0.85, 0.68), target=P(0, 1.2, 1.2))

    if exterior:                                                                             # trening centar kroz prozor
        box('ext_ground', (220, 160, 0.20), (0, -80, -0.10), grass_mat('train', stripe=6.0), e, bevel=0)
        wl = mat('ext_line', hx('F1F2E8'), rough=0.7)
        lines = []
        for cx in (-30.0, 40.0):
            for sx in (-1, 1):
                lines.append((cx + sx * 30, -45, 0.003, 0.10, 80, 0.006))
                lines.append((cx, -45 + sx * 40, 0.003, 60, 0.10, 0.006))
            lines.append((cx, -45, 0.003, 60, 0.10, 0.006))
        _fast('ext_lines', lines, wl, e)
        gw = mat('ext_goal', hx('F4F4F0'), rough=0.4)
        posts = []
        for cx, gy in ((-30, -5.0), (40, -5.0), (-30, -85.0), (40, -85.0)):
            for sx in (-1, 1):
                posts.append((cx + sx * 3.66, gy, 1.22, 0.12, 0.12, 2.44))
            posts.append((cx, gy, 2.44, 7.44, 0.12, 0.12))
        for k, (gx, gy) in enumerate(((-12, -18), (8, -28), (22, -40))):
            for sx in (-1, 1):
                posts.append((gx + sx * 1.5, gy, 0.75, 0.07, 0.07, 1.5))
            posts.append((gx, gy, 1.5, 3.07, 0.07, 0.07))
        _fast('ext_goals', posts, gw, e)
        cones = mat('ext_cone', hx('E86A1A'), rough=0.5)
        for k in range(10):
            cyl('ext_cone%d' % k, 0.10, 0.22, (-20 + k * 2.2, -22 + (k % 2) * 1.5, 0.11), cones, e, seg=10, r2=0.015)
        box('ext_hedge', (150, 1.20, 1.60), (0, -90, 0.80), mat('ext_hedgem', hx('2F4522'), rough=0.9), e, bevel=0.2)
        for k in range(64):
            x = -120 + (k % 32) * 7.6 + rnd.uniform(-2.5, 2.5)
            yy = rnd.uniform(-104, -96) if k < 32 else rnd.uniform(-125, -110)
            tree('ext_tree%02d' % k, e, (x, yy, 0), rnd.uniform(11, 18), seed=k)
        bld = mat('ext_bld', hx('B9B3A8'), rough=0.8)
        box('ext_bld', (25, 8, 3.6), (45, -75, 1.8), bld, e, bevel=0.05)
        box('ext_roof', (25.6, 8.6, 0.3), (45, -75, 3.75), mat('ext_roofm', hx('4A4D50'), rough=0.6, metal=0.5), e, bevel=0)
        win = []
        for k in range(10):
            win.append((35 + k * 2.2, -70.98, 2.0, 1.4, 0.05, 1.0))
        _fast('ext_win', win, mat('ext_winm', hx('394552'), rough=0.1, metal=0.4), e)
    if sky_on:
        overcast()
    out = dict(chair=P(0, 1.05, 0), desk=P(0, 1.80, 0.78), guest=P(0.55, 2.75, 0), door=P(dx, D - 0.3, 0))
    if cams:
        out['cams'] = [(P(0, 4.8, 1.6), P(0, 0, 1.30), 35),
                       (P(1.1, 3.7, 1.45), P(-0.3, 1.0, 1.05), 50, 2.9, 2.8),
                       (P(-1.6, 0.9, 1.5), P(1.4, 5.8, 1.25), 24)]
    return out
