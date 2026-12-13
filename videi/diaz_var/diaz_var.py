"""Diaz VAR - 'check complete' (Tottenham 2-1 Liverpool, 30 Sep 2023). 26 kadrova, 1080x1920."""
import bpy, sys, os, json, math, importlib
import numpy as np

BASE = os.environ.get('F3D_BASE') or os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(BASE, 'lib'))
import f3d, sets, rb, glatko, izgled
importlib.reload(f3d); importlib.reload(sets); importlib.reload(rb); importlib.reload(glatko); importlib.reload(izgled)
from f3d import Shot, key, interp, show_between, box, sphere, cyl, empty, text, mat, stripes, pbr
from sets import Set

NAME = 'diaz_var'
FONT = os.path.join(BASE, 'lib', 'Anton.ttf')
W = glatko.Rijeci(os.path.join(BASE, 'glas', NAME + '_timing.json'))
T = W.T
FPS = 30
PI = math.pi
F = lambda t: int(round(t * FPS)) + 1
SH = dict(W.sh)


def wf(word, s=None, default=None):
    """frame of a spoken word (falls back to the middle of sentence s)"""
    try:
        return W.f(word, s=s)
    except Exception:
        if default is not None:
            return default
        a, b = SH[s]
        return (a + b) // 2


END = F(T['duration']) + 2
SH[26] = (SH[26][0], END + 1)

f3d.reset(FPS)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
f3d.collection('world')
f3d.world()
sets.ground()
rb.load(os.path.join(BASE, 'lib'))

WHT, BLK = (0.95, 0.95, 0.95), (0.03, 0.03, 0.03)
LFC_RED, NAVY = (0.80, 0.04, 0.12), (0.06, 0.08, 0.25)
R90 = (PI / 2, 0, 0)
M_BLK = lambda: mat('black', BLK, rough=0.4)
M_MET = lambda: mat('metal', (0.3, 0.3, 0.32), metal=0.6, rough=0.4)


