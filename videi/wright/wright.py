"""Ian Wright & Mr Pigden - the reunion at Highbury. 23 recenice / 26 kadrova, 1080x1920."""
import bpy, sys, os, json, math, importlib, random
import numpy as np
from mathutils import Vector, Matrix

BASE = os.environ.get('F3D_BASE') or os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(BASE, 'lib'))
import f3d, sets, rb, glatko, izgled
importlib.reload(f3d); importlib.reload(sets); importlib.reload(rb); importlib.reload(glatko); importlib.reload(izgled)
from f3d import Shot, key, interp, show_between, box, sphere, cyl, empty, text, mat, stripes, pbr
from sets import Set

NAME = 'wright'
FONT = os.path.join(BASE, 'lib', 'Anton.ttf')
W = glatko.Rijeci(os.path.join(BASE, 'glas', NAME + '_timing.json'))
T = W.T
FPS = 30
PI = math.pi
F = lambda t: int(round(t * FPS)) + 1
SH = dict(W.sh)


def wf(word, s=None, default=None):
    try:
        return W.f(word, s=s)
    except Exception:
        if default is not None:
            return default
        a, b = SH[s]
        return (a + b) // 2


def split(i, j, fr):
    a, b = SH[i]
    fr = max(a + 14, min(b - 14, fr))
    SH[i] = (a, fr); SH[j] = (fr, b)


END = F(T['duration']) + 2
SH[23] = (SH[23][0], END + 1)
split(13, 24, wf('played', 13))          # Arsenal goal | England
split(19, 25, wf('felt', 19))            # the hug | seven years old again
split(21, 26, wf('picked', 21))          # the young pilot | the flypast

f3d.reset(FPS)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
f3d.collection('world')
f3d.world()
sets.ground()
rb.load(os.path.join(BASE, 'lib'))

WHT, BLK = (0.95, 0.95, 0.95), (0.03, 0.03, 0.03)
RED, NAVY = (0.78, 0.03, 0.06), (0.05, 0.07, 0.22)
R90 = (PI / 2, 0, 0)
M_BLK = lambda: mat('black', BLK, rough=0.4)
M_MET = lambda: mat('metal', (0.3, 0.3, 0.32), metal=0.6, rough=0.4)
many = sets._many_boxes


# =================================================================== KITS
def _px(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def _patch_number(A):
    A[504:562, 466:558] = A[444:502, 466:558]          # the dark collar patch (must go before it is copied over the number)
    A[619:759, 455:570] = A[469:609, 455:570]
    return A


_B4 = _px(bpy.data.images['IB_blue4'])
_r, _g, _b = _B4[..., 0], _B4[..., 1], _B4[..., 2]
_BLUE = (_b > _r + 0.15) & (_b > _g + 0.10)
_WHITE = np.minimum(np.minimum(_r, _g), _b) > 0.72
_yy, _xx = np.mgrid[0:1024, 0:1024]
_SHORTS = _WHITE & (_yy > 798) & ((_xx < 290) | (_xx > 735))
_SKIN = (_r > _b + 0.06) & (_r > 0.2) & ((_r - _g) < 0.3) & ~_BLUE & ~_WHITE


def _recol(col, shorts=None, sleeves=None):
    A = _patch_number(_B4.copy())
    s = np.clip(A[..., 2] / 0.72, 0, 1.35)
    bl = (A[..., 2] > A[..., 0] + 0.15) & (A[..., 2] > A[..., 1] + 0.10)
    for c in range(3):
        A[..., c] = np.where(bl, s * col[c], A[..., c])
    if sleeves:
        sl = bl & (_yy > 425) & (_yy < 692) & (((_xx > 264) & (_xx < 406)) | ((_xx > 617) & (_xx < 760)))
        for c in range(3):
            A[..., c] = np.where(sl, np.clip(s, 0, 1.05) * sleeves[c], A[..., c])
    sc = shorts or col
    s2 = np.clip(A[..., :3].mean(-1) / 0.93, 0, 1.1)
    for c in range(3):
        A[..., c] = np.where(_SHORTS, s2 * sc[c], A[..., c])
    return A


def _england():
    A = _patch_number(_px(bpy.data.images['IB_bolton8']).copy())
    s2 = np.clip(A[..., :3].mean(-1) / 0.93, 0, 1.1)
    for c in range(3):
        A[..., c] = np.where(_SHORTS, s2 * NAVY[c], A[..., c])
    return A


KITS = {
    'ars': _recol(RED, (0.93, 0.93, 0.93), sleeves=(0.93, 0.93, 0.93)),
    'eng': _england(),
    'opp': _recol((0.10, 0.22, 0.62)),
    'gk': _recol((0.55, 0.85, 0.10), (0.08, 0.08, 0.08)),
    'school': _recol((0.36, 0.38, 0.44), (0.10, 0.10, 0.13)),
    'school2': _recol((0.42, 0.20, 0.20), (0.10, 0.10, 0.13)),
    'gkk': _recol((0.15, 0.50, 0.25), (0.10, 0.10, 0.10)),
}
_KIMG = {}
if os.environ.get('W_DUMP'):
    for _k, _A in (('ars', KITS['ars']), ('b4', _B4), ('diakit', _px(bpy.data.images['IB_dia_kit']))):
        _im = bpy.data.images.new('dump_' + _k, 1024, 1024)
        _im.pixels.foreach_set(_A.astype(np.float32).ravel())
        _im.filepath_raw = os.path.join(os.environ['W_DUMP'], 'kit_%s.png' % _k); _im.file_format = 'PNG'; _im.save()
    raise SystemExit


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


def _body_mats(actor, A, nm):
    im = bpy.data.images.new(nm, A.shape[1], A.shape[0])
    im.pixels.foreach_set(A.astype(np.float32).ravel())
    im.pack()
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


def _raf(A):
    """dark suit -> RAF blue-grey uniform"""
    A = A.copy()
    mx = A[..., :3].max(-1); lum = A[..., :3].mean(-1)
    dark = (mx < 0.32) & ~izgled._skin_mask(A)
    for c, v in enumerate((0.20, 0.24, 0.31)):
        A[..., c] = np.where(dark, v * (0.55 + lum * 2.6), A[..., c])
    return A


def _coat(A):
    """white shirt -> light stone-grey coat tone, jeans -> dark trousers"""
    A = A.copy()
    r, g, b = A[..., 0], A[..., 1], A[..., 2]
    blue = (b > r + 0.04) & (b > 0.15)
    lum = A[..., :3].mean(-1)
    for c, v in enumerate((0.16, 0.16, 0.19)):
        A[..., c] = np.where(blue, v * (0.4 + lum * 1.6), A[..., c])
    return A


_BIMG = {}


def body_image(actor, tag, fn):
    if (actor, tag) not in _BIMG:
        _BIMG[(actor, tag)] = _body_mats(actor, fn(_px(bpy.data.images['IB_' + actor])), 'BODY_%s_%s' % (actor, tag))
    return _BIMG[(actor, tag)]


# =================================================================== LOOKS
def _skin_mean(actor):
    A = _px(bpy.data.images['IH_' + actor])
    m = izgled._skin_mask(A)
    return tuple(float(v) for v in A[..., :3][m].mean(0))


izgled.HAIR['bald'] = dict(paint=[('scalp', 0.985, 0.06, 0.066)], shell=[])
izgled.HAIR['sides'] = dict(paint=[('scalp', 0.80, 0.55, 0.118)], shell=[('scalp', 0.004, 0.006, 0.0, 0.0, 0.118)])
izgled.HAIR['teacher'] = dict(paint=[('scalp', 0.88, 0.55, 0.102)], shell=[('scalp', 0.007, 0.007, 0.25, 0.0, 0.102)])
izgled.BEARD['tache'] = dict(paint=[('mustache', 0.9, 0.5)], shell=[('mustache', 0.002, 0.004, 0.0)])
izgled.BEARD['tache_goatee'] = dict(paint=[('goatee', 0.80, 0.7)], shell=[])

DIA_SKIN = _skin_mean('dia_casual')
CAPCOL = (0.10, 0.10, 0.12)
CAST = {
    'wright':     dict(src='dia_casual', hair='bald', hair_col=tuple(v * 0.97 for v in DIA_SKIN), beard='none', rglasses=True),
    'wright_ars': dict(src='dia_kit', kit='ars', hair='none', beard='none'),
    'wright_eng': dict(src='dia_kit', kit='eng', hair='none', beard='none'),
    'ian':        dict(src='dia_train', kit='school', hair='none', beard='none', h=0.70, hs=1.26),
    'ian_teen':   dict(src='dia_train', kit='school', hair='none', beard='none', h=0.86, hs=1.10),
    'pig70':      dict(src='dean', hair='teacher', hair_col=(0.34, 0.30, 0.26), beard='tache', beard_col=(0.30, 0.27, 0.24)),
    'pigold':     dict(src='dean', hair='sides', hair_col=(0.90, 0.90, 0.88), beard='tache_goatee', beard_col=(0.62, 0.62, 0.61)),
    'pilot':      dict(src='official', body='raf', hair='none', beard='none'),
}
BODYFN = {'raf': _raf, 'coat': _coat}


def round_glasses(name, src, col=(0.02, 0.02, 0.02)):
    """round black frames like the reference photos"""
    d = izgled.head_data(src)
    U, Fw, L = Vector(d['U']), Vector(d['F']), Vector(d['L'])
    base = Vector(d['nose']) + U * 0.034 - Fw * 0.010
    import bmesh
    me = bpy.data.meshes.new(name + '_rgl')
    bm = bmesh.new()

    def tube(pts, r, closed=True):
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            a = pts[(i + 1) % n] - pts[i - 1] if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            a.normalize()
            s1 = a.cross(U if abs(a.dot(U)) < 0.9 else Fw).normalized()
            s2 = a.cross(s1).normalized()
            rings.append([bm.verts.new(p + (s1 * math.cos(t) + s2 * math.sin(t)) * r) for t in (0, 1.57, 3.14, 4.71)])
        for i in range(n if closed else n - 1):
            r0, r1 = rings[i], rings[(i + 1) % n]
            for k in range(4):
                bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))

    R = 0.0235
    for side in (-1, 1):
        cx = base + L * (side * 0.033)
        pts = [cx + L * (math.cos(2 * PI * k / 24) * R) + U * (math.sin(2 * PI * k / 24) * R) - Fw * (0.004 * math.cos(2 * PI * k / 24) ** 2)
               for k in range(24)]
        tube(pts, 0.0034)
        hinge = base + L * (side * 0.057) + U * 0.006 - Fw * 0.005
        ear = base + L * (side * 0.072) - Fw * (d['yfront'] + 0.02) + U * 0.0
        tube([hinge, hinge.lerp(ear, 0.5) + L * side * 0.004, ear], 0.0015, closed=False)
    tube([base + L * -0.010 + U * 0.012, base + U * 0.016 + Fw * 0.002, base + L * 0.010 + U * 0.012], 0.0016, closed=False)
    tube([base + L * -0.010 + U * 0.004, base + U * 0.007 + Fw * 0.002, base + L * 0.010 + U * 0.004], 0.0014, closed=False)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + '_rgl', me)
    f3d.COL.objects.link(o)
    o.data.materials.append(mat('rglasses', col, rough=0.3))
    return o


