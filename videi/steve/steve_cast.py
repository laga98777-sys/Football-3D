# Steve video - dresovi, likovi, lice (izvrsava se iz steve.py, u istom prostoru imena)
import lice
importlib.reload(lice)

CLARET, SKY = (0.36, 0.05, 0.11), (0.45, 0.70, 0.90)

# =================================================================== KITS
# West Ham: the Burnley body texture (claret, sky-blue sleeves, white shorts) with our own number on the back
_BU = _px(bpy.data.images['IB_burn10'])
NUMBOX = (265, 405, 455, 570)                               # back-number area in top-down pixels (rows, cols)


def _whu(num=None):
    A = _BU[::-1].copy()                                    # top-down
    r0, r1, c0, c1 = NUMBOX
    reg = A[r0 - 16:r1 + 16, c0 - 16:c1 + 16, :3]
    white = reg.min(-1) > 0.55
    lum = reg.mean(-1)
    cloth = (~white) & (lum > np.percentile(lum[~white], 35))           # not the old number, not its dark outline
    base = np.median(reg[cloth], axis=0) if cloth.any() else np.array(CLARET)
    # wipe the whole panel (old number, its outline and shadow) with the cloth colour, soft edge so no seam shows
    hh_, ww_ = reg.shape[:2]
    ey = np.minimum(np.arange(hh_), np.arange(hh_)[::-1])[:, None]; ex = np.minimum(np.arange(ww_), np.arange(ww_)[::-1])[None, :]
    soft = np.clip(np.minimum(ey, ex) / 10.0, 0, 1)[..., None]
    reg[:] = reg * (1 - soft) + base * soft
    if num is not None:
        m = np.load(os.path.join(BASE, 'lib', 'digits', '%d.npy' % num))[..., None]     # made by run/s_digits.py (already rotated)
        num_ = A[r0:r1, c0:c1, :3]
        A[r0:r1, c0:c1, :3] = num_ * (1 - m) + np.array((0.93, 0.93, 0.93)) * m
    return A[::-1].copy()


class _Kits(dict):
    def __missing__(self, k):
        if k.startswith('whu'):
            self[k] = _whu(int(k[3:]) if k[3:] else None)
            return self[k]
        raise KeyError(k)


