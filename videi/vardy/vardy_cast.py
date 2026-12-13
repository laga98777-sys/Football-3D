# Vardy video - dresovi, likovi, lice (izvrsava se iz vardy.py, u istom prostoru imena)
import lice
importlib.reload(lice)

LEI, LEIS = (0.02, 0.10, 0.55), (0.02, 0.09, 0.48)
YEL, ROY = (0.92, 0.72, 0.03), (0.04, 0.12, 0.50)
HALB, FLR = (0.10, 0.30, 0.80), (0.72, 0.04, 0.05)
WHT_ = (0.93, 0.93, 0.93)

# =================================================================== KITS
NUMBOX = (265, 405, 455, 570)                               # back-number area in top-down pixels (rows, cols)


def _numkit(col, shorts, num=9, numcol=(0.93, 0.93, 0.93)):
    """plain kit (the old number is already patched out by _recol) + our own number on the back"""
    A = _recol(col, shorts)[::-1].copy()
    if num is not None:
        r0, r1, c0, c1 = NUMBOX
        m = np.load(os.path.join(BASE, 'lib', 'digits', '%d.npy' % num))[..., None]
        A[r0:r1, c0:c1, :3] = A[r0:r1, c0:c1, :3] * (1 - m) + np.array(numcol) * m
    return A[::-1].copy()


