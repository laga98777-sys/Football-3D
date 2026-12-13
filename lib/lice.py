"""lice - bolji izgled Rocketbox likova: glatka mreza, koza, sjaj u ocima i IZRAZI LICA preko kostiju lica.
Kosti lica su djeca glave. Pomaci se zadaju u prostoru glave (gore, naprijed, lijevo od lika) u metrima.
  lice.upgrade(actor)                      glatka mreza + koza + sjaj ociju
  lice.expr(actor, frame, 'surprised', w)  kljuc izraza (w = jacina 0..1)
  lice.blinks(actor, f0, f1, seed)         prirodno treptanje"""
import bpy, math, random
from mathutils import Matrix, Vector, Quaternion
import f3d

# (kost, gore, naprijed, lijevo-od-lika(+)/desno(-) kao 'van' za L/R kosti, rotacija oko lijevo-desno ose)
EXPR = {
    'neutral': [],
    'blink': [('REyeBlinkTop', -0.0115, 0, 0, 0), ('LEyeBlinkTop', -0.0115, 0, 0, 0),
              ('REyeBlinkBottom', 0.002, 0, 0, 0), ('LEyeBlinkBottom', 0.002, 0, 0, 0)],
    'surprised': [('RInnerEyebrow', 0.010, 0, 0, 0), ('LInnerEyebrow', 0.010, 0, 0, 0), ('MMiddleEyebrow', 0.009, 0, 0, 0),
                  ('ROuterEyebrow', 0.008, 0, 0, 0), ('LOuterEyebrow', 0.008, 0, 0, 0),
                  ('REyeBlinkTop', 0.0025, 0, 0, 0), ('LEyeBlinkTop', 0.0025, 0, 0, 0),
                  ('MJaw', -0.009, 0, 0, 0)],
    'smile': [('RMouthCorner', 0.007, -0.003, 0.007, 0), ('LMouthCorner', 0.007, -0.003, 0.007, 0),
              ('RCheek', 0.004, 0.001, 0, 0), ('LCheek', 0.004, 0.001, 0, 0),
              ('REyeBlinkBottom', 0.0012, 0, 0, 0), ('LEyeBlinkBottom', 0.0012, 0, 0, 0)],
    'angry': [('RInnerEyebrow', -0.007, 0, -0.003, 0), ('LInnerEyebrow', -0.007, 0, -0.003, 0), ('MMiddleEyebrow', -0.005, 0, 0, 0),
              ('ROuterEyebrow', 0.001, 0, 0, 0), ('LOuterEyebrow', 0.001, 0, 0, 0),
              ('REyeBlinkTop', -0.0015, 0, 0, 0), ('LEyeBlinkTop', -0.0015, 0, 0, 0),
              ('RMouthCorner', -0.002, 0, 0, 0), ('LMouthCorner', -0.002, 0, 0, 0)],
    'talk': [('MJaw', -0.007, 0, 0, 0), ('MBottomLip', -0.001, 0, 0, 0)],
    'shout': [('MJaw', -0.016, 0, 0, 0), ('RInnerEyebrow', -0.003, 0, -0.001, 0), ('LInnerEyebrow', -0.003, 0, -0.001, 0),
              ('MUpperLip', 0.002, 0, 0, 0)],
}


def _depth(b):
    d = 0
    while b.parent:
        b = b.parent; d += 1
    return d


