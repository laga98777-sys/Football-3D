"""izgled - make a Rocketbox actor resemble a real person.
- skin: head + body texture scaled towards a target colour
- beard / stubble / buzz hair: painted into the head texture (UV raster, per-pixel grain)
- volume hair / thick beard: a smooth shell grown from the actor's own scalp / jaw faces, with curl displacement
- cap: dome + peak
All geometry lives in the head-bone frame (rb.Actor.holder) so it follows the head."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
import f3d

_HEAD = {}


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _interp(theta, pts):
    xs = [p[0] * math.pi for p in pts]
    ys = [p[1] for p in pts]
    return np.interp(theta, xs, ys)


def head_data(actor):
    """All vertices of the source mesh in head-bone space (metres, rest pose) + face coordinates
    relative to the nose tip: z up, y forward, x sideways, theta 0 = face front, pi = back of head."""
    if actor in _HEAD:
        return _HEAD[actor]
    arm = bpy.data.objects['ACT_' + actor]
    me = bpy.data.objects['ACTM_' + actor]
    vg = me.vertex_groups.get('Bip01 Head')
    lcs = [lc for lc in bpy.context.view_layer.layer_collection.children if lc.name == 'rb_src']
    was = [lc.exclude for lc in lcs]
    for lc in lcs:
        lc.exclude = False
    old_pp = arm.data.pose_position
    arm.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae, mev = arm.evaluated_get(dg), me.evaluated_get(dg)
    Mb = ae.matrix_world @ ae.pose.bones['Bip01 Head'].matrix
    Bn = Matrix.LocRotScale(Mb.translation, Mb.to_quaternion(), (1, 1, 1))
    M = Bn.inverted() @ mev.matrix_world
    R3 = M.to_3x3().normalized()
    ev = mev.data.vertices
    n = len(me.data.vertices)
    P = np.empty((n, 3)); N = np.empty((n, 3)); W = np.zeros(n)
    for v in me.data.vertices:
        P[v.index] = tuple(M @ ev[v.index].co)
        N[v.index] = tuple((R3 @ ev[v.index].normal).normalized())
        for g in v.groups:
            if g.group == vg.index:
                W[v.index] = g.weight
    arm.data.pose_position = old_pp
    for lc, w in zip(lcs, was):
        lc.exclude = w
    bpy.context.view_layer.update()

    hmi = [i for i, m in enumerate(me.data.materials) if m and m.name.startswith('MH_')]
    hmi = hmi[0] if hmi else -1
    me.data.calc_loop_triangles()
    uvl = me.data.uv_layers.active.data
    tris, tuv = [], []
    for t in me.data.loop_triangles:
        if t.material_index == hmi:
            tris.append(tuple(t.vertices))
            tuv.append([tuple(uvl[l].uv) for l in t.loops])
    tris = np.array(tris, int); tuv = np.array(tuv, float)
    onhead = np.zeros(n, bool); onhead[np.unique(tris)] = True

    R = Bn.to_3x3().inverted()
    U = np.array((R @ Vector((0, 0, 1))).normalized())
    F = np.array((R @ Vector((0, -1, 0))).normalized())
    L = np.cross(U, F)
    pu, pf, pl = P @ U, P @ F, P @ L
    hv = onhead & (W > 0.5)
    lmid = np.median(pl[hv])
    band = hv & (np.abs(pl - lmid) < 0.012)
    i_nose = np.where(band)[0][np.argmax(pf[band])]
    z = pu - pu[i_nose]
    top = z[hv].max()
    mid = hv & (z > -0.01) & (z < 0.06)
    fmid = (pf[mid].max() + pf[mid].min()) / 2
    y = pf - fmid
    x = pl - lmid
    theta = np.arctan2(np.abs(x), y)
    d = dict(P=P, N=N, W=W, U=U, F=F, L=L, z=z, y=y, x=x, theta=theta, top=top, onhead=onhead,
             tris=tris, tuv=tuv, nose=P[i_nose], c=P[hv].mean(0), fmid=fmid, lmid=lmid,
             yfront=pf[mid].max() - fmid, xhalf=np.abs(x[mid]).max())
    _HEAD[actor] = d
    return d


# ---------------------------------------------------------------- regions (soft weights 0..1 per vertex)
def _lips(d):
    z, x, y = d['z'], np.abs(d['x']), d['y']
    return _ss(0.032, 0.024, x) * _ss(-0.052, -0.046, z) * _ss(-0.014, -0.019, z) * _ss(0.0, 0.02, y)


def region(d, kind, front=0.095):
    z, x, y, th = d['z'], np.abs(d['x']), d['y'], d['theta']
    if kind == 'scalp':        # hairline: forehead -> temples -> above the ears -> nape
        thr = _interp(th, [(0, front), (0.30, front - 0.005), (0.42, 0.075), (0.52, 0.055), (0.62, 0.045), (0.75, 0.0), (1.0, -0.045)])
        return _ss(thr, thr + 0.012, z)
    if kind == 'top':          # only the top (faded sides)
        thr = _interp(th, [(0, front), (0.35, front), (0.5, 0.085), (1.0, 0.07)])
        return _ss(thr, thr + 0.02, z)
    if kind in ('beard', 'stubble'):
        ub = _interp(th, [(0, -0.012), (0.12, -0.014), (0.22, -0.02), (0.30, 0.0), (0.40, 0.022), (0.50, 0.05), (0.56, 0.065)])
        w = _ss(ub + 0.004, ub - 0.008, z) * _ss(0.60, 0.53, th / math.pi) * _ss(-0.135, -0.11, z)
        return w * (1 - _lips(d))
    if kind == 'goatee':       # mustache + chin, joined at the mouth corners
        w = _ss(0.030, 0.022, x) * _ss(-0.012, -0.016, z) * _ss(-0.088, -0.074, z) * _ss(0.035, 0.055, y)
        return w * (1 - _lips(d))
    if kind == 'mustache':
        return _ss(0.032, 0.026, x) * _ss(-0.011, -0.015, z) * _ss(-0.027, -0.022, z) * _ss(0.0, 0.02, y)
    raise KeyError(kind)


# ---------------------------------------------------------------- texture painting
def _px(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def _skin_mask(A):
    r, g, b = A[..., 0], A[..., 1], A[..., 2]
    return (r > b + 0.01) & (r > 0.18) & ((r - g) < 0.3) & (r < 0.99)


def skin_ratio(actor, target):
    A = _px(bpy.data.images['IH_' + actor])
    m = _skin_mask(A)
    mean = A[..., :3][m].mean(0) if m.any() else np.array([0.7, 0.5, 0.4])
    return np.array(target) / np.maximum(mean, 1e-3)


def _raster(d, w, size):
    """per-vertex weight -> UV-space weight map (h, w) by barycentric rasterisation of head triangles"""
    H, Wd = size[1], size[0]
    out = np.zeros((H, Wd), np.float32)
    tw = w[d['tris']]
    keep = tw.max(1) > 0.003
    for uv, ww in zip(d['tuv'][keep], tw[keep]):
        px = uv[:, 0] * Wd - 0.5; py = uv[:, 1] * H - 0.5
        x0, x1 = int(max(0, math.floor(px.min()))), int(min(Wd - 1, math.ceil(px.max())))
        y0, y1 = int(max(0, math.floor(py.min()))), int(min(H - 1, math.ceil(py.max())))
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        den = (py[1] - py[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (py[0] - py[2])
        if abs(den) < 1e-9:
            continue
        a = ((py[1] - py[2]) * (gx - px[2]) + (px[2] - px[1]) * (gy - py[2])) / den
        b = ((py[2] - py[0]) * (gx - px[2]) + (px[0] - px[2]) * (gy - py[2])) / den
        c = 1 - a - b
        ins = (a >= -0.02) & (b >= -0.02) & (c >= -0.02)
        val = np.clip(a * ww[0] + b * ww[1] + c * ww[2], 0, 1)
        sub = out[y0:y1 + 1, x0:x1 + 1]
        np.maximum(sub, np.where(ins, val, 0), out=sub)
    return out


def _blur(m, r=2):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    m = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, m)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, m)


_FACE = {}


def face_image(src, ratio, paints, name, seed=1):
    """tinted head texture with painted hair layers. paints: [(kind, colour, opacity, grain, front)]"""
    key = (src, tuple(np.round(ratio, 3)), repr(paints))
    if key in _FACE:
        return _FACE[key]
    img = bpy.data.images['IH_' + src]
    A = _px(img).copy()
    m = _skin_mask(A)
    for c in range(3):
        A[..., c] = np.where(m, np.clip(A[..., c] * ratio[c], 0, 1), A[..., c])
    if paints:
        d = head_data(src)
        rng = np.random.default_rng(seed)
        H, Wd = img.size[1], img.size[0]
        for kind, col, op, grain, front in paints:
            wm = _blur(_raster(d, region(d, kind, front), img.size), 3 if H >= 2048 else 2)
            g = rng.random((H, Wd)).astype(np.float32)
            g = np.clip(1 - grain + grain * g * 1.6, 0, 1)
            al = (wm * op * g)[..., None]
            A[..., :3] = A[..., :3] * (1 - al) + np.array(col, np.float32) * al
    im = bpy.data.images.new(name, img.size[0], img.size[1])
    im.pixels.foreach_set(A.astype(np.float32).ravel())
    im.pack()
    _FACE[key] = im
    return im


def swap_image(material, prefix, img, new_name):
    m2 = material.copy()
    m2.name = new_name
    for n in m2.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith(prefix):
            n.image = img
    return m2


# ---------------------------------------------------------------- shells (volume hair / beard)
def _hair_mat(col, curl):
    nm = 'hairsh_%.3f_%.3f_%.3f_%d' % (tuple(col) + (int(curl * 1000),))
    if nm in bpy.data.materials:
        return bpy.data.materials[nm]
    m = bpy.data.materials.new(nm)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*[c for c in col], 1)
    bs.inputs['Roughness'].default_value = 0.74
    if 'Specular IOR Level' in bs.inputs:
        bs.inputs['Specular IOR Level'].default_value = 0.22
    if 'Sheen Weight' in bs.inputs:
        bs.inputs['Sheen Weight'].default_value = 0.08
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 1.0 / max(curl, 0.002)
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 900.0
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.8
    bp.inputs['Distance'].default_value = 0.004
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = 0.35
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mx.inputs[0])
    nt.links.new(vo.outputs['Distance'], mx.inputs[2])
    nt.links.new(mx.outputs[0], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    # darker in the crevices
    cr = nt.nodes.new('ShaderNodeMapRange')
    cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.6
    cr.inputs['To Min'].default_value = 0.45; cr.inputs['To Max'].default_value = 1.0
    nt.links.new(vo.outputs['Distance'], cr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    sA = [x for x in mul.inputs if x.name == 'A' and x.type == 'RGBA'][0]
    sB = [x for x in mul.inputs if x.name == 'B' and x.type == 'RGBA'][0]
    sR = [x for x in mul.outputs if x.type == 'RGBA'][0]
    sA.default_value = (*col, 1)
    nt.links.new(cr.outputs['Result'], sB)
    nt.links.new(sR, bs.inputs['Base Color'])
    return m


def shell(name, d, w, thick, col, curl=0.012, lump=0.5, up=0.0, min_off=0.0015, seed=1):
    """grow a smooth layer from the head faces with weight w: offset = thick * w (+ up * height)"""
    keep = (w[d['tris']].max(1) > 0.02)
    tri = d['tris'][keep]
    if len(tri) == 0:
        return None
    vids = np.unique(tri)
    remap = {v: i for i, v in enumerate(vids)}
    P, N = d['P'][vids], d['N'][vids]
    ww = np.clip(w[vids], 0, 1)
    U = d['U']
    hz = np.clip((d['z'][vids]) / max(d['top'], 1e-3), 0, 1)
    off = (thick * ww ** 0.8) * (1 + up * hz) + min_off * (ww > 0.02)
    Q = P + N * off[:, None]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vv = [bm.verts.new(tuple(q)) for q in Q]
    for t in tri:
        try:
            bm.faces.new([vv[remap[i]] for i in t])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0008)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    f3d.COL.objects.link(o)
    o.data.materials.append(_hair_mat(col, curl))
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    if lump > 0 and thick > 0.006:
        tx = bpy.data.textures.get('curl_%d' % int(curl * 1000)) or bpy.data.textures.new('curl_%d' % int(curl * 1000), 'VORONOI')
        tx.noise_scale = curl * 1.3
        tx.distance_metric = 'DISTANCE'
        dp = o.modifiers.new('curl', 'DISPLACE')
        dp.texture = tx
        dp.texture_coords = 'LOCAL'
        dp.strength = -thick * lump
        dp.mid_level = 0.5
        sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 2
    return o


# ---------------------------------------------------------------- styles
# hair: volume shells and painted layers.  front = hairline height above the nose tip (m)
HAIR = {
    'curly':       dict(paint=[('scalp', 0.85, 0.55, 0.098)], shell=[('top', 0.024, 0.011, 0.55, 0.35, 0.098), ('scalp', 0.006, 0.007, 0.3, 0.0, 0.098)]),
    'curly_big':   dict(paint=[('scalp', 0.85, 0.5, 0.088)], shell=[('scalp', 0.036, 0.013, 0.5, 0.4, 0.088)]),
    'curly_short': dict(paint=[('scalp', 0.85, 0.5, 0.095)], shell=[('scalp', 0.016, 0.009, 0.45, 0.3, 0.095)]),
    'afro':        dict(paint=[('scalp', 0.9, 0.4, 0.092)], shell=[('scalp', 0.058, 0.016, 0.45, 0.4, 0.092)]),
    'buzz':        dict(paint=[('scalp', 0.92, 0.65, 0.098)], shell=[]),
    'short_grey':  dict(paint=[('scalp', 0.8, 0.7, 0.10)], shell=[]),
    'none':        dict(paint=[], shell=[]),
}
# beard: painted layers (kind, opacity, grain) + shells (kind, thick, curl, lump)
BEARD = {
    'goatee':     dict(paint=[('goatee', 0.92, 0.55)], shell=[('goatee', 0.0015, 0.004, 0.0)]),
    'stubble':    dict(paint=[('stubble', 0.55, 0.85)], shell=[]),
    'full':       dict(paint=[('beard', 0.95, 0.4)], shell=[('beard', 0.010, 0.007, 0.35)]),
    'short_full': dict(paint=[('beard', 0.9, 0.6)], shell=[('beard', 0.0035, 0.005, 0.0)]),
    'none':       dict(paint=[], shell=[]),
}


def paints_for(look):
    hc = look.get('hair_col', (0.02, 0.015, 0.01))
    bc = look.get('beard_col') or hc
    out = []
    for kind, op, gr, front in HAIR[look.get('hair', 'none')]['paint']:
        out.append((kind, hc, op, gr, front))
    for kind, op, gr in BEARD[look.get('beard', 'none')]['paint']:
        out.append((kind, bc, op, gr, 0.095))
    return out


def dress(actor_obj, src, f0, f1, look, seed=1):
    """volume hair / beard shells + cap, following the head bone, visible f0..f1"""
    d = head_data(src)
    h = actor_obj.height
    holder = actor_obj.holder('Head', actor_obj.name + '_look')
    sc = f3d.empty(actor_obj.name + '_lookscale', (0, 0, 0), holder)
    with f3d.interp('CONSTANT'):
        f3d.key(sc, 'scale', max(0, f0 - 1), (0.0001,) * 3)
        f3d.key(sc, 'scale', f0, (h, h, h))
        f3d.key(sc, 'scale', f1, (0.0001,) * 3)
    hc = look.get('hair_col', (0.02, 0.015, 0.01))
    bc = look.get('beard_col') or hc
    objs = []
    for k, (kind, th, curl, lump, up, front) in enumerate(HAIR[look.get('hair', 'none')]['shell']):
        o = shell('%s_hair%d' % (actor_obj.name, k), d, region(d, kind, front), th, hc, curl, lump, up, seed=seed + k)
        if o:
            objs.append(o)
    for k, (kind, th, curl, lump) in enumerate(BEARD[look.get('beard', 'none')]['shell']):
        o = shell('%s_beard%d' % (actor_obj.name, k), d, region(d, kind), th, bc, curl, lump, 0.0, min_off=0.001, seed=seed + 7 + k)
        if o:
            objs.append(o)
    if look.get('cap'):
        objs.append(_cap(actor_obj.name, d, look['cap']))
    if look.get('glasses'):
        objs.append(_glasses(actor_obj.name, d, look['glasses']))
    for o in objs:
        o.parent = sc
    return objs


def _cap(name, d, col):
    """baseball cap: dome over the scalp + peak to the front (sized from the head)."""
    U, Fw, L = Vector(d['U']), Vector(d['F']), Vector(d['L'])
    P = d['P'][d['onhead'] & (d['z'] > 0.07)]
    pu = P @ d['U']
    top = pu.max()
    base_z = d['nose'] @ d['U'] + 0.085
    c = Vector(P.mean(0))
    ctr = c - U * (U.dot(c) - base_z)
    pf = P @ d['F']; pl = P @ d['L']
    rf, rl = (pf.max() - pf.min()) / 2 + 0.008, (pl.max() - pl.min()) / 2 + 0.008
    ctr = ctr + Fw * ((pf.max() + pf.min()) / 2 - Fw.dot(ctr)) + L * ((pl.max() + pl.min()) / 2 - L.dot(ctr))
    hgt = top - base_z + 0.012
    me = bpy.data.meshes.new(name + '_cap')
    bm = bmesh.new()
    rows, segs = 10, 32
    rings = []
    for i in range(rows + 1):
        a = (i / rows) * (math.pi / 2)
        ring = []
        for k in range(segs):
            t = 2 * math.pi * k / segs
            r = math.cos(a)
            p = ctr + U * (math.sin(a) * hgt) + Fw * (r * math.cos(t) * rf) + L * (r * math.sin(t) * rl)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(rows):
        for k in range(segs):
            if i == rows - 1:
                pass
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    pk = []
    for k in range(11):
        t = (k / 10.0 - 0.5) * 1.7
        for rr_ in (0.98, 1.85):
            dz = 0.002 - 0.016 * (rr_ - 1)
            pk.append(ctr + U * dz + Fw * (math.cos(t) * rf * rr_) + L * (math.sin(t) * rl * (1.0 if rr_ < 1.5 else 0.85)))
    pv = [bm.verts.new(p) for p in pk]
    for k in range(10):
        bm.faces.new((pv[2 * k], pv[2 * k + 2], pv[2 * k + 3], pv[2 * k + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.005)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name + '_cap', me)
    f3d.COL.objects.link(o)
    o.data.materials.append(f3d.mat('cap_%.2f_%.2f' % (col[0], col[2]), col, rough=0.75))
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    return o


def _glasses(name, d, col):
    """thin rectangular frames at eye level + temples to the ears"""
    U, Fw, L = Vector(d['U']), Vector(d['F']), Vector(d['L'])
    nose = Vector(d['nose'])
    eye_z = 0.036
    base = nose + U * eye_z - Fw * 0.012
    hx = d['xhalf']
    me = bpy.data.meshes.new(name + '_glasses')
    bm = bmesh.new()

    def tube(pts, r=0.0013, closed=True):
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            a = pts[(i + 1) % n] - pts[i - 1] if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            a.normalize()
            s1 = a.cross(U if abs(a.dot(U)) < 0.9 else Fw).normalized()
            s2 = a.cross(s1).normalized()
            rings.append([bm.verts.new(p + (s1 * math.cos(t) + s2 * math.sin(t)) * r) for t in (0, 2.1, 4.2)])
        for i in range(n if closed else n - 1):
            r0, r1 = rings[i], rings[(i + 1) % n]
            for k in range(3):
                bm.faces.new((r0[k], r0[(k + 1) % 3], r1[(k + 1) % 3], r1[k]))

    for side in (-1, 1):
        cx = base + L * (side * 0.032)
        pts = []
        for k in range(16):
            t = 2 * math.pi * k / 16
            px, pz = math.cos(t) * 0.025, math.sin(t) * 0.017
            px = math.copysign(abs(px) ** 0.8 * 0.025 ** 0.2, px)
            pz = math.copysign(abs(pz) ** 0.8 * 0.017 ** 0.2, pz)
            pts.append(cx + L * px + U * pz - Fw * (0.004 * (px / 0.025) ** 2))
        tube(pts)
        hinge = base + L * (side * 0.058) - Fw * 0.006
        ear = base + L * (side * 0.071) - Fw * (d['yfront'] + 0.02) - U * 0.004
        tube([hinge, hinge.lerp(ear, 0.5) + L * side * 0.004, ear], closed=False)
    tube([base + L * -0.008 + U * 0.004, base + U * 0.007 + Fw * 0.002, base + L * 0.008 + U * 0.004], closed=False)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name + '_glasses', me)
    f3d.COL.objects.link(o)
    o.data.materials.append(f3d.mat('glasses_%.2f' % col[0], col, rough=0.35))
    return o