def A(name, actor, S, f0, f1, kit=None, h=1.0, hs=1.0):
    look = CAST.get(actor)
    ratio = None
    if look:
        actor, kit, h, hs = look['src'], look.get('kit'), look.get('h', 1.0), look.get('hs', 1.0)
        ratio = izgled.skin_ratio(actor, look['skin']) if look.get('skin') else np.ones(3)
    a = rb.Actor(name, actor, height=h)
    mats = dict(kit_image(actor, kit, ratio)) if kit else {}
    if look and look.get('body'):
        mats.update(body_image(actor, look['body'], BODYFN[look['body']]))
    if look:
        for m in bpy.data.objects['ACTM_' + actor].data.materials:
            if m and m.name.startswith('MH_'):
                im = izgled.face_image(actor, ratio, izgled.paints_for(look), 'IH_%s_%s' % (actor, name.rstrip('0123456789_')))
                mats[m.name] = izgled.swap_image(m, 'IH_', im, 'MHT_%s_%s' % (actor, im.name))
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
        if look.get('rglasses'):
            round_glasses(name, actor).parent = bpy.data.objects[name + '_lookscale']
    if hs != 1.0:
        ad = a.arm.animation_data
        if ad.action is None:
            ad.action = bpy.data.actions.new(name + '_reach')
        pb = a.arm.pose.bones['Bip01 Head']
        pb.scale = (hs,) * 3
        pb.keyframe_insert('scale', frame=1)
        sc = bpy.data.objects.get(name + '_lookscale')
        if sc:
            with interp('CONSTANT'):
                key(sc, 'scale', f0, (h * hs,) * 3)
    return a


KIDS = ('blyth12', 'bolton5', 'leeds6', 'burn10', 'saint6', 'leeds2', 'bpool4', 'blyth15', 'saint5')


def kid(name, k, S, f0, f1, kit=None):
    return A(name, KIDS[k % len(KIDS)], S, f0, f1, kit or ('school', 'school2')[k % 2], h=0.66 + 0.02 * (k % 3), hs=1.26)


def cap_on(a, until=None):
    c = izgled._cap(a.name, izgled.head_data(a.src), CAPCOL)
    c.parent = bpy.data.objects[a.name + '_lookscale']
    show_between(c, a.f0, until or a.f1)
    return c


def cap_in_hand(a, frame, f_from, side='R'):
    """a second cap that sits in the hand from f_from on (grip pose read at `frame`)"""
    c = izgled._cap(a.name + 'h', izgled.head_data(a.src), CAPCOL)
    ctr = sum((Vector(v.co) for v in c.data.vertices), Vector()) / len(c.data.vertices)
    e = empty(a.name + '_capgrip')
    c.parent = e
    c.location = -ctr
    a._ev(frame)
    M, _ = a.palm_matrix(side)
    Rf = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_4x4()          # cap "up" (head X) -> out of the palm
    a.grip(e, '%s Hand' % side, M @ Matrix.Translation((0, 0.02, 0.05)) @ Rf)
    show_between(e, f_from, a.f1)
    return e


def target(S, x, y, z, name='tg'):
    return empty(name, S.p(x, y, z))


def sit(a, f0, x, y, heading, clip, f1, off=30, z=0.0):
    a.at(f0, x, y, heading, z=z)
    a.play(clip, f0 - off, f1 + 10)


