# Beckham video - dresovi i likovi (izvrsava se POSLIJE vardy_cast.py, u istom prostoru imena)
NAVY = (0.03, 0.05, 0.16)
MUR = (0.70, 0.03, 0.04)
ENR = (0.74, 0.03, 0.05)
SKYB = (0.32, 0.58, 0.88)
GREB = (0.05, 0.20, 0.62)
REFY = (0.92, 0.80, 0.10)
BLKS = (0.03, 0.03, 0.04)

KITS['eng7'] = _numkit(WHT_, NAVY, 7, NAVY)                                     # England home: white shirt, navy shorts, number 7
KITS['eng'] = _recol(WHT_, NAVY)
KITS['arg98'] = _recol(NAVY, NAVY)                                              # Argentina's dark away kit in Saint-Etienne
KITS['ref'] = _recol(REFY, BLKS)
KITS['mu7'] = _numkit(MUR, WHT_, 7)                                             # Manchester United
KITS['mu'] = _recol(MUR, WHT_)
KITS['tr'] = _recol((0.17, 0.18, 0.20), (0.05, 0.05, 0.06))                     # training gear
KITS['gre'] = _recol(GREB, GREB)                                                # Greece, all blue
KITS['engr7'] = _numkit(ENR, WHT_, 7)                                           # England in red, Sapporo 2002
KITS['engr'] = _recol(ENR, WHT_)
KITS['arg02'] = np.where(_vst, _recol(SKYB, BLKS), _recol(WHT_, BLKS))          # Argentina stripes
for _k in ('eng7', 'eng', 'arg98', 'ref', 'mu7', 'mu', 'tr', 'gre', 'engr7', 'engr', 'arg02'):      # no black boot collar
    _a = KITS[_k]
    _dk = _BOOT & (_a[..., :3].mean(axis=2) < 0.55)
    for _c in range(3):
        _a[..., _c] = np.where(_dk, 0.80 + 0.25 * _a[..., _c], _a[..., _c])
    KITS[_k] = _a


def _red_tee(A_):
    """blue t-shirt -> red supporter's tee (ordinary clothes, not a kit)"""
    A_ = A_.copy()
    r, g, b = A_[..., 0].copy(), A_[..., 1].copy(), A_[..., 2].copy()
    tee = (b > r + 0.05) & (b > 0.25) & (_yy < 560) & ~_hands(A_)
    lum = (r + g + b) / 3
    A_[..., 0] = np.where(tee, np.clip(0.30 + lum * 1.1, 0, 0.85), r)
    A_[..., 1] = np.where(tee, 0.025 + lum * 0.05, g)
    A_[..., 2] = np.where(tee, 0.03 + lum * 0.05, b)
    return A_


def _white_tee(A_):
    A_ = A_.copy()
    r, g, b = A_[..., 0].copy(), A_[..., 1].copy(), A_[..., 2].copy()
    tee = (b > r + 0.05) & (b > 0.25) & (_yy < 560) & ~_hands(A_)
    lum = (r + g + b) / 3
    for c in range(3):
        A_[..., c] = np.where(tee, np.clip(0.50 + lum * 1.0, 0, 0.93), A_[..., c])
    return A_


BODYFN['redtee'] = _red_tee
BODYFN['whitetee'] = _white_tee