_vst = ((_xx // 26) % 2 == 0)[..., None]
KITS['lei'] = _numkit(LEI, LEIS, 9)                         # Leicester City 2015-16 (no sponsor)
KITS['lei0'] = _recol(LEI, LEIS)
KITS['stock'] = _numkit(YEL, ROY, 9, (0.04, 0.10, 0.45))    # Stocksbridge Park Steels: yellow and royal blue
KITS['stock0'] = _recol(YEL, ROY)
KITS['hal'] = _numkit(HALB, WHT_, 9)                        # Halifax
KITS['fle'] = _numkit(FLR, WHT_, 9)                         # Fleetwood
KITS['swfc'] = np.where(_vst, _recol((0.05, 0.16, 0.62), (0.03, 0.03, 0.04)), _recol(WHT_, (0.03, 0.03, 0.04)))   # Sheffield Wednesday stripes
KITS['opw'] = _recol((0.90, 0.90, 0.90), (0.05, 0.05, 0.07))                    # opponents in white
KITS['opr'] = _recol((0.62, 0.05, 0.06), (0.92, 0.92, 0.92))                    # opponents in red

_BOOT = (_yy < 149) & (((_xx > 212) & (_xx < 402)) | ((_xx > 622) & (_xx < 812)))      # the boots: no black collar (it reads as a second tag)
for _k in ('lei', 'lei0', 'stock', 'stock0', 'hal', 'fle', 'swfc', 'opw', 'opr'):
    _a = KITS[_k]
    _dk = _BOOT & (_a[..., :3].mean(axis=2) < 0.55)
    for _c in range(3):
        _a[..., _c] = np.where(_dk, 0.80 + 0.25 * _a[..., _c], _a[..., _c])
    KITS[_k] = _a

# =================================================================== CAST
LBROWN = (0.085, 0.055, 0.030)
DARK, BROWN = (0.030, 0.022, 0.016), (0.075, 0.045, 0.025)
izgled.HAIR['vscalp'] = dict(paint=[('scalp', 0.85, 0.5, 0.100)], shell=[])
_VH = dict(col=LBROWN, top=0.015, side=0.005, front=0.100, lift=1.0, part=0.3, back=0.4, n=24000)
_V = dict(hair='vscalp', hair_col=LBROWN, beard='stubble', beard_col=(0.075, 0.05, 0.03), ohide=True, real=_VH)
_B = dict(hair='vscalp', hair_col=LBROWN, beard='none', ohide=True, h=0.88,
          real=dict(col=LBROWN, top=0.024, side=0.010, front=0.104, lift=0.5, part=0.6, back=0.6, n=24000))
CAST.update({
    'vardy': dict(_V, src='saint8', kit='lei'),
    'vst':   dict(_V, src='saint8', kit='stock'),
    'vhal':  dict(_V, src='saint8', kit='hal'),
    'vfl':   dict(_V, src='saint8', kit='fle'),
    'vcas':  dict(_V, src='physio'),
    'boy':   dict(_B, src='saint8', kit='swfc'),
    'boyc':  dict(_B, src='physio'),
    'coach': dict(src='official', hair='none', beard='none', h=1.04),
    'clerk': dict(CAST['adams']),
    'dad':   dict(src='redknapp', hair='none', beard='none'),
    'friend': dict(src='kitman', hair='none', beard='none'),
})
CAST['harry']['real'] = dict(col=GREY, top=0.022, side=0.009, front=0.106)
CAST['harry']['hair_col'] = GREY

lice.EXPR['angry_talk'] = [e for e in lice.EXPR['angry'] if 'MouthCorner' not in e[0]] + [('MJaw', -0.009, 0, 0, 0)]
lice.EXPR['surprised_shut'] = [e for e in lice.EXPR['surprised'] if e[0] != 'MJaw']
lice.EXPR['joy'] = lice.EXPR['smile'] + [('MJaw', -0.011, 0, 0, 0), ('RInnerEyebrow', 0.004, 0, 0, 0), ('LInnerEyebrow', 0.004, 0, 0, 0),
                                         ('ROuterEyebrow', 0.003, 0, 0, 0), ('LOuterEyebrow', 0.003, 0, 0, 0)]
lice.EXPR['smile_talk'] = lice.EXPR['smile'] + [('MJaw', -0.007, 0, 0, 0)]
lice.EXPR['sad'] = [('RInnerEyebrow', 0.007, 0, 0, 0), ('LInnerEyebrow', 0.007, 0, 0, 0), ('MMiddleEyebrow', 0.004, 0, 0, 0),
                    ('ROuterEyebrow', -0.002, 0, 0, 0), ('LOuterEyebrow', -0.002, 0, 0, 0),
                    ('RMouthCorner', -0.004, 0, 0, 0), ('LMouthCorner', -0.004, 0, 0, 0)]
lice.EXPR['stern'] = [('RInnerEyebrow', -0.004, 0, -0.002, 0), ('LInnerEyebrow', -0.004, 0, -0.002, 0), ('MMiddleEyebrow', -0.003, 0, 0, 0)]

_A0 = A
ACTORS = []
MAIN = ('vardy', 'vst', 'vhal', 'vfl', 'vcas', 'boy', 'boyc', 'coach', 'clerk', 'dad', 'friend', 'harry')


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


def bp(a, f, bone, dz=0.0):
    """any bone of the actor at frame f in SET coordinates"""
    a._ev(int(f))
    p = a.arm.matrix_world @ a.bone(bone).head
    return (p.x - a.S.o[0], p.y - a.S.o[1], p.z + dz)


def dirs(hd):
    """forward and left unit vectors (world) for a heading"""
    return Vector((math.sin(hd), -math.cos(hd), 0)), Vector((math.cos(hd), math.sin(hd), 0))


def ankle_tag(a, frame, side='R', r=0.050, up_=0.062, front=False):
    """the electronic tag: a black band round the shin just above the ankle + the grey unit on the outside. Follows the calf bone."""
    a._ev(int(frame))
    mw = a.arm.matrix_world
    foot = mw @ a.bone('%s Foot' % side).head
    knee = mw @ a.bone('%s Calf' % side).head
    up = (knee - foot).normalized()
    c = foot + up * (up_ * a.height)
    e = empty(a.name + '_tag')
    r = r * a.height
    cyl(a.name + '_tagband', r, 0.034, (0, 0, 0), mat('tagband', (0.02, 0.02, 0.022), rough=0.55), e, seg=28)
    sg = -1 if side == 'R' else 1
    box(a.name + '_tagunit', (0.034, 0.060, 0.058), (sg * (r + 0.010), 0, 0.004), mat('tagunit', (0.20, 0.21, 0.23), rough=0.45), e, bevel=0.008)
    sphere(a.name + '_tagled', 0.0045, (sg * (r + 0.028), 0.012, 0.016), mat('tagled', (0.1, 1.0, 0.2), emit=4.0), e, seg=8)
    if front:                                               # a second unit on the front of the shin (local -Y), for cameras in front of him
        box(a.name + '_tagunit2', (0.060, 0.034, 0.058), (0, -(r + 0.010), 0.004), mat('tagunit', (0.20, 0.21, 0.23), rough=0.45), e, bevel=0.008)
        sphere(a.name + '_tagled2', 0.0045, (0.012, -(r + 0.028), 0.016), mat('tagled', (0.1, 1.0, 0.2), emit=4.0), e, seg=8)
    # local Z along the shin, local X towards the actor's left (so -X is the outside of the right leg)
    lf = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    x = (lf - up * lf.dot(up)).normalized()
    y = up.cross(x)
    M = Matrix((x, y, up)).transposed().to_4x4()
    M.translation = c
    return a.grip(e, '%s Calf' % side, M, frame=int(frame))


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