def move(a, f0, f1, p0, p1, clip='walk_neutral_01', blend=8, offset=0, z0=0.0, z1=0.0):
    """like rb.Actor.move but the stride is scaled with the actor's height (children) and z can ramp (stairs)"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    hd = math.atan2(dx, -dy)
    v = math.hypot(dx, dy) / max(1e-6, (f1 - f0) / FPS)
    cs = ((rb.CLIPS.get('m_' + clip) or {}).get('speed', 0) or v) * a.height
    sp = min(1.5, max(0.7, v / cs))
    a.play(clip, f0, f1, speed=sp, blend=blend, offset=offset)
    a.at(f0, p0[0], p0[1], hd, z=z0, kind='LINEAR')
    a.at(f1, p1[0], p1[1], hd, z=z1, kind='LINEAR')


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    t = t * t * (3 - 2 * t)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def dribble(b, S, f0, f1, p0, p1, lead=0.65, z=0.11):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    with interp('LINEAR'):
        for f in range(f0, f1 + 1, 5):
            t = (f - f0) / float(f1 - f0)
            kick = 0.25 * abs(math.sin(t * PI * 6))
            key(b, 'location', f, S.p(p0[0] + dx * t + ux * (lead + kick), p0[1] + dy * t + uy * (lead + kick), z))
            key(b, 'rotation_euler', f, (-(f - f0) * 0.45, 0, 0))


def fly(b, S, f0, f1, p0, p1, peak=1.0):
    with interp('LINEAR'):
        n = max(2, f1 - f0)
        for k in range(n + 1):
            t = k / float(n)
            z = p0[2] + (p1[2] - p0[2]) * t + 4 * peak * t * (1 - t)
            key(b, 'location', f0 + k, S.p(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z))
            key(b, 'rotation_euler', f0 + k, (-k * 0.6, 0, k * 0.2))


# =================================================================== SETS
# ---------------------------------------------------------------- school corridor
f3d.collection('set_cor')
COR = Set('cor', (2000, 0))
r = COR.root
box('cfloor', (26, 2.8, 0.06), (0, 0, -0.026), pbr('wood_floor', tile=2.0, fallback=(0.45, 0.32, 0.20)), r, bevel=0)
m_dado = mat('dado', (0.20, 0.38, 0.30), rough=0.35)
m_cream = mat('cream', (0.86, 0.82, 0.70), rough=0.9)
m_door = mat('doorwood', (0.36, 0.22, 0.12), rough=0.45)
for sy in (-1, 1):
    box('cdado', (26, 0.12, 1.15), (0, sy * 1.36, 0.575), m_dado, r, bevel=0)
    box('cwall', (26, 0.10, 2.3), (0, sy * 1.37, 2.3), m_cream, r, bevel=0)
    box('crail', (26, 0.14, 0.06), (0, sy * 1.35, 1.17), mat('rail_d', (0.14, 0.26, 0.20), rough=0.4), r, bevel=0)
for x in (-10, -6, -2, 2, 6, 10):
    box('cdoorfr', (1.15, 0.06, 2.2), (x, 1.31, 1.1), mat('doorfr', (0.90, 0.88, 0.80), rough=0.5), r, bevel=0)
    box('cdoor', (0.95, 0.08, 2.05), (x, 1.29, 1.03), m_door, r, bevel=0.01)
    box('cdoorwin', (0.5, 0.09, 0.6), (x, 1.285, 1.55), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
    sphere('cknob', 0.035, (x + 0.36, 1.23, 1.0), mat('gold', (0.9, 0.7, 0.1), rough=0.25, metal=0.8), r, seg=10)
    box('cwin', (1.9, 0.09, 1.2), (x + 2, -1.31, 2.0), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
    box('cwinbar', (0.05, 0.11, 1.2), (x + 2, -1.30, 2.0), mat('winfr', (0.95, 0.95, 0.95)), r, bevel=0)
for k, x in enumerate((-8, -4, 0.9, 4, 8)):
    box('cboard', (1.2, 0.04, 0.8), (x, 1.30, 1.75), mat('cork', (0.62, 0.45, 0.28), rough=0.9), r, bevel=0)
    for j in range(4):
        box('cpaper', (0.22, 0.045, 0.3), (x - 0.4 + j * 0.27, 1.29, 1.75 + 0.1 * ((j + k) % 2)),
            mat('ppr%d' % ((j + k) % 4), ((0.95, 0.95, 0.9), (0.9, 0.8, 0.4), (0.6, 0.8, 0.9), (0.95, 0.7, 0.7))[(j + k) % 4], rough=0.8), r, bevel=0)
box('cend', (0.15, 2.8, 3.4), (13, 0, 1.7), m_cream, r, bevel=0)
box('cend2', (0.15, 2.8, 3.4), (-13, 0, 1.7), m_cream, r, bevel=0)
for x in (-8, -3, 2, 7):
    f3d.area('corl%d' % x, COR.p(x, 0, 3.3), 70, 2.0, target=COR.p(x, 0.3, 0.8), color=(1.0, 0.95, 0.85))

# ---------------------------------------------------------------- classroom
f3d.collection('set_cls')
CLS = Set('cls', (2200, 0))
r = CLS.root
box('kfloor', (9, 7.6, 0.06), (0, 0, -0.026), pbr('wood_floor', tile=2.0, fallback=(0.45, 0.32, 0.20)), r, bevel=0)
m_cw = mat('clswall', (0.80, 0.78, 0.64), rough=0.9)
box('kwn', (9, 0.15, 3.3), (0, 3.7, 1.65), m_cw, r, bevel=0)
box('kws', (9, 0.15, 3.3), (0, -3.7, 1.65), m_cw, r, bevel=0)
box('kww', (0.15, 7.6, 3.3), (-4.45, 0, 1.65), m_cw, r, bevel=0)
box('kwe', (0.15, 7.6, 3.3), (4.45, 0, 1.65), m_cw, r, bevel=0)
for y in (-2.2, 0.2, 2.4):
    box('kwin', (0.06, 1.7, 1.5), (-4.36, y, 1.9), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
    box('kwinb', (0.07, 0.05, 1.5), (-4.34, y, 1.9), mat('winfr', (0.95, 0.95, 0.95)), r, bevel=0)
box('kboardfr', (3.9, 0.05, 1.5), (0, 3.61, 1.65), mat('doorwood', (0.36, 0.22, 0.12), rough=0.45), r, bevel=0)
box('kboard', (3.7, 0.06, 1.3), (0, 3.59, 1.65), mat('blackboard', (0.07, 0.16, 0.12), rough=0.8), r, bevel=0)
for j, (bx, bw) in enumerate(((-1.2, 1.0), (-0.9, 1.6), (0.9, 0.8), (0.6, 1.3))):
    box('kchalk', (bw, 0.065, 0.03), (bx, 3.585, 2.05 - j * 0.22), mat('chalk', (0.9, 0.9, 0.88), rough=0.9), r, bevel=0)
box('kdoor', (0.08, 0.95, 2.05), (4.38, 1.7, 1.03), m_door, r, bevel=0.01)
box('kdesk_t', (1.5, 0.75, 0.06), (-2.7, 2.7, 0.75), mat('deskwood', (0.36, 0.20, 0.10), rough=0.4), r, bevel=0.01)
box('kdesk_b', (1.4, 0.65, 0.72), (-2.7, 2.7, 0.36), mat('deskwood', (0.36, 0.20, 0.10), rough=0.4), r, bevel=0.01)
for j in range(5):
    box('kposter', (0.7, 0.03, 0.9), (-3 + j * 1.5, -3.61, 1.8), mat('pst%d' % j, ((0.85, 0.3, 0.25), (0.25, 0.5, 0.8), (0.9, 0.8, 0.3), (0.3, 0.65, 0.4), (0.8, 0.5, 0.2))[j], rough=0.8), r, bevel=0)
DX, DY = (-2.0, 0.0, 2.0), (0.4, -1.0, -2.4)
m_dk = mat('kdeskwood', (0.62, 0.46, 0.27), rough=0.5)
dt, dl, cs_, cb = [], [], [], []
for dx in DX:
    for dy in DY:
        dt.append((dx, dy, 0.52, 0.95, 0.52, 0.04))
        for sx in (-0.42, 0.42):
            for sy in (-0.2, 0.2):
                dl.append((dx + sx, dy + sy, 0.25, 0.035, 0.035, 0.5))
        cs_.append((dx, dy - 0.5, 0.31, 0.38, 0.36, 0.04))
        cb.append((dx, dy - 0.69, 0.50, 0.38, 0.04, 0.34))
        for sx in (-0.16, 0.16):
            for sy in (-0.15, 0.15):
                dl.append((dx + sx, dy - 0.5 + sy, 0.15, 0.03, 0.03, 0.3))
many('kdesks', dt + cs_ + cb, m_dk, r)
many('klegs', dl, M_MET(), r)
f3d.area('clsl1', CLS.p(0, 0, 3.4), 220, 5.0, target=CLS.p(0, 0, 0.6), color=(1.0, 0.96, 0.88))
f3d.area('clsl2', CLS.p(-3.6, 1.0, 2.2), 120, 3.0, target=CLS.p(0.5, 0.5, 0.9), color=(0.9, 0.95, 1.0))
f3d.area('clsl3', CLS.p(2.5, 2.8, 2.4), 90, 3.0, target=CLS.p(0, 0.2, 0.9))


def book(name, loc):
    e = empty(name, loc)
    box(name + 'c', (0.30, 0.21, 0.012), (0, 0, 0), mat('bookcover', (0.15, 0.25, 0.55), rough=0.6), e, bevel=0)
    box(name + 'p', (0.28, 0.19, 0.006), (0, 0, 0.009), mat('paper', (0.97, 0.97, 0.95), rough=0.8), e, bevel=0)
    for j in range(5):
        box(name + 'l', (0.10, 0.004, 0.001), (-0.07, 0.06 - j * 0.03, 0.013), mat('ink', (0.1, 0.1, 0.2)), e, bevel=0)
        box(name + 'l', (0.10, 0.004, 0.001), (0.07, 0.06 - j * 0.03, 0.013), mat('ink', (0.1, 0.1, 0.2)), e, bevel=0)
    return e


def crate(name):
    e = empty(name)
    mc = mat('cratem', (0.20, 0.35, 0.65), rough=0.5)
    box(name + 'b', (0.34, 0.24, 0.02), (0, 0, -0.05), mc, e, bevel=0)
    for sx in (-1, 1):
        box(name + 's', (0.02, 0.24, 0.10), (sx * 0.16, 0, 0), mc, e, bevel=0)
        box(name + 't', (0.34, 0.02, 0.10), (0, sx * 0.11, 0), mc, e, bevel=0)
    for i in range(3):
        for j in range(2):
            cyl(name + 'bt', 0.032, 0.13, (-0.10 + i * 0.10, -0.05 + j * 0.10, 0.03), mat('milk', (0.97, 0.97, 0.94), rough=0.3), e, seg=10)
            cyl(name + 'cp', 0.02, 0.02, (-0.10 + i * 0.10, -0.05 + j * 0.10, 0.105), mat('milkcap', (0.75, 0.75, 0.8), metal=0.7, rough=0.3), e, seg=10)
    return e


# ---------------------------------------------------------------- school yard + gate
f3d.collection('set_yd')
YD = Set('yd', (2400, 0))
r = YD.root
box('yasph', (60, 46, 0.06), (0, 0, -0.01), pbr('asphalt', tile=3.0, fallback=(0.30, 0.30, 0.32)), r, bevel=0)
box('ygrass', (22, 14, 0.03), (0, 5.5, 0.03), stripes('ymow', sets.GRASS1, sets.GRASS2, freq=PI / 2.0, axis=1, rough=0.95), r, bevel=0)
m_brick = pbr('brick_wall', tile=2.0, fallback=(0.55, 0.27, 0.20))
box('yschool', (44, 6, 8.5), (0, 19, 4.25), m_brick, r, bevel=0)
box('yroof', (45, 7, 0.5), (0, 19, 8.7), mat('slate', (0.22, 0.22, 0.26)), r, bevel=0)
for i in range(-5, 6):
    for z in (2.2, 5.6):
        box('ywin', (2.2, 0.1, 2.0), (i * 3.8, 15.96, z), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
        box('ywinb', (0.08, 0.12, 2.0), (i * 3.8, 15.95, z), mat('winfr', (0.95, 0.95, 0.95)), r, bevel=0)
mw_ = mat('post', WHT, rough=0.4)
for sx in (-1, 1):
    cyl('ygp', 0.05, 1.6, (sx * 1.6, 9.5, 0.8), mw_, r)
cyl('ygb', 0.05, 3.3, (0, 9.5, 1.6), mw_, r, rot=(0, PI / 2, 0))
mn_ = mat('net', (1, 1, 1), alpha=0.28, rough=0.9)
box('ynetb', (3.2, 0.02, 1.6), (0, 10.5, 0.8), mn_, r, bevel=0)
box('ynett', (3.2, 1.0, 0.02), (0, 10.0, 1.6), mn_, r, bevel=0)
for sx in (-1, 1):
    box('ynets', (0.02, 1.0, 1.6), (sx * 1.6, 10.0, 0.8), mn_, r, bevel=0)
    box('ywall', (26, 0.35, 1.5), (sx * 14.6, -9, 0.75), m_brick, r, bevel=0)
    box('ypil', (0.6, 0.6, 2.3), (sx * 1.6, -9, 1.15), m_brick, r, bevel=0)
    box('ypilcap', (0.75, 0.75, 0.15), (sx * 1.6, -9, 2.37), mat('stonecap', (0.75, 0.73, 0.68), rough=0.8), r, bevel=0.02)
    box('ygate', (1.3, 0.05, 1.5), (sx * 2.2, -9.6, 0.8), mat('gateiron', (0.05, 0.12, 0.08), rough=0.4), r, bevel=0, rot=(0, 0, sx * 1.2))
sets.trees(YD, [(-9, -6), (9, -5.5), (-14, 12), (14, 12), (-18, -4)], seed=5)

# ---------------------------------------------------------------- stadium (matchday)
f3d.collection('set_stad')
STAD = Set('stad', (0, 0))
sets.pitch(STAD)
for sy in (-1, 1):
    sets.goal(STAD, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
CROWD = ((0.80, 0.05, 0.08), (0.95, 0.95, 0.95), (0.60, 0.05, 0.08))
sets.stand(STAD, 'standW', (-41, 0, 0), PI / 2, 104, crowd=CROWD, wall=(0.6, 0.05, 0.08), density=0.92, seed=3)
sets.stand(STAD, 'standE', (41, 0, 0), -PI / 2, 104, crowd=CROWD, wall=(0.6, 0.05, 0.08), density=0.92, seed=7)
sets.stand(STAD, 'standN', (0, 59, 0), 0, 70, crowd=CROWD, wall=(0.6, 0.05, 0.08), density=0.92, seed=9)
sets.stand(STAD, 'standS', (0, -59, 0), PI, 70, crowd=CROWD, wall=(0.6, 0.05, 0.08), density=0.92, seed=14)
for sx in (-1, 1):
    sets.hoardings(STAD, sx * 37.6, -50, 50, cols=((0.75, 0.05, 0.08), WHT, (0.08, 0.10, 0.30), WHT))

# ---------------------------------------------------------------- dressing room
f3d.collection('set_dr')
DR = Set('dr', (500, 0))
sets.dressing_room(DR, FONT)

# ---------------------------------------------------------------- Highbury: an empty stand, red seats, aisle steps
f3d.collection('set_hb')
HB = Set('hb', (2600, 0))
r = HB.root
RISE, DEP, NT, LEN = 0.5, 0.8, 16, 46.0
m_conc = pbr('concrete_floor', tile=2.5, fallback=(0.56, 0.56, 0.58))
tiers, ais = [], []
for i in range(1, NT):
    wid = LEN / 2 - 0.65
    for sx in (-1, 1):
        tiers.append((sx * (0.65 + wid / 2), DEP * (i + 0.5), RISE * i / 2, wid, DEP, RISE * i))
for k in range(2 * NT - 1):
    top = 0.25 * (k + 1)
    ais.append((0, 0.6 + 0.4 * k, top / 2, 1.3, 0.4, top))
many('hb_tiers', tiers, m_conc, r)
many('hb_aisle', ais, mat('aislec', (0.62, 0.62, 0.63), rough=0.85), r)
many('hb_nosing', [(0, 0.42 + 0.4 * k, 0.25 * (k + 1) - 0.01, 1.3, 0.05, 0.03) for k in range(2 * NT - 1)], mat('nosing', (0.92, 0.85, 0.2), rough=0.6), r)
seats, backs = [], []
for i in range(NT):
    x = 0.92
    while x < LEN / 2 - 0.3:
        for sx in (-1, 1):
            seats.append((sx * x, DEP * i + 0.42, RISE * i + 0.42, 0.47, 0.40, 0.07))
            backs.append((sx * x, DEP * i + 0.66, RISE * i + 0.66, 0.47, 0.07, 0.44))
        x += 0.55
m_seat = mat('seatred', (0.72, 0.04, 0.06), rough=0.45)
many('hb_seats', seats, m_seat, r)
many('hb_backs', backs, m_seat, r)
box('hb_walk', (LEN + 6, 4.6, 0.08), (0, -1.5, -0.03), m_conc, r, bevel=0)
box('hb_backwall', (LEN, 0.4, RISE * NT + 5), (0, DEP * NT + 0.2, (RISE * NT + 5) / 2), mat('hbwall', (0.90, 0.88, 0.82), rough=0.8), r, bevel=0)
box('hb_band', (LEN, 0.45, 0.9), (0, DEP * NT + 0.18, RISE * NT + 3.2), mat('hbband', (0.70, 0.04, 0.06), rough=0.6), r, bevel=0)
box('hb_board', (LEN + 6, 0.12, 0.85), (0, -3.9, 0.42), mat('hbboard', (0.92, 0.92, 0.92), rough=0.5), r, bevel=0)
box('hb_grass', (130, 76, 0.04), (0, -43, 0.0), stripes('hbmow', sets.GRASS1, sets.GRASS2, freq=PI / 5.5, axis=0, rough=0.95), r, bevel=0)
box('hb_line', (110, 0.12, 0.004), (0, -8, 0.024), mat('line', (0.96, 0.96, 0.96), rough=0.8), r, bevel=0)
sets.stand(HB, 'hb_opp', (0, -83, 0), PI, 110, crowd=((0.72, 0.04, 0.06),), density=0.97, wall=(0.9, 0.9, 0.9), seed=4)
f3d.area('hbfill', HB.p(0, -6, 3.5), 500, 6.0, target=HB.p(0, 0.5, 1.5), color=(1.0, 0.97, 0.92))


def hb_z(y):
    """height of the aisle step under y"""
    if y < 0.4:
        return 0.0
    return 0.25 * (int((y - 0.4) / 0.4) + 1)


def tv_camera(S, loc, rz):
    e = empty('tvcam', S.p(*loc))
    e.rotation_euler = (0, 0, rz)
    for a_ in (0, 2.09, 4.19):
        cyl('tvleg', 0.02, 1.5, (0.28 * math.cos(a_), 0.28 * math.sin(a_), 0.72), M_BLK(), e, rot=(0.33 * math.sin(a_), -0.33 * math.cos(a_), 0), seg=8)
    box('tvbody', (0.22, 0.48, 0.26), (0, 0, 1.58), mat('tvgrey', (0.16, 0.16, 0.18), rough=0.45), e, bevel=0.02)
    cyl('tvlens', 0.075, 0.24, (0, -0.34, 1.58), M_BLK(), e, rot=R90, seg=16)
    box('tvvf', (0.08, 0.16, 0.08), (-0.12, 0.18, 1.72), M_BLK(), e, bevel=0.01)
    return e


tv_camera(HB, (-2.3, -2.2, 0), -0.6)

# ---------------------------------------------------------------- 1945: airfield + the palace
def plane(name, sc=1.0, prop=True):
    """simple WW2 fighter, nose towards +X"""
    e = empty(name)
    mg = mat('planegreen', (0.20, 0.27, 0.16), rough=0.6)
    mu = mat('planegrey', (0.55, 0.60, 0.62), rough=0.6)
    sphere(name + 'f', 1.0, (0, 0, 0), mg, e, scale=(4.3, 0.52, 0.62), seg=20)
    sphere(name + 'w', 1.0, (0.5, 0, -0.18), mg, e, scale=(1.05, 5.5, 0.07), seg=20)
    sphere(name + 'u', 1.0, (0.5, 0, -0.24), mu, e, scale=(1.0, 5.4, 0.05), seg=16)
    sphere(name + 't', 1.0, (-3.6, 0, 0.12), mg, e, scale=(0.5, 1.7, 0.05), seg=14)
    sphere(name + 'v', 1.0, (-3.75, 0, 0.55), mg, e, scale=(0.55, 0.05, 0.62), seg=14)
    sphere(name + 'c', 1.0, (0.2, 0, 0.5), mat('canopy', (0.7, 0.85, 0.95), rough=0.1, alpha=0.6), e, scale=(0.8, 0.32, 0.32), seg=14)
    cyl(name + 'sp', 0.28, 0.5, (4.3, 0, 0), mat('spinner', (0.75, 0.1, 0.1), rough=0.4), e, rot=(0, PI / 2, 0), r2=0.03, seg=14)
    if prop:
        cyl(name + 'pr', 1.45, 0.03, (4.25, 0, 0), mat('propdisc', (0.2, 0.2, 0.2), alpha=0.22), e, rot=(0, PI / 2, 0), seg=24)
    else:
        for a_ in (0.3, 2.4, 4.5):
            box(name + 'bl', (0.05, 0.16, 1.4), (4.3, -0.7 * math.sin(a_), 0.7 * math.cos(a_)), mat('propblade', (0.05, 0.05, 0.05), rough=0.4), e, bevel=0, rot=(a_, 0, 0))
    for sy in (-1, 1):
        for rr, col, dz in ((0.62, (0.08, 0.12, 0.45), 0.0), (0.38, WHT, 0.004), (0.17, (0.75, 0.05, 0.05), 0.008)):
            cyl(name + 'rd', rr, 0.01, (0.5, sy * 3.5, -0.108 + dz), mat('rd%.2f' % col[0], col, rough=0.5), e, seg=20)
            cyl(name + 'ru', rr, 0.01, (0.5, sy * 3.5, -0.292 - dz), mat('rd%.2f' % col[0], col, rough=0.5), e, seg=20)
        for rr, col, dy in ((0.36, (0.08, 0.12, 0.45), 0.0), (0.22, WHT, 0.004), (0.10, (0.75, 0.05, 0.05), 0.008)):
            cyl(name + 'rs', rr, 0.01, (-1.6, sy * (0.46 + dy), 0.1), mat('rd%.2f' % col[0], col, rough=0.5), e, rot=R90, seg=16)
    e.scale = (sc, sc, sc)
    return e


f3d.collection('set_air')
AIR = Set('air', (2800, 0))
r = AIR.root
box('agrass', (200, 200, 0.03), (0, 40, 0.0), stripes('amow', (0.16, 0.42, 0.14), (0.19, 0.47, 0.16), freq=PI / 9, axis=0, rough=0.95), r, bevel=0)
box('ahangar', (34, 14, 8), (-10, 46, 4), mat('hangar', (0.34, 0.38, 0.30), rough=0.8), r, bevel=0)
sphere('ahroof', 1.0, (-10, 46, 8), mat('hangar2', (0.28, 0.31, 0.26), rough=0.7), r, scale=(17, 7, 3.2), seg=20)
box('ahdoor', (22, 0.2, 6.5), (-10, 38.95, 3.25), mat('hangardoor', (0.12, 0.13, 0.12), rough=0.7), r, bevel=0)
pp = plane('parked', prop=False); pp.parent = r; pp.location = (2.9, 5.2, 1.55); pp.rotation_euler = (0, -0.16, -2.5)
for sy in (-1, 1):
    cyl('pwheelleg', 0.05, 1.3, (3.3 + sy * 0.9, 4.6 - sy * 1.1, 0.72), M_MET(), r, seg=8)
    cyl('pwheel', 0.3, 0.14, (3.3 + sy * 0.9, 4.6 - sy * 1.1, 0.3), M_BLK(), r, rot=(PI / 2, 0, 0.65), seg=14)
p2 = plane('parked2', prop=False); p2.parent = r; p2.location = (-9, 16, 1.55); p2.rotation_euler = (0, -0.16, -2.2)

f3d.collection('set_pal')
PAL = Set('pal', (3000, 0))
r = PAL.root
box('pcourt', (220, 110, 0.05), (0, 30, 0.0), mat('court', (0.62, 0.56, 0.50), rough=0.9), r, bevel=0)
m_st = mat('palstone', (0.84, 0.79, 0.68), rough=0.85)
box('palace', (124, 16, 24), (0, 72, 12), m_st, r, bevel=0)
box('palmid', (30, 18, 28), (0, 71.5, 14), m_st, r, bevel=0)
for sx in (-1, 1):
    box('palend', (16, 18, 26), (sx * 54, 71.5, 13), m_st, r, bevel=0)
box('palcorn', (126, 17, 0.8), (0, 72, 24.3), mat('palstone2', (0.90, 0.86, 0.76), rough=0.8), r, bevel=0)
wins = [(-58 + i * 4.0, 63.9, z, 1.7, 0.3, hh) for i in range(30) for z, hh in ((4.5, 4.0), (11.5, 4.4), (18.5, 3.2)) if abs(-58 + i * 4.0) > 15.5]
wins += [(-12 + i * 4.0, 62.4, z, 1.7, 0.3, hh) for i in range(7) for z, hh in ((4.5, 4.0), (19.5, 3.2))]
many('palwins', wins, mat('palwin', (0.10, 0.13, 0.18), rough=0.25), r)
for i in range(8):
    cyl('palcol', 0.75, 13, (-12.3 + i * 3.5, 62.0, 15.0), mat('palstone2', (0.90, 0.86, 0.76), rough=0.8), r, seg=14)
box('palbalc', (14, 2.6, 1.3), (0, 61.2, 8.6), mat('palstone2', (0.90, 0.86, 0.76), rough=0.8), r, bevel=0)
box('palbalcdrape', (9, 0.1, 1.5), (0, 59.85, 8.6), mat('drape', (0.65, 0.05, 0.08), rough=0.8), r, bevel=0)
cyl('palpole', 0.12, 9, (0, 71, 32.5), M_MET(), r, seg=8)
box('palflag', (4.2, 0.05, 2.4), (2.2, 71, 35.6), mat('palflagm', (0.75, 0.08, 0.10), rough=0.8), r, bevel=0)
many('palfence', [(-70 + i * 1.0, 46, 1.6, 0.08, 0.08, 3.2) for i in range(141)], mat('fenceblk', (0.03, 0.03, 0.03), rough=0.4, metal=0.5), r)
box('palfencer', (140, 0.1, 0.12), (0, 46, 3.0), mat('fenceblk', (0.03, 0.03, 0.03), rough=0.4, metal=0.5), r, bevel=0)
_rnd = random.Random(11)
CCOL = ((0.30, 0.30, 0.34), (0.42, 0.34, 0.26), (0.12, 0.14, 0.28), (0.50, 0.48, 0.38), (0.62, 0.60, 0.58), (0.45, 0.12, 0.12))
bod = {i: [] for i in range(len(CCOL))}
hd_, arms = [], []
for yy in np.arange(2.0, 44.0, 0.62):
    for xx in np.arange(-34, 34, 0.56):
        if _rnd.random() > 0.86 or (abs(xx) < 0.9 and yy < 4):
            continue
        x_, y_ = xx + _rnd.uniform(-0.1, 0.1), yy + _rnd.uniform(-0.1, 0.1)
        hgt = _rnd.uniform(1.35, 1.6)
        bod[_rnd.randrange(len(CCOL))].append((x_, y_, hgt / 2, 0.42, 0.26, hgt))
        hd_.append((x_, y_, hgt + 0.12, 0.19, 0.2, 0.22))
        if _rnd.random() < 0.35:
            arms.append((x_ + 0.2, y_, hgt + 0.25, 0.09, 0.09, 0.6))
for i, c in enumerate(CCOL):
    many('pcrowd%d' % i, bod[i], mat('pcr%d' % i, c, rough=0.9), r)
many('pcrowdarms', arms, mat('pcr0', CCOL[0], rough=0.9), r)
for i, c in enumerate(((0.87, 0.62, 0.48), (0.80, 0.56, 0.44), (0.30, 0.22, 0.16))):
    many('pheads%d' % i, hd_[i::3], mat('phead%d' % i, c, rough=0.8), r)


# =================================================================== SHOTS
PY, PZ = 0.84, 0.5            # where Mr Pigden stops on the aisle steps (two steps above Wright)
WY = 0.32                     # Wright, at the foot of the steps

f3d.collection('shot01')
# ---- 1  HOOK: Wright in his cap looks out over the pitch; behind him, up the steps, an old man is waiting
f0, f1 = SH[1]
sh = Shot(1, f0, f1, 44, HB.o)
glatko.path(sh, (2.6, -3.3, 1.35), (0.7, -3.9, 1.5), (0, 0.5, 1.55), (0, 0.9, 1.8), ease=0.15)
w1 = A('wr1', 'wright', HB, f0, f1); cap_on(w1)
w1.at(f0, 0, WY, 0.0); w1.play('idle_neutral_02', f0 - 40, f1 + 10)
p1 = A('pg1', 'pigold', HB, f0, f1)
p1.at(f0, 0, 2.6, 0.0, z=hb_z(2.6)); p1.play('idle_neutral_01', f0 - 20, f1 + 10)
glatko.punch(sh, wf('cry', 1), amount=1.06)

f3d.collection('shot02')
# ---- 2  the seventies: a small boy stood on his own in the school corridor
f0, f1 = SH[2]
sh = Shot(2, f0, f1, 42, COR.o)
glatko.path(sh, (-5.4, -0.55, 1.35), (-2.3, -0.35, 1.0), (0, 0.9, 0.9), (0, 0.9, 0.85))
sh.tag('BROCKLEY · 1970s', FONT)
i2 = A('ian2', 'ian', COR, f0, f1)
i2.at(f0, 0, 0.98, 0.0); i2.play('idle_neutral_02', f0 - 30, f1 + 10)
i2.look(target(COR, 0.1, 0.2, 0.0, 'tg_i2'), [(f0, 0.45), (f1, 0.45)])

f3d.collection('shot03')
# ---- 3  can't read, can't write, angry: he shoves the exercise book away
f0, f1 = SH[3]
sh = Shot(3, f0, f1, 44, CLS.o)
glatko.path(sh, (1.7, 2.9, 1.2), (0.95, 2.5, 1.05), (0, -0.05, 0.74), (0, 0.0, 0.72))
i3 = A('ian3', 'ian', CLS, f0, f1)
sit(i3, f0, 0.0, -0.1, PI, 'sit_table_idle_look_around', f1, 20)
fa = wf('angry', 3)
bk = book('book3', CLS.p(0.0, 0.36, 0.548)); show_between(bk, f0, f1)
B0, B1 = (0.0, 0.36, 0.548), (-0.30, 0.66, 0.548)
key(bk, 'location', fa - 3, CLS.p(*B0)); key(bk, 'location', fa + 6, CLS.p(*B1))
key(bk, 'rotation_euler', fa - 3, (0, 0, 0)); key(bk, 'rotation_euler', fa + 6, (0, 0, 0.7))
i3.reach('R', fa - 16, f1 + 1, lambda fr: CLS.p(*[a_ + b_ for a_, b_ in zip(lerp(B0, B1, (fr - (fa - 3)) / 9.0), (0.06, -0.08, 0.05))]),
         pole=(1, -0.3, -0.6), hand_dir=(-0.3, 1, -0.1), hand_up=(-1, -0.2, 0.3), ramp=10)
for k, (ix, iy) in enumerate(((0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (1, 2), (0, 0))):
    kd = kid('k3_%d' % k, k, CLS, f0, f1)
    sit(kd, f0, DX[ix], DY[iy] - 0.5, PI, ('sit_table_idle_neutral_01', 'sit_table_idle_look_around')[k % 2], f1, 15 + k * 22)
    bkk = book('bookk3_%d' % k, CLS.p(DX[ix], DY[iy] + 0.0, 0.548)); show_between(bkk, f0, f1)

f3d.collection('shot04')
# ---- 4  the teacher points at the door, and he walks out
f0, f1 = SH[4]
sh = Shot(4, f0, f1, 56, CLS.o)
glatko.path(sh, (4.0, 2.7, 1.35), (3.9, 2.9, 1.3), (0.2, 0.9, 1.0), (0.8, 1.0, 0.98))
t4 = A('tch4', 'souness', CLS, f0, f1)
t4.at(f0, -0.9, 1.6, PI / 2 + 0.25); t4.play('idle_angry_01', f0 - 30, f1 + 10)
t4.reach('R', f0, f1 + 1, CLS.p(-0.28, 1.30, 1.46), pole=(0, -0.3, -1), hand_dir=(1, -0.15, 0.0), hand_up=(0, 0, 1), ramp=14, curl=0.25)
i4 = A('ian4', 'ian', CLS, f0, f1)
move(i4, f0 - 4, f1 + 10, (0.9, 0.95), (2.6, 1.5), 'walk_slow_01')
i4.look(target(CLS, 3.2, 1.6, 0.0, 'tg_i4'), [(f0, 0.4), (f1, 0.4)])
for k, (ix, iy) in enumerate(((0, 0), (2, 0), (0, 1), (1, 1), (2, 1))):
    kd = kid('k4_%d' % k, k + 2, CLS, f0, f1)
    sit(kd, f0, DX[ix], DY[iy] - 0.5, PI, ('sit_table_idle_look_around', 'sit_table_idle_neutral_01')[k % 2], f1, 15 + k * 22)

f3d.collection('shot05')
# ---- 5  one day Mr Pigden walks past... and stops
f0, f1 = SH[5]
sh = Shot(5, f0, f1, 44, COR.o)
glatko.path(sh, (-3.9, -0.55, 1.5), (-2.9, -0.65, 1.4), (0.7, 0.5, 1.15), (0.5, 0.6, 1.15))
i5 = A('ian5', 'ian', COR, f0, f1)
i5.at(f0, 0, 0.98, 0.0); i5.play('idle_neutral_02', f0 - 80, f1 + 10)
p5 = A('pg5', 'pig70', COR, f0, f1)
fs5 = f0 + 100
move(p5, f0 - 6, fs5, (4.7, 0.25), (0.9, 0.35), 'walk_neutral_01')
p5.play('idle_neutral_01', fs5 - 4, f1 + 10, blend=12)
p5.at(fs5 + 16, 0.9, 0.35, -2.15)
i5.look(target(COR, 0.1, 0.2, 0.0, 'tg_i5a'), [(f0, 0.45), (fs5 - 10, 0.45), (fs5 + 6, 0.0)])
i5.look(target(COR, 0.9, 0.35, 1.75, 'tg_i5b'), [(f0, 0.0), (fs5 - 10, 0.0), (fs5 + 8, 0.8), (f1, 0.8)])
p5.look(target(COR, 0.0, 0.98, 1.2, 'tg_p5'), [(f0, 0.0), (fs5 - 30, 0.0), (fs5 - 5, 0.8), (f1, 0.8)])
glatko.punch(sh, wf('Pigden', 5, f0 + 50), amount=1.06)

f3d.collection('shot06')
# ---- 6  no shouting: a hand on the shoulder, and they walk off down the corridor together
f0, f1 = SH[6]
sh = Shot(6, f0, f1, 44, COR.o)
glatko.path(sh, (-5.6, -0.5, 1.25), (-6.6, -0.35, 1.2), (0.3, 0.6, 1.0), (-2.3, 0.35, 1.0))
fw = f0 + 30
K0, K1 = (0.0, 0.98), (-2.7, 0.55)
Q0, Q1 = (0.9, 0.35), (-2.35, 0.05)
i6 = A('ian6', 'ian', COR, f0, f1)
i6.at(f0, K0[0], K0[1], 0.0); i6.play('idle_neutral_02', f0 - 60, fw + 4)
i6.at(fw - 14, K0[0], K0[1], 0.0); i6.at(fw, K0[0], K0[1], -PI / 2)
move(i6, fw, f1 + 12, K0, K1, 'walk_fast_01', blend=10)
p6 = A('pg6', 'pig70', COR, f0, f1)
p6.at(f0, Q0[0], Q0[1], -2.15); p6.play('idle_neutral_01', f0 - 40, fw + 4)
p6.at(fw - 12, Q0[0], Q0[1], -2.15)
move(p6, fw, f1 + 12, Q0, Q1, 'walk_neutral_01', blend=10)


def sh6(fr):
    t = (fr - fw) / float(f1 + 12 - fw)
    kx, ky = (K0[0] + (K1[0] - K0[0]) * max(0, t), K0[1] + (K1[1] - K0[1]) * max(0, t))
    off = lerp((0.14, -0.02, 1.03), (0.02, -0.14, 1.03), (fr - (fw - 14)) / 14.0)
    return COR.p(kx + off[0], ky + off[1], off[2])


p6.reach('R', f0 + 2, f1 + 1, sh6, pole=(0.6, -0.3, -0.8), hand_dir=(-0.8, 0.5, -0.3), hand_up=(-0.3, -0.5, 0.8), ramp=18, curl=0.2)

f3d.collection('shot07')
# ---- 7  he taught him to read and to write
f0, f1 = SH[7]
sh = Shot(7, f0, f1, 48, CLS.o)
glatko.path(sh, (-2.1, 2.5, 1.4), (-1.7, 2.2, 1.3), (0.3, 0.15, 0.95), (0.3, 0.15, 0.92))
i7 = A('ian7', 'ian', CLS, f0, f1)
sit(i7, f0, 0.0, -0.1, PI, 'sit_table_idle_neutral_01', f1, 40)
i7.reach('R', f0, f1 + 1, lambda fr: CLS.p(0.10 + 0.025 * math.sin(fr * 0.9), 0.30 + 0.01 * math.sin(fr * 1.7), 0.60), pole=(1, -0.3, -0.6), hand_dir=(-0.2, 1, -0.3), hand_up=(-1, 0, 0.3), curl=0.5)
i7.look(target(CLS, 0.05, 0.36, 0.55, 'tg_i7'), [(f0, 0.5), (f1, 0.5)])
bk7 = book('book7', CLS.p(0.0, 0.36, 0.548)); show_between(bk7, f0, f1)
p7 = A('pg7', 'pig70', CLS, f0, f1)
p7.at(f0, 0.72, 0.30, -PI / 2 - 0.3); p7.play('idle_neutral_01', f0 - 20, f1 + 10)
p7.reach('R', f0, f1 + 1, lambda fr: CLS.p(0.16, 0.40 + 0.03 * math.sin(fr * 0.25), 0.66), pole=(0.3, 1, -0.2), hand_dir=(-0.8, 0, -0.6), hand_up=(0, -1, 0), curl=0.3)
p7.look(bk7, [(f0, 0.7), (f1, 0.7)])
for k, (ix, iy) in enumerate(((0, 1), (1, 1), (2, 1), (1, 2), (2, 0))):
    kd = kid('k7_%d' % k, k + 4, CLS, f0, f1)
    sit(kd, f0, DX[ix], DY[iy] - 0.5, PI, ('sit_table_idle_look_around', 'sit_table_idle_neutral_01')[k % 2], f1, 15 + k * 22)

f3d.collection('shot08')
# ---- 8  milk monitor: he carries the crate through the classroom, head up
f0, f1 = SH[8]
sh = Shot(8, f0, f1, 44, CLS.o)
C0, C1 = (-2.7, 1.75), (0.9, 1.75)
glatko.path(sh, (3.0, 1.15, 1.0), (3.5, 0.95, 1.0), (-1.9, 1.75, 0.85), (0.9, 1.75, 0.85))
i8 = A('ian8', 'ian', CLS, f0, f1)
move(i8, f0 - 4, f1 + 10, C0, C1, 'walk_neutral_01')


def cr8(fr):
    t = (fr - (f0 - 4)) / float(f1 + 14 - f0)
    return (C0[0] + (C1[0] - C0[0]) * t + 0.27, C0[1], 0.69 + 0.008 * math.sin(fr * 0.8))


cr = crate('crate8'); show_between(cr, f0, f1)
with interp('LINEAR'):
    for fr in range(f0 - 4, f1 + 11, 2):
        key(cr, 'location', fr, CLS.p(*cr8(fr)))
for side, sg in (('R', -1), ('L', 1)):
    i8.reach(side, f0 - 2, f1 + 1, lambda fr, sg=sg: CLS.p(cr8(fr)[0] - 0.04, cr8(fr)[1] + sg * 0.15, cr8(fr)[2] + 0.0),
             pole=(-0.3, sg * 0.7, -1), hand_dir=(1, -sg * 0.25, 0), hand_up=(0, 0, 1), curl=0.45)
p8 = A('pg8', 'pig70', CLS, f0, f1)
p8.at(f0, -1.5, 2.5, 0.5); p8.play('idle_neutral_01', f0 - 50, f1 + 10)
for k, (ix, iy) in enumerate(((0, 0), (1, 0), (2, 0), (1, 1), (2, 1))):
    kd = kid('k8_%d' % k, k + 1, CLS, f0, f1)
    sit(kd, f0, DX[ix], DY[iy] - 0.5, PI, ('sit_table_idle_look_around', 'sit_table_idle_neutral_01')[k % 2], f1, 15 + k * 22)

f3d.collection('shot09')
# ---- 9  on the pitch: don't blast it, look for the space, score beautiful goals
f0, f1 = SH[9]
sh = Shot(9, f0, f1, 46, YD.o)
fk = wf('beautiful', 9, f1 - 70)
fr0 = fk - 58
glatko.path(sh, (4.4, 0.6, 1.15), (3.0, 4.0, 1.1), (0.2, 2.2, 0.8), (0.32, 9.37, 0.6))
key(sh.tgt, 'location', fr0, YD.p(0.3, 2.3, 0.8)); key(sh.tgt, 'location', fk, YD.p(0.4, 5.0, 0.7))
key(sh.cam, 'location', fr0, YD.p(4.3, 1.6, 1.15))
i9 = A('ian9', 'ian', YD, f0, f1)
i9.at(f0, 0.6, 1.4, PI); i9.play('idle_neutral_02', f0 - 20, fr0 + 4)
move(i9, fr0, fk, (0.6, 1.4), (0.35, 4.9), 'run_slow_01', blend=8)
i9.play('cheer_03', fk + 14, f1 + 10, blend=12, loop=False)
i9.at(fk + 16, 0.33, 5.5, PI, kind='BEZIER')
b9 = sets.ball(YD, (0.6, 1.85, 0.14)); show_between(b9, f0, f1)
key(b9, 'location', f0, YD.p(0.6, 1.85, 0.14)); key(b9, 'location', fr0, YD.p(0.6, 1.85, 0.14))
dribble(b9, YD, fr0 + 1, fk, (0.6, 1.4), (0.35, 4.9), lead=0.45, z=0.14)
fly(b9, YD, fk + 1, fk + 15, (0.33, 5.5, 0.14), (1.25, 10.1, 0.25), peak=0.10)
with interp('LINEAR'):
    key(b9, 'location', fk + 20, YD.p(1.2, 10.4, 0.16)); key(b9, 'location', f1, YD.p(1.15, 10.3, 0.14))
p9 = A('pg9', 'pig70', YD, f0, f1)
p9.at(f0, -1.7, 3.6, PI - 0.25); p9.play('idle_neutral_01', f0 - 20, f1 + 10)
p9.reach('R', f0 + 8, f1 + 1, YD.p(-1.02, 4.10, 1.36), pole=(0.3, 0, -1), hand_dir=(0.42, 0.88, -0.2), hand_up=(0, 0, 1), ramp=16, curl=0.15)
g9 = kid('gk9', 3, YD, f0, f1, 'gkk')
g9.at(f0, -0.15, 9.1, 0.0); g9.play('idle_waiting_01', f0 - 20, fk)
move(g9, fk - 2, fk + 14, (-0.15, 9.1), (-0.95, 9.2), 'walk_fast_01', blend=5)
g9.play('idle_scratch_head_01', fk + 12, f1 + 10, blend=10)
g9.at(fk + 24, -0.95, 9.2, 0.0)
for k, (x, y, hd) in enumerate(((-3.2, 7.0, 2.4), (3.0, 7.6, -2.6))):
    kd = kid('k9_%d' % k, k + 5, YD, f0, f1)
    kd.at(f0, x, y, hd); kd.play(('idle_look_around_01', 'idle_waiting_01')[k], f0 - 20 * k - 10, f1 + 10)

f3d.collection('shot10')
# ---- 10  the boy grows up and walks out of the gate; Mr Pigden waves him off
f0, f1 = SH[10]
sh = Shot(10, f0, f1, 44, YD.o)
glatko.path(sh, (1.0, -12.6, 1.3), (1.4, -13.8, 1.35), (0, -7.4, 1.05), (0.1, -8.6, 1.05))
i10 = A('ian10', 'ian_teen', YD, f0, f1)
move(i10, f0 - 6, f1 + 10, (0.45, -6.2), (0.6, -9.9), 'walk_neutral_01')
p10 = A('pg10', 'pig70', YD, f0, f1)
p10.at(f0, -0.75, -5.0, 0.0); p10.play('idle_neutral_01', f0 - 20, f1 + 10)
p10.reach('R', f0 - 1, f1 + 1, lambda fr: YD.p(-1.2 + 0.10 * math.sin(fr * 0.42), -5.15, 1.98), pole=(-1, 0.2, -0.4),
          hand_dir=(0, 0, 1), hand_up=(1, 0, 0), curl=0.05)

f3d.collection('shot11')
# ---- 11  "that's not even the maddest bit": a ball on the turf, the camera climbs up a red shirt
f0, f1 = SH[11]
sh = Shot(11, f0, f1, 40, STAD.o)
glatko.path(sh, (2.9, 27.2, 0.45), (2.7, 26.6, 1.25), (2.05, 29.6, 0.25), (2.0, 30.0, 1.45), ease=0.1)
w11 = A('wr11', 'wright_ars', STAD, f0, f1)
w11.at(f0, 2.0, 30.0, 0.2); w11.play('idle_neutral_02', f0 - 30, f1 + 10)
b11 = sets.ball(STAD, (2.1, 29.5, 0.11)); show_between(b11, f0, f1)

f3d.collection('shot12')
# ---- 12  that kid was Ian Wright
f0, f1 = SH[12]
sh = Shot(12, f0, f1, 42, STAD.o)
glatko.path(sh, (0.4, 26.3, 1.5), (1.0, 26.8, 1.6), (2.0, 30.0, 1.5), (2.0, 30.0, 1.55))
sh.tag('HIGHBURY · THE NINETIES', FONT)
w12 = A('wr12', 'wright_ars', STAD, f0, f1)
w12.at(f0, 2.0, 30.0, -0.3); w12.play('cheer_01', f0 - 25, f1 + 10)
for k, (x, y) in enumerate(((5.5, 34.0), (-1.5, 35.0))):
    a_ = A('m12_%d' % k, ('leeds2', 'saint6')[k], STAD, f0, f1, 'ars')
    move(a_, f0 - 6, f1 + 10, (x, y), (x - (x - 2) * 0.35, y - 1.8), 'run_slow_01', offset=k * 6)
glatko.punch(sh, wf('Wright', 12, f0 + 30))

f3d.collection('shot13')
# ---- 13  185 goals for Arsenal: through on goal, picks his spot
f0, f1 = SH[13]
sh = Shot(13, f0, f1, 42, STAD.o)
fs = f0 + 30
glatko.path(sh, (9.0, 36.0, 1.8), (7.6, 42.5, 1.7), (5.0, 38.6, 1.0), (0.2, 49.5, 0.8))
w13 = A('wr13', 'wright_ars', STAD, f0, f1)
move(w13, f0 - 10, fs, (5.8, 36.2), (3.5, 42.7), 'run_fast_01')
move(w13, fs, f1 + 12, (3.5, 42.7), (4.9, 45.4), 'run_slow_01', blend=8)
w13.play('cheer_02', fs + 10, f1 + 12, blend=10)
b13 = sets.ball(STAD, (5, 37, 0.11)); show_between(b13, f0, f1)
dribble(b13, STAD, f0 - 10, fs, (5.8, 36.2), (3.5, 42.7), lead=0.7)
fly(b13, STAD, fs + 1, fs + 11, (3.4, 43.4, 0.11), (-3.0, 53.2, 0.28), peak=0.08)
with interp('LINEAR'):
    key(b13, 'location', fs + 15, STAD.p(-3.1, 54.4, 0.18)); key(b13, 'location', fs + 24, STAD.p(-2.95, 54.3, 0.11)); key(b13, 'location', f1, STAD.p(-2.9, 54.25, 0.11))
d13 = A('def13', 'blyth15', STAD, f0, f1, 'opp')
move(d13, f0 - 10, f1 + 12, (7.6, 34.4), (4.6, 41.5), 'run_neutral_01', offset=7)
g13 = A('gk13', 'leeds8', STAD, f0, f1, 'gk')
g13.at(f0, 0.2, 49.8, 0.25); g13.play('idle_waiting_01', f0 - 20, fs)
move(g13, fs - 4, fs + 18, (0.2, 49.8), (1.1, 50.9), 'walk_fast_01', blend=6)
g13.play('idle_angry_01', fs + 16, f1 + 10, blend=10)
glatko.punch(sh, fs + 11, amount=1.06)

f3d.collection('shot24')
# ---- 13b  ...and 33 caps for England
f0, f1 = SH[24]
sh = Shot(24, f0, f1, 42, STAD.o)
glatko.path(sh, (-1.9, -24.8, 1.55), (-2.5, -24.2, 1.6), (-3.0, -20.0, 1.45), (-3.0, -20.0, 1.5))
w24 = A('wr24', 'wright_eng', STAD, f0, f1)
w24.at(f0, -3.0, -20.0, 0.1); w24.play('claphands_01', f0 - 30, f1 + 10)
for k, (x, y) in enumerate(((-5.6, -15.0), (-0.6, -13.5), (-8.0, -11.0))):
    a_ = A('e24_%d' % k, ('bolton5', 'bolton8', 'burn6')[k], STAD, f0, f1, 'eng')
    move(a_, f0 - 6, f1 + 10, (x, y), (x + 0.3, y - 2.4), 'walk_neutral_01', offset=k * 9)

f3d.collection('shot14')
# ---- 14  for years he believed Mr Pigden had died
f0, f1 = SH[14]
sh = Shot(14, f0, f1, 42, DR.o)
glatko.path(sh, (2.0, -2.4, 1.35), (1.1, -1.7, 1.25), (0, 1.8, 1.0), (0, 1.8, 1.02))
w14 = A('wr14', 'wright', DR, f0, f1)
sit(w14, f0, 0.0, 1.86, 0.0, 'sit_chair_idle_neutral_01', f1, 60, z=0.03)
w14.look(target(DR, 0.1, 0.9, 0.0, 'tg_w14'), [(f0, 0.5), (f1, 0.5)])

f3d.collection('shot15')
# ---- 15  Highbury, a TV crew... and a voice behind him: "Hello, Ian."
f0, f1 = SH[15]
sh = Shot(15, f0, f1, 44, HB.o)
glatko.path(sh, (-2.7, -3.5, 1.5), (-1.5, -2.9, 1.6), (0, 0.6, 1.6), (0, 0.7, 1.7))
sh.tag('HIGHBURY · LONDON', FONT)
w15 = A('wr15', 'wright', HB, f0, f1); cap_on(w15)
w15.at(f0, 0, WY, 0.0); w15.play('idle_neutral_02', f0 - 100, f1 + 10)
p15 = A('pg15', 'pigold', HB, f0, f1)
fe = f1 - 14
ys = PY + 0.82 * (fe - (f0 - 6)) / 30.0
move(p15, f0 - 6, fe, (0, ys), (0, PY), 'walk_slow_01', z0=0.625 * (ys - 0.15), z1=PZ)
p15.play('idle_neutral_01', fe - 4, f1 + 10, blend=12)
p15.at(f1, 0, PY, 0.0, z=PZ)

f3d.collection('shot16')
# ---- 16  he turns round, and there he is, very much alive
f0, f1 = SH[16]
sh = Shot(16, f0, f1, 46, HB.o)
glatko.path(sh, (4.0, -0.9, 1.75), (3.5, -0.4, 1.8), (0, 0.55, 1.5), (0, 0.6, 1.55))
w16 = A('wr16', 'wright', HB, f0, f1); cap_on(w16)
w16.play('idle_neutral_02', f0 - 30, f1 + 10)
w16.at(f0, 0, WY, 0.0); w16.at(f0 + 5, 0, WY, 0.0); w16.at(f0 + 27, 0, WY, PI)
p16 = A('pg16', 'pigold', HB, f0, f1)
p16.at(f0, 0, PY, 0.0, z=PZ); p16.play('idle_neutral_01', f0 - 60, f1 + 10)
tgw = target(HB, 0, WY, 1.72, 'tg_w16'); tgp = target(HB, 0, PY, PZ + 1.72, 'tg_p16')
p16.look(tgw, [(f0, 0.7), (f1, 0.7)])
w16.look(tgp, [(f0, 0.0), (f0 + 24, 0.0), (f0 + 36, 0.5), (f1, 0.5)])
glatko.punch(sh, wf('alive', 16, f1 - 20), amount=1.06)

f3d.collection('shot17')
# ---- 17  the cap comes off like a schoolboy's... and the tears come
f0, f1 = SH[17]
sh = Shot(17, f0, f1, 50, HB.o)
glatko.path(sh, (1.4, 1.35, 2.0), (1.1, 1.2, 1.95), (0, WY, 1.55), (0, WY, 1.52))
w17 = A('wr17', 'wright', HB, f0, f1)
w17.at(f0, 0, WY, PI); w17.play('idle_neutral_02', f0 - 20, f1 + 10)
fA, fB = f0 + 20, f0 + 42
ft = wf('bursts', 17, f1 - 40)
HEADP, CHEST = (0.10, WY + 0.10, 1.83), (0.10, WY + 0.24, 1.22)


def cap17(fr):
    if fr <= fA:
        return HB.p(*HEADP)
    return HB.p(*lerp(HEADP, CHEST, (fr - fA) / float(fB - fA)))


w17.reach('R', f0 + 2, f1 + 1, cap17, pole=(1, 0.3, -0.5), hand_dir=(-0.9, 0.1, 0.3), hand_up=(0, 0.3, 1), ramp=16, curl=0.4)
cap_on(w17, until=fA)
cap_in_hand(w17, fB, fA)
w17.reach('L', ft - 4, f1 + 1, HB.p(-0.045, WY + 0.13, 1.63), pole=(-1, 0.2, -0.6), hand_dir=(0.6, -0.2, 0.75), hand_up=(0.3, 0.9, 0), ramp=14, curl=0.1)
w17.look(target(HB, 0, WY + 0.9, 0.9, 'tg_w17'), [(f0, 0.0), (ft - 6, 0.0), (ft + 10, 0.55), (f1, 0.55)])
p17 = A('pg17', 'pigold', HB, f0, f1)
p17.at(f0, 0, PY, 0.0, z=PZ); p17.play('idle_neutral_01', f0 - 90, f1 + 10)

f3d.collection('shot18')
# ---- 18  "I thought you were dead" - a hand on his shoulder
f0, f1 = SH[18]
sh = Shot(18, f0, f1, 46, HB.o)
glatko.path(sh, (-3.8, -0.7, 1.7), (-3.4, -0.3, 1.75), (0, 0.55, 1.55), (0, 0.6, 1.6))
w18 = A('wr18', 'wright', HB, f0, f1)
w18.at(f0, 0, WY, PI); w18.play('idle_neutral_02', f0 - 50, f1 + 10)
p18 = A('pg18', 'pigold', HB, f0, f1)
p18.at(f0, 0, 0.64, 0.0, z=0.25); p18.play('idle_neutral_01', f0 - 30, f1 + 10)
p18.reach('R', f0 - 8, f1 + 1, HB.p(-0.20, WY + 0.06, 1.50), pole=(-1, 0, -0.2), hand_dir=(0, -0.8, -0.6), hand_up=(1, 0, 0), ramp=14, curl=0.2)
w18.look(target(HB, 0, 0.64, 1.95, 'tg_w18'), [(f0, 0.5), (f1, 0.5)])
p18.look(target(HB, 0, WY, 1.72, 'tg_p18'), [(f0, 0.7), (f1, 0.7)])


def hug(lo, hi, S, lo_xy, hi_xy, hi_z, f0, f1, lo_h=1.0):
    """lo stands below and wraps his arms round hi; hi (above) puts his arms over lo's shoulders. They face each other along Y."""
    (lx, ly), (hx, hy) = lo_xy, hi_xy
    d = Vector((hx - lx, hy - ly, 0)).normalized()         # lo looks along d
    s = Vector((d.y, -d.x, 0))                             # lo's right-hand side
    up = Vector((0, 0, 1))
    P = lambda v: S.p(v.x, v.y, v.z)
    for side, sg in (('L', -1), ('R', 1)):
        lo.reach(side, f0 - 2, f1 + 1, P(Vector((hx, hy, hi_z + 1.12 * hi.height)) + s * sg * 0.21 + d * 0.04),
                 pole=tuple(s * sg - d * 0.2 - up * 0.4), hand_dir=tuple(-s * sg * 0.7 + d * 0.7), hand_up=(0, 0, 1), curl=0.2)
    for side, sg in (('R', -1), ('L', 1)):                 # hi faces lo: his right is on lo's left
        hi.reach(side, f0 - 2, f1 + 1, P(Vector((lx, ly, 1.47 * lo_h)) + s * sg * 0.17 - d * 0.02),
                 pole=tuple(s * sg + up * 0.1), hand_dir=tuple(-s * sg * 0.5 - d * 0.6 - up * 0.6), hand_up=tuple(-s * sg + up * 0.2), curl=0.15)