def _basis(actor, spec, frame):
    """pose-bone basis (loc, quat) for a head-space spec, measured at `frame`; neutral basis as well"""
    arm = actor.arm
    actor._ev(frame, False)
    A3 = arm.matrix_world.to_3x3()
    A3i = A3.inverted()
    Hw = (arm.matrix_world @ arm.pose.bones['Bip01 Head'].matrix).to_3x3()
    up, fw, lf = [Hw.col[i].normalized() for i in range(3)]
    out = {}
    spec = sorted(spec, key=lambda s: _depth(arm.data.bones['Bip01 ' + s[0]]))
    saved = {}
    for bn, du, df, dl, rot in spec:
        pb = arm.pose.bones.get('Bip01 ' + bn)
        if pb is None:
            continue
        pb.rotation_mode = 'QUATERNION'
        saved[bn] = (pb.location.copy(), pb.rotation_quaternion.copy())
        side = -1.0 if bn.startswith('R') and bn[1].isupper() else 1.0       # 'out' for right-side bones is -left
        dw = up * du + fw * df + lf * (dl * side)
        M = pb.matrix.copy()
        if rot:
            ax = (A3i @ lf).normalized()
            piv = M.translation.copy()
            M = Matrix.Translation(piv) @ Matrix.Rotation(rot, 4, ax) @ Matrix.Translation(-piv) @ M
        M.translation = M.translation + A3i @ dw
        pb.matrix = M
        bpy.context.view_layer.update()
        out[bn] = (pb.location.copy(), pb.rotation_quaternion.copy())
    for bn, (l, q) in saved.items():                                          # put the neutral pose back
        pb = arm.pose.bones['Bip01 ' + bn]
        pb.location, pb.rotation_quaternion = l, q
    bpy.context.view_layer.update()
    return out, saved


def expr(actor, frame, name, w=1.0, add=None, _cache={}, plan=True):
    """key expression `name` with weight w at `frame` (all face bones get a key, so expressions replace each other).
    add: a second expression laid over it at full weight (e.g. 'blink')."""
    arm = actor.arm

    def get(nm):
        key = (actor.name, nm)
        if key not in _cache:
            _cache[key] = _basis(actor, EXPR[nm], getattr(actor, 'f0', frame))
        return _cache[key]
    tgt, neu = get(name)
    tgt = {bn: (neu[bn][0].lerp(v[0], w), neu[bn][1].slerp(v[1], w)) for bn, v in tgt.items()}
    if add:
        t2, n2 = get(add)
        tgt.update(t2); neu = dict(neu); neu.update(n2)
    allb = getattr(actor, '_facebones', None)
    if allb is None:
        # every face bone any expression can move gets a key from the very first expression on:
        # otherwise a bone first keyed by a later expression (blink, open jaw) holds that pose from frame 0
        allb = actor._facebones = {}
        for spec in EXPR.values():
            for sp in spec:
                pb = arm.pose.bones.get('Bip01 ' + sp[0])
                if pb is not None and sp[0] not in allb and sp[0] not in neu:
                    pb.rotation_mode = 'QUATERNION'
                    allb[sp[0]] = (pb.location.copy(), pb.rotation_quaternion.copy())
    for bn in tgt:
        allb.setdefault(bn, neu[bn])
    for bn, (l0, q0) in allb.items():
        pb = arm.pose.bones['Bip01 ' + bn]
        pb.rotation_mode = 'QUATERNION'
        pb.location, pb.rotation_quaternion = tgt.get(bn, (l0, q0))
        pb.keyframe_insert('location', frame=frame)
        pb.keyframe_insert('rotation_quaternion', frame=frame)
    if plan:
        if not hasattr(actor, '_faceplan'):
            actor._faceplan = []
        actor._faceplan.append((frame, name, w))