# =================================================================== KITS (recolour the kit texture, keep the actor's own skin)
def _px(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def _patch_number(A):
    """paint over the shirt number with the plain shirt just below it (rows are bottom-up)"""
    A[619:759, 455:570] = A[469:609, 455:570]
    return A


_B4 = _px(bpy.data.images['IB_blue4'])
_r, _g, _b = _B4[..., 0], _B4[..., 1], _B4[..., 2]
_BLUE = (_b > _r + 0.15) & (_b > _g + 0.10)
_WHITE = np.minimum(np.minimum(_r, _g), _b) > 0.72
_yy, _xx = np.mgrid[0:1024, 0:1024]
_SHORTS = _WHITE & (_yy > 798) & ((_xx < 290) | (_xx > 735))
_SKIN = (_r > _b + 0.06) & (_r > 0.2) & ((_r - _g) < 0.3) & ~_BLUE & ~_WHITE


def _recol(col, shorts=None):
    A = _patch_number(_B4.copy())
    s = np.clip(A[..., 2] / 0.72, 0, 1.35)
    bl = (A[..., 2] > A[..., 0] + 0.15) & (A[..., 2] > A[..., 1] + 0.10)
    for c in range(3):
        A[..., c] = np.where(bl, s * col[c], A[..., c])
    sc = shorts or col
    s2 = np.clip(A[..., :3].mean(-1) / 0.93, 0, 1.1)
    for c in range(3):
        A[..., c] = np.where(_SHORTS, s2 * sc[c], A[..., c])
    return A


KITS = {
    'lfc': _recol(LFC_RED),
    'thfc': _patch_number(_px(bpy.data.images['IB_bolton8']).copy()),
    'ref': _recol((0.07, 0.07, 0.08)),
    'gk': _recol((0.55, 0.85, 0.10), (0.08, 0.08, 0.08)),
    'gk2': _recol((0.05, 0.55, 0.55), (0.05, 0.40, 0.40)),
}
_KIMG = {}


def kit_image(actor, kit, ratio=None):
    k = (actor, kit, None if ratio is None else tuple(np.round(ratio, 3)))
    if k not in _KIMG:
        own = _px(bpy.data.images['IB_' + actor])
        if ratio is not None:
            own = own.copy()
            for c in range(3):
                own[..., c] = np.clip(own[..., c] * ratio[c], 0, 1)
        A = np.where(_SKIN[..., None], own, KITS[kit]).astype(np.float32)
        im = bpy.data.images.new('KIT_%s_%s_%d' % (actor, kit, len(_KIMG)), 1024, 1024)
        im.pixels.foreach_set(A.ravel())
        im.pack()
        mats = {}
        for m in bpy.data.objects['ACTM_' + actor].data.materials:
            if m and m.name.startswith('MB_'):
                m2 = m.copy()
                m2.name = 'MK_%s_%s_%d' % (actor, kit, len(_KIMG))
                for n in m2.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('IB_'):
                        n.image = im
                mats[m.name] = m2
        _KIMG[k] = mats
    return _KIMG[k]


# =================================================================== PROPS / SETS
def stadium(S, crowd, wall, density=0.9, seeds=(3, 7, 9)):
    sets.pitch(S)
    for sy in (-1, 1):
        sets.goal(S, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
    sets.stand(S, 'standW', (-41, 0, 0), PI / 2, 104, crowd=crowd, wall=wall, density=density, seed=seeds[0])
    sets.stand(S, 'standE', (41, 0, 0), -PI / 2, 104, crowd=crowd, wall=wall, density=density, seed=seeds[1])
    sets.stand(S, 'standN', (0, 59, 0), 0, 70, crowd=((0.80, 0.05, 0.10), (0.95, 0.95, 0.95), (0.80, 0.05, 0.10)), wall=wall, density=density, seed=seeds[2])
    sets.stand(S, 'standS', (0, -59, 0), PI, 70, crowd=crowd, wall=wall, density=density, seed=seeds[2] + 5)
    for sx in (-1, 1):
        sets.hoardings(S, sx * 37.6, -50, 50, cols=((0.06, 0.08, 0.25), (0.95, 0.95, 0.95), (0.20, 0.45, 0.85), (0.95, 0.95, 0.95)))


def card(col, name='card'):
    e = empty(name)
    box(name + 'c', (0.075, 0.105, 0.005), (0, 0.045, 0.012), mat('card%.2f%.2f' % col[:2], col, rough=0.4, emit=0.15), e, bevel=0.002)
    return e


def flag():
    e = empty('flag')
    cyl('flagstick', 0.012, 0.62, (0, 0.27, 0), mat('flagstick', (0.12, 0.12, 0.13), rough=0.4), e, rot=R90, seg=8)
    box('flagcloth', (0.36, 0.28, 0.006), (0.19, 0.42, 0), stripes('flagm', (0.95, 0.85, 0.05), (0.85, 0.08, 0.08), 18.0, 0), e, bevel=0)
    return e


def screen(parent, loc, w, h, rz=0.0, name='scr'):
    """Monitor showing a top-down replay (attack goes up). Returns dict of layers."""
    e = empty(name, loc, parent)
    e.rotation_euler = (0, 0, rz)
    box(name + '_frame', (w + 0.06, 0.05, h + 0.06), (0, 0.03, 0), M_BLK(), e, bevel=0.01)
    L = {'root': e}
    pitch_l = empty(name + '_pitch', (0, -0.004, 0), e)
    box(name + '_grass', (w, 0.004, h), (0, 0, 0), mat('scrgrass', (0.10, 0.45, 0.12), emit=0.7), pitch_l, bevel=0)
    for k in range(-2, 3):
        box(name + '_mow', (w, 0.003, h * 0.09), (0, -0.002, k * h * 0.2), mat('scrgrass2', (0.13, 0.55, 0.15), emit=0.8), pitch_l, bevel=0)
    for k, (dx, dz, c) in enumerate(((-0.10, 0.06, (0.95, 0.95, 0.95)), (0.18, 0.03, (0.95, 0.95, 0.95)), (-0.30, -0.05, (0.95, 0.95, 0.95)),
                                     (0.05, -0.02, (0.85, 0.05, 0.10)), (0.32, -0.20, (0.85, 0.05, 0.10)))):
        cyl(name + '_dot', h * 0.035, 0.004, (dx * w, -0.004, dz * h), mat('scrd%d' % k, c, emit=1.0), pitch_l, rot=R90, seg=12)
    box(name + '_ldef', (w, 0.003, h * 0.012), (0, -0.006, 0.03 * h), mat('offblue', (0.1, 0.4, 1.0), emit=3.0), pitch_l, bevel=0)
    box(name + '_latt', (w, 0.003, h * 0.012), (0, -0.007, -0.02 * h), mat('offred', (1.0, 0.1, 0.1), emit=3.0), pitch_l, bevel=0)
    L['pitch'] = pitch_l
    chk = empty(name + '_chk', (0, -0.012, -0.30 * h), e)
    box(name + '_chkbg', (w * 0.86, 0.003, h * 0.20), (0, 0, 0), mat('chkbg', (0.01, 0.02, 0.03), emit=0.0), chk, bevel=0)
    text(name + '_chkt', 'CHECK COMPLETE', h * 0.11, (0, -0.003, 0), mat('chkgreen', (0.2, 1.0, 0.3), emit=3.0), chk, rot=R90, font=FONT)
    L['check'] = chk
    return L


def wave_screen(parent, loc, w, h, rz=0.0, name='wv'):
    """TV showing an audio waveform (bars) - the released VAR audio."""
    e = empty(name, loc, parent)
    e.rotation_euler = (0, 0, rz)
    box(name + '_frame', (w + 0.04, 0.04, h + 0.04), (0, 0.03, 0), M_BLK(), e, bevel=0.005)
    box(name + '_bg', (w, 0.004, h), (0, 0, 0), mat('wvbg', (0.02, 0.05, 0.12), emit=0.6), e, bevel=0)
    bars = []
    n = 24
    mb = mat('wvbar', (0.3, 0.85, 1.0), emit=2.5)
    for k in range(n):
        b = box(name + '_bar', (w * 0.6 / n, 0.004, h * 0.5), (-w * 0.42 + k * w * 0.84 / (n - 1), -0.004, 0), mb, e, bevel=0)
        bars.append(b)
    return e, bars


def wave_anim(bars, f0, f1, seed=0):
    rnd = np.random.default_rng(seed)
    for f in range(f0, f1 + 1, 3):
        for k, b in enumerate(bars):
            v = 0.15 + 0.85 * abs(math.sin(f * 0.37 + k * 0.9)) * rnd.uniform(0.4, 1.0)
            key(b, 'scale', f, (1, 1, v))


def room(S, wall=(0.62, 0.55, 0.42), floor=(0.40, 0.26, 0.15)):
    r = S.root
    box('lfloor', (8, 8, 0.06), (0, 0, -0.026), mat('fl%.2f' % floor[0], floor, rough=0.6), r, bevel=0)
    mw = mat('lw%.2f%.2f' % (wall[0], wall[2]), wall, rough=0.9)
    box('lwallb', (8, 0.15, 3.2), (0, 3.0, 1.6), mw, r, bevel=0)
    box('lwalll', (0.15, 8, 3.2), (-3.9, 0, 1.6), mw, r, bevel=0)
    box('lwallr', (0.15, 8, 3.2), (3.9, 0, 1.6), mw, r, bevel=0)
    box('lwinfr', (1.7, 0.08, 1.3), (2.3, 2.94, 1.8), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
    box('lwin', (1.5, 0.06, 1.1), (2.3, 2.90, 1.8), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
    box('lrug', (2.6, 1.8, 0.02), (0, 0.6, -0.002), mat('rug', (0.20, 0.25, 0.45), rough=1), r, bevel=0)
    f3d.area(S.name + '_l1', S.p(0, -2.0, 3.0), 45, 4.0, target=S.p(0, 1, 1))
    f3d.area(S.name + '_l2', S.p(-2.5, -3.0, 2.0), 20, 3.0, target=S.p(0, 1.2, 1.1))


def sofa(parent, loc, rz=0.0, col=(0.20, 0.32, 0.42), length=1.9):
    e = empty('sofa', loc, parent)
    e.rotation_euler = (0, 0, rz)
    m = mat('sofa%.2f' % col[0], col, rough=0.9)
    box('sofaseat', (length, 0.58, 0.30), (0, 0.16, 0.30), m, e, bevel=0.05)
    box('sofaback', (length, 0.22, 0.85), (0, 0.52, 0.50), m, e, bevel=0.06)
    for sx in (-1, 1):
        box('sofaarm', (0.2, 0.72, 0.62), (sx * (length / 2 + 0.08), 0.20, 0.36), m, e, bevel=0.06)
    return e


def pint(parent, loc):
    e = empty('pint', loc, parent)
    cyl('pintglass', 0.04, 0.15, (0, 0, 0.075), mat('beer', (0.85, 0.55, 0.08), rough=0.2, emit=0.2), e, r2=0.046, seg=14)
    cyl('pinthead', 0.046, 0.02, (0, 0, 0.16), mat('foam', (0.98, 0.96, 0.9)), e, seg=14)
    return e


def chair(parent, loc, rz=0.0):
    e = empty('chair', loc, parent)
    e.rotation_euler = (0, 0, rz)
    mc = mat('chair', (0.12, 0.12, 0.14), rough=0.5)
    box('chseat', (0.55, 0.55, 0.10), (0, 0, 0.47), mc, e, bevel=0.03)
    box('chback', (0.55, 0.10, 0.75), (0, 0.32, 0.90), mc, e, bevel=0.03)
    cyl('chleg', 0.04, 0.42, (0, 0, 0.21), M_MET(), e)
    return e


# ---------------------------------------------------------------- stadium
f3d.collection('set_stad')
STAD = Set('stad', (0, 0))
CROWD = ((0.95, 0.95, 0.95), (0.06, 0.08, 0.25), (0.75, 0.75, 0.78))
stadium(STAD, CROWD, (0.06, 0.08, 0.25))
SB0 = sets.scoreboard(STAD, (0, -58.6, 15.0), FONT, 'TOTTENHAM', 'LIVERPOOL', (0, 0), rot=PI)
SB1 = sets.scoreboard(STAD, (0, -58.6, 15.0), FONT, 'TOTTENHAM', 'LIVERPOOL', (1, 1), rot=PI)
SB2 = sets.scoreboard(STAD, (0, -58.6, 15.0), FONT, 'TOTTENHAM', 'LIVERPOOL', (2, 1), rot=PI)
SB3 = sets.scoreboard(STAD, (0, 58.6, 15.0), FONT, 'TOTTENHAM', 'LIVERPOOL', (2, 1))
F_OG = SH[18][0] + 40                                   # Matip's own goal goes in
show_between(SB0, 0, SH[15][0])
show_between(SB1, SH[15][0], F_OG)
show_between(SB3, SH[23][0], SH[23][1])
show_between(SB2, F_OG, 99999)

# ---------------------------------------------------------------- VAR hub
f3d.collection('set_var')
VAR = Set('var', (300, 0))
r = VAR.root
box('vfloor', (10, 9, 0.06), (0, 0, -0.026), pbr('carpet', tile=2.0, fallback=(0.20, 0.22, 0.26)), r, bevel=0)
mvw = mat('varwall', (0.36, 0.38, 0.44), rough=0.85)
box('vwallb', (10, 0.15, 3.4), (0, 3.2, 1.7), mvw, r, bevel=0)
for sx in (-1, 1):
    box('vwalls', (0.15, 9, 3.4), (sx * 4.6, 0, 1.7), mvw, r, bevel=0)
box('vceil', (10, 9, 0.1), (0, 0, 3.45), mat('ceil', (0.7, 0.7, 0.68), rough=1), r, bevel=0)
md = mat('vdesk', (0.85, 0.86, 0.88), rough=0.35)
box('vdesk', (4.2, 0.9, 0.06), (0, 1.0, 0.75), md, r, bevel=0.01)
box('vdeskfront', (4.2, 0.05, 0.70), (0, 0.57, 0.38), mat('vdeskf', (0.10, 0.12, 0.18), rough=0.5), r, bevel=0)
STATIONS = {'eng': -0.85, 'cook': 0.95}
DESKMON = {}
for nm, x in STATIONS.items():
    chair(r, (x, 1.82, 0), 0.0)
    for k, dx in enumerate((-0.48, 0.48)):
        m_ = screen(r, (x + dx, 0.82, 1.02), 0.46, 0.27, rz=PI + (0.45 if dx < 0 else -0.45), name='dm_%s%d' % (nm, k))
        cyl('dmstand', 0.02, 0.2, (x + dx, 0.85, 0.85), M_BLK(), r, seg=8)
        DESKMON[(nm, k)] = m_
    box('kbd', (0.42, 0.14, 0.02), (x, 1.12, 0.79), M_BLK(), r, bevel=0.005)
    phones = empty('headset_' + nm, (x + 0.3, 1.2, 0.80), r)
    f3d.ring('hsring', 0.07, 0.012, (0, 0, 0.0), M_BLK(), phones, h=0.02, seg=20)
WALL = screen(r, (0, 3.08, 2.15), 3.0, 1.69, rz=0.0, name='wall')
WALL2 = screen(r, (-3.0, 3.08, 2.15), 1.6, 0.9, rz=0.0, name='wall2')
WALL3 = screen(r, (3.0, 3.08, 2.15), 1.6, 0.9, rz=0.0, name='wall3')
sets.desk_phone(r, (1.75, 1.05, 0.78), 0.3)
f3d.area('varl1', VAR.p(0, -2.0, 3.2), 140, 5.0, target=VAR.p(0, 1.5, 1.0))
f3d.area('varl2', VAR.p(-3.0, -3.0, 2.4), 60, 3.0, target=VAR.p(0, 1.5, 1.2), color=(0.85, 0.9, 1.0))
F_CHECK = wf('check', 9)
for L_ in [WALL] + list(DESKMON.values()):
    show_between(L_['check'], F_CHECK, 99999)

# ---------------------------------------------------------------- PGMOL office / Liverpool office
f3d.collection('set_pg')
PG = Set('pg', (500, 0))
sets.office(PG, wall=(0.56, 0.60, 0.66), accent=(0.10, 0.16, 0.36), board=False)
box('pgpaper', (0.21, 0.30, 0.004), PG.p(-0.3, 0.85, 0.783), mat('paper', (0.97, 0.97, 0.95), rough=0.8), None, bevel=0)

f3d.collection('set_lo')
LO = Set('lo', (600, 0))
sets.office(LO, wall=(0.58, 0.52, 0.46), accent=(0.62, 0.06, 0.10), board=False)

# ---------------------------------------------------------------- press conference
f3d.collection('set_press')
PR = Set('press', (700, 0))
r = PR.root
box('pfl', (9, 8, 0.06), (0, 0, -0.026), pbr('carpet', tile=2.0, fallback=(0.22, 0.22, 0.25)), r, bevel=0)
box('pback', (9, 0.15, 3.4), (0, 2.9, 1.7), mat('pressback', (0.55, 0.08, 0.10), rough=0.8), r, bevel=0)
for k in range(-4, 5):
    for j in range(3):
        box('pbtile', (0.7, 0.02, 0.5), (k * 0.95, 2.81, 0.9 + j * 0.8), mat('pbtile', (0.62, 0.12, 0.14), rough=0.6), r, bevel=0)
box('ptable', (2.4, 0.8, 0.06), (0, 1.0, 0.75), mat('ptable', (0.92, 0.92, 0.93), rough=0.4), r, bevel=0.01)
box('pskirt', (2.4, 0.04, 0.72), (0, 0.62, 0.38), mat('pskirt', (0.08, 0.08, 0.10), rough=0.7), r, bevel=0)
chair(r, (0, 1.8, 0), 0.0)
for k, dx in enumerate((-0.18, -0.05, 0.08, 0.2)):
    cyl('micstem', 0.008, 0.28, (dx, 0.82 + 0.03 * k, 0.92), M_BLK(), r, rot=(0.5, 0, dx), seg=8)
    sphere('mic', 0.03, (dx, 0.88 + 0.03 * k, 1.05), mat('mic%d' % k, ((0.15, 0.15, 0.17), (0.75, 0.1, 0.1), (0.1, 0.2, 0.6), (0.9, 0.9, 0.9))[k], rough=0.5), r, scale=(1, 1, 1.3), seg=12)
cyl('bottle', 0.035, 0.22, (0.75, 1.05, 0.89), mat('bottle', (0.6, 0.8, 0.95), alpha=0.5, rough=0.1), r, seg=12)
f3d.area('prl1', PR.p(0, -2.5, 3.0), 120, 4.0, target=PR.p(0, 1.5, 1.2))
f3d.area('prl2', PR.p(2.5, -2.5, 2.0), 40, 3.0, target=PR.p(0, 1.5, 1.2), color=(1.0, 0.92, 0.85))

# ---------------------------------------------------------------- living room
f3d.collection('set_liv')
LIV = Set('liv', (900, 0))
room(LIV, wall=(0.48, 0.50, 0.52), floor=(0.40, 0.31, 0.22))
sofa(LIV.root, (0.85, 1.35, 0), 0.0, (0.22, 0.30, 0.40))
box('tvunit', (1.6, 0.45, 0.5), (-0.95, 0.42, 0.25), mat('unit', (0.45, 0.45, 0.46), rough=0.4), LIV.root, bevel=0.01, rot=(0, 0, 0.55))
TVW, BARS = wave_screen(LIV.root, (-0.95, 0.35, 1.07), 1.15, 0.65, 0.55)

# ---------------------------------------------------------------- pub
f3d.collection('set_pub')
PUB = Set('pub', (1100, 0))
r = PUB.root
box('pfloor', (9, 9, 0.06), (0, 0, -0.026), pbr('wood_floor', tile=2.0, fallback=(0.36, 0.23, 0.13)), r, bevel=0)
box('pwall', (9, 0.15, 3.4), (0, 3.0, 1.7), mat('pubwall', (0.30, 0.14, 0.10), rough=0.8), r, bevel=0)
box('pwainscot', (9, 0.05, 1.1), (0, 2.9, 0.55), mat('pubwood', (0.22, 0.12, 0.06), rough=0.4), r, bevel=0)
for sx in (-1, 1):
    box('pwalls', (0.15, 9, 3.4), (sx * 3.6, 0, 1.7), mat('pubwall', (0.30, 0.14, 0.10), rough=0.8), r, bevel=0)
box('pbar', (4.2, 0.6, 1.08), (0.3, 1.9, 0.54), mat('pubwood', (0.22, 0.12, 0.06), rough=0.4), r, bevel=0.02)
box('pbartop', (4.4, 0.75, 0.06), (0.3, 1.85, 1.10), mat('bartop', (0.40, 0.22, 0.10), rough=0.25), r, bevel=0.01)
for k in range(3):
    cyl('pump', 0.025, 0.32, (-0.9 + k * 0.25, 1.95, 1.29), mat('gold', (0.9, 0.7, 0.1), rough=0.25, metal=0.8), r, seg=10)
PUBTV = screen(r, (2.25, 2.55, 2.2), 1.5, 0.84, rz=-PI / 4, name='pubtv')
show_between(PUBTV['check'], 0, 99999)
f3d.area('publ', PUB.p(0, -2.5, 3.0), 60, 4.0, target=PUB.p(0, 1.5, 1.4), color=(1.0, 0.85, 0.65))
f3d.area('publ2', PUB.p(2.5, -3, 2.0), 60, 3.0, target=PUB.p(0, 1.2, 1.2), color=(1.0, 0.9, 0.8))


# =================================================================== ACTORS
CAST = {
    'diaz':  dict(src='letiss', kit='lfc', skin=(0.45, 0.29, 0.20), hair='curly', hair_col=(0.02, 0.015, 0.012), beard='goatee'),
    'jones': dict(src='leeds6', kit='lfc', skin=(0.58, 0.39, 0.28), hair='curly_big', hair_col=(0.22, 0.13, 0.06), beard='stubble', beard_col=(0.14, 0.09, 0.05)),
    'jota':  dict(src='saint4', kit='lfc', skin=(0.68, 0.48, 0.36), hair='curly_short', hair_col=(0.07, 0.045, 0.03), beard='stubble', beard_col=(0.08, 0.05, 0.035)),
    'matip': dict(src='dia_kit', kit='lfc', skin=(0.45, 0.29, 0.21), hair='buzz', hair_col=(0.02, 0.02, 0.02), beard='goatee', h=1.05),
    'salah': dict(src='dia_blyth', kit='lfc', skin=(0.52, 0.34, 0.24), hair='afro', hair_col=(0.035, 0.025, 0.018), beard='full'),
    'klopp': dict(src='redknapp', kit=None, skin=(0.86, 0.63, 0.53), hair='short_grey', hair_col=(0.40, 0.38, 0.35), beard='short_full', beard_col=(0.42, 0.40, 0.37), cap=(0.04, 0.05, 0.10), glasses=(0.03, 0.03, 0.03)),
}


def A(name, actor, S, f0, f1, kit=None, h=1.0):
    look = CAST.get(actor)
    ratio = None
    if look:
        actor, kit, h = look['src'], look['kit'], look.get('h', 1.0)
        ratio = izgled.skin_ratio(actor, look['skin'])
    a = rb.Actor(name, actor, height=h)
    if kit or look:
        mats = dict(kit_image(actor, kit, ratio)) if kit else {}
        if look:
            for m in bpy.data.objects['ACTM_' + actor].data.materials:
                if m and m.name.startswith('MH_'):
                    im = izgled.face_image(actor, ratio, izgled.paints_for(look), 'IH_%s_%s' % (actor, name.rstrip('0123456789_')))
                    mats[m.name] = izgled.swap_image(m, 'IH_', im, 'MHT_%s_%s' % (actor, im.name))
        a.mesh.data = a.mesh.data.copy()
        for i, m in enumerate(a.mesh.data.materials):
            if m and m.name in mats:
                a.mesh.data.materials[i] = mats[m.name]
    a.origin = S.o
    a.show(f0, f1)
    if look:
        izgled.dress(a, actor, f0, f1, look, seed=len(name))
    return a


def target(S, x, y, z, name='tg'):
    return empty(name, S.p(x, y, z))


def sit(a, f0, x, y, heading, clip, f1, off=30, z=-0.03):
    a.at(f0, x, y, heading, z=z)
    a.play(clip, f0 - off, f1 + 10)


def raise_hand(o, S, f0, f1, x, y, heading, props, start, side='R', hz=2.02):
    """Arm straight up above the head (card / flag) from `start`; props are gripped in the palm."""
    fx, fy = math.sin(heading), -math.cos(heading)
    lx, ly = -fy, fx
    sg = -1 if side == 'R' else 1
    p = S.p(x + lx * sg * 0.20 + fx * 0.10, y + ly * sg * 0.20 + fy * 0.10, hz * o.height)
    o.reach(side, start, f1 + 1, p, pole=(lx * sg + fx * 0.2, ly * sg + fy * 0.2, -0.6),
            hand_dir=(0, 0, 1), hand_up=(-lx * sg, -ly * sg, 0), ramp=12, curl=0.45)
    o._ev(min(f1, start + 16))
    M, _ = o.palm_matrix(side)
    for pr in props:
        o.grip(pr, '%s Hand' % side, M)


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


def cam_look(sh, a):
    return a.look(sh.cam, [(sh.f0, 0.6), (sh.f1, 0.6)])


# =================================================================== SHOTS
f3d.collection('shot01')
# ---- 1  HOOK: over Diaz's shoulder - he smashes it into the bottom corner, wheels away to celebrate... then turns, arms out
f0, f1 = SH[1]
sh = Shot(1, f0, f1, 40, STAD.o)
fs1 = f0 + 16
F_REF1 = wf('referees', 1, f0 + 62)
glatko.path(sh, (7.4, 35.4, 1.75), (9.2, 39.4, 1.65), (1.4, 47.5, 0.9), (5.4, 46.4, 1.2), ease=0.15)
b1 = sets.ball(STAD, (4.6, 39.5, 0.11)); show_between(b1, f0, f1)
dribble(b1, STAD, f0 - 10, fs1, (5.2, 37.6), (3.5, 42.7), lead=0.6)
fly(b1, STAD, fs1 + 1, fs1 + 10, (3.6, 43.4, 0.11), (-3.0, 53.2, 0.28), peak=0.08)
with interp('LINEAR'):
    key(b1, 'location', fs1 + 14, STAD.p(-3.1, 54.4, 0.18)); key(b1, 'location', fs1 + 22, STAD.p(-2.95, 54.3, 0.11))
    key(b1, 'location', f1, STAD.p(-2.9, 54.25, 0.11))
d1 = A('diaz1', 'diaz', STAD, f0, f1, 'lfc')
d1.move(f0 - 10, fs1, (5.2, 37.6), (3.5, 42.7), 'run_fast_01')
d1.move(fs1, F_REF1 - 4, (3.5, 42.7), (5.6, 45.7), 'run_slow_01', blend=8)
d1.play('cheer_02', fs1 + 8, F_REF1 + 2, blend=10)
d1.at(F_REF1 + 12, 5.6, 45.7, 0.6)
d1.play('gestic_shrug_01', F_REF1, f1 + 10, blend=10)
gk1 = A('gk1', 'leeds8', STAD, f0, f1, 'gk')
gk1.at(f0, 0.3, 51.4, PI + 0.3); gk1.play('idle_waiting_01', f0 - 20, fs1 + 2)
gk1.move(fs1 - 2, fs1 + 16, (0.3, 51.4), (1.3, 51.8), 'walk_fast_01', blend=5)
gk1.play('idle_angry_01', fs1 + 14, f1 + 10, blend=10)
df1 = A('def1', 'blyth15', STAD, f0, f1, 'thfc')
df1.move(f0 - 10, f1 + 10, (1.0, 38.0), (0.6, 44.0), 'run_neutral_01', offset=5)
glatko.punch(sh, fs1 + 10)
glatko.punch(sh, wf('cancelled', 1))
f3d.collection('shot02')
# ---- 2  the ground: Tottenham v Liverpool
f0, f1 = SH[2]
sh = Shot(2, f0, f1, 44, STAD.o)
glatko.path(sh, (-34.0, -30.0, 24.0), (-27.0, -36.0, 17.0), (0, 0, 0), (2, 4, 0))
sh.tag('TOTTENHAM · 30 SEP 2023', FONT)
for k, (n_, kit, x, y, hd) in enumerate((('bolton8', None, -6, 6, 0.3), ('blyth15', 'thfc', 4, 9, -0.2), ('bolton5', None, 10, -4, 0.5),
                                          ('diaz', 'lfc', -2, -6, PI), ('salah', 'lfc', 7, -12, PI - 0.3), ('burn10', 'lfc', -9, -10, PI + 0.4))):
    a_ = A('p2_%d' % k, n_, STAD, f0, f1, kit)
    a_.move(f0 - 5, f1 + 10, (x, y), (x + 2.5 * math.sin(hd), y - 2.5 * math.cos(hd)), 'run_slow_01', offset=k * 5)
b2 = sets.ball(STAD, (1, 2, 0.11)); show_between(b2, f0, f1)
dribble(b2, STAD, f0, f1, (0.5, 1.5), (2.5, 4.5))
r2 = A('ref2', 'leeds11', STAD, f0, f1, 'ref'); r2.move(f0 - 5, f1 + 10, (3, 0), (4.5, 2), 'run_slow_01')

f3d.collection('shot03')
# ---- 3  Curtis Jones sent off: red card up, he walks
f0, f1 = SH[3]
sh = Shot(3, f0, f1, 40, STAD.o)
glatko.path(sh, (2.8, 0.2, 1.65), (1.9, 1.2, 1.55), (-0.2, 5.4, 1.45), (-1.6, 5.2, 1.4))
glatko.dof(sh, 3.5)
ref3 = A('ref3', 'leeds11', STAD, f0, f1, 'ref')
ref3.at(f0, 0.2, 5.73, -0.88)
ref3.play('idle_neutral_01', f0 - 30, f1 + 10)
rc3 = card((0.85, 0.02, 0.04), 'red3'); show_between(rc3, f0, f1)
raise_hand(ref3, STAD, f0, f1, 0.2, 5.73, -0.88, [rc3], f0 + 4)
jo3 = A('jones3', 'jones', STAD, f0, f1, 'lfc')
jo3.at(f0, -0.8, 5.07, 2.05)
jo3.play('gestic_listen_deny_01', f0 - 4, f0 + 50, loop=False)
jo3.move(f0 + 46, f1 + 10, (-0.8, 5.07), (-3.4, 3.4), 'walk_slow_01', blend=12)
ref3.look(target(STAD, -0.8, 5.07, 1.62, 'tg_jo3'), [(f0, 1.0), (f1, 1.0)])
jo3.look(target(STAD, 0.2, 5.73, 1.66, 'tg_ref3'), [(f0, 1.0), (f0 + 30, 1.0), (f0 + 42, 0.0)])
sp3 = A('sp3', 'bolton5', STAD, f0, f1); sp3.at(f0, 1.9, 7.4, PI + 0.6); sp3.play('idle_touch_face_01', f0 - 40, f1 + 10)

f3d.collection('shot04')
# ---- 4  34th minute: Diaz runs in behind and smashes it in
f0, f1 = SH[4]
sh = Shot(4, f0, f1, 42, STAD.o)
glatko.path(sh, (12.5, 29.0, 2.0), (10.5, 39.0, 1.9), (5.0, 32.0, 1.0), (-0.6, 49.5, 0.8))
d4 = A('diaz4', 'diaz', STAD, f0, f1, 'lfc')
fs4 = f0 + 72
d4.move(f0 - 8, fs4, (6.2, 29.0), (3.4, 42.6), 'run_fast_01')
d4.move(fs4, f1 + 12, (3.4, 42.6), (2.6, 45.4), 'run_slow_01', blend=10)
b4 = sets.ball(STAD, (6, 30, 0.11)); show_between(b4, f0, f1)
dribble(b4, STAD, f0 - 8, fs4, (6.2, 29.0), (3.4, 42.6), lead=0.7)
fly(b4, STAD, fs4 + 1, fs4 + 11, (3.3, 43.4, 0.11), (-3.0, 53.2, 0.28), peak=0.08)
with interp('LINEAR'):
    key(b4, 'location', fs4 + 15, STAD.p(-3.1, 54.4, 0.18)); key(b4, 'location', fs4 + 24, STAD.p(-2.95, 54.3, 0.11)); key(b4, 'location', f1, STAD.p(-2.9, 54.25, 0.11))
df4 = A('def4', 'blyth15', STAD, f0, f1, 'thfc')
df4.move(f0 - 8, f1 + 12, (8.2, 27.2), (4.6, 41.0), 'run_neutral_01', offset=7)
gk4 = A('gk4', 'leeds8', STAD, f0, f1, 'gk')
gk4.at(f0, 0.2, 49.8, 0.25); gk4.play('idle_waiting_01', f0 - 20, fs4)
gk4.move(fs4 - 4, fs4 + 20, (0.2, 49.8), (1.1, 50.9), 'walk_fast_01', blend=6)
gk4.play('idle_angry_01', fs4 + 18, f1 + 10, blend=10)

f3d.collection('shot05')
# ---- 5  the linesman's flag goes up
f0, f1 = SH[5]
sh = Shot(5, f0, f1, 40, STAD.o)
glatko.path(sh, (-29.4, 28.4, 1.75), (-30.1, 29.6, 1.65), (-34.4, 31.0, 1.55), (-34.4, 31.0, 1.75))
glatko.dof(sh, 3.0)
li5 = A('lino5', 'saint8', STAD, f0, f1, 'ref')
li5.at(f0, -34.4, 31.0, PI / 2 - 0.25)
li5.play('idle_neutral_02', f0 - 40, f1 + 10)
fl5 = flag(); show_between(fl5, f0, f1)
raise_hand(li5, STAD, f0, f1, -34.4, 31.0, PI / 2 - 0.25, [fl5], f0 + 2, hz=2.10)
glatko.punch(sh, wf('offside', 5))

f3d.collection('shot06')
# ---- 6  VAR exists for this: the referee's hand goes to his earpiece
f0, f1 = SH[6]
sh = Shot(6, f0, f1, 40, STAD.o)
glatko.path(sh, (4.6, 31.2, 1.75), (3.5, 32.4, 1.65), (1.9, 36.0, 1.55))
glatko.dof(sh, 3.0)
ref6 = A('ref6', 'leeds11', STAD, f0, f1, 'ref')
ref6.at(f0, 1.9, 36.0, 0.45)
ref6.play('cell_phone_listen_01', f0 - 80, f1 + 2, blend=0)
for k, (n_, kit, x, y) in enumerate((('diaz', 'lfc', -1.6, 39.5), ('bolton8', None, 4.8, 40.0))):
    a_ = A('p6_%d' % k, n_, STAD, f0, f1, kit); a_.at(f0, x, y, (0.6, -0.6)[k])
    a_.play(('idle_waiting_01', 'idle_look_around_01')[k], f0 - 30, f1 + 10)

f3d.collection('shot07')
# ---- 7  the VAR room: Darren England checks the replay - Diaz is onside
f0, f1 = SH[7]
sh = Shot(7, f0, f1, 44, VAR.o)
glatko.path(sh, (1.6, -3.6, 1.75), (0.6, -2.6, 1.6), (-0.4, 2.2, 1.7), (-0.6, 2.4, 1.75))
sh.tag('STOCKLEY PARK · VAR HUB', FONT)
en7 = A('eng7', 'leeds4', VAR, f0, f1, 'ref')
sit(en7, f0, STATIONS['eng'], 1.80, 0.0, 'sit_table_idle_neutral_01', f1, 40, z=0.02)
co7 = A('cook7', 'leeds9', VAR, f0, f1, 'ref')
sit(co7, f0, STATIONS['cook'], 1.80, 0.0, 'sit_table_idle_look_around', f1, 80, z=0.02)

f3d.collection('shot08')
# ---- 8  the twist: England thinks the referee already gave the goal
f0, f1 = SH[8]
sh = Shot(8, f0, f1, 38, VAR.o)
glatko.path(sh, (-1.6, -0.6, 1.38), (-1.2, -0.2, 1.35), (-0.85, 1.75, 1.25))
glatko.dof(sh, 2.8)
en8 = A('eng8', 'leeds4', VAR, f0, f1, 'ref')
sit(en8, f0, STATIONS['eng'], 1.80, 0.0, 'sit_table_idle_look_around', f1, 120, z=0.02)
glatko.punch(sh, wf('twist', 8), amount=1.06)

f3d.collection('shot09')
# ---- 9  "check complete"
f0, f1 = SH[9]
sh = Shot(9, f0, f1, 42, VAR.o)
glatko.path(sh, (0.6, -2.2, 1.55), (0.1, -1.6, 1.6), (-0.5, 2.5, 1.75), (-0.3, 3.0, 2.0))
en9 = A('eng9', 'leeds4', VAR, f0, f1, 'ref')
sit(en9, f0, STATIONS['eng'], 1.80, 0.0, 'sit_table_idle_neutral_01', f1, 90, z=0.02)
co9 = A('cook9', 'leeds9', VAR, f0, f1, 'ref')
sit(co9, f0, STATIONS['cook'], 1.80, 0.0, 'sit_table_idle_neutral_01', f1, 20, z=0.02)
glatko.punch(sh, wf('complete', 9))

f3d.collection('shot10')
# ---- 10  on the pitch the offside stands - Diaz, hands to his face
f0, f1 = SH[10]
sh = Shot(10, f0, f1, 40, STAD.o)
glatko.path(sh, (4.8, 40.6, 1.7), (3.9, 41.4, 1.6), (2.4, 45.2, 1.5))
glatko.dof(sh, 3.2)
d10 = A('diaz10', 'diaz', STAD, f0, f1, 'lfc')
d10.at(f0, 2.4, 45.2, 0.35); d10.play('idle_touch_face_01', f0 - 20, f1 + 10)
r10 = A('ref10', 'leeds11', STAD, f0, f1, 'ref'); r10.at(f0, -0.6, 47.2, 0.9); r10.play('idle_neutral_01', f0 - 10, f1 + 10)

f3d.collection('shot11')
# ---- 11  Spurs take the free kick, the game moves on
f0, f1 = SH[11]
sh = Shot(11, f0, f1, 42, STAD.o)
glatko.path(sh, (2.2, 34.6, 1.6), (1.7, 33.4, 1.65), (0.5, 40.8, 1.0), (0.3, 37.6, 1.15))
fk = A('fk11', 'bolton8', STAD, f0, f1)
fkick = f0 + 26
fk.move(f0 - 4, fkick, (0.6, 41.9), (0.3, 40.5), 'walk_fast_01')
fk.move(fkick, f1 + 10, (0.3, 40.5), (0.2, 37.2), 'run_slow_01', blend=8)
b11 = sets.ball(STAD, (0.3, 40.0, 0.11)); show_between(b11, f0, f1)
fly(b11, STAD, fkick, f1 + 2, (0.3, 40.0, 0.11), (2.4, 16.0, 0.5), peak=7.0)
d11 = A('diaz11', 'diaz', STAD, f0, f1, 'lfc'); d11.move(f0 - 10, f1 + 10, (3.4, 43.0), (3.9, 40.2), 'walk_slow_01')

f3d.collection('shot12')
# ---- 12  seconds later Dan Cook realises
f0, f1 = SH[12]
sh = Shot(12, f0, f1, 42, VAR.o)
glatko.path(sh, (2.6, -1.4, 1.55), (2.0, -0.9, 1.6), (0.95, 1.8, 1.3), (0.95, 1.9, 1.6))
glatko.dof(sh, 3.0)
co12 = A('cook12', 'leeds9', VAR, f0, f1, 'ref')
co12.at(f0, STATIONS['cook'], 1.80, 0.0, z=0.02)
co12.play('sit_table_idle_neutral_01', f0 - 40, f0 + 22)
co12.play('sit_stand_up_chair_01', f0 + 14, f1 + 10, blend=10, loop=False)
co12.at(f0 + 14, STATIONS['cook'], 1.80, 0.0, z=0.02); co12.at(f0 + 40, STATIONS['cook'], 1.80, 0.0, z=-0.03)
en12 = A('eng12', 'leeds4', VAR, f0, f1, 'ref')
sit(en12, f0, STATIONS['eng'], 1.80, 0.0, 'sit_table_idle_neutral_01', f1, 60, z=0.02)

f3d.collection('shot13')
# ---- 13  "That's wrong that, Daz."
f0, f1 = SH[13]
sh = Shot(13, f0, f1, 38, VAR.o)
glatko.path(sh, (1.9, 0.25, 1.62), (1.75, 0.4, 1.62), (0.95, 1.75, 1.6))
glatko.dof(sh, 2.8)
co13 = A('cook13', 'leeds9', VAR, f0, f1, 'ref')
co13.at(f0, STATIONS['cook'], 1.75, -0.5)
co13.play('gestic_listen_deny_01', f0 - 10, f1 + 10)
co13.look(target(VAR, STATIONS['eng'], 1.8, 1.2, 'tg13'), [(f0, 0.6), (f1, 0.6)])

f3d.collection('shot14')
# ---- 14  the game has restarted - too late for VAR
f0, f1 = SH[14]
sh = Shot(14, f0, f1, 42, STAD.o)
glatko.path(sh, (3.2, 6.5, 1.8), (2.4, 3.0, 1.7), (1.5, 20.0, 1.0), (1.2, 13.0, 1.0))
b14 = sets.ball(STAD, (2, 18, 0.11)); show_between(b14, f0, f1)
PL14 = (('bolton5', None, 2.4, 20.5, 0.6, 10.5), ('leeds2', 'thfc', -2.5, 22.0, -2.0, 13.0), ('salah', 'lfc', 4.5, 23.0, 2.5, 14.5),
        ('diaz', 'lfc', -0.5, 25.0, -0.2, 16.6), ('leeds11', 'ref', 6.5, 21.5, 4.5, 12.8))
for k, (n_, kit, x0, y0, x1, y1) in enumerate(PL14):
    a_ = A('p14_%d' % k, n_, STAD, f0, f1, kit)
    a_.move(f0 - 6, f1 + 10, (x0, y0), (x1, y1), 'run_neutral_01' if k < 2 else 'run_slow_01', offset=k * 6)
dribble(b14, STAD, f0 - 6, f1 + 10, (2.4, 20.5), (0.6, 10.5))

f3d.collection('shot15')
# ---- 15  England: "Can't do anything."
f0, f1 = SH[15]
sh = Shot(15, f0, f1, 38, VAR.o)
glatko.path(sh, (-0.2, 0.05, 1.55), (-0.45, 0.25, 1.52), (-0.85, 1.8, 1.25), (-0.85, 1.8, 1.30))
glatko.dof(sh, 2.8)
en15 = A('eng15', 'leeds4', VAR, f0, f1, 'ref')
sit(en15, f0, STATIONS['eng'], 1.80, 0.0, 'sit_chair_idle_neutral_01', f1, 30, z=-0.01)
en15.reach('R', f0, f1, lambda fr: VAR.p(STATIONS['eng'] - 0.06, 1.66, 1.22), pole=(-1, -0.2, -1), hand_dir=(0, 0.3, 1), hand_up=(1, 0, 0), ramp=14, curl=0.3)

f3d.collection('shot16')
# ---- 16  Jota: second yellow, then red - nine men
f0, f1 = SH[16]
sh = Shot(16, f0, f1, 40, STAD.o)
glatko.path(sh, (-12.0, -11.5, 1.7), (-12.7, -11.0, 1.6), (-14.4, -5.2, 1.45), (-14.8, -4.6, 1.4))
glatko.dof(sh, 3.5)
ref16 = A('ref16', 'leeds11', STAD, f0, f1, 'ref')
ref16.at(f0, -13.84, -4.58, -1.1); ref16.play('idle_neutral_01', f0 - 30, f1 + 10)
yc = card((0.98, 0.85, 0.05), 'yel16'); rc = card((0.85, 0.02, 0.04), 'red16')
F_RED = wf('yellow', 16) + 12
show_between(yc, f0, F_RED); show_between(rc, F_RED, f1)
raise_hand(ref16, STAD, f0, f1, -13.84, -4.58, -1.1, [yc, rc], f0 + 2)
jo16 = A('jota16', 'jota', STAD, f0, f1, 'lfc')
jo16.at(f0, -14.96, -5.02, 1.85); jo16.play('gestic_listen_deny_01', f0 - 10, F_RED + 6)
jo16.move(F_RED + 4, f1 + 10, (-14.96, -5.02), (-16.6, -3.0), 'walk_slow_01', blend=12)
ref16.look(target(STAD, -14.96, -5.02, 1.62, 'tg_jo16'), [(f0, 1.0), (f1, 1.0)])
jo16.look(target(STAD, -13.84, -4.58, 1.66, 'tg_ref16'), [(f0, 1.0), (F_RED - 10, 1.0), (F_RED + 2, 0.0)])

f3d.collection('shot17')
# ---- 17  nine men hold on... until the 96th minute
f0, f1 = SH[17]
sh = Shot(17, f0, f1, 44, STAD.o)
glatko.path(sh, (6.0, -24.0, 3.0), (4.0, -30.0, 2.6), (0.0, -44.0, 1.4), (0.0, -50.0, 6.0))
for k, (x, y) in enumerate(((-3.5, -30.0), (2.0, -31.5), (5.5, -29.0), (-6.5, -32.0))):
    a_ = A('l17_%d' % k, ('matip', 'salah', 'burn10', 'bpool4')[k], STAD, f0, f1, 'lfc', h=1.05 if k == 0 else 1.0)
    a_.move(f0 - 6, f1 + 10, (x, y), (x * 0.6, y - 11.0), 'run_neutral_01', offset=k * 5)
for k, (x, y) in enumerate(((-1.0, -24.0), (4.0, -25.0))):
    a_ = A('s17_%d' % k, ('bolton5', 'blyth15')[k], STAD, f0, f1, None if k == 0 else 'thfc')
    a_.move(f0 - 6, f1 + 10, (x, y), (x * 0.7, y - 12.0), 'run_neutral_01', offset=3 + k * 4)
b17 = sets.ball(STAD, (0, -26, 0.11)); show_between(b17, f0, f1)
dribble(b17, STAD, f0 - 6, f1 + 10, (-1.0, -24.0), (-0.7, -36.0))
glatko.punch(sh, wf('96th', 17, SH[17][1] - 20), amount=1.06)

f3d.collection('shot18')
# ---- 18  Matip turns it into his own net - 2-1
f0, f1 = SH[18]
sh = Shot(18, f0, f1, 42, STAD.o)
glatko.path(sh, (-9.0, -42.0, 1.9), (-8.0, -43.5, 1.8), (0.4, -50.0, 1.0), (0.2, -50.6, 1.0))
ma = A('matip18', 'matip', STAD, f0, f1, 'lfc', h=1.05)
ma.move(f0 - 6, F_OG - 8, (1.4, -46.0), (0.6, -49.0), 'run_neutral_01')
ma.play('idle_touch_face_01', F_OG - 8, f1 + 10, blend=10)
gk18 = A('gk18', 'bpool7', STAD, f0, f1, 'gk2'); gk18.at(f0, -0.2, -51.6, PI - 0.3); gk18.play('idle_waiting_01', f0 - 20, F_OG)
gk18.play('idle_angry_01', F_OG + 4, f1 + 10, blend=10)
sp18 = A('sp18', 'bolton8', STAD, f0, f1); sp18.move(f0 - 6, f1 + 10, (4.6, -44.0), (3.0, -47.5), 'run_slow_01')
b18 = sets.ball(STAD, (12, -46, 0.11)); show_between(b18, f0, f1)
fly(b18, STAD, F_OG - 28, F_OG - 8, (13.0, -47.0, 0.15), (0.9, -49.5, 0.6), peak=1.4)
fly(b18, STAD, F_OG - 8, F_OG + 2, (0.9, -49.5, 0.6), (-0.4, -52.9, 0.7), peak=0.1)
with interp('LINEAR'):
    key(b18, 'location', F_OG + 10, STAD.p(-0.6, -53.4, 0.15)); key(b18, 'location', f1, STAD.p(-0.6, -53.5, 0.11))
glatko.punch(sh, F_OG)

f3d.collection('shot19')
# ---- 19  that night the referees' body admits a "significant human error"
f0, f1 = SH[19]
sh = Shot(19, f0, f1, 40, PG.o)
glatko.path(sh, (1.8, -4.4, 1.6), (0.6, -3.8, 1.55), (0.0, 1.0, 1.35), (-0.1, 1.2, 1.45))
sh.tag('LONDON · THAT NIGHT', FONT)
pg = A('pg19', 'official', PG, f0, f1)
pg.at(f0, -0.1, 0.25, 0.1); pg.play('documents_note', f0 - 30, f1 + 10)
glatko.punch(sh, wf('error', 19), amount=1.06)

f3d.collection('shot20')
# ---- 20  the audio is released - the whole country hears it
f0, f1 = SH[20]
sh = Shot(20, f0, f1, 46, LIV.o)
glatko.path(sh, (1.6, -4.0, 1.6), (0.9, -3.4, 1.6), (0.3, 1.2, 1.25), (-0.4, 0.8, 1.2))
sh.tag('3 OCT 2023', FONT)
wave_anim(BARS, f0, f1)
fa = A('fan20a', 'kitman', LIV, f0, f1); sit(fa, f0, 0.45, 1.47, 0.45, 'sit_chair_idle_neutral_01', f1, 60)
fb = A('fan20b', 'physio', LIV, f0, f1); sit(fb, f0, 1.15, 1.47, 0.45, 'sit_chair_idle_look_around', f1, 20)
for a_ in (fa, fb):
    a_.look(TVW, [(f0, 0.7), (f1, 0.7)])

f3d.collection('shot21')
# ---- 21  Liverpool: the mistake undermined sporting integrity
f0, f1 = SH[21]
sh = Shot(21, f0, f1, 40, LO.o)
glatko.path(sh, (-1.8, -4.2, 1.6), (-0.7, -3.6, 1.55), (1.6, 2.1, 1.5), (1.9, 2.2, 1.55))
sh.tag('LIVERPOOL · 1 OCT 2023', FONT)
ex = A('ex21', 'souness', LO, f0, f1)
ex.at(f0, 1.7, 2.2, 0.35); ex.play('idle_angry_01', f0 - 30, f1 + 10)

f3d.collection('shot22')
# ---- 22  Klopp: the fair outcome would be a replay
f0, f1 = SH[22]
sh = Shot(22, f0, f1, 38, PR.o)
glatko.path(sh, (1.2, -2.6, 1.35), (0.4, -2.3, 1.32), (0.0, 1.6, 1.25), (0.0, 1.7, 1.3))
sh.tag('PRESS CONFERENCE · OCT 2023', FONT)
kl = A('klopp22', 'klopp', PR, f0, f1)
sit(kl, f0, 0.0, 1.80, 0.0, 'sit_table_idle_look_around', f1, 40, z=0.02)
glatko.punch(sh, wf('replay', 22), amount=1.06)

f3d.collection('shot23')
# ---- 23  it never happened - the result stands
f0, f1 = SH[23]
sh = Shot(23, f0, f1, 42, STAD.o)
glatko.path(sh, (6.0, 22.0, 2.5), (3.0, 30.0, 6.0), (0, 58.6, 14.0), (0, 58.6, 15.0))
d23 = A('diaz23', 'diaz', STAD, f0, f1, 'lfc'); d23.move(f0 - 10, f1 + 10, (2.2, 36.0), (0.6, 39.5), 'walk_slow_01')

f3d.collection('shot24')
# ---- 24  every VAR argument in Britain comes back to it
f0, f1 = SH[24]
sh = Shot(24, f0, f1, 46, PUB.o)
glatko.path(sh, (0.2, -4.6, 1.55), (0.8, -4.0, 1.6), (0.6, 1.0, 1.45), (0.9, 1.0, 1.55))
PF = (('weah', -0.2, 0.9, 0.55, 'gestic_listen_deny_01'), ('dia_casual', 0.6, 1.05, -0.2, 'idle_angry_01'), ('shadow', 1.4, 0.75, -0.8, 'gestic_shrug_02'))
for k, (n_, x, y, hd, clip) in enumerate(PF):
    a_ = A('pub%d' % k, n_, PUB, f0, f1); a_.at(f0, x, y, hd)
    a_.play(clip, f0 - 10 - k * 8, f1 + 10)
    pt = pint(None, PUB.p(x + 0.1, 1.72, 1.13)); show_between(pt, f0, f1)

f3d.collection('shot25')
# ---- 25  a tool built to stop mistakes...
f0, f1 = SH[25]
sh = Shot(25, f0, f1, 42, VAR.o)
glatko.path(sh, (0.0, -3.8, 1.6), (0.0, -2.0, 1.75), (0.0, 2.8, 1.6), (0.0, 3.0, 1.9))

f3d.collection('shot26')
# ---- 26  so be honest... scrap it, or replay it?
f0, f1 = SH[26]
sh = Shot(26, f0, f1, 40, STAD.o)
glatko.path(sh, (3.6, 41.2, 1.6), (0.9, 41.0, 1.62), (1.6, 45.0, 1.5), (1.4, 45.0, 1.55))
glatko.dof(sh, 3.2)
d26 = A('diaz26', 'diaz', STAD, f0, f1, 'lfc')
d26.at(f0, 1.5, 45.0, 0.05); d26.play('idle_neutral_02', f0 - 30, f1 + 10)
d26.look(sh.cam, [(f0, 0.0), (f0 + 20, 0.0), (f0 + 40, 0.75), (f1, 0.75)])
li26 = A('lino26', 'saint8', STAD, f0, f1, 'ref'); li26.at(f0, -3.5, 50.0, 1.2); li26.play('idle_neutral_01', f0 - 20, f1 + 10)

# =================================================================== OUTPUT
SETOF = {1: 'stad', 2: 'stad', 3: 'stad', 4: 'stad', 5: 'stad', 6: 'stad', 7: 'var', 8: 'var', 9: 'var', 10: 'stad',
         11: 'stad', 12: 'var', 13: 'var', 14: 'stad', 15: 'var', 16: 'stad', 17: 'stad', 18: 'stad', 19: 'pg',
         20: 'liv', 21: 'lo', 22: 'press', 23: 'stad', 24: 'pub', 25: 'var', 26: 'stad'}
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
print('DIAZ_BUILT frames', END, 'objects', len(bpy.data.objects))