f3d.collection('shot19')
# ---- 19  the hug: the old man a few steps above him
f0, f1 = SH[19]
sh = Shot(19, f0, f1, 46, HB.o)
glatko.path(sh, (3.9, -0.6, 1.6), (3.2, 0.2, 1.75), (0, 0.6, 1.6), (0, 0.62, 1.65))
w19 = A('wr19', 'wright', HB, f0, f1)
w19.at(f0, 0, 0.30, PI); w19.play('idle_neutral_02', f0 - 20, f1 + 10)
w19.root.rotation_euler = (0.11, 0, PI); key(w19.root, 'rotation_euler', f0)
p19 = A('pg19', 'pigold', HB, f0, f1)
p19.at(f0, 0, PY, 0.0, z=PZ); p19.play('idle_neutral_01', f0 - 20, f1 + 10)
hug(w19, p19, HB, (0, 0.30), (0, PY), PZ, f0, f1)
p19.look(target(HB, 0, 0.28, 1.5, 'tg_p19'), [(f0, 0.6), (f1, 0.6)])

f3d.collection('shot25')
# ---- 19b  ...seven years old again
f0, f1 = SH[25]
sh = Shot(25, f0, f1, 60, COR.o)
glatko.path(sh, (0.55, -1.25, 1.25), (0.3, -1.25, 1.2), (0.15, 0.4, 1.06), (0.15, 0.4, 1.04))
i25 = A('ian25', 'ian', COR, f0, f1)
i25.at(f0, 0, 0.4, PI / 2); i25.play('idle_neutral_02', f0 - 20, f1 + 10)
p25 = A('pg25', 'pig70', COR, f0, f1)
p25.at(f0, 0.31, 0.4, -PI / 2); p25.play('idle_neutral_01', f0 - 20, f1 + 10)
for side, sg in (('L', -1), ('R', 1)):                 # the kid's arms round his waist
    i25.reach(side, f0 - 2, f1 + 1, COR.p(0.30, 0.4 - sg * 0.18, 1.0), pole=(-0.2, -sg, -0.4), hand_dir=(0.7, sg * 0.7, 0), hand_up=(0, 0, 1), curl=0.2)