def upgrade(actor, subsurf=1, sss=0.07, eyes=True):
    """smoother mesh, a little subsurface in the face skin, glossy eyes"""
    me = actor.mesh
    if subsurf and not any(m.type == 'SUBSURF' for m in me.modifiers):
        md = me.modifiers.new('glatko', 'SUBSURF')
        md.levels = subsurf; md.render_levels = subsurf
        md.uv_smooth = 'PRESERVE_BOUNDARIES'; md.boundary_smooth = 'PRESERVE_CORNERS'
    if sss:
        if me.data.users > 1:
            me.data = me.data.copy()
        for i, m in enumerate(me.data.materials):
            if not m or not m.name.startswith('MH'):
                continue
            m2 = bpy.data.materials.get(m.name + '_sk')
            if m2 is None:
                m2 = m.copy(); m2.name = m.name + '_sk'
                for n in m2.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED':
                        n.inputs['Subsurface Weight'].default_value = sss
                        n.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
                        n.inputs['Subsurface Scale'].default_value = 0.012
                        n.inputs['Roughness'].default_value = 0.48
                        n.inputs['Specular IOR Level'].default_value = 0.42
            me.data.materials[i] = m2
    if eyes:
        mt = bpy.data.materials.get('eye_gloss')
        if mt is None:
            mt = bpy.data.materials.new('eye_gloss'); mt.use_nodes = True
            nt = mt.node_tree; nt.nodes.clear()
            o = nt.nodes.new('ShaderNodeOutputMaterial'); ad = nt.nodes.new('ShaderNodeAddShader')
            tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy')
            gl.inputs['Roughness'].default_value = 0.04; gl.inputs['Color'].default_value = (0.55, 0.55, 0.55, 1)
            nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(gl.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs[0])
            try:
                mt.surface_render_method = 'BLENDED'
            except Exception:
                pass
        actor._ev(getattr(actor, 'f0', 1), False)
        h = actor.holder('Head', actor.name + '_eyes')
        Hinv = actor.bone_world('Head').inverted()
        sc = actor.arm.matrix_world.to_scale().x
        for side in ('R', 'L'):
            pb = actor.arm.pose.bones.get('Bip01 %sEye' % side)
            if pb is None:
                continue
            wp = actor.arm.matrix_world @ pb.head
            s = f3d.sphere(actor.name + '_eye' + side, 0.0122 * sc, (0, 0, 0), mt, None, seg=16)
            s.parent = h
            s.matrix_parent_inverse = Matrix.Identity(4)
            s.location = Hinv @ wp
            f3d.show_between(s, getattr(actor, 'f0', 1), getattr(actor, 'f1', 250))
    mouth_inside(actor)


_MOUTH = {}
_MOUTHC = {}
MOUTH_DBG = []


def _mat_image(m):
    if not m or not m.use_nodes:
        return None
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB':
            return n.image
    return None


