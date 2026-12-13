# Aston video - dresovi, likovi, lice (izvrsava se iz aston.py, u istom prostoru imena)
import lice
importlib.reload(lice)

SKYA = (0.36, 0.62, 0.88)

# =================================================================== KITS
_vst = ((_xx // 26) % 2 == 0)[..., None]
KITS['eng'] = _recol((0.92, 0.92, 0.92), (0.04, 0.06, 0.22))                         # England 1966: white shirt, navy shorts
KITS['arg'] = np.where(_vst, _recol(SKYA, (0.03, 0.03, 0.04)), _recol((0.93, 0.93, 0.93), (0.03, 0.03, 0.04)))   # sky/white stripes, black shorts
KITS['ref'] = _recol((0.035, 0.035, 0.04), (0.035, 0.035, 0.04))
KITS['rus'] = _recol((0.62, 0.04, 0.04), (0.92, 0.92, 0.92))                         # USSR 1970: red shirt, white shorts
KITS['mex'] = _recol((0.05, 0.36, 0.16), (0.92, 0.92, 0.92))                         # Mexico: green shirt, white shorts


def _cardigan(A):
    """white shirt -> soft rose cardigan (only the sleeves are ever seen)"""
    A = A.copy()
    r, g, b = A[..., 0].copy(), A[..., 1].copy(), A[..., 2].copy()
    lum = (r + g + b) / 3
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    shirt = (lum > 0.13) & (sat < 0.16) & ~_hands(A)
    for c, v in enumerate((0.70, 0.42, 0.46)):
        A[..., c] = np.where(shirt, (0.45 + lum * 0.55) * v, A[..., c])
    return A


BODYFN['cardi'] = _cardigan

# =================================================================== CAST
DARK, BROWN = (0.030, 0.022, 0.016), (0.075, 0.045, 0.025)
ADARK = (0.050, 0.044, 0.040)
izgled.HAIR['aston'] = dict(paint=[('scalp', 0.85, 0.5, 0.100)], shell=[])
hybrid('kreit','letiss', 'dean')                            # small bald referee: football body + older bald head
CAST.update({
    'aston':    dict(src='official', hair='aston', hair_col=ADARK, beard='none', h=1.05, ohide=True,
                     real=dict(col=ADARK, top=0.020, side=0.008, front=0.100, lift=0.6, part=0.8, n=24000)),
    'rattin':   dict(src='blyth15', kit='arg', hair='none', beard='none', h=1.07,
                     real=dict(col=DARK, top=0.022, side=0.009, front=0.100, lift=0.6, part=0.8, n=24000)),
    'kreit':    dict(src='kreit', kit='ref', hair='none', beard='none', h=0.93),
    'charlton': dict(src='bolton5', hair='none', beard='none', h=1.07),
    'ref70':    dict(src='leeds6', kit='ref', hair='none', beard='none'),
    'rus':      dict(src='burn10', kit='rus', hair='none', beard='none'),
    'wife':     dict(src='dean', body='cardi', hair='none', beard='none', h=0.90),
})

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
MAIN = ('aston', 'rattin', 'kreit', 'charlton', 'ref70', 'rus', 'wife')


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


def chat(a, f0, f1, shut='neutral', opened='talk', step=6):
    """the mouth moves as if speaking (somebody the narrator is not voicing)"""
    for k, fr in enumerate(range(int(f0), int(f1), step)):
        lice.expr(a, fr, opened if k % 2 == 0 else shut, 0.9 if k % 4 == 0 else 0.6)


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


CARDY, CARDR = (0.95, 0.72, 0.02), (0.80, 0.03, 0.03)


def card(name, col, w=0.075, h=0.105):
    """a referee's card: origin = centre, face towards local -Y, long side along Z"""
    return box(name, (w, 0.003, h), (0, 0, 0), mat('card_%.2f' % col[1], col, rough=0.55), None, bevel=0.001)


def card_up(a, hd, f0, f1, cd, side='R', ramp=0, lift=0.535, fwd=0.03):
    """arm straight up holding a card above the head (the linesman's flag recipe). Returns the wrist point."""
    fw, lf = dirs(hd)
    a._ev(int(f1) - 2)
    shl = a.arm.matrix_world @ a.bone('%s UpperArm' % side).head
    WR = shl + fw * fwd + Vector((0, 0, lift * a.height))
    sg = -1 if side == 'R' else 1
    a.reach(side, f0, f1, tuple(WR), pole=tuple(lf * sg * 1.0 + Vector((0, 0, 0.2))), hand_dir=tuple(fw * 0.1 + Vector((0, 0, 1))),
            hand_up=tuple(-lf * sg), ramp=ramp, curl=1.0)        # palm forward, thumb towards the head: no twist in the wrist
    return WR