p25.reach('R', f0 - 2, f1 + 1, COR.p(-0.04, 0.50, 1.15), pole=(0, 1, 0.1), hand_dir=(-0.6, -0.5, -0.6), hand_up=(0, -1, 0.2), curl=0.15)
i25.look(sh.cam, [(f0, 0.5), (f1, 0.5)])
p25.look(target(COR, 0, 0.4, 1.1, 'tg_p25'), [(f0, 0.6), (f1, 0.6)])
glatko.punch(sh, f0 + 4, amount=1.07)

f3d.collection('shot20')
# ---- 20  but Mr Pigden had a story of his own
f0, f1 = SH[20]
sh = Shot(20, f0, f1, 40, HB.o)
glatko.path(sh, (0.9, -1.1, 2.05), (0.6, -0.6, 2.1), (0, PY, PZ + 1.66), (0, PY, PZ + 1.68))
glatko.dof(sh, 3.5)
w20 = A('wr20', 'wright', HB, f0, f1)
w20.at(f0, -0.12, WY - 0.05, PI); w20.play('idle_neutral_02', f0 - 70, f1 + 10)
p20 = A('pg20', 'pigold', HB, f0, f1)
p20.at(f0, 0, PY, 0.0, z=PZ); p20.play('idle_neutral_01', f0 - 10, f1 + 10)
p20.look(sh.cam, [(f0, 0.0), (f0 + 20, 0.0), (f0 + 40, 0.6), (f1, 0.6)])
glatko.punch(sh, wf('story', 20, f1 - 30), amount=1.06)