def mouth_inside(actor):
    """the dark faces behind the lips (mouth bag) get a matte dark red material instead of a glossy near-black one"""
    import numpy as np, izgled
    me = actor.mesh.data
    src = getattr(actor, 'src', None)
    if src is None or ('ACTM_' + src) not in bpy.data.objects:
        MOUTH_DBG.append('no src %r' % (src,))
        return
    if src not in _MOUTH:
        d = izgled.head_data(src)
        z, x, y = d['z'], np.abs(d['x']), d['y']
        fr = (x < 0.02) & (z > -0.045) & (z < -0.025) & (d['W'] > 0.3)
        if not fr.any():
            _MOUTH[src] = []
            MOUTH_DBG.append('%s: no lip verts' % src)
            return
        ylip = y[fr].max()
        ins = (x < 0.046) & (z > -0.10) & (z < 0.0) & (y < ylip - 0.004) & (y > ylip - 0.09) & (d['W'] > 0.2)
        XYZ = np.stack([d['x'], y, z], 1)                                  # head coords: sideways, forward, up
        NXYZ = np.stack([d['N'] @ d['L'], d['N'] @ d['F'], d['N'] @ d['U']], 1)
        C = np.array((0.0, ylip - 0.034, -0.036))                          # middle of the mouth cavity
        uv = me.uv_layers.active.data
        px = {}
        out, st = [], []
        for p in me.polygons:
            vs = list(p.vertices)
            if not all(ins[v] for v in vs):
                continue
            if float(NXYZ[vs].mean(0) @ (C - XYZ[vs].mean(0))) <= 0:         # faces looking away from the cavity = skin, front of teeth
                continue
            img = _mat_image(me.materials[p.material_index])
            if img is None:
                continue
            if img.name not in px:
                a = np.empty(img.size[0] * img.size[1] * 4, 'f4'); img.pixels.foreach_get(a)
                px[img.name] = a.reshape(img.size[1], img.size[0], 4)
            A = px[img.name]
            u = sum((uv[l].uv[0] for l in p.loop_indices)) / p.loop_total
            v = sum((uv[l].uv[1] for l in p.loop_indices)) / p.loop_total
            c = A[int(v % 1.0 * (A.shape[0] - 1)), int(u % 1.0 * (A.shape[1] - 1)), :3]
            lum = float(c.mean())
            dark = not (lum > 0.45 and abs(float(c[0]) - float(c[2])) < 0.16)   # everything but the teeth
            st.append((dark, lum, float(c[0]), float(c[2])))
            if dark:
                out.append(p.index)
        cx, cy, cz = 0.0, ylip - 0.044, -0.037                              # mouth bag: an unlit ball behind the teeth
        _MOUTHC[src] = d['L'] * (cx + d['lmid']) + d['F'] * (cy + d['fmid']) + d['U'] * (cz + float(d['nose'] @ d['U']))
        _MOUTH[src] = out
        MOUTH_DBG.append('%s: inside polys %d, dark %d, lum dark %.2f bright %.2f' % (
            src, len(st), len(out), np.mean([s[1] for s in st if s[0]] or [0]), np.mean([s[1] for s in st if not s[0]] or [0])))
    idx = _MOUTH[src]
    mm = bpy.data.materials.get('usta_unutra')
    if mm is None:
        mm = bpy.data.materials.new('usta_unutra'); mm.use_nodes = True     # unlit: the sky must not light the inside of the head
        nt = mm.node_tree; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (0.045, 0.010, 0.011, 1); em.inputs['Strength'].default_value = 1.0
        nt.links.new(em.outputs[0], o.inputs[0])
    if src in _MOUTHC and (actor.name + '_usta') not in bpy.data.objects:
        par = bpy.data.objects.get(actor.name + '_lookscale')
        if par is None:
            hh = actor.holder('Head', actor.name + '_usta_h')
            par = f3d.empty(actor.name + '_usta_s', (0, 0, 0), hh)
            par.scale = (actor.height,) * 3
        s = f3d.sphere(actor.name + '_usta', 0.028, tuple(_MOUTHC[src]), mm, None, seg=16)
        s.parent = par
        if hasattr(actor, 'f0'):
            f3d.show_between(s, actor.f0, actor.f1)
        MOUTH_DBG.append('%s bag at %s parent %s' % (actor.name, tuple(round(float(v), 3) for v in _MOUTHC[src]), par.name))
    if not idx:
        return
    if actor.mesh.data.users > 1:
        actor.mesh.data = actor.mesh.data.copy(); me = actor.mesh.data
    if 'usta_unutra' not in [m.name for m in me.materials if m]:
        me.materials.append(mm)
    k = [m.name if m else '' for m in me.materials].index('usta_unutra')
    for i in idx:
        me.polygons[i].material_index = k


def _hair_mat(col):
    name = 'vlasi_%02x%02x%02x' % tuple(int(min(1, c) * 255) for c in col)
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs['Roughness'].default_value = 0.42
    bs.inputs['Specular IOR Level'].default_value = 0.35
    hi = nt.nodes.new('ShaderNodeHairInfo')
    ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'
    ma.inputs[1].default_value = 0.9; ma.inputs[2].default_value = 0.55
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Color'].default_value = (col[0], col[1], col[2], 1)
    nt.links.new(hi.outputs['Random'], ma.inputs[0])
    nt.links.new(ma.outputs[0], hs.inputs['Value'])
    nt.links.new(hs.outputs['Color'], bs.inputs['Base Color'])
    return m


_HAIRC = {}


def hair(actor, src, col, top=0.032, side=0.011, part=1.0, n=26000, front=0.106, lift=0.42, seed=1, parent=None, back=0.85):
    """real hair strands (Curves) grown from the scalp of `src`, combed back and to one side; follows the head.
    The strand data is built once per look and shared by all copies of the character."""
    ck = (src, tuple(col), top, side, part, n, front, lift, seed, back)
    if ck not in _HAIRC:
        _HAIRC[ck] = _hair_build(src, col, top, side, part, n, front, lift, seed, back)
    ob = bpy.data.objects.new(actor.name + '_vlasi', _HAIRC[ck])
    f3d.COL.objects.link(ob)
    ob.parent = parent or bpy.data.objects[actor.name + '_lookscale']
    try:
        bpy.context.scene.render.hair_type = 'STRIP'; bpy.context.scene.render.hair_subdiv = 1
    except Exception:
        pass
    return ob


