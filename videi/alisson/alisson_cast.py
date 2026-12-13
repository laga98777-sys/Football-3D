# Alisson video - dresovi i likovi (izvrsava se POSLIJE vardy_cast.py, u istom prostoru imena: koristi njegove pomocne funkcije)
LIVR = (0.66, 0.025, 0.045)
GKB = (0.035, 0.035, 0.042)
NAVY = (0.03, 0.05, 0.16)
JGR = (0.05, 0.36, 0.16)

_ARM = (_yy < 434) & ((_xx < 300) | (_xx > 725))            # forearms and hands in the body texture (array rows: 0 = bottom)
_HAND = _ARM & (_yy < 196)
_LUM = np.clip(_B4[..., :3].mean(axis=2) / 0.52, 0.35, 1.25)
GLOVES = {}


def _gk(col, shorts, num, glove, numcol=(0.93, 0.93, 0.93)):
    """goalkeeper kit: long sleeves in the shirt colour and gloves (the texture keeps the shading of the fingers)"""
    A_ = _numkit(col, shorts, num, numcol)
    for c in range(3):
        A_[..., c] = np.where(_ARM & ~_HAND, np.clip(_LUM * 1.5, 0.7, 1.3) * col[c], A_[..., c])
        A_[..., c] = np.where(_HAND, np.clip(_LUM, 0.45, 1.1) * glove[c], A_[..., c])
    cuff = _ARM & (_yy >= 196) & (_yy < 214)
    for c in range(3):
        A_[..., c] = np.where(cuff, glove[c] * 0.55, A_[..., c])
    return A_


KITS['liv'] = _recol(LIVR, LIVR)
KITS['liv66'] = _numkit(LIVR, LIVR, 66)
KITS['gk'] = _gk(GKB, GKB, 1, (0.86, 0.88, 0.86))                               # Alisson: all black, white gloves
KITS['jgk'] = _gk(JGR, (0.03, 0.03, 0.04), 1, (0.80, 0.74, 0.60))               # his father, an amateur keeper in Brazil
KITS['wba'] = np.where(_vst, _recol(NAVY, (0.92, 0.92, 0.92)), _recol(WHT_, (0.92, 0.92, 0.92)))   # West Brom stripes
KITS['tr'] = _recol((0.17, 0.18, 0.20), (0.05, 0.05, 0.06))                              # training gear (at home, in the dressing room)
GLOVES.update(gk=1, jgk=1)

for _k in ('liv', 'liv66', 'gk', 'jgk', 'wba', 'tr'):                                 # no black boot collar
    _a = KITS[_k]
    _dk = _BOOT & (_a[..., :3].mean(axis=2) < 0.55)
    for _c in range(3):
        _a[..., _c] = np.where(_dk, 0.80 + 0.25 * _a[..., _c], _a[..., _c])
    KITS[_k] = _a
for _k in ('liv', 'liv66'):                                                     # Liverpool wore red socks
    _a = KITS[_k]
    _sock = (_yy < 300) & (_yy >= 149) & (((_xx > 212) & (_xx < 402)) | ((_xx > 622) & (_xx < 812))) & (_a[..., :3].min(axis=2) > 0.6)
    KITS[_k] = _a

_ki0 = kit_image


def kit_image(actor, kit, ratio=None):
    """keeper kits cover the arms and the hands (sleeves + gloves), so the skin mask is cut there"""
    global _SKIN
    if kit in GLOVES:
        keep = _SKIN
        _SKIN = _SKIN & ~_ARM
        try:
            return _ki0(actor, kit, ratio)
        finally:
            _SKIN = keep
    return _ki0(actor, kit, ratio)


# =================================================================== CAST
ADARK = (0.018, 0.011, 0.007)
izgled.HAIR['ascalp'] = dict(paint=[('scalp', 0.90, 0.5, 0.100)], shell=[])
izgled.BEARD['apaint'] = dict(paint=[('beard', 0.74, 0.62)], shell=[])            # painted full beard (the shell version looks like a mask)
_AH = dict(col=ADARK, top=0.036, side=0.015, front=0.102, lift=0.9, part=0.5, back=0.5, n=30000)
_AL = dict(hair='ascalp', hair_col=(0.014, 0.009, 0.006), beard='apaint', beard_col=(0.040, 0.027, 0.018), ohide=True, real=_AH, h=1.06)
lice.EXPR['sad'] = [(e[0], e[1] * 0.62, e[2], e[3] * 0.62, e[4]) for e in lice.EXPR['sad']]            # a quieter sadness (the full one is a cartoon frown)
lice.EXPR['cry'] = lice.EXPR['sad'] + [e for e in lice.EXPR['blink'] if e[0] not in [s[0] for s in lice.EXPR['sad']]]
EXL = ('saint8', 'blyth12', 'burn10', 'leeds9', 'saint4', 'letiss', 'bpool7', 'bolton5', 'burn6', 'leeds11')   # nobody with Alisson's face
_JH = dict(col=(0.34, 0.33, 0.32), top=0.016, side=0.008, front=0.100, lift=0.5, part=0.4, back=0.5, n=22000)
_ASRC = os.environ.get('A_SRC', 'bolton8')
CAST.update({
    'ali':   dict(_AL, src=_ASRC, kit='gk'),
    'alic':  dict(_AL, src=_ASRC, kit='tr'),                                               # at home, his own clothes
    'ali_a': dict(_AL, src='blyth15', kit='gk'),
    'ali_b': dict(_AL, src='bolton8', kit='gk'),
    'ali_c': dict(_AL, src='leeds6', kit='gk'),
    'jose':  dict(hair='ascalp', hair_col=(0.30, 0.29, 0.28), beard='stubble', beard_col=(0.42, 0.41, 0.40), ohide=True, real=_JH,
                  src='leeds8', kit='jgk', h=1.02),
    'trent': dict(src='dia_kit', kit='liv66', hair='none', beard='none'),
    'fan':   dict(src='burn10', kit='liv', hair='none', beard='none'),
})
MAIN = ('ali', 'alic', 'ali_a', 'ali_b', 'ali_c', 'jose', 'trent', 'fan')