f3d.collection('shot21')
# ---- 21  one of the youngest pilots of World War Two
f0, f1 = SH[21]
sh = Shot(21, f0, f1, 44, AIR.o)
glatko.path(sh, (-1.9, -4.4, 1.45), (-0.8, -3.5, 1.55), (0.3, 0.4, 1.5), (0.5, 0.8, 1.6))
sh.tag('ENGLAND · 1945', FONT)
pl = A('pilot21', 'pilot', AIR, f0, f1)
pl.at(f0, 0, 0, 0.15); pl.play('idle_neutral_01', f0 - 30, f1 + 10)
pl.look(sh.cam, [(f0, 0.5), (f1, 0.5)])

f3d.collection('shot26')
# ---- 21b  the victory flypast over Buckingham Palace
f0, f1 = SH[26]
sh = Shot(26, f0, f1, 50, PAL.o)
glatko.path(sh, (0.0, -1.6, 1.75), (0.6, -3.0, 1.65), (0, 72, 24), (0, 72, 30))
sh.tag('LONDON · 1945', FONT)
for k, (dx, dy, dz) in enumerate(((0, 0, 0), (-9, -8, -1), (-9, 8, -1), (-18, -16, -2), (-18, 16, -2))):
    pn = plane('fly%d' % k, 1.5)
    pn.location = PAL.p(-80 + dx, 50 + dy, 37 + dz)
    with interp('LINEAR'):
        key(pn, 'location', f0 - 2, PAL.p(-62 + dx, 50 + dy, 36 + dz))
        key(pn, 'location', f1 + 2, PAL.p(58 + dx, 50 + dy, 39 + dz))
