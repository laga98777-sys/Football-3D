# Ibe video - dresovi i likovi (izvrsava se POSLIJE vardy_cast.py i beckham_cast.py, u istom prostoru imena)
LIVR = (0.70, 0.03, 0.05)
BOUR = (0.72, 0.04, 0.05)
_wst = ((_xx // 52) % 2 == 0)[..., None]                     # wide stripes

KITS['iliv'] = _recol(LIVR, LIVR)                                                      # Liverpool: all red
KITS['ibou'] = np.where(_vst, _recol(BOUR, BLKS), _recol(BLKS, BLKS))                 # Bournemouth: red and black stripes
KITS['ider'] = _recol(WHT_, BLKS)                                                     # Derby County: white shirt, black shorts
KITS['iebb'] = _recol((0.74, 0.05, 0.06), WHT_)                                       # Ebbsfleet: red shirt, white shorts
KITS['ihay'] = _recol((0.70, 0.04, 0.05), BLKS)                                       # Hayes & Yeading: red shirt, black shorts
KITS['ihun'] = _recol(WHT_, BLKS)                                                     # Hungerford Town: white shirt, black shorts
KITS['isit'] = np.where(_vst, _recol((0.76, 0.05, 0.05), BLKS), _recol(BLKS, BLKS))   # Sittingbourne: red and black stripes
KITS['ilok'] = np.where(_wst, _recol((0.66, 0.03, 0.04), BLKS), _recol(BLKS, BLKS))   # Lokomotiv Sofia: red and black, wide stripes
KITS['iada'] = np.where(_vst, _recol((0.93, 0.42, 0.04), WHT_), _recol(WHT_, WHT_))   # Adanaspor: orange and white stripes
KITS['itr'] =_recol((0.20, 0.22, 0.26), (0.05, 0.05, 0.06))                          # training top / his own clothes
KITS['itrl'] = _recol((0.55, 0.58, 0.62), (0.06, 0.07, 0.10))                         # a pale grey top
KITS['opb'] = _recol((0.10, 0.22, 0.60), (0.92, 0.92, 0.92))                          # the others at the small ground: blue bibs
for _k in ('iada', 'iliv','ibou', 'ider', 'iebb', 'ihay', 'ihun', 'isit', 'ilok', 'itr', 'itrl', 'opb'):   # no black boot collar
    _a = KITS[_k]
    _dk = _BOOT & (_a[..., :3].mean(axis=2) < 0.55)
    for _c in range(3):
        _a[..., _c] = np.where(_dk, 0.80 + 0.25 * _a[..., _c], _a[..., _c])
    KITS[_k] = _a

# =================================================================== CAST
IBLK = (0.012, 0.009, 0.007)
_ISRC = os.environ.get('I_SRC', 'dia_kit')
_IHM = os.environ.get('I_HAIR', 'real')
if _IHM == 'real':
    _IH = dict(col=IBLK, top=0.009, side=0.004, front=0.100, lift=1.0, part=0.0, back=0.3, n=30000)
    _IY = dict(hair='bscalp', hair_col=IBLK, beard='none', ohide=True, real=_IH, src=_ISRC, h=0.97)
    _IA = dict(hair='bscalp', hair_col=IBLK, beard='stubble', beard_col=(0.02, 0.014, 0.01), ohide=True, real=_IH, src=_ISRC, h=1.0)
elif _IHM == 'scalp':
    _IY = dict(hair='bscalp', hair_col=IBLK, beard='none', ohide=True, src=_ISRC, h=0.97)
    _IA = dict(hair='bscalp', hair_col=IBLK, beard='stubble', beard_col=(0.02, 0.014, 0.01), ohide=True, src=_ISRC, h=1.0)
else:
    _IY = dict(hair='none', beard='none', src=_ISRC, h=0.97)
    _IA = dict(hair='none', beard='stubble', beard_col=(0.02, 0.014, 0.01), src=_ISRC, h=1.0)
CAST.update({
    'iliv':  dict(_IY, kit='iliv'),          # 17, Liverpool
    'ibou':  dict(_IY, kit='ibou', h=1.0),   # 20, Bournemouth
    'ider':  dict(_IA, kit='ider'),
    'iebb':  dict(_IA, kit='iebb'),
    'ihay':  dict(_IA, kit='ihay'),
    'ihun':  dict(_IA, kit='ihun'),
    'isit':  dict(_IA, kit='isit'),
    'ilok':  dict(_IA, kit='ilok'),
    'iada':  dict(_IA, kit='iada'),
    'itr':   dict(_IA, kit='itr'),           # at home / on his own
    'iytr':  dict(_IY, kit='itr', h=1.0),    # 24, leaving Bournemouth
    'iboss': dict(src='official', hair='none', beard='none', h=1.04),      # the man behind the desk
    'iclub': dict(src=os.environ.get('I_CLUB', 'dean'), hair='none', beard='none'),   # the man from the small club
})
MAIN = ('iada', 'iliv','ibou', 'ider', 'iebb', 'ihay', 'ihun', 'isit', 'ilok', 'itr', 'iytr', 'iboss', 'iclub')
EXL = ('bolton8', 'leeds8', 'letiss', 'leeds11', 'burn6', 'saint4', 'bpool7', 'blyth12', 'leeds6')