_old = KITS
KITS = _Kits(_old)
_hoop = ((_yy // 34) % 2 == 0)[..., None]
KITS['oxf'] = np.where(_hoop, _recol((0.07, 0.17, 0.62), (0.05, 0.10, 0.40)), _recol((0.90, 0.90, 0.92), (0.05, 0.10, 0.40)))
KITS['ref'] = _recol((0.035, 0.035, 0.04), (0.035, 0.035, 0.04))

# =================================================================== CAST
BLOND, DARK, BROWN = (0.30, 0.21, 0.09), (0.030, 0.022, 0.016), (0.075, 0.045, 0.025)
izgled.HAIR['martin'] = dict(paint=[('scalp', 0.85, 0.5, 0.100)], shell=[])
_STEVE_HAIR = dict(col=BLOND, top=0.020, side=0.008, front=0.100, lift=0.75, part=0.35, back=0.45, n=24000)
CAST.update({
    'steve':     dict(src='physio', hair='none', beard='none', real=_STEVE_HAIR),
    'steve_k':   dict(src='saint8', kit='whu3', hair='none', beard='none', real=_STEVE_HAIR),
    'chapman':   dict(src='blyth15', kit='whu9', hair='none', beard='none', h=1.06,
                      real=dict(col=DARK, top=0.022, side=0.009, front=0.100, lift=0.6, part=0.8, n=24000)),
    'martin':    dict(src='leeds11', kit='whu5', hair='martin', hair_col=BROWN, beard='none', ohide=True, h=1.03,
                      real=dict(col=BROWN, top=0.016, side=0.008, front=0.100, lift=0.7, part=0.5, n=22000)),
    'kitman':    dict(src='kitman', hair='none', beard='none'),
    'lino':      dict(src='letiss', kit='ref', hair='none', beard='none'),
    'announcer': dict(CAST['adams']),
    'lad':       dict(src='shadow', hair='none', beard='none'),
})
CAST['harry']['real'] = dict(col=SANDY, top=0.027, side=0.010, front=0.106)

lice.EXPR['angry_talk'] = [e for e in lice.EXPR['angry'] if 'MouthCorner' not in e[0]] + [('MJaw', -0.009, 0, 0, 0)]
lice.EXPR['surprised_shut'] = [e for e in lice.EXPR['surprised'] if e[0] != 'MJaw']
lice.EXPR['joy'] = lice.EXPR['smile'] + [('MJaw', -0.011, 0, 0, 0), ('RInnerEyebrow', 0.004, 0, 0, 0), ('LInnerEyebrow', 0.004, 0, 0, 0),
                                         ('ROuterEyebrow', 0.003, 0, 0, 0), ('LOuterEyebrow', 0.003, 0, 0, 0)]
lice.EXPR['smile_talk'] = lice.EXPR['smile'] + [('MJaw', -0.007, 0, 0, 0)]
lice.EXPR['sad'] = [('RInnerEyebrow', 0.007, 0, 0, 0), ('LInnerEyebrow', 0.007, 0, 0, 0), ('MMiddleEyebrow', 0.004, 0, 0, 0),
                    ('ROuterEyebrow', -0.002, 0, 0, 0), ('LOuterEyebrow', -0.002, 0, 0, 0),
                    ('RMouthCorner', -0.004, 0, 0, 0), ('LMouthCorner', -0.004, 0, 0, 0), ('MJaw', -0.004, 0, 0, 0)]
lice.EXPR['stern'] = [('RInnerEyebrow', -0.004, 0, -0.002, 0), ('LInnerEyebrow', -0.004, 0, -0.002, 0), ('MMiddleEyebrow', -0.003, 0, 0, 0)]

_A0 = A
ACTORS = []
MAIN = ('steve', 'steve_k', 'harry', 'chapman', 'martin', 'kitman', 'lino', 'announcer', 'lad')


def A(name, actor, S, f0, f1, kit=None, h=1.0, up=True):
    a = _A0(name, actor, S, f0, f1, kit, h)
    look = CAST.get(actor)
    if up:
        lice.upgrade(a, subsurf=1 if actor in MAIN else 0)       # smoothing the extras costs 2 s per frame and nobody sees it
        if look and look.get('real'):
            lice.hair(a, look['src'], **look['real'])
    a.S = S
    ACTORS.append(a)
    return a


def face(a, t, name, w=1.0):
    """expression key at time t (seconds) or frame (int)"""
    lice.expr(a, t if isinstance(t, int) else F(t), name, w)


def talk(a, t0, t1, shut='neutral', opened='talk'):
    """jaw opens on every narrated word between t0 and t1 (seconds)"""
    for wd in W.T['words']:
        if t0 - 0.01 <= wd['start'] < t1 - 0.03:
            fa = F(wd['start']); fb = max(fa + 4, F(min(wd['end'], t1)))
            lice.expr(a, fa, shut); lice.expr(a, fa + 2, opened)
            if fb - fa >= 9:
                lice.expr(a, (fa + fb) // 2, opened, 0.45); lice.expr(a, (fa + fb) // 2 + 2, opened)
            lice.expr(a, fb, shut)


def hp(a, f, dz=0.08, dx=0.0, dy=0.0):
    """head of the actor at frame f in SET coordinates (for camera targets): the bone sits at the jaw, dz lifts to the nose"""
    a._ev(int(f))
    p = a.arm.matrix_world @ a.bone('Head').head
    return (p.x - a.S.o[0] + dx, p.y - a.S.o[1] + dy, p.z + dz)


def hw(a, f, dz=0.08):
    a._ev(int(f))
    p = a.arm.matrix_world @ a.bone('Head').head
    return Vector((p.x, p.y, p.z + dz))


def dirs(hd):
    """forward and left unit vectors (world) for a heading"""
    return Vector((math.sin(hd), -math.cos(hd), 0)), Vector((math.cos(hd), math.sin(hd), 0))


def point(a, side, f0, f1, tgt, ramp=8, ext=0.50, pole=(0, 0, -1), curl=1.15):
    """point the index finger at world point tgt (arm almost straight, fist with the index out)"""
    a._ev(int(f0 + ramp))
    sh = a.arm.matrix_world @ a.bone('%s UpperArm' % side).head
    d = (Vector(tgt) - sh).normalized()
    a.reach(side, f0, f1, tuple(sh + d * ext * a.height), pole=pole, hand_dir=tuple(d), hand_up=(0, 0, 1), ramp=ramp, curl=curl)
    from mathutils import Quaternion
    for fn in ('1', '11', '12'):
        pb = a.arm.pose.bones.get('Bip01 %s Finger%s' % (side, fn))
        if pb is None:
            continue
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        for fr in (f0, f0 + ramp, f1):
            pb.keyframe_insert('rotation_quaternion', frame=int(fr))


def shirt_prop(name, num='3'):
    """a West Ham shirt held up by the shoulders: origin = collar, hangs down, the back (number) faces local -Y"""
    e = empty(name)
    mc = mat('shirtclaret', (0.20, 0.028, 0.06), rough=0.85); ms = mat('shirtsky', (0.33, 0.55, 0.78), rough=0.85)
    box(name + 'b', (0.46, 0.03, 0.62), (0, 0, -0.31), mc, e, bevel=0.012)
    for sx in (-1, 1):
        box(name + 's', (0.20, 0.03, 0.22), (sx * 0.30, 0, -0.10), ms, e, bevel=0.012, rot=(0, sx * 0.5, 0))
    box(name + 'c', (0.16, 0.034, 0.03), (0, 0, -0.012), ms, e, bevel=0.008)
    text(name + 'n', num, 0.34, (0, -0.018, -0.32), mat('numwhite', (0.94, 0.94, 0.94), rough=0.7), e, rot=R90, font=FONT)
    return e


def folded_shirt(name):
    e = empty(name)
    box(name + 'b', (0.30, 0.24, 0.05), (0, 0, 0), mat('shirtclaret', (0.20, 0.028, 0.06), rough=0.85), e, bevel=0.015)
    box(name + 's', (0.30, 0.07, 0.052), (0, 0.085, 0), mat('shirtsky', (0.33, 0.55, 0.78), rough=0.85), e, bevel=0.012)
    return e


def flag(name):
    """linesman's flag: origin = bottom of the stick, stick along +Z, cloth towards +X"""
    e = empty(name)
    cyl(name + 'st', 0.011, 0.56, (0, 0, 0.28), mat('flagstick', (0.9, 0.85, 0.2), rough=0.5), e, seg=10)
    my, mr = mat('flagyel', (0.85, 0.55, 0.01), rough=0.6), mat('flagred', (0.55, 0.012, 0.012), rough=0.6)
    for i, (dx, dz) in enumerate(((0.09, 0.50), (0.27, 0.50), (0.09, 0.37), (0.27, 0.37))):
        box(name + 'c%d' % i, (0.18, 0.006, 0.13), (dx, 0, dz), (my, mr, mr, my)[i], e, bevel=0)
    return e
