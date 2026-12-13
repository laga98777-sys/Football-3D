# Boxing Day video - dresovi i likovi (izvrsava se POSLIJE vardy_cast.py i beckham_cast.py, u istom prostoru imena)
IPSB = (0.04, 0.13, 0.62)                                   # Ipswich Town: blue shirt, white shorts
TANG = (0.93, 0.36, 0.03)                                   # Blackpool: tangerine shirt, white shorts

KITS['kips'] = _recol(IPSB, WHT_)
KITS['kful'] = _recol(WHT_, BLKS)                           # Fulham: white shirt, black shorts
KITS['kbla'] = _recol(TANG, WHT_)
KITS['kcas'] = _recol((0.20, 0.22, 0.26), (0.05, 0.05, 0.06))     # his own clothes on the train
for _k in ('kips', 'kful', 'kbla', 'kcas'):                 # no black boot collar
    _a = KITS[_k]
    _dk = _BOOT & (_a[..., :3].mean(axis=2) < 0.55)
    for _c in range(3):
        _a[..., _c] = np.where(_dk, 0.80 + 0.25 * _a[..., _c], _a[..., _c])
    KITS[_k] = _a

# =================================================================== CAST
_PH = dict(col=LBROWN, top=0.022, side=0.008, front=0.102, lift=0.7, part=0.45, back=0.5, n=24000)
_P = dict(hair='vscalp', hair_col=LBROWN, beard='none', ohide=True, real=_PH)
_FH = dict(col=SDARK, top=0.020, side=0.008, front=0.102, lift=0.7, part=0.4, back=0.5, n=24000)
_FU = dict(hair='bscalp', hair_col=SDARK, beard='none', ohide=True, real=_FH)
CAST.update({
    'pip':   dict(_P, src='saint8', kit='kips'),            # the Ipswich player (the man the story follows)
    'pipc':  dict(_P, src='saint8', kit='kcas'),            # the same man in his own clothes
    'pful':  dict(_FU, src='bolton8', kit='kful'),          # the Fulham player
    'pbla':  dict(_FU, src='blyth15', kit='kbla'),          # the Blackpool player, 1965
    'league': dict(src='official', hair='none', beard='none', h=1.04),     # the man with the fixture list
    'homer': dict(src='redknapp', hair='none', beard='none'),              # the supporter who stays at home
})
MAIN = ('pip', 'pipc', 'pful', 'pbla', 'league', 'homer', 'fan_t', 'fan_u', 'fan_e', 'fan_o')
EXL = ('leeds8', 'letiss', 'leeds11', 'burn6', 'saint4', 'bpool7', 'blyth12', 'leeds6')
