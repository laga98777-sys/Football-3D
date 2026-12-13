"""Kanu & Harry Redknapp - "he's 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""
import bpy, bmesh, sys, os, json, math, importlib, random
import numpy as np
from mathutils import Vector, Matrix

BASE = os.environ.get('F3D_BASE') or os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(BASE, 'lib'))
import f3d, sets, rb, glatko, izgled
importlib.reload(f3d); importlib.reload(sets); importlib.reload(rb); importlib.reload(glatko); importlib.reload(izgled)
from f3d import Shot, key, interp, show_between, box, sphere, cyl, empty, text, mat, stripes, pbr
from sets import Set

NAME = 'kanu'
FONT = os.path.join(BASE, 'lib', 'Anton.ttf')
W = glatko.Rijeci(os.path.join(BASE, 'glas', NAME + '_timing.json'))
T = W.T
FPS = 30
PI = math.pi
F = lambda t: int(round(t * FPS)) + 1
SH = dict(W.sh)
END = F(T['duration']) + 2
SH[28] = (SH[28][0], END + 1)


def wf(word, s=None, default=None, n=1):
    try:
        return W.f(word, n, s=s)
    except Exception:
        if default is not None:
            return default
        a, b = SH[s]
        return (a + b) // 2


f3d.reset(FPS)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
f3d.collection('world')
SUN = f3d.world()
sets.ground()
rb.load(os.path.join(BASE, 'lib'))

WHT, BLK = (0.95, 0.95, 0.95), (0.03, 0.03, 0.03)
POM = (0.04, 0.13, 0.62)
R90 = (PI / 2, 0, 0)
M_BLK = lambda: mat('black', BLK, rough=0.4)
M_MET = lambda: mat('metal', (0.3, 0.3, 0.32), metal=0.6, rough=0.4)
M_CHR = lambda: mat('chrome', (0.75, 0.76, 0.78), metal=0.9, rough=0.22)
many = sets._many_boxes


# =================================================================== TEXTURES
def _px(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def _newimg(name, A):
    im = bpy.data.images.new(name, A.shape[1], A.shape[0])
    im.pixels.foreach_set(A.astype(np.float32).ravel())
    im.pack()
    return im


def _patch_number(A):
    A[504:562, 466:558] = A[444:502, 466:558]
    A[619:759, 455:570] = A[469:609, 455:570]
    return A


_B4 = _px(bpy.data.images['IB_blue4'])
_r, _g, _b = _B4[..., 0], _B4[..., 1], _B4[..., 2]
_BLUE = (_b > _r + 0.15) & (_b > _g + 0.10)
_WHITE = np.minimum(np.minimum(_r, _g), _b) > 0.72
_yy, _xx = np.mgrid[0:1024, 0:1024]
_SHORTS = _WHITE & (_yy > 798) & ((_xx < 290) | (_xx > 735))
_SKIN = (_r > _b + 0.06) & (_r > 0.2) & ((_r - _g) < 0.3) & ~_BLUE & ~_WHITE


def _recol(col, shorts=None, socks=None):
    A = _patch_number(_B4.copy())
    s = np.clip(A[..., 2] / 0.72, 0, 1.35)
    bl = (A[..., 2] > A[..., 0] + 0.15) & (A[..., 2] > A[..., 1] + 0.10)
    for c in range(3):
        A[..., c] = np.where(bl, s * col[c], A[..., c])
    sc = shorts or col
    s2 = np.clip(A[..., :3].mean(-1) / 0.93, 0, 1.1)
    wb = (bl | _SHORTS) & (_yy > 940) & ((_xx < 290) | (_xx > 735))      # jagged shirt colour on the waistband -> shorts
    for c in range(3):
        A[..., c] = np.where(_SHORTS, s2 * sc[c], A[..., c])
        A[..., c] = np.where(wb, 0.97 * sc[c], A[..., c])
    return A


KITS = {
    'pom': _recol(POM, (0.93, 0.93, 0.93)),
    'opp': _recol((0.80, 0.80, 0.82), (0.10, 0.10, 0.12)),
    'bib': _recol((0.95, 0.75, 0.05), (0.93, 0.93, 0.93)),
}
_KIMG = {}
if os.environ.get('K_KITDUMP'):
    np.save(os.path.join(BASE, 'prev', 'kit_pom.npy'), KITS['pom'][::-1, :, :3])
    np.save(os.path.join(BASE, 'prev', 'kit_b4.npy'), _B4[::-1, :, :3])
    raise SystemExit


def _body_mats(actor, A, nm):
    im = _newimg(nm, A)
    mats = {}
    for m in bpy.data.objects['ACTM_' + actor].data.materials:
        if m and m.name.startswith('MB_'):
            m2 = m.copy()
            m2.name = 'M' + nm
            for n in m2.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('IB_'):
                    n.image = im
            mats[m.name] = m2
    return mats


def kit_image(actor, kit, ratio=None):
    k = (actor, kit, None if ratio is None else tuple(np.round(ratio, 3)))
    if k not in _KIMG:
        own = _px(bpy.data.images['IB_' + actor])
        if ratio is not None:
            own = own.copy()
            for c in range(3):
                own[..., c] = np.clip(own[..., c] * ratio[c], 0, 1)
        A = np.where(_SKIN[..., None], own, KITS[kit]).astype(np.float32)
        _KIMG[k] = _body_mats(actor, A, 'KIT_%s_%s_%d' % (actor, kit, len(_KIMG)))
    return _KIMG[k]


def _hands(A):
    """hands sit in the two bottom corners of the Rocketbox body texture"""
    return (_yy < 200) & ((_xx < 215) | (_xx > 809))


def _harry_suit(A):
    """tweed jacket -> light grey suit, maroon shirt -> white shirt + dark striped tie, black trousers -> grey"""
    A = A.copy()
    r, g, b = A[..., 0].copy(), A[..., 1].copy(), A[..., 2].copy()
    lum = (r + g + b) / 3
    hands = _hands(A) & (r > 0.35)
    shirt = (r > 0.14) & (r > 1.55 * g) & (r > 1.4 * b) & ~hands
    trous = ~shirt & ~hands & ((_xx < 317) | (_xx > 707)) & (_yy > 584)
    jacket = ~shirt & ~hands & ~trous & (lum > 0.10)
    for c, v in enumerate((0.74, 0.75, 0.78)):
        A[..., c] = np.where(jacket, (0.42 + (np.clip(lum * 1.75, 0, 1) - 0.42) * 0.55) * v, A[..., c])
        A[..., c] = np.where(trous, (0.20 + lum * 1.5) * v, A[..., c])
    sl = np.clip(0.62 + r * 1.3, 0, 1.0)
    for c in range(3):
        A[..., c] = np.where(shirt, sl * 0.95, A[..., c])
    tie = shirt & (np.abs(_xx - 512) < 15) & (_yy > 300) & (_yy < 700)
    stripe = ((_xx + _yy) % 22) < 3
    for c in range(3):
        A[..., c] = np.where(tie, np.where(stripe, 0.75, 0.03), A[..., c])
    return A


def _adams_suit(A):
    """black suit, red tie -> charcoal blazer, open white shirt"""
    A = A.copy()
    r, g, b = A[..., 0].copy(), A[..., 1].copy(), A[..., 2].copy()
    lum = (r + g + b) / 3
    hands = _hands(A) & (r > 0.35)
    red = (r > 0.18) & (r > 1.7 * g) & ~hands
    for c in range(3):
        A[..., c] = np.where(red, np.clip(0.7 + r * 0.5, 0, 0.95), A[..., c])
    dark = (lum < 0.22) & ~hands & ~red
    for c, v in enumerate((0.085, 0.10, 0.105)):
        A[..., c] = np.where(dark, v * (0.55 + lum * 6.0), A[..., c])
    return A


def _blue_track(A):
    """red tracksuit -> Pompey blue"""
    A = A.copy()
    r, g, b = A[..., 0].copy(), A[..., 1].copy(), A[..., 2].copy()
    red = (r > 0.15) & (r > 1.6 * g) & ~(_hands(A) & (g > 0.3))
    A[..., 0] = np.where(red, b * 0.5, r); A[..., 2] = np.where(red, np.clip(r * 1.15, 0, 1), b); A[..., 1] = np.where(red, g * 1.2, g)
    return A


def _doc_coat(A):
    """blue t-shirt -> white medical polo"""
    A = A.copy()
    r, g, b = A[..., 0].copy(), A[..., 1].copy(), A[..., 2].copy()
    tee = (b > r + 0.05) & (b > 0.25) & (_yy < 560) & ~_hands(A)
    lum = (r + g + b) / 3
    for c in range(3):
        A[..., c] = np.where(tee, np.clip(0.45 + lum * 1.1, 0, 0.96), A[..., c])
    return A


def _dark_jeans(A):
    A = A.copy()
    r, g, b = A[..., 0], A[..., 1], A[..., 2]
    blue = (b > r + 0.03) & (b > 0.12)
    lum = A[..., :3].mean(-1)
    for c, v in enumerate((0.10, 0.11, 0.15)):
        A[..., c] = np.where(blue, v * (0.4 + lum * 1.8), A[..., c])
    return A


BODYFN = {'harry': _harry_suit, 'adams': _adams_suit, 'bluetrack': _blue_track, 'doc': _doc_coat, 'darkjeans': _dark_jeans}
_BIMG = {}


def body_image(actor, tag):
    if (actor, tag) not in _BIMG:
        _BIMG[(actor, tag)] = _body_mats(actor, BODYFN[tag](_px(bpy.data.images['IB_' + actor])), 'BODY_%s_%s' % (actor, tag))
    return _BIMG[(actor, tag)]


# =================================================================== HYBRID ACTOR (body of one avatar + head of another)
def hybrid(new, body, head):
    col = bpy.data.collections['rb_src']
    arm = bpy.data.objects['ACT_' + body].copy()
    arm.name = 'ACT_' + new
    col.objects.link(arm)

    def part(src, prefix):
        o = bpy.data.objects['ACTM_' + src].copy()
        o.data = o.data.copy()
        col.objects.link(o)
        keep = [i for i, m in enumerate(o.data.materials) if m and m.name.startswith(prefix)]
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in keep], context='FACES')
        for f in bm.faces:
            f.material_index = keep.index(f.material_index)
        bm.to_mesh(o.data); bm.free()
        ms = [o.data.materials[i] for i in keep]
        o.data.materials.clear()
        for m in ms:
            o.data.materials.append(m)
        return o
    b, h = part(body, 'MB_'), part(head, 'MH_')
    h.data.uv_layers.active.name = b.data.uv_layers.active.name
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=b, object=b, selected_objects=[b, h], selected_editable_objects=[b, h]):
        bpy.ops.object.join()
    b.name = 'ACTM_' + new
    b.parent = arm
    for md in b.modifiers:
        if md.type == 'ARMATURE':
            md.object = arm
    for i, m in enumerate(b.data.materials):
        pre = m.name[:3]                                   # MB_ / MH_
        m2 = m.copy(); m2.name = pre + new
        for n in m2.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('I' + pre[1] + '_'):
                im = n.image.copy(); im.name = 'I' + pre[1] + '_' + new
                n.image = im
        b.data.materials[i] = m2
    return b


hybrid('adams', 'souness', 'dean')

# =================================================================== LOOKS
def _skin_mean(actor):
    A = _px(bpy.data.images['IH_' + actor])
    m = izgled._skin_mask(A)
    return tuple(float(v) for v in A[..., :3][m].mean(0))


izgled.HAIR['harry'] = dict(paint=[('scalp', 0.88, 0.5, 0.106)], shell=[])
izgled.HAIR['adams'] = dict(paint=[('scalp', 0.85, 0.55, 0.112)], shell=[])
izgled.HAIR['rows'] = dict(paint=[('scalp', 0.55, 0.3, 0.098)], shell=[])
izgled.BEARD['kanu'] = dict(paint=[('goatee', 0.55, 0.7)], shell=[])

_HS = _skin_mean('redknapp')
_raster0 = izgled._raster


def _raster_dil(d, w, size):
    """painted hair: spread the mask a few pixels past the UV island borders so no seam line shows on the scalp"""
    out = _raster0(d, w, size)
    for _ in range(4):
        nb = out.copy()
        nb[1:, :] = np.maximum(nb[1:, :], out[:-1, :]); nb[:-1, :] = np.maximum(nb[:-1, :], out[1:, :])
        nb[:, 1:] = np.maximum(nb[:, 1:], out[:, :-1]); nb[:, :-1] = np.maximum(nb[:, :-1], out[:, 1:])
        out = np.where(out < 0.004, nb, out)
    return out


izgled._raster = _raster_dil
SANDY = (0.17, 0.11, 0.065)
GREY = (0.12, 0.115, 0.105)
CAST = {
    'harry':    dict(src='redknapp', body='harry', hair='harry', hair_col=SANDY, beard='none',
                     skin=(_HS[0] * 1.04, _HS[1] * 0.93, _HS[2] * 0.90), ohide=True),
    'adams':    dict(src='adams', body='adams', hair='adams', hair_col=GREY, beard='none', rect_glasses=True),
    'kanu':     dict(src='dia_kit', kit='pom', hair='rows', beard='kanu', rows=True, h=1.07),
    'kanu_bib': dict(src='dia_kit', kit='bib', hair='rows', beard='kanu', rows=True, h=1.07),
    'kanu_cas': dict(src='dia_casual', hair='rows', beard='kanu', rows=True, h=1.07),
    'kitman':   dict(src='kitman', body='bluetrack', hair='none', beard='none'),
    'doc':      dict(src='physio', body='doc', hair='none', beard='none'),
}


def _tube(bm, pts, r, U, Fw, closed=True, sides=4, rfun=None):
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        a = pts[(i + 1) % n] - pts[i - 1] if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        a.normalize()
        s1 = a.cross(U if abs(a.dot(U)) < 0.9 else Fw).normalized()
        s2 = a.cross(s1).normalized()
        rr = r * (rfun(i) if rfun else 1.0)
        rings.append([bm.verts.new(p + (s1 * math.cos(2 * PI * k / sides) + s2 * math.sin(2 * PI * k / sides)) * rr) for k in range(sides)])
    for i in range(n if closed else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))


def rect_glasses(name, src, col=(0.035, 0.035, 0.045)):
    """thick dark rectangular frames (Tony Adams)"""
    d = izgled.head_data(src)
    U, Fw, L = Vector(d['U']), Vector(d['F']), Vector(d['L'])
    base = Vector(d['nose']) + U * 0.034 - Fw * 0.021
    me = bpy.data.meshes.new(name + '_gl')
    bm = bmesh.new()
    for side in (-1, 1):
        cx = base + L * (side * 0.033)
        pts = []
        for k in range(20):
            t = 2 * PI * k / 20
            px, pz = math.cos(t), math.sin(t)
            px = math.copysign(abs(px) ** 0.45, px) * 0.026
            pz = math.copysign(abs(pz) ** 0.45, pz) * 0.0165
            pts.append(cx + L * px + U * pz - Fw * (0.004 * (px / 0.026) ** 2))
        _tube(bm, pts, 0.0030, U, Fw)
        hinge = base + L * (side * 0.060) + U * 0.006 - Fw * 0.004
        ear = base + L * (side * 0.073) - Fw * (d['yfront'] + 0.02) + U * 0.002
        _tube(bm, [hinge, hinge.lerp(ear, 0.5) + L * side * 0.004, ear], 0.0026, U, Fw, closed=False)
    _tube(bm, [base + L * -0.008 + U * 0.008, base + U * 0.011 + Fw * 0.002, base + L * 0.008 + U * 0.008], 0.0026, U, Fw, closed=False)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + '_gl', me)
    f3d.COL.objects.link(o)
    o.data.materials.append(mat('rectglasses', col, rough=0.3))
    return o


_ROWS = {}


def cornrow_mesh(src):
    """braided rows running straight back over the scalp, loose ends at the nape (built once per source head)"""
    if src in _ROWS:
        return _ROWS[src]
    d = izgled.head_data(src)
    U, Fw, L = Vector(d['U']), Vector(d['F']), Vector(d['L'])
    hv = d['onhead'] & (d['W'] > 0.5)
    x, y, z = d['x'][hv], d['y'][hv], d['z'][hv]
    P = d['P'][hv]
    ZC = 0.055                                             # centre of the skull above the nose tip
    ang = np.arctan2(z - ZC, y)                            # 0 = forward, pi/2 = up, pi = back
    rad = np.hypot(z - ZC, y)
    # origin of the (x, y, z) face frame in head-bone space
    i0 = int(np.argmin(np.abs(x) + np.abs(y) + np.abs(z - ZC)))
    O = Vector(P[i0]) - L * float(x[i0]) - Fw * float(y[i0]) - U * float(z[i0])
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(p) for p in d['P']], [tuple(int(i) for i in t) for t in d['tris']])
    bm = bmesh.new()
    R = 0.0056
    for k in range(-5, 6):
        xk = k * 0.0128
        a0 = math.radians(38 + 2.5 * abs(k))                # hairline
        a1 = math.radians(184 - 2.0 * abs(k))               # back of the head
        pts = []
        N = 34
        for i in range(N + 1):
            a = a0 + (a1 - a0) * i / N
            dv = Fw * math.cos(a) + U * math.sin(a)
            hit = bvh.ray_cast(O + L * xk + U * ZC + dv * 0.4, -dv)
            if hit[0] is None:
                continue
            pts.append(hit[0] + dv * (R * 0.55))
        if len(pts) < 8:
            continue
        last = pts[-1]
        for j in range(1, 5):                               # loose braid ends, hugging the neck
            pts.append(last - U * (0.011 * j) + Fw * (0.004 * j) + L * (0.0008 * j * (1 if k >= 0 else -1)))
        _tube(bm, pts, R, U, Fw, closed=False, sides=6, rfun=lambda i: 1.0 + 0.22 * math.sin(i * 2.4) if 0 < i < 38 else 0.6)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new('rows_' + src)
    bm.to_mesh(me); bm.free()
    _ROWS[src] = me
    return me


def cornrows(name, src):
    o = bpy.data.objects.new(name + '_rows', cornrow_mesh(src))
    f3d.COL.objects.link(o)
    if not o.data.materials:
        o.data.materials.append(izgled._hair_mat((0.012, 0.010, 0.008), 0.004))
    return o


_OMAT = {}


def _otint(actor, col):
    """recolour the alpha hair cards (MO_) of an avatar"""
    if actor not in _OMAT:
        out = {}
        for m in bpy.data.objects['ACTM_' + actor].data.materials:
            if m and m.name.startswith('MO_'):
                m2 = m.copy(); m2.name = 'MOT_' + actor
                for n in m2.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('IO_'):
                        A = _px(n.image).copy()
                        lum = A[..., :3].mean(-1)
                        for c in range(3):
                            A[..., c] = np.clip(lum * 1.9 * col[c] / max(col), 0, 1) * max(col) * 1.6
                        n.image = _newimg('IOT_' + actor, A)
                out[m.name] = m2
        _OMAT[actor] = out
    return _OMAT[actor]


def A(name, actor, S, f0, f1, kit=None, h=1.0):
    look = CAST.get(actor)
    ratio = None
    if look:
        actor, kit, h = look['src'], look.get('kit'), look.get('h', 1.0)
        ratio = izgled.skin_ratio(actor, look['skin']) if look.get('skin') else np.ones(3)
    a = rb.Actor(name, actor, height=h)
    mats = dict(kit_image(actor, kit, ratio)) if kit else {}
    if look and look.get('body'):
        mats.update(body_image(actor, look['body']))
    if look:
        for m in bpy.data.objects['ACTM_' + actor].data.materials:
            if m and m.name.startswith('MH_'):
                im = izgled.face_image(actor, ratio, izgled.paints_for(look), 'IH_%s_%s' % (actor, name.rstrip('0123456789_')))
                mats[m.name] = izgled.swap_image(m, 'IH_', im, 'MHT_%s_%s' % (actor, im.name))
        if look.get('otint'):
            mats.update(_otint(actor, look['otint']))
        if look.get('ohide'):                      # no alpha hair cards: the painted scalp is the hair
            for m in bpy.data.objects['ACTM_' + actor].data.materials:
                if m and m.name.startswith('MO_'):
                    mats[m.name] = mat('clearhair', (0, 0, 0), alpha=0.0)
    if mats:
        a.mesh.data = a.mesh.data.copy()
        for i, m in enumerate(a.mesh.data.materials):
            if m and m.name in mats:
                a.mesh.data.materials[i] = mats[m.name]
    a.origin = S.o
    a.show(f0, f1)
    a.f0, a.f1, a.src = f0, f1, actor
    if look:
        izgled.dress(a, actor, f0, f1, look, seed=len(name))
        sc = bpy.data.objects[name + '_lookscale']
        if look.get('rect_glasses'):
            rect_glasses(name, actor).parent = sc
        if look.get('rows'):
            cornrows(name, actor).parent = sc
    return a


def target(S, x, y, z, name='tg'):
    return empty(name, S.p(x, y, z))


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    t = t * t * (3 - 2 * t)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def move(a, f0, f1, p0, p1, clip='walk_neutral_01', blend=8, offset=0, z0=0.0, z1=0.0):
    """like rb.Actor.move but the stride is scaled with the actor's height and z can ramp"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    hd = math.atan2(dx, -dy)
    v = math.hypot(dx, dy) / max(1e-6, (f1 - f0) / FPS)
    cs = ((rb.CLIPS.get('m_' + clip) or {}).get('speed', 0) or v) * a.height
    sp = min(1.5, max(0.7, v / cs))
    a.play(clip, f0, f1, speed=sp, blend=blend, offset=offset)
    a.at(f0, p0[0], p0[1], hd, z=z0, kind='LINEAR')
    a.at(f1, p1[0], p1[1], hd, z=z1, kind='LINEAR')