glatko.punch(sh, wf('palace', 21, f0 + 30), amount=1.05)

f3d.collection('shot22')
# ---- 22  prouder of you playing for England than of that flight
f0, f1 = SH[22]
sh = Shot(22, f0, f1, 42, HB.o)
glatko.path(sh, (-3.3, 0.9, 1.75), (-2.9, 0.5, 1.8), (0, 0.5, 1.6), (0, 0.5, 1.65))
w22 = A('wr22', 'wright', HB, f0, f1)
w22.at(f0, 0, WY, PI); w22.play('idle_neutral_02', f0 - 110, f1 + 10)
p22 = A('pg22', 'pigold', HB, f0, f1)
p22.at(f0, 0, 0.64, 0.0, z=0.25); p22.play('idle_neutral_01', f0 - 80, f1 + 10)
p22.reach('R', f0 - 2, f1 + 1, HB.p(-0.20, WY + 0.06, 1.50), pole=(-1, 0, -0.2), hand_dir=(0, -0.8, -0.6), hand_up=(1, 0, 0), curl=0.2)
tw22 = target(HB, 0, 0.64, 1.95, 'tg_w22')
w22.look(tw22, [(f0, 0.3), (f1, 0.3)])
for k in range(4):                                     # a slow nod
    fn = f0 + 26 + k * 22
    key(tw22, 'location', fn, HB.p(0, 0.64, 1.95)); key(tw22, 'location', fn + 9, HB.p(0, 0.64, 1.5))