# =================================================================== CAST
BLOND = (0.40, 0.28, 0.125)
DBLOND = (0.27, 0.19, 0.095)
SDARK = (0.020, 0.014, 0.010)
izgled.HAIR['bscalp'] = dict(paint=[('scalp', 0.80, 0.5, 0.100)], shell=[])
_H98 = dict(col=BLOND, top=0.058, side=0.026, front=0.104, lift=0.55, part=0.6, back=0.55, n=30000)       # 1998: longer blond hair
_H01 = dict(col=DBLOND, top=0.007, side=0.004, front=0.100, lift=1.0, part=0.2, back=0.4, n=24000)        # 2001: cropped
_H02 = dict(col=BLOND, top=0.034, side=0.004, front=0.102, lift=1.25, part=0.0, back=0.25, n=26000)       # 2002: short sides, top standing up
_B98 = dict(hair='bscalp', hair_col=(0.36, 0.26, 0.13), beard='none', ohide=True, real=_H98, h=1.02)
_B01 = dict(hair='bscalp', hair_col=DBLOND, beard='stubble', beard_col=(0.20, 0.14, 0.08), ohide=True, real=_H01, h=1.02)
_B02 = dict(hair='bscalp', hair_col=(0.30, 0.22, 0.11), beard='stubble', beard_col=(0.20, 0.14, 0.08), ohide=True, real=_H02, h=1.02)
_SH = dict(col=SDARK, top=0.030, side=0.016, front=0.102, lift=0.6, part=0.4, back=0.7, n=28000)
_BSRC = os.environ.get('B_SRC', 'leeds9')
lice.EXPR['sad'] = [(e[0], e[1] * 0.62, e[2], e[3] * 0.62, e[4]) for e in lice.EXPR['sad']]            # a quieter sadness
lice.EXPR['cry'] = lice.EXPR['sad'] + [e for e in lice.EXPR['blink'] if e[0] not in [s[0] for s in lice.EXPR['sad']]]
CAST.update({
    'b98':   dict(_B98, src=_BSRC, kit='eng7'),
    'b98c':  dict(_B98, src='physio', body='whitetee'),                         # at home
    'bmu':   dict(_B98, src=_BSRC, kit='mu7'),
    'btr':   dict(_B98, src=_BSRC, kit='tr'),
    'b01':   dict(_B01, src=_BSRC, kit='eng7'),
    'b02':   dict(_B02, src=_BSRC, kit='engr7'),
    'sim98': dict(hair='bscalp', hair_col=SDARK, beard='stubble', beard_col=(0.03, 0.02, 0.015), ohide=True, real=_SH, src='blyth15', kit='arg98'),
    'sim02': dict(hair='bscalp', hair_col=SDARK, beard='stubble', beard_col=(0.03, 0.02, 0.015), ohide=True, real=_SH, src='blyth15', kit='arg02'),
    'ref':   dict(src='burn10', kit='ref', hair='none', beard='none', h=1.06),
    'fergie': dict(CAST['harry']),
    'teddy': dict(src='bolton8', kit='eng', hair='bscalp', hair_col=(0.10, 0.065, 0.04), beard='none', ohide=True,
                  real=dict(col=(0.10, 0.065, 0.04), top=0.020, side=0.008, front=0.102, lift=0.7, part=0.4, back=0.5, n=24000)),
    'fan_t': dict(src='physio', body='redtee', hair='bscalp', hair_col=(0.045, 0.032, 0.024), beard='stubble', beard_col=(0.05, 0.035, 0.03)),
    'fan_u': dict(src='physio', body='whitetee', hair='bscalp', hair_col=(0.16, 0.10, 0.06), beard='none'),
    'fan_k': dict(src='kitman', hair='none', beard='none'),
    'fan_d': dict(src='dia_casual', hair='none', beard='none'),
    'fan_e': dict(src='dean', hair='none', beard='none'),
    'fan_s': dict(src='souness', hair='none', beard='none'),
    'fan_w': dict(src='weah', hair='none', beard='none'),
    'fan_o': dict(src='official', hair='none', beard='none'),
})
MAIN = ('b98', 'b98c', 'bmu', 'btr', 'b01', 'b02', 'sim98', 'sim02', 'ref', 'fergie', 'teddy')
FSRC = ('fan_t', 'fan_k', 'fan_d', 'fan_u', 'fan_k', 'fan_e', 'fan_d', 'fan_t', 'fan_s', 'fan_k', 'fan_u', 'fan_d', 'fan_w', 'fan_t')
EXL = ('leeds6', 'letiss', 'leeds11', 'burn6', 'saint4', 'bpool7', 'blyth12', 'leeds8')     # nobody with Beckham's, Simeone's or Teddy's face


def armband(a, frame, col=(0.80, 0.04, 0.05), side='L'):
    """captain's armband round the upper arm; follows the bone"""
    a._ev(int(frame))
    mw = a.arm.matrix_world
    p0 = mw @ a.bone('%s UpperArm' % side).head
    p1 = mw @ a.bone('%s Forearm' % side).head
    ax = (p1 - p0).normalized()
    c = p0.lerp(p1, 0.47)
    lf_ = (mw @ a.bone('%s UpperArm' % ('R' if side == 'L' else 'L')).head) - p0             # towards the body
    lf_ = lf_ - ax * lf_.dot(ax)
    c = c + lf_.normalized() * float(os.environ.get('B_BANDIN', '0.012')) * a.height
    e = empty(a.name + '_band')
    cyl(a.name + '_bandc', float(os.environ.get('B_BANDR', '0.062')) * a.height, 0.07, (0, 0, 0), mat('band_%.2f' % col[0], col, rough=0.75), e, seg=24)
    x = Vector((0, 0, 1)).cross(ax)
    x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0))
    y = ax.cross(x)
    M = Matrix((x, y, ax)).transposed().to_4x4()
    M.translation = c
    return a.grip(e, '%s UpperArm' % side, M, frame=int(frame))


def bend(a, bone, keys, axis=(0, 0, 1)):
    """extra rotation of one bone on top of the mocap: keys = [(frame, angle)]"""
    from mathutils import Quaternion
    pb = a.arm.pose.bones['Bip01 ' + bone]
    f3d.finalize()
    base = []
    for fr, ang in keys:
        a._ev(int(fr), False)
        base.append((int(fr), pb.matrix_basis.to_quaternion(), ang))
    ad = a.arm.animation_data
    if ad.action is None:
        ad.action = bpy.data.actions.new(a.name + '_bend')
    pb.rotation_mode = 'QUATERNION'
    for fr, q, ang in base:
        pb.rotation_quaternion = q @ Quaternion(axis, ang)
        pb.keyframe_insert('rotation_quaternion', frame=fr)


def lie(a, f, x, y, hd, prone=True, z=None):
    """lying on the pitch: feet at (x, y), the body stretches along the heading (prone) or away from it (on the back)"""
    a.at(f, x, y, hd, z=(0.16 if prone else 0.13) if z is None else z)
    key(a.root, 'rotation_euler', f, (PI / 2 if prone else -PI / 2, 0, hd))


def wide(a, f0, f1, up=0.22, ramp=6, out=0.56):
    """both arms stretched out to the sides (the celebration)"""
    hd = a.state['heading']
    lf = Vector((math.cos(hd), math.sin(hd), 0))
    for side, sg in (('R', -1), ('L', 1)):
        def tg(fr, side=side, sg=sg):
            sh_ = a.arm.matrix_world @ a.bone('%s UpperArm' % side).head
            return tuple(sh_ + lf * (sg * out * a.height) + Vector((0, 0, up)))
        a.reach(side, f0, f1, tg, pole=(0, 0, -1), hand_dir=tuple(lf * sg), hand_up=(0, 0, 1), ramp=ramp, curl=0.0)