def _hair_build(src, col, top, side, part, n, front, lift, seed, back):
    import numpy as np, izgled
    d = izgled.head_data(src)
    rng = np.random.default_rng(seed)
    P, N, U, F, L = d['P'], d['N'], d['U'], d['F'], d['L']
    ws = izgled.region(d, 'scalp', front); wt = izgled.region(d, 'top', front)
    T = d['tris']
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) * 0.5
    wtri = ws[T].mean(1)
    pr = area * (wtri > 0.2)
    pr = pr / pr.sum()
    ti = rng.choice(len(T), size=n, p=pr)
    r1 = np.sqrt(rng.random(n)); r2 = rng.random(n)
    bc = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
    tv = T[ti]
    p0 = (P[tv] * bc[:, :, None]).sum(1)
    nn = (N[tv] * bc[:, :, None]).sum(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    s_ = (ws[tv] * bc).sum(1); t_ = (wt[tv] * bc).sum(1)
    keep = s_ > 0.45
    p0, nn, s_, t_ = p0[keep], nn[keep], s_[keep], t_[keep]
    n = len(p0)
    ctop = -F * back + L * part * 0.55
    cside = -U * 0.75 - F * 0.55
    comb = t_[:, None] * ctop[None] + (1 - t_[:, None]) * cside[None] + rng.normal(0, 0.22, (n, 3))
    tan = comb - nn * (nn * comb).sum(1, keepdims=True)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    ln = (side + (top - side) * t_) * rng.uniform(0.75, 1.15, n) * np.clip((s_ - 0.45) / 0.3, 0.35, 1.0)
    K = 5
    pts = np.empty((n, K, 3)); pts[:, 0] = p0 - nn * 0.0015
    lf = lift * (0.45 + 0.55 * t_)[:, None]
    for k in range(1, K):
        fr = k / (K - 1.0)
        dv = nn * (1 - fr) ** 2 * lf + tan * (0.35 + 1.0 * fr) - nn * 0.22 * fr - U[None] * 0.12 * fr
        dv /= np.linalg.norm(dv, axis=1, keepdims=True) + 1e-9
        pts[:, k] = pts[:, k - 1] + dv * (ln[:, None] / (K - 1))
    cu = bpy.data.hair_curves.new('vlasi_' + src)
    cu.add_curves([K] * n)
    cu.attributes['position'].data.foreach_set('vector', pts.reshape(-1).astype('f4'))
    rad = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT')
    rr = np.tile(np.linspace(0.00042, 0.00012, K), n).astype('f4')
    rad.data.foreach_set('value', rr)
    cu.materials.append(_hair_mat(col))
    return cu


def blink_at(actor, f):
    """one blink at frame f on top of whatever expression is planned there"""
    plan = sorted(getattr(actor, '_faceplan', []))
    name, w = 'neutral', 1.0
    for fr, nm, ww in plan:
        if fr <= f:
            name, w = nm, ww
    if any(f - 4 <= fr <= f + 6 for fr, _, _ in plan):          # an expression change is in the way: skip
        return
    expr(actor, f - 3, name, w, plan=False); expr(actor, f, name, w, add='blink', plan=False)
    expr(actor, f + 1, name, w, add='blink', plan=False); expr(actor, f + 5, name, w, plan=False)


def blinks(actor, f0, f1, seed=0, first=(10, 40)):
    """call AFTER all expr() keys of the actor"""
    r = random.Random(seed)
    f = f0 + r.randint(*first)
    while f < f1 - 7:
        blink_at(actor, f)
        f += r.randint(60, 120)