# =================================================================== FACE TEST
if os.environ.get('K_FACE'):
    exec(compile(open(os.path.join(BASE, 'run', 'k_face_test.py'), encoding='utf-8').read(), 'k_face_test.py', 'exec'))

# =================================================================== CAST TEST
if os.environ.get('K_CAST'):
    f3d.collection('shot99')
    TS = Set('test', (3000, 0))
    box('tbg', (20, 0.2, 6), TS.p(0, 3, 3), mat('tbg', (0.45, 0.5, 0.55)), None, bevel=0)
    f3d.area('tl', TS.p(0, -4, 3), 500, 6, target=TS.p(0, 0, 1.6))
    names = list(CAST)
    if os.environ.get('K_CASTN'):
        izgled.HAIR['h2'] = dict(paint=[('scalp', 0.88, 0.5, 0.106)], shell=[])
        izgled.HAIR['h3'] = dict(paint=[('scalp', 0.88, 0.5, 0.106)], shell=[('top', 0.005, 0.0025, 0.0, 0.2, 0.106)])
        izgled.HAIR['h4'] = dict(paint=[('scalp', 0.88, 0.5, 0.106)], shell=[('scalp', 0.0025, 0.0025, 0.0, 0.0, 0.106)])
        SG = (0.17, 0.11, 0.065)
        for k_, hh_ in enumerate(('h2', 'h3', 'h4')):
            CAST['harry' + hh_] = dict(CAST['harry'], hair=hh_, hair_col=SG, otint=SG)
        CAST['adams2'] = dict(CAST['adams'], hair='h2')
        names = ['harry', 'harryh2', 'harryh3', 'harryh4', 'adams', 'adams2']
    for k, n in enumerate(names):
        a = A('t_' + n, n, TS, 1, 100)
        a.at(1, (k - (len(names) - 1) / 2) * 1.2, 0, 0.0)
        a.play('idle_neutral_01', 1, 110)
    rb.hide_sources()
    f3d.finalize()
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = lc.name not in ('world', 'shot99')
    s = scene
    s.frame_set(50)
    cd = bpy.data.cameras.new('closecam'); cd.type = 'ORTHO'
    cc = bpy.data.objects.new('closecam', cd); s.collection.objects.link(cc)
    s.camera = cc
    s.render.engine = 'BLENDER_EEVEE'
    s.render.image_settings.media_type = 'IMAGE'
    s.render.image_settings.file_format = 'JPEG'
    s.render.resolution_percentage = 100
    glatko.izgled()
    for n in names:
        arm = bpy.data.objects['t_' + n + '_arm']
        hp = arm.matrix_world @ arm.pose.bones['Bip01 Head'].head
        for tag, ang, sc_, zz, rx, ry in (('f', 0.0, 0.46, hp.z + 0.09, 460, 520), ('s', 0.95, 0.46, hp.z + 0.09, 460, 520),
                                         ('k', 2.6, 0.46, hp.z + 0.09, 460, 520), ('b', 0.25, 2.25, 1.0, 300, 560)):
            cd.ortho_scale = sc_
            cc.location = (hp.x + 4 * math.sin(ang), hp.y - 4 * math.cos(ang), zz)
            cc.rotation_euler = (PI / 2, 0, ang)
            s.render.resolution_x, s.render.resolution_y = rx, ry
            s.render.filepath = os.path.join(BASE, 'prev', 'kcast', 'kc_%s_%s.jpg' % (n, tag))
            bpy.ops.render.render(write_still=True)
    open(os.path.join(BASE, 'run', 'result_k.txt'), 'w').write('DONE cast')
    raise SystemExit

exec(compile(open(os.path.join(BASE, 'videi', NAME, 'kanu_sc.py'), encoding='utf-8').read(), 'kanu_sc.py', 'exec'))