p22.look(target(HB, 0, WY, 1.72, 'tg_p22'), [(f0, 0.7), (f1, 0.7)])
glatko.punch(sh, wf('England', 22, f0 + 50), amount=1.06)

f3d.collection('shot23')
# ---- 23  "so who was your Mr Pigden?" - the two of them, side by side, looking out over the pitch
f0, f1 = SH[23]
sh = Shot(23, f0, f1, 44, HB.o)
glatko.path(sh, (1.7, -2.6, 1.1), (0.9, -5.0, 2.1), (1.19, 0.4, 0.95), (1.19, 1.2, 1.25), ease=0.2)
w23 = A('wr23', 'wright', HB, f0, f1)
sit(w23, f0, 1.47, 0.44, 0.0, 'sit_chair_idle_neutral_01', f1, 50, z=-0.01)
p23 = A('pg23', 'pigold', HB, f0, f1)
sit(p23, f0, 0.92, 0.44, 0.0, 'sit_chair_idle_look_around', f1, 90, z=-0.01)

# =================================================================== OUTPUT
SETOF = {1: 'hb', 2: 'cor', 3: 'cls', 4: 'cls', 5: 'cor', 6: 'cor', 7: 'cls', 8: 'cls', 9: 'yd', 10: 'yd', 11: 'stad', 12: 'stad',
         13: 'stad', 24: 'stad', 14: 'dr', 15: 'hb', 16: 'hb', 17: 'hb', 18: 'hb', 19: 'hb', 25: 'cor', 20: 'hb', 21: 'air',
         26: 'pal', 22: 'hb', 23: 'hb'}
for _i, _sh in f3d.SHOTS.items():
    _sh.cols.append('set_' + SETOF[_i])
RENDER = os.path.join(BASE, 'render')
AUDIO = os.path.join(BASE, 'glas', NAME + '_mix.wav')
MULT = 2


def reassemble(preview=False):
    import glob
    tag = 'prev' if preview else 'final60'
    d = os.path.join(RENDER, NAME + '_shots_' + tag)
    clips = {i: (glob.glob(os.path.join(d, 's%02d_*' % i)) or [None])[0] for i in f3d.SHOTS}
    scene.render.resolution_percentage = 30 if preview else 100
    f3d.assemble(clips, AUDIO, os.path.join(RENDER, '%s_%s_' % (NAME, tag)), 1 if preview else MULT)
    return clips


def render_final(only=None, preview=False):
    tag = 'prev' if preview else 'final60'
    prog = os.path.join(RENDER, 'progress_%s.txt' % tag)
    open(prog, 'w').write('start\n')
    if preview:
        scene.render.resolution_percentage = 30
        scene.eevee.taa_render_samples = 8
    else:
        scene.render.resolution_percentage = 100
        scene.eevee.taa_render_samples = 32
    m = 1 if preview else MULT
    todo = only or list(f3d.SHOTS)
    clips = f3d.render_shots(os.path.join(RENDER, NAME + '_shots_' + tag), todo, prog, mult=m, blur=not preview)
    if not only:
        reassemble(preview)
        open(prog, 'a').write('FINAL DONE\n')
    return clips


rb.hide_sources()
f3d.finalize()
f3d.render_setup(os.path.join(BASE, 'render', NAME + '_'), preview=bool(os.environ.get('F3D_PREVIEW')))
glatko.izgled()
f3d.activate(1)
scene.frame_set(1)
if not bpy.app.background or os.environ.get('F3D_SAVE'):
    try:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'videi', NAME, NAME + '.blend'))
    except Exception as e:
        print('save', e)
print('WRIGHT_BUILT frames', END, 'objects', len(bpy.data.objects))
