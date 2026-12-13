# Robertson video - dresovi i likovi (izvrsava se POSLIJE vardy_cast.py i beckham_cast.py, u istom prostoru imena)
CELG = (0.02, 0.40, 0.15)
TANG = (0.93, 0.36, 0.03)
AMBER = (0.93, 0.56, 0.05)
LIVR = (0.70, 0.03, 0.05)
SCON = (0.03, 0.05, 0.17)
_hst = ((_yy // 24) % 2 == 0)[..., None]                     # hoops
_hst2 = ((_yy // 12) % 2 == 0)[..., None]                    # thin hoops


def _num2(col, shorts, a, b, numcol=(0.93, 0.93, 0.93)):
    """two-digit number made of two single digits squeezed side by side"""
    A_ = _recol(col, shorts)[::-1].copy()
    r0, r1, c0, c1 = NUMBOX
    w = c1 - c0
    m = np.zeros((r1 - r0, w), dtype=np.float32)
    for k, d in enumerate((a, b)):
        g = np.load(os.path.join(BASE, 'lib', 'digits', '%d.npy' % d))
        g = g[:, ::2][:, :w // 2]
        m[:, k * (w // 2):k * (w // 2) + g.shape[1]] = g
    m = m[..., None]
    A_[r0:r1, c0:c1, :3] = A_[r0:r1, c0:c1, :3] * (1 - m) + np.array(numcol) * m
    return A_[::-1].copy()


KITS['cel'] = np.where(_hst, _recol(CELG, WHT_), _recol(WHT_, WHT_))                  # Celtic academy: green and white hoops
KITS['qp'] = np.where(_hst2, _recol(BLKS, WHT_), _recol(WHT_, WHT_))                  # Queen's Park: thin black and white hoops
KITS['du'] = _recol(TANG, BLKS)                                                       # Dundee United: tangerine
KITS['hull'] = np.where(_vst, _recol(AMBER, BLKS), _recol(BLKS, BLKS))                # Hull City: amber and black stripes
KITS['liv26'] = _num2(LIVR, LIVR, 2, 6)                                               # Liverpool: all red, 26
KITS['liv'] = _recol(LIVR, LIVR)
KITS['sco3'] = _numkit(SCON, WHT_, 3)                                                 # Scotland: navy, white shorts
KITS['sco'] = _recol(SCON, WHT_)
KITS['rtr'] = _recol((0.40, 0.45, 0.56), (0.07, 0.08, 0.11))                          # training / at home: dark grey top
KITS['rwork'] = _recol((0.84, 0.86, 0.90), (0.06, 0.07, 0.10))                        # the day job: pale shirt
for _k in ('cel', 'qp', 'du', 'hull', 'liv26', 'liv', 'sco3', 'sco', 'rtr', 'rwork'):  # no black boot collar
    _a = KITS[_k]
    _dk = _BOOT & (_a[..., :3].mean(axis=2) < 0.55)
    for _c in range(3):
        _a[..., _c] = np.where(_dk, 0.80 + 0.25 * _a[..., _c], _a[..., _c])
    KITS[_k] = _a

# =================================================================== CAST
RDARK = (0.050, 0.034, 0.022)
_RSRC = os.environ.get('R_SRC', 'leeds6')
_RHB = dict(col=RDARK, top=0.030, side=0.014, front=0.104, lift=0.5, part=0.5, back=0.6, n=26000)        # the boy: a longer fringe
_RHY = dict(col=RDARK, top=0.022, side=0.006, front=0.102, lift=0.9, part=0.3, back=0.45, n=26000)       # 18: short back and sides
_RHA = dict(col=RDARK, top=0.018, side=0.004, front=0.101, lift=1.0, part=0.2, back=0.4, n=26000)        # the man
_RB = dict(hair='bscalp', hair_col=RDARK, beard='none', ohide=True, real=_RHB, h=0.88, src=_RSRC)
_RY = dict(hair='bscalp', hair_col=RDARK, beard='none', ohide=True, real=_RHY, h=0.98, src=_RSRC)
_RA = dict(hair='bscalp', hair_col=RDARK, beard='stubble', beard_col=(0.045, 0.03, 0.02), ohide=True, real=_RHA, h=1.0, src=_RSRC)
CAST.update({
    'r15':   dict(_RB, kit='cel'),
    'rqp':   dict(_RY, kit='qp'),
    'rhome': dict(_RY, kit='rtr'),
    'rwork': dict(_RY, kit='rwork'),
    'rdu':   dict(_RY, kit='du'),
    'rhull': dict(_RA, kit='hull'),
    'rliv':  dict(_RA, kit='liv26'),
    'rltr':  dict(_RA, kit='rtr'),
    'rsco':  dict(_RA, kit='sco3'),
    'rcoach': dict(src='official', hair='none', beard='none', h=1.04),
    'rdad':  dict(src='redknapp', hair='none', beard='none'),
    'rboss': dict(CAST['harry']),
})
MAIN = ('r15', 'rqp', 'rhome', 'rwork', 'rdu', 'rhull', 'rliv', 'rltr', 'rsco', 'rcoach', 'rdad', 'rboss')
EXL = tuple(x for x in ('bolton8', 'leeds8', 'letiss', 'leeds11', 'burn6', 'saint4', 'bpool7', 'blyth12', 'leeds6') if x != _RSRC)   # nobody with his face
