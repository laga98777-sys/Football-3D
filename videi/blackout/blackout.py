"""3pm blackout - zasto Britanci ne mogu gledati fudbal subotom u 15h. 24 kadra, 1080x1920."""
import bpy, sys, os, json, math, importlib

BASE = os.environ.get('F3D_BASE') or os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(BASE, 'lib'))
import f3d, sets, rb
importlib.reload(f3d); importlib.reload(sets); importlib.reload(rb)
from f3d import Shot, key, interp, show_between, box, sphere, cyl, empty, text, mat, stripes, pbr
from sets import Set

FONT = os.path.join(BASE, 'lib', 'Anton.ttf')
T = json.load(open(os.path.join(BASE, 'glas', 'blackout_timing.json')))
FPS = 30
PI = math.pi
F = lambda t: int(round(t * FPS)) + 1
SH = {s['i']: (F(s['start']), F(s['end'])) for s in T['sentences']}
END = F(T['duration']) + 2
SH[24] = (SH[24][0], END + 1)

f3d.reset(FPS)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
f3d.collection('world')
f3d.world()
sets.ground()
rb.load(os.path.join(BASE, 'lib'))

WHT, BLK = (0.95, 0.95, 0.95), (0.03, 0.03, 0.03)
TANG, CLARET, SKY = (0.95, 0.38, 0.05), (0.42, 0.06, 0.15), (0.45, 0.68, 0.90)
R90 = (PI / 2, 0, 0)
M_BLK = lambda: mat('black', BLK, rough=0.4)
M_MET = lambda: mat('metal', (0.3, 0.3, 0.32), metal=0.6, rough=0.4)


# =================================================================== PROPS
def tv(parent, loc, rz=0.0, kind='crt', w=0.8):
    """TV set, screen faces local -Y. Returns dict of screen layers (toggle with show_between) and the root."""
    e = empty('tv', loc, parent)
    e.rotation_euler = (0, 0, rz)
    h = w * (0.75 if kind == 'crt' else 0.56)
    if kind == 'crt':
        mwood = mat('tvwood', (0.33, 0.18, 0.08), rough=0.45)
        box('tvbody', (w + 0.36, 0.5, h + 0.16), (0.12, 0.25, 0), mwood, e, bevel=0.03)
        for sx in (-1, 1):
            for sy in (0.06, 0.44):
                cyl('tvleg', 0.02, 0.45, (0.12 + sx * (w / 2 + 0.1), sy, -h / 2 - 0.3), M_BLK(), e, seg=8)
        for k in range(2):
            cyl('tvknob', 0.035, 0.03, (w / 2 + 0.17, -0.01, 0.12 - k * 0.2), mat('knob', (0.8, 0.75, 0.6), metal=0.5), e, rot=R90, seg=12)
        for sx in (-1, 1):
            cyl('aerial', 0.006, 0.55, (0.12 + sx * 0.13, 0.25, h / 2 + 0.32), M_MET(), e, rot=(0, sx * 0.45, 0), seg=6)
    else:
        box('tvbody', (w + 0.04, 0.04, h + 0.04), (0, 0.03, 0), M_BLK(), e, bevel=0.005)
        box('tvstand', (0.06, 0.06, 0.25), (0, 0.05, -h / 2 - 0.12), M_BLK(), e, bevel=0)
        box('tvfoot', (0.5, 0.22, 0.02), (0, 0.05, -h / 2 - 0.25), M_BLK(), e, bevel=0)
    L = {}
    L['off'] = box('scr_off', (w, 0.006, h), (0, -0.004, 0), mat('scr_off', (0.005, 0.005, 0.008), rough=0.15), e, bevel=0)
    on = empty('scr_on', (0, -0.012, 0), e)
    box('scr_grass', (w, 0.004, h), (0, 0, 0), mat('scr_grass', (0.04, 0.36, 0.08), emit=0.5), on, bevel=0)
    ml = mat('scr_line', (1, 1, 1), emit=2.0)
    box('scr_mid', (0.008, 0.005, h), (0, -0.002, 0), ml, on, bevel=0)
    rg = f3d.ring('scr_circ', h * 0.22, 0.008, (0, -0.003, 0), ml, on)
    rg.rotation_euler = R90
    dots = []
    for k, (dx, dz, c) in enumerate(((-0.25, 0.1, (1, 0.1, 0.1)), (-0.1, -0.2, (1, 0.1, 0.1)), (0.2, 0.15, (0.1, 0.2, 1)),
                                     (0.3, -0.1, (0.1, 0.2, 1)), (0.02, 0.02, (1, 1, 1)))):
        d = cyl('scr_dot', w * (0.016 if k == 4 else 0.024), 0.004, (dx * w, -0.004, dz * h), mat('scr_d%d' % k, c, emit=1.2), on, rot=R90, seg=10)
        dots.append(d)
    L['on'], L['dots'] = on, dots
    ban = empty('scr_ban', (0, -0.02, 0), e)
    mr = mat('banred', (0.70, 0.0, 0.02), emit=0.45)
    rb_ = f3d.ring('ban_ring', h * 0.36, h * 0.09, (0, 0, 0), mr, ban)
    rb_.rotation_euler = R90
    box('ban_bar', (h * 0.72, 0.004, h * 0.09), (0, -0.001, 0), mr, ban, bevel=0, rot=(0, PI / 4, 0))
    L['ban'] = ban
    L['root'], L['w'], L['h'] = e, w, h
    return L


def tv_play(L, f0, f1):
    """animate the little players on the screen (smooth drift)"""
    for k, d in enumerate(L['dots']):
        x, y, z = d.location
        for f in range(f0, f1 + 1, 12):
            a = (f - f0) * 0.08 + k * 1.7
            key(d, 'location', f, (x + 0.05 * L['w'] * math.sin(a), y, z + 0.06 * L['h'] * math.cos(a * 0.8)))


def tv_state(L, spans):
    """spans: [(f0, f1, 'on'|'off'|'ban')] - 'off' plane is always there; 'ban' = black + red no-entry sign."""
    for n in ('on', 'ban'):
        o = L[n]
        with interp('CONSTANT'):
            key(o, 'scale', 0, (0.0001,) * 3)
            for a, b, st in spans:
                key(o, 'scale', a, (1, 1, 1) if st == n else (0.0001,) * 3)


def tv_camera(parent, loc, rz=0.0, label='BBC'):
    """Old studio camera on a tripod, lens points along local -Y."""
    e = empty('tvcam', loc, parent)
    e.rotation_euler = (0, 0, rz)
    mg = mat('camgrey', (0.55, 0.57, 0.6), rough=0.4, metal=0.3)
    box('cambody', (0.34, 0.62, 0.40), (0, 0, 1.55), mg, e, bevel=0.02)
    cyl('camlens', 0.09, 0.26, (0, -0.42, 1.55), M_BLK(), e, rot=R90, seg=16)
    cyl('camglass', 0.075, 0.01, (0, -0.555, 1.55), mat('lens', (0.1, 0.2, 0.4), rough=0.05, metal=0.8), e, rot=R90, seg=16)
    box('camfinder', (0.12, 0.2, 0.12), (0, 0.38, 1.70), M_BLK(), e, bevel=0.01)
    ml = mat('lbl_white', (1, 1, 1), emit=1.6)
    for sx in (-1, 1):
        text('camlbl', label, 0.13, (sx * 0.172, 0, 1.55), ml, e, rot=(PI / 2, 0, sx * PI / 2), font=FONT)
    cyl('campost', 0.035, 0.45, (0, 0, 1.15), M_BLK(), e, seg=10)
    for k in range(3):
        a = k * 2 * PI / 3 + PI / 6
        l = cyl('camleg', 0.022, 1.15, (0.24 * math.cos(a), 0.24 * math.sin(a), 0.5), M_BLK(), e, seg=8)
        l.rotation_euler = (0.42 * math.sin(a), -0.42 * math.cos(a), 0)
    return e


def sofa(parent, loc, rz=0.0, col=(0.20, 0.32, 0.42), length=1.9):
    e = empty('sofa', loc, parent)
    e.rotation_euler = (0, 0, rz)
    m = mat('sofa%.2f' % col[0], col, rough=0.9)
    box('sofaseat', (length, 0.58, 0.30), (0, 0.16, 0.30), m, e, bevel=0.05)
    box('sofaback', (length, 0.22, 0.85), (0, 0.52, 0.50), m, e, bevel=0.06)
    for sx in (-1, 1):
        box('sofaarm', (0.2, 0.72, 0.62), (sx * (length / 2 + 0.08), 0.20, 0.36), m, e, bevel=0.06)
    return e


def room(S, wall=(0.62, 0.55, 0.42), floor=(0.40, 0.26, 0.15), wallpaper=None):
    r = S.root
    box('lfloor', (8, 8, 0.06), (0, 0, -0.026), mat('fl%.2f' % floor[0], floor, rough=0.6), r, bevel=0)
    mw = wallpaper or mat('lw%.2f%.2f' % (wall[0], wall[2]), wall, rough=0.9)
    box('lwallb', (8, 0.15, 3.2), (0, 3.0, 1.6), mw, r, bevel=0)
    box('lwalll', (0.15, 8, 3.2), (-3.9, 0, 1.6), mw, r, bevel=0)
    box('lwallr', (0.15, 8, 3.2), (3.9, 0, 1.6), mw, r, bevel=0)
    box('lskirt', (8, 0.03, 0.12), (0, 2.92, 0.08), mat('skirtw', (0.9, 0.9, 0.88)), r, bevel=0)
    box('lwinfr', (1.7, 0.08, 1.3), (2.3, 2.94, 1.8), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
    box('lwin', (1.5, 0.06, 1.1), (2.3, 2.90, 1.8), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
    box('lrug', (2.6, 1.8, 0.02), (0, 0.6, -0.002), mat('rug', (0.55, 0.14, 0.12), rough=1), r, bevel=0)
    f3d.area(S.name + '_l1', S.p(0, -2.0, 3.0), 45, 4.0, target=S.p(0, 1, 1))
    f3d.area(S.name + '_l2', S.p(-2.5, -3.0, 2.0), 20, 3.0, target=S.p(0, 1.2, 1.1))


def wall_clock(parent, loc, R=0.5, hm=(3, 0), rz=0.0):
    """Clock face in the XZ plane facing -Y. Returns (root, hour_hand, minute_hand)."""
    e = empty('clock', loc, parent)
    e.rotation_euler = (0, 0, rz)
    cyl('clk_rim', R * 1.08, 0.08, (0, 0.03, 0), M_BLK(), e, rot=R90, seg=48)
    cyl('clk_face', R, 0.02, (0, -0.02, 0), mat('clkface', (0.80, 0.79, 0.74), rough=0.5, emit=0.05), e, rot=R90, seg=48)
    for k in range(12):
        a = k * PI / 6
        big = k % 3 == 0
        box('clk_tick', (R * (0.05 if big else 0.025), 0.01, R * (0.16 if big else 0.09)),
            (R * 0.86 * math.sin(a), -0.034, R * 0.86 * math.cos(a)), M_BLK(), e, bevel=0, rot=(0, a, 0))
    hh = empty('clk_h', (0, -0.045, 0), e)
    box('clk_hh', (R * 0.075, 0.012, R * 0.55), (0, 0, R * 0.22), M_BLK(), hh, bevel=0)
    mh = empty('clk_m', (0, -0.058, 0), e)
    box('clk_mh', (R * 0.05, 0.012, R * 0.85), (0, 0, R * 0.36), M_BLK(), mh, bevel=0)
    cyl('clk_pin', R * 0.06, 0.03, (0, -0.07, 0), mat('gold', (0.9, 0.7, 0.1), rough=0.25, metal=0.8), e, rot=R90, seg=12)
    hh.rotation_euler = (0, (hm[0] + hm[1] / 60.0) * PI / 6, 0)
    mh.rotation_euler = (0, hm[1] * PI / 30, 0)
    return e, hh, mh


def clock_sweep(hh, mh, f0, f1, t0, t1):
    """hands run from t0 to t1 (hours as float), smooth."""
    for o, mul in ((hh, PI / 6), (mh, 2 * PI)):
        with interp('LINEAR'):
            key(o, 'rotation_euler', f0, (0, t0 * mul, 0))
            key(o, 'rotation_euler', f1, (0, t1 * mul, 0))


def pie(parent, R, a0, a1, m, y=-0.03, r_in=0.0, n=24, name='pie'):
    """Flat sector in the XZ plane (angles clockwise from 12 o'clock)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for k in range(n):
        b0 = a0 + (a1 - a0) * k / n
        b1 = a0 + (a1 - a0) * (k + 1) / n
        vs = [bm.verts.new((r * math.sin(b), 0, r * math.cos(b))) for r, b in ((r_in, b0), (R, b0), (R, b1), (r_in, b1))]
        bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    f3d.COL.objects.link(o)
    o.parent = parent
    o.location = (0, y, 0)
    o.data.materials.append(m)
    return o


def year_counter(parent, loc, years, f0, f1, size=0.5, rz=0.0, col=(1.0, 0.72, 0.1), hold_last=None):
    """Flip-board year display: black board + amber digits that tick through `years` between f0 and f1."""
    e = empty('years', loc, parent)
    e.rotation_euler = (0, 0, rz)
    box('yr_board', (size * 2.5, 0.06, size * 1.5), (0, 0.03, 0), M_BLK(), e, bevel=0.01)
    m = mat('yr_%.2f' % col[1], col, emit=3.0)
    n = len(years)
    for k, y in enumerate(years):
        a = f0 + int((f1 - f0) * k / n)
        b = f0 + int((f1 - f0) * (k + 1) / n) if k < n - 1 else (hold_last or 99999)
        t = text('yr', str(y), size, (0, -0.012, 0), m, e, rot=R90, font=FONT)
        show_between(t, a, b)
    return e


def sign(parent, body, loc, size=0.3, rz=0.0, bg=(0.05, 0.05, 0.06), fg=(1, 1, 1), pad=1.0, emit=0.6):
    e = empty('sign', loc, parent)
    e.rotation_euler = (0, 0, rz)
    w = len(body) * size * 0.50 * pad + size * 0.8
    box('signbg', (w, 0.05, size * 1.7), (0, 0.025, 0), mat('sg%.2f%.2f%.2f' % bg, bg, rough=0.6), e, bevel=0.01)
    text('signtx', body, size, (0, -0.006, 0), mat('sf%.2f%.2f%.2f' % fg, fg, emit=emit), e, rot=R90, font=FONT)
    return e


def turnstile(parent, loc, col=(0.5, 0.1, 0.1), name=None, rz=0.0):
    """Brick turnstile block with an open doorway (hollow), sign above. Doorway along local Y."""
    e = empty('turnstile', loc, parent)
    e.rotation_euler = (0, 0, rz)
    mb = pbr('brick_wall', tile=1.6, fallback=(0.55, 0.25, 0.18))
    for sx in (-1, 1):
        box('ts_side', (0.55, 1.2, 2.6), (sx * 0.78, 0, 1.3), mb, e, bevel=0)
    box('ts_top', (2.1, 1.2, 0.5), (0, 0, 2.35), mb, e, bevel=0)
    box('ts_band', (2.12, 1.22, 0.22), (0, 0, 2.72), mat('tsb%.2f%.2f' % (col[0], col[2]), col, rough=0.6), e, bevel=0)
    box('ts_bar', (0.9, 0.04, 0.04), (0, 0, 0.95), M_MET(), e, bevel=0, rot=(0, 0, 0.5))
    if name:
        sign(e, name, (0, -0.63, 2.36), 0.20, bg=col, fg=(1, 1, 1))
    return e


def paper(parent, loc, rz=0.0, s=1.0):
    return box('paper', (0.21 * s, 0.30 * s, 0.004), loc, mat('paper', (0.97, 0.97, 0.95), rough=0.8), parent, bevel=0, rot=(0, 0, rz))


def pint(parent, loc):
    e = empty('pint', loc, parent)
    cyl('pintglass', 0.04, 0.15, (0, 0, 0.075), mat('beer', (0.85, 0.55, 0.08), rough=0.2, emit=0.2), e, r2=0.046, seg=14)
    cyl('pinthead', 0.046, 0.02, (0, 0, 0.16), mat('foam', (0.98, 0.96, 0.9)), e, seg=14)
    return e


def stadium(S, crowd, wall, density=0.9, seeds=(3, 7, 9)):
    sets.pitch(S)
    for sy in (-1, 1):
        sets.goal(S, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
    sets.stand(S, 'standW', (-41, 0, 0), PI / 2, 104, crowd=crowd, wall=wall, density=density, seed=seeds[0])
    sets.stand(S, 'standE', (41, 0, 0), -PI / 2, 104, crowd=crowd, wall=wall, density=density, seed=seeds[1])
    sets.stand(S, 'standN', (0, 59, 0), 0, 70, crowd=crowd, wall=wall, density=density, seed=seeds[2])
    sets.stand(S, 'standS', (0, -59, 0), PI, 70, crowd=crowd, wall=wall, density=density, seed=seeds[2] + 5)
    for sx in (-1, 1):
        sets.hoardings(S, sx * 37.6, -50, 50)


# =================================================================== SETS
f3d.collection('set_liv60')                       # 1960s living room
LIV = Set('liv60', (0, 0))
room(LIV, wall=(0.42, 0.40, 0.26), floor=(0.30, 0.19, 0.11))
sofa(LIV.root, (0.85, 1.35, 0), 0.0, (0.45, 0.30, 0.16))
TV1 = tv(LIV.root, (-0.95, 0.35, 0.95), 0.55, 'crt', 0.72)
box('lamp', (0.05, 0.05, 1.5), (-3.0, 2.5, 0.75), M_MET(), LIV.root, bevel=0)
cyl('lampshade', 0.25, 0.3, (-3.0, 2.5, 1.6), mat('shade', (0.95, 0.8, 0.5), emit=1.0), LIV.root, r2=0.14, seg=14)

f3d.collection('set_livnow')                      # modern living room
NOW = Set('livnow', (100, 0))
room(NOW, wall=(0.36, 0.42, 0.50), floor=(0.40, 0.31, 0.22))
sofa(NOW.root, (0.85, 1.35, 0), 0.0, (0.22, 0.30, 0.40))
box('tvunit', (1.6, 0.45, 0.5), (-0.95, 0.42, 0.25), mat('unit', (0.45, 0.45, 0.46), rough=0.4), NOW.root, bevel=0.01, rot=(0, 0, 0.55))
TV2 = tv(NOW.root, (-0.95, 0.35, 1.07), 0.55, 'flat', 1.15)
stick = box('firestick', (0.035, 0.012, 0.09), (0.50, 0.012, -0.12), M_BLK(), TV2['root'], bevel=0.003)
NCLK, NH, NM = wall_clock(NOW.root, (0.4, 2.9, 2.25), 0.30, (3, 0))

f3d.collection('set_bloom')                       # Bloomfield Road 1960, full
BLOOM = Set('bloom', (300, 0))
stadium(BLOOM, (TANG, WHT, (0.2, 0.2, 0.24)), (0.75, 0.30, 0.05))
sets.scoreboard(BLOOM, (0, 58.5, 14.5), FONT, 'BLACKPOOL', 'BOLTON', (0, 0))
tv_camera(BLOOM.root, (-3.2, -9.0, 0), PI + 0.35, 'ITV')

f3d.collection('set_bloomq')                      # the same ground, poor crowd
BLQ = Set('bloomq', (500, 0))
stadium(BLQ, (TANG, WHT, (0.2, 0.2, 0.24)), (0.75, 0.30, 0.05), density=0.22, seeds=(4, 8, 10))
sets.scoreboard(BLQ, (0, 58.5, 14.5), FONT, 'BLACKPOOL', 'BOLTON', (0, 1))

f3d.collection('set_turf')                        # Turf Moor
TURF = Set('turf', (700, 0))
stadium(TURF, (CLARET, SKY, (0.9, 0.9, 0.9)), (0.35, 0.05, 0.12))
box('fascia', (40, 0.3, 1.6), TURF.p(0, 58.2, 11.2)[:2] + (11.2,), mat('fascia', CLARET, rough=0.6), None, bevel=0)
text('fasciatx', 'BOB LORD STAND', 1.25, TURF.p(0, 58.0, 11.2), mat('lbl_white', (1, 1, 1), emit=1.6), None, rot=R90, font=FONT)

f3d.collection('set_office')                      # 1960 office / boardroom
OFF = Set('office', (900, 0))
sets.office(OFF, board=False)
case = empty('case', OFF.p(0.0, 0.8, 0.78))
box('casebase', (0.46, 0.32, 0.07), (0, 0, 0.035), mat('caseleather', (0.25, 0.13, 0.06), rough=0.5), case, bevel=0.01)
box('caselid', (0.46, 0.02, 0.32), (0, 0.16, 0.20), mat('caseleather', (0.25, 0.13, 0.06), rough=0.5), case, bevel=0.01, rot=(-0.25, 0, 0))
for i in range(3):
    for j in range(2):
        box('cash', (0.13, 0.065, 0.05), (-0.145 + i * 0.145, -0.07 + j * 0.13, 0.09), mat('cash', (0.55, 0.72, 0.52), rough=0.8), case, bevel=0.004)
        box('cashband', (0.03, 0.068, 0.052), (-0.145 + i * 0.145, -0.07 + j * 0.13, 0.09), mat('paper', (0.97, 0.97, 0.95)), case, bevel=0)
bin_ = cyl('bin', 0.17, 0.36, OFF.p(1.55, -0.4, 0.18), mat('binmetal', (0.45, 0.47, 0.5), metal=0.6, rough=0.4), None, r2=0.21, seg=18)
box('binhole', (0.01, 0.01, 0.01), OFF.p(1.55, -0.4, 0.37), M_BLK(), None, bevel=0)
cyl('bintop', 0.195, 0.01, OFF.p(1.55, -0.4, 0.355), mat('bindark', (0.02, 0.02, 0.02)), None, seg=18)

f3d.collection('set_office2')                     # modern boardroom
OF2 = Set('office2', (1000, 0))
sets.office(OF2, wall=(0.56, 0.60, 0.66), accent=(0.10, 0.16, 0.36), board=False)
MCLK, MH, MM = wall_clock(OF2.root, (-0.2, 3.08, 2.15), 0.42, (2, 45))
pie(MCLK, 0.40, 2.75 * PI / 6, 5.25 * PI / 6, mat('piered', (0.70, 0.0, 0.02), emit=0.25), y=-0.031)
MH.rotation_euler = (0, 2.75 * PI / 6, 0)
paper(OF2.root, (-0.25, 0.82, 0.785), 0.2)

f3d.collection('set_shop')                        # butcher's shop (inside)
SHOP = Set('shop', (1100, 0))
r = SHOP.root
box('shfloor', (8, 8, 0.06), (0, 0, -0.026), mat('shopfloor', (0.30, 0.29, 0.26), rough=0.95), r, bevel=0)
box('shwall', (8, 0.15, 3.2), (0, 2.6, 1.6), mat('shopwall', (0.46, 0.54, 0.48), rough=0.95), r, bevel=0)
for sx in (-1, 1):
    box('shwalls', (0.15, 8, 3.2), (sx * 3.2, 0, 1.6), mat('shopwall', (0.46, 0.54, 0.48), rough=0.95), r, bevel=0)
box('shceil', (8, 8, 0.1), (0, 0, 3.25), mat('ceil', (0.7, 0.7, 0.68), rough=1), r, bevel=0)
box('shcounter', (2.6, 0.7, 0.95), (0, 0.6, 0.475), mat('counter', (0.36, 0.38, 0.36), rough=0.7), r, bevel=0.02)
box('shglass', (2.5, 0.5, 0.28), (0, 0.5, 1.09), mat('glass', (0.8, 0.9, 1.0), alpha=0.25, rough=0.05), r, bevel=0.01)
mm_ = mat('meat', (0.42, 0.05, 0.05), rough=0.5)
mf_ = mat('fat', (0.70, 0.58, 0.52), rough=0.5)
for i in range(6):
    box('steak', (0.22, 0.16, 0.05), (-1.0 + i * 0.4, 0.5, 0.985), mm_, r, bevel=0.02, rot=(0, 0, 0.3 * (i % 3 - 1)))
    box('steakfat', (0.22, 0.03, 0.052), (-1.0 + i * 0.4, 0.57, 0.985), mf_, r, bevel=0.01, rot=(0, 0, 0.3 * (i % 3 - 1)))
box('shrail', (2.8, 0.03, 0.03), (0, 2.3, 2.35), M_MET(), r, bevel=0)
for i in range(5):
    x = -1.1 + i * 0.55
    cyl('hook', 0.008, 0.25, (x, 2.3, 2.22), M_MET(), r, seg=6)
    if i % 2 == 0:
        sphere('ham', 0.17, (x, 2.3, 1.82), mm_, r, scale=(0.8, 0.7, 1.6), seg=14)
        sphere('hamfat', 0.172, (x, 2.3, 1.70), mf_, r, scale=(0.78, 0.68, 0.6), seg=14)
    else:
        for k in range(5):
            sphere('sausage', 0.045, (x + 0.03 * math.sin(k * 2.2), 2.3, 2.02 - k * 0.11), mat('sausage', (0.48, 0.18, 0.12), rough=0.4), r, scale=(1, 1, 1.5), seg=10)
sign(r, 'R. LORD  ·  FAMILY BUTCHER', (0, 2.5, 2.78), 0.22, bg=CLARET, fg=(0.98, 0.92, 0.7), pad=0.9)
box('block', (0.5, 0.4, 0.08), (0.75, 0.62, 1.28), mat('woodblock', (0.55, 0.36, 0.18), rough=0.7), r, bevel=0.01)
f3d.area('shopl', SHOP.p(0, -2, 3.0), 40, 4.0, target=SHOP.p(0, 1, 1.2))
f3d.area('shopl2', SHOP.p(2.5, -2.5, 2.0), 18, 3.0, target=SHOP.p(0, 1.5, 1.4))

f3d.collection('set_street')                      # row of butcher's shops
STR = Set('street', (1200, 0))
r = STR.root
box('pave', (40, 4, 0.12), (0, 0, -0.052), pbr('stone_paving', tile=2.0, fallback=(0.62, 0.62, 0.6)), r, bevel=0)
box('road', (40, 8, 0.05), (0, -6, -0.021), pbr('asphalt', tile=3.0, fallback=(0.18, 0.18, 0.2)), r, bevel=0)
mb = pbr('brick_wall', tile=1.6, fallback=(0.55, 0.25, 0.18))
for i in range(-3, 4):
    x = i * 4.2
    box('shopwallup', (4.2, 0.4, 3.4), (x, 2.2, 4.7), mb, r, bevel=0)
    box('shoproof', (4.3, 1.2, 0.3), (x, 2.4, 6.5), mat('slate', (0.22, 0.22, 0.26)), r, bevel=0)
    for sx in (-1, 1):
        box('shoppier', (0.35, 0.42, 3.0), (x + sx * 1.92, 2.2, 1.5), mb, r, bevel=0)
        box('upwin', (0.9, 0.1, 1.2), (x + sx * 0.9, 1.98, 4.8), mat('winsky', (0.65, 0.85, 1.0), emit=1.0), r, bevel=0)
    box('shopwin', (2.1, 0.06, 1.7), (x - 0.55, 2.05, 1.55), mat('shopglass', (0.35, 0.48, 0.55), emit=0.1, rough=0.1), r, bevel=0)
    box('shopsill', (2.3, 0.3, 0.7), (x - 0.55, 2.15, 0.35), mat('sill', CLARET, rough=0.5), r, bevel=0)
    box('shopdoor', (0.95, 0.08, 2.1), (x + 1.15, 2.1, 1.05), mat('door', (0.30, 0.05, 0.10), rough=0.4), r, bevel=0.01)
    box('awning', (3.8, 1.1, 0.06), (x, 1.55, 2.75), stripes('awn', CLARET, (0.95, 0.95, 0.9), 22.0, 0), r, bevel=0, rot=(0.28, 0, 0))
    sign(r, 'R. LORD', (x, 1.98, 3.28), 0.30, bg=CLARET, fg=(0.98, 0.92, 0.7))
    for k in range(3):
        sphere('winham', 0.14, (x - 1.1 + k * 0.55, 2.2, 1.7), mm_, r, scale=(0.8, 0.7, 1.5), seg=12)
trophy = empty('trophy', STR.p(8.4, 0.2, 0))
box('tr_plinth', (0.5, 0.5, 1.0), (0, 0, 0.5), mat('plinth', CLARET, rough=0.5), trophy, bevel=0.01)
mg = mat('silver', (0.85, 0.86, 0.9), rough=0.2, metal=0.9)
cyl('tr_base', 0.12, 0.08, (0, 0, 1.04), mg, trophy, seg=18)
cyl('tr_stem', 0.03, 0.18, (0, 0, 1.17), mg, trophy, seg=12)
cyl('tr_cup', 0.07, 0.30, (0, 0, 1.41), mg, trophy, r2=0.17, seg=20)
for sx in (-1, 1):
    hd = f3d.ring('tr_handle', 0.08, 0.02, (sx * 0.2, 0, 1.42), mg, trophy, h=0.01)
    hd.rotation_euler = R90
    box('tr_rib', (0.04, 0.01, 0.5), (sx * 0.1, -0.02, 1.25), mat('rib%d' % sx, CLARET if sx < 0 else SKY, rough=0.6), trophy, bevel=0, rot=(0, sx * 0.25, 0))

f3d.collection('set_gate')                        # Turf Moor gates / turnstiles (1964)
GATE = Set('gate', (1300, 0))
r = GATE.root
box('gpave', (40, 14, 0.1), (0, -3, -0.042), pbr('stone_paving', tile=2.0, fallback=(0.62, 0.62, 0.6)), r, bevel=0)
mb = pbr('brick_wall', tile=1.6, fallback=(0.55, 0.25, 0.18))
for sx in (-1, 1):
    box('gwall', (14, 0.5, 4.2), (sx * 8.6, 3, 2.1), mb, r, bevel=0)
    box('gpier', (0.7, 0.7, 4.8), (sx * 1.6, 3, 2.4), mb, r, bevel=0)
box('glintel', (3.9, 0.6, 0.9), (0, 3, 4.35), mat('glintel', CLARET, rough=0.6), r, bevel=0)
text('gname', 'TURF MOOR', 0.55, (0, 2.68, 4.35), mat('lbl_cream', (0.98, 0.92, 0.7), emit=1.0), r, rot=R90, font=FONT)
box('gdark', (2.5, 0.1, 3.9), (0, 3.6, 1.95), mat('tsdark', (0.03, 0.03, 0.04)), r, bevel=0)
box('gstandback', (40, 1, 9), (0, 12, 4.5), mat('standback', (0.30, 0.30, 0.34), rough=0.8), r, bevel=0)
box('gstandroof', (40, 6, 0.3), (0, 10, 9.1), mat('roof', (0.75, 0.76, 0.8), rough=0.5), r, bevel=0)
gates = []
mgate = mat('gateiron', (0.10, 0.22, 0.42), rough=0.5, metal=0.3)
for sx in (-1, 1):
    g = empty('gateleaf', (sx * 1.25, 2.9, 0), r)
    box('gl_frame', (1.25, 0.06, 3.3), (-sx * 0.625, 0, 1.65), mgate, g, bevel=0.01)
    for k in range(5):
        box('gl_bar', (0.05, 0.08, 3.3), (-sx * (0.12 + k * 0.25), -0.02, 1.65), mat('gatebar', (0.07, 0.15, 0.30), metal=0.4), g, bevel=0)
    gates.append((g, sx))
chain = empty('chain', GATE.p(0, 2.80, 1.45))
for k in range(9):
    lk = box('link', (0.12, 0.035, 0.05) if k % 2 else (0.12, 0.05, 0.035), (-0.44 + k * 0.11, 0, -0.025 * math.sin(k * PI / 8)), M_MET(), chain, bevel=0.012)
box('padlock', (0.20, 0.08, 0.20), (0, -0.05, -0.22), mat('gold', (0.9, 0.7, 0.1), rough=0.25, metal=0.8), chain, bevel=0.02)
for sx in (-1, 1):
    cyl('shackle', 0.015, 0.14, (sx * 0.055, -0.05, -0.08), M_MET(), chain, seg=8)

f3d.collection('set_small')                       # lower-league ground with three turnstiles
SML = Set('small', (1500, 0))
r = SML.root
box('spave', (40, 16, 0.1), (0, -3, -0.042), pbr('asphalt', tile=3.0, fallback=(0.3, 0.3, 0.32)), r, bevel=0)
for fx, fw in ((-12.0, 16.9), (12.0, 16.9), (-1.15, 0.2), (1.15, 0.2)):
    box('sfence', (fw, 0.2, 2.6), (fx, 4.0, 1.3), mat('sfence', (0.20, 0.35, 0.22), rough=0.7), r, bevel=0)
box('sgrass', (40, 14, 0.06), (0, 12, -0.022), mat('sgrass', (0.12, 0.46, 0.12), rough=0.9), r, bevel=0)
for i in range(-4, 5):
    box('shouse', (5.6, 5, 6), (i * 6.0, -14, 3), mat('house%d' % (i % 3), ((0.62, 0.32, 0.22), (0.70, 0.38, 0.26), (0.55, 0.28, 0.2))[i % 3], rough=0.9), r, bevel=0)
    box('shroof', (5.9, 5.6, 0.4), (i * 6.0, -14, 6.2), mat('slate', (0.22, 0.22, 0.26)), r, bevel=0)
box('sstandback', (30, 1, 6), (0, 24, 3), mat('standback', (0.30, 0.30, 0.34), rough=0.8), r, bevel=0)
box('sstandroof', (30, 5, 0.25), (0, 22, 6.1), mat('roof', (0.75, 0.76, 0.8), rough=0.5), r, bevel=0)
for k in range(2):
    px = -9 + k * 18
    cyl('flpole', 0.12, 12, (px, 3.2, 6), M_MET(), r, seg=10)
    box('flhead', (1.6, 0.3, 1.0), (px, 3.4, 12.2), mat('flhead', (0.95, 0.95, 0.85), emit=1.5), r, bevel=0)
TS = [(-2.3, (0.05, 0.05, 0.06), 'GRIMSBY'), (0.0, (0.10, 0.25, 0.65), 'TRANMERE'), (2.3, (0.75, 0.08, 0.10), 'ACCRINGTON')]
for x, c, n in TS:
    turnstile(r, (x, 4.0, 0), c, n)
    sign(r, n, (x, 4.63, 2.36), 0.20, rz=PI, bg=c)

f3d.collection('set_clock')                       # stadium clock wall
CLK = Set('clock', (1700, 0))
r = CLK.root
box('cpave', (30, 14, 0.1), (0, -3, -0.042), pbr('stone_paving', tile=2.0, fallback=(0.62, 0.62, 0.6)), r, bevel=0)
box('cwall', (30, 0.6, 9), (0, 3.3, 4.5), pbr('brick_wall', tile=1.6, fallback=(0.55, 0.25, 0.18)), r, bevel=0)
BCLK, BH, BM = wall_clock(r, (0, 2.95, 3.3), 1.25, (2, 45))
box('cplinth', (1.2, 0.8, 0.7), (0, 1.9, 0.35), mat('plinth2', (0.25, 0.25, 0.28), rough=0.6), r, bevel=0.01)
TV3 = tv(r, (-0.06, 1.75, 1.14), 0.0, 'crt', 0.62)
TV4 = tv(r, (0, 1.80, 1.14), 0.0, 'flat', 1.05)
f3d.area('clkl', CLK.p(0, -4, 4.0), 60, 5.0, target=CLK.p(0, 3, 2.5))

f3d.collection('set_pub')                         # pub
PUB = Set('pub', (1900, 0))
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
    sphere('pumptop', 0.045, (-0.9 + k * 0.25, 1.95, 1.47), mat('pumpc%d' % k, ((0.7, 0.1, 0.1), (0.1, 0.3, 0.1), (0.1, 0.1, 0.5))[k]), r, seg=10)
TVP = tv(r, (2.25, 2.55, 2.25), -PI / 4, 'flat', 1.5)
# Soccer-Saturday style panel on the screen: four blokes behind a desk, watching monitors
panel = empty('panel', (0, -0.016, 0), TVP['root'])
box('pn_bg', (1.5, 0.004, 0.84), (0, 0, 0), mat('pn_bg', (0.04, 0.10, 0.38), emit=0.7), panel, bevel=0)
box('pn_desk', (1.4, 0.006, 0.20), (0, -0.004, -0.30), mat('pn_desk', (0.8, 0.05, 0.08), emit=1.5), panel, bevel=0)
for k in range(4):
    x = -0.50 + k * 0.335
    cyl('pn_head', 0.065, 0.004, (x, -0.006, 0.10), mat('pn_skin%d' % (k % 2), ((0.9, 0.68, 0.55), (0.55, 0.36, 0.25))[k % 2], emit=1.2), panel, rot=R90, seg=16)
    box('pn_body', (0.22, 0.004, 0.24), (x, -0.005, -0.10), mat('pn_suit', (0.03, 0.03, 0.06), emit=0.2), panel, bevel=0)
    f3d.ring('pn_phones', 0.07, 0.014, (x, -0.008, 0.11), M_BLK(), panel, h=0.002, seg=20).rotation_euler = R90
    box('pn_mon', (0.14, 0.004, 0.09), (x, -0.009, -0.27), mat('scr_grass', (0.04, 0.36, 0.08), emit=0.5), panel, bevel=0)
f3d.area('publ', PUB.p(0, -2.5, 3.0), 60, 4.0, target=PUB.p(0, 1.5, 1.4), color=(1.0, 0.85, 0.65))
f3d.area('publ2', PUB.p(2.5, -3, 2.0), 60, 3.0, target=PUB.p(0, 1.2, 1.2), color=(1.0, 0.9, 0.8))

f3d.collection('set_bly')                         # non-league ground (pitch side)
BLY = Set('bly', (2100, 0))
sets.small_ground(BLY)


# =================================================================== SHOTS
def A(name, actor, S, f0, f1, **kw):
    a = rb.Actor(name, actor, **kw)
    a.origin = S.o
    a.show(f0, f1)
    return a


def target(S, x, y, z, name='tg'):
    return empty(name, S.p(x, y, z))


def sit(a, f0, x, y, heading, clip, f1, off=30, z=-0.03):
    a.at(f0, x, y, heading, z=z)
    a.play(clip, f0 - off, f1 + 10)


def handshake(a, b, S, f0, f1, cx, cy, start=24):
    def hs(sx):
        def f(fr):
            i = fr - f0
            return S.p(cx + sx * 0.07, cy - sx * 0.014, 1.07 + (0.03 * math.sin((i - start) * 0.5) if start < i < start + 44 else 0.0))
        return f
    a.reach('R', f0, f1, hs(-1), pole=(0, -0.5, -1), hand_dir=(1, 0, -0.1), hand_up=(0, 0, 1), ramp=18, curl=0.45)
    b.reach('R', f0, f1, hs(1), pole=(0, 0.5, -1), hand_dir=(-1, 0, -0.1), hand_up=(0, 0, 1), ramp=18, curl=0.45)


f3d.collection('shot01')
# ---- 1  HOOK: the match on the telly is cut off - black screen + red no-entry sign
f0, f1 = SH[1]
sh = Shot(1, f0, f1, 56, LIV.o)
sh.path((0.3, -4.6, 1.5), (-0.1, -3.6, 1.35), (-0.2, 0.8, 0.98), (-0.3, 0.7, 0.98))
tv_play(TV1, f0, f1)
tv_state(TV1, [(0, f0 + 21, 'on'), (f0 + 22, SH[10][0] - 1, 'ban'), (SH[10][0], 99999, 'on')])
key(TV1['ban'], 'rotation_euler', f0 + 22, (0, 0, 0))
fa = A('fan1', 'kitman', LIV, f0, f1)
sit(fa, f0, 0.45, 1.47, 0.45, 'sit_chair_idle_look_around', f1, 60)
fb = A('fan1b', 'physio', LIV, f0, f1)
sit(fb, f0, 1.15, 1.47, 0.45, 'sit_chair_idle_neutral_01', f1, 20)
for a_ in (fa, fb):
    a_.look(TV1['root'], [(f0, 0.7), (f1, 0.7)])

f3d.collection('shot02')
# ---- 2  3pm Saturday: full ground, kick-off - and the TV camera is covered up
f0, f1 = SH[2]
sh = Shot(2, f0, f1, 44, BLOOM.o)
sh.path((-6.5, -16.0, 3.4), (-5.0, -13.5, 2.6), (0, 2, 1.6), (0.3, 3, 2.2))
sh.tag('SATURDAY · 3 PM', FONT)
cover = box('camcover', (0.44, 0.95, 0.50), BLOOM.p(-3.2, -9.0, 1.56), mat('cover', (0.10, 0.10, 0.12), rough=0.95), None, bevel=0.06, rot=(0, 0, PI + 0.35))
show_between(cover, f0, f1)
k1 = A('ko1', 'bpool9', BLOOM, f0, f1); k1.at(f0, -0.5, 0.2, PI / 2); k1.play('idle_neutral_01', f0 - 20, f1 + 5)
k2 = A('ko2', 'bpool7', BLOOM, f0, f1); k2.move(f0 + 18, f1 + 20, (1.6, -1.2), (6.5, 5.5), 'run_neutral_01')
k2.at(f0, 1.6, -1.2, 0.6); k2.play('idle_neutral_02', f0 - 30, f0 + 22)
k3 = A('ko3', 'bolton8', BLOOM, f0, f1); k3.at(f0, 0.5, 9.3, 0.0); k3.play('idle_waiting_01', f0 - 20, f1 + 5)
k4 = A('ko4', 'bolton5', BLOOM, f0, f1); k4.move(f0 + 30, f1 + 20, (-5, 11), (-2.0, 6.5), 'run_slow_01')
k4.at(f0, -5, 11, 0.0)
b2 = sets.ball(BLOOM, (0, 0, 0.11))
show_between(b2, f0, f1)
key(b2, 'location', f0 + 16, BLOOM.p(0, 0, 0.11)); key(b2, 'location', f0 + 34, BLOOM.p(1.7, -0.9, 0.11))
key(b2, 'location', f0 + 44, BLOOM.p(2.4, 0.2, 0.11)); key(b2, 'location', f1, BLOOM.p(6.5, 6.0, 0.11))

f3d.collection('shot03')
# ---- 3  one butcher from Burnley
f0, f1 = SH[3]
sh = Shot(3, f0, f1, 42, SHOP.o)
sh.path((1.5, -3.6, 1.75), (0.5, -2.5, 1.62), (0.15, 1.4, 1.50))
sh.tag('BURNLEY · LANCASHIRE', FONT)
lord = A('lord3', 'redknapp', SHOP, f0, f1)
lord.at(f0, 0.25, 1.35, 0.12)
lord.play('idle_neutral_01', f0 - 40, f1 + 10)
lord.look(sh.cam, [(f0, 0.5), (f1, 0.5)])
cleaver = empty('cleaver', SHOP.p(0.75, 0.62, 1.33))
box('cl_blade', (0.11, 0.004, 0.20), (0, 0, 0.06), mat('steel', (0.8, 0.82, 0.85), metal=0.9, rough=0.2), cleaver, bevel=0)
box('cl_handle', (0.03, 0.025, 0.12), (0, 0, 0.22), mat('woodblock', (0.55, 0.36, 0.18)), cleaver, bevel=0.005)
cleaver.rotation_euler = (0, 0.25, 0.4)
show_between(cleaver, f0, f1)

f3d.collection('shot04')
# ---- 4  1960: ITV buys live league football - a case full of cash, deal done
f0, f1 = SH[4]
sh = Shot(4, f0, f1, 40, OFF.o)
sh.path((1.6, -5.4, 1.55), (-0.6, -4.6, 1.40), (0, -0.6, 1.10), (-0.1, -0.3, 1.05))
sh.tag('LONDON · 1960', FONT)
itv = A('itv4', 'weah', OFF, f0, f1); itv.at(f0, -0.40, -1.0, PI / 2); itv.play('idle_neutral_01', f0 - 20, f1 + 10)
lg = A('lg4', 'souness', OFF, f0, f1); lg.at(f0, 0.40, -1.0, -PI / 2); lg.play('idle_neutral_02', f0 - 40, f1 + 10)
handshake(itv, lg, OFF, f0, f1, 0, -1.0, start=40)
case4 = empty('case4h', (0, 0, 0)); case.parent = None
show_between(case, 0, SH[7][0])
tvc4 = tv_camera(None, OFF.p(2.1, 1.6, 0), 0.9, 'ITV'); show_between(tvc4, f0, SH[7][1])
contract = paper(None, OFF.p(0.6, 0.8, 0.785), -0.2); show_between(contract, f0, f1)

f3d.collection('shot05')
# ---- 5  game one: Blackpool v Bolton, ITV camera rolling
f0, f1 = SH[5]
sh = Shot(5, f0, f1, 42, BLOOM.o)
sh.path((0.9, -4.6, 1.75), (0.1, -5.0, 1.62), (-3.5, -9.3, 1.40), (-3.6, -9.4, 1.40))
sh.tag('BLOOMFIELD ROAD · 10 SEP 1960', FONT)
p5a = A('p5a', 'bpool4', BLOOM, f0, f1); p5a.move(f0 - 10, f1 + 10, (-10.0, -12.6), (-2.0, -13.4), 'run_neutral_01')
p5b = A('p5b', 'bolton8', BLOOM, f0, f1); p5b.move(f0 - 10, f1 + 10, (-11.5, -11.6), (-3.8, -12.2), 'run_neutral_01', offset=9)
b5 = sets.ball(BLOOM, (0, 0, 0.11)); show_between(b5, f0, f1)
key(b5, 'location', f0 - 10, BLOOM.p(-9.0, -12.9, 0.11)); key(b5, 'location', f1 + 10, BLOOM.p(-0.9, -13.7, 0.11))
op5 = A('op5', 'official', BLOOM, f0, f1); op5.at(f0, -2.80, -9.70, PI + 0.55); op5.play('idle_neutral_01', f0 - 10, f1 + 5)

f3d.collection('shot06')
# ---- 6  dreadful: 0-1, empty terraces, a player with his head in his hands
f0, f1 = SH[6]
sh = Shot(6, f0, f1, 44, BLQ.o)
sh.path((2.5, 24.0, 2.0), (0.8, 27.0, 2.2), (0, 42, 3.4), (0, 50, 6.6))
p6 = A('p6', 'bpool9', BLQ, f0, f1); p6.at(f0, -0.6, 39.5, 0.25); p6.play('idle_touch_face_01', f0 - 50, f1 + 10)
p6b = A('p6b', 'bpool7', BLQ, f0, f1); p6b.move(f0 - 5, f1 + 10, (2.6, 44.5), (1.4, 40.8), 'walk_slow_01')
b6 = sets.ball(BLQ, (0.3, 38.6, 0.11)); show_between(b6, f0, f1)

f3d.collection('shot07')
# ---- 7  ITV bins the deal - and the years tick by until 1983
f0, f1 = SH[7]
sh = Shot(7, f0, f1, 42, OFF.o)
sh.path((2.4, -5.2, 1.5), (1.8, -4.8, 1.7), (1.2, -0.2, 0.85), (0.7, 2.6, 1.75))
ex7 = A('ex7', 'dean', OFF, f0, f1); ex7.at(f0, 0.75, 0.2, 0.5)
ex7.play('gestic_listen_deny_01', f0 - 8, f0 + 75, loop=False); ex7.play('idle_neutral_02', f0 + 62, f1 + 10, blend=14)
ball7 = sphere('paperball', 0.07, OFF.p(0.9, -0.1, 1.2), mat('paper', (0.97, 0.97, 0.95), rough=0.8), None, scale=(1, 0.9, 0.85), seg=8)
show_between(ball7, f0 + 14, f1)
with interp('LINEAR'):
    for k in range(0, 15):
        t = k / 14.0
        key(ball7, 'location', f0 + 14 + k, OFF.p(0.9 + 0.65 * t, -0.1 - 0.3 * t, 1.2 + 1.3 * t - 2.15 * t * t))
    key(ball7, 'location', f0 + 30, OFF.p(1.55, -0.4, 0.30))
year_counter(None, OFF.p(0.5, 3.05, 1.95), list(range(1960, 1984)), f0 + 50, f1 - 22, 0.42)

f3d.collection('shot08')
# ---- 8  Bob Lord is loving it
f0, f1 = SH[8]
sh = Shot(8, f0, f1, 40, TURF.o)
sh.path((15.6, 44.0, 1.7), (14.5, 45.2, 1.62), (14, 49.5, 1.45))
sh.tag('TURF MOOR · BURNLEY', FONT)
lo8 = A('lord8', 'redknapp', TURF, f0, f1); lo8.at(f0, 14, 49.5, 0.1)
lo8.play('gestic_laugh_loud', f0 - 30, f1 + 10)

f3d.collection('shot09')
# ---- 9  the butcher with a chain of shops and the league trophy
f0, f1 = SH[9]
sh = Shot(9, f0, f1, 42, STR.o)
sh.path((-1.0, -8.0, 1.9), (6.4, -6.2, 1.6), (1.2, 0.6, 1.5), (7.4, 0.4, 1.25))
lo9 = A('lord9', 'redknapp', STR, f0, f1)
lo9.move(f0, f1, (1.0, 0.0), (7.0, 0.15), 'walk_neutral_01')

f3d.collection('shot10')
# ---- 10  football on the telly = nobody at the turnstiles
f0, f1 = SH[10]
sh = Shot(10, f0, f1, 44, GATE.o)
sh.path((-2.2, -6.2, 1.5), (0.6, -5.4, 1.7), (-1.0, -1.5, 1.15), (0.3, 1.0, 1.8))
crate = box('crate', (0.9, 0.6, 0.55), GATE.p(-1.3, -1.9, 0.275), mat('woodblock', (0.55, 0.36, 0.18), rough=0.7), None, bevel=0.01, rot=(0, 0, 0.35))
show_between(crate, f0, f1)
TV10 = tv(None, GATE.p(-1.3, -1.9, 0.95), 0.35 + PI * 0 - 0.0, 'crt', 0.62)
show_between(TV10['root'], f0, f1); tv_play(TV10, f0, f1); tv_state(TV10, [(0, 99999, 'on')])
lo10 = A('lord10', 'redknapp', GATE, f0, f1); lo10.at(f0, 0.75, 0.3, 0.45); lo10.play('idle_look_around_01', f0 - 20, f1 + 10)
for g, sx in gates:
    key(g, 'rotation_euler', 0, (0, 0, sx * 1.35))
    key(g, 'rotation_euler', SH[11][1] - 1, (0, 0, sx * 1.35))
    with interp('CONSTANT'):
        key(g, 'rotation_euler', SH[12][0], (0, 0, 0))

f3d.collection('shot11')
# ---- 11  1964: the BBC cameraman is stopped at the gate
f0, f1 = SH[11]
sh = Shot(11, f0, f1, 44, GATE.o)
sh.path((6.6, -2.6, 1.75), (5.6, -1.2, 1.6), (0, -0.3, 1.28), (0, -0.1, 1.3))
sh.tag('TURF MOOR · 1964', FONT)
lo11 = A('lord11', 'redknapp', GATE, f0, f1); lo11.at(f0, 0.35, 0.75, 0.0); lo11.play('idle_neutral_01', f0 - 20, f1 + 10)
lo11.reach('R', f0 + 20, f1, lambda fr: GATE.p(0.12, 0.18, 1.42), pole=(0.6, 0, -1), hand_dir=(0, 0, 1), hand_up=(-1, 0, 0), ramp=16)
bbc = A('bbc11', 'souness', GATE, f0, f1)
bbc.move(f0 - 4, f0 + 44, (-0.9, -3.3), (-0.25, -1.05), 'walk_neutral_01')
bbc.play('idle_neutral_02', f0 + 36, f1 + 10, blend=12)
cam11 = tv_camera(None, GATE.p(-1.3, -1.9, 0), PI - 0.25, 'BBC'); show_between(cam11, f0, SH[12][1])

f3d.collection('shot12')
# ---- 12  for five whole years: gates chained, the camera waits outside
f0, f1 = SH[12]
sh = Shot(12, f0, f1, 40, GATE.o)
sh.path((1.7, -4.2, 1.5), (1.3, -3.2, 1.5), (0.85, 2.6, 1.85))
with interp('CONSTANT'):
    key(chain, 'scale', 0, (0.0001,) * 3); key(chain, 'scale', f0, (1, 1, 1)); key(chain, 'scale', f1, (0.0001,) * 3)
year_counter(None, GATE.p(1.6, 2.62, 2.55), [1964, 1965, 1966, 1967, 1968, 1969], f0 + 2, f1 - 4, 0.36)

f3d.collection('shot13')
# ---- 13  the rule: quarter to three until quarter past five - screens go dark
f0, f1 = SH[13]
sh = Shot(13, f0, f1, 44, CLK.o)
sh.path((1.8, -8.0, 1.6), (0.4, -5.2, 2.0), (0, 2.5, 2.2), (0, 2.5, 2.45))
show_between(TV3['root'], f0, SH[13][1]); show_between(TV4['root'], SH[16][0], 99999)
tv_play(TV3, f0, f1)
ts, te = f0 + 44, f1 - 22
tv_state(TV3, [(0, ts - 1, 'on'), (ts, 99999, 'ban')])
with interp('LINEAR'):
    for o, mul in ((BH, PI / 6), (BM, 2 * PI)):
        key(o, 'rotation_euler', f0, (0, 2.25 * mul, 0))
        key(o, 'rotation_euler', ts, (0, 2.75 * mul, 0))
        key(o, 'rotation_euler', te, (0, 5.25 * mul, 0))
        key(o, 'rotation_euler', f1, (0, 5.25 * mul + (0.02 * mul), 0))
mred = mat('piered', (0.70, 0.0, 0.02), emit=0.25)
NS = 20
for k in range(NS):
    a0 = (2.75 + 2.5 * k / NS) * PI / 6
    a1 = (2.75 + 2.5 * (k + 1) / NS) * PI / 6 + 0.002
    sl = pie(BCLK, 1.18, a0, a1, mred, y=-0.031, n=3, name='slice')
    show_between(sl, ts + int((te - ts) * (k + 1) / NS), 99999)

f3d.collection('shot14')
# ---- 14  can't watch from the sofa -> get yourself down the ground
f0, f1 = SH[14]
sh = Shot(14, f0, f1, 46, LIV.o)
sh.path((-1.6, -3.6, 1.5), (-0.6, -3.2, 1.55), (0.6, 1.2, 1.0), (0.75, 1.0, 1.25))
tv_state(TV1, [(0, SH[1][0] + 21, 'on'), (SH[1][0] + 22, SH[10][0] - 1, 'ban'), (SH[10][0], SH[14][0] - 1, 'on'), (SH[14][0], 99999, 'ban')])
fa14 = A('fan14', 'kitman', LIV, f0, f1)
fa14.at(f0, 0.75, 1.47, 0.25, z=-0.03)
fa14.play('sit_chair_idle_neutral_01', f0 - 40, f0 + 16)
fa14.play('sit_stand_up_chair_01', f0 + 6, f1 + 10, blend=8, loop=False)
scarf = box('scarf14', (0.9, 0.16, 0.03), LIV.p(1.5, 1.25, 0.63), stripes('scarf', CLARET, SKY, 40.0, 0), None, bevel=0.01, rot=(0, 0, 0.2))
show_between(scarf, f0, f1)

f3d.collection('shot15')
# ---- 15  Grimsby, Tranmere, Accrington: your money goes through their turnstiles
f0, f1 = SH[15]
sh = Shot(15, f0, f1, 50, SML.o)
sh.path((-2.8, 12.0, 1.9), (2.8, 11.6, 1.8), (-1.7, 4.6, 1.5), (1.7, 4.6, 1.5))
FANS = ('kitman', 'dia_casual', 'physio')
for k, (x, c, n) in enumerate(TS):
    a_ = A('fan15_%d' % k, FANS[k], SML, f0, f1)
    a_.move(f0 - 10 - k * 6, f1 + 16, (x, 1.5 - k * 0.5), (x + 0.3 * (k - 1), 9.5), 'walk_neutral_01', offset=k * 11)
    q = A('fan15b_%d' % k, ('weah', 'shadow', 'dean')[k], SML, f0, f1)
    q.move(f0 - 10, f1 + 16, (x, -2.6 - k * 0.4), (x, 4.6), 'walk_slow_01', offset=k * 7 + 3)

f3d.collection('shot16')
# ---- 16  sixty years later the rule still stands
f0, f1 = SH[16]
sh = Shot(16, f0, f1, 44, CLK.o)
sh.path((-2.6, -6.4, 1.5), (-1.2, -5.6, 1.9), (0.3, 2.5, 2.2), (0.6, 2.5, 2.3))
tv_state(TV4, [(0, 99999, 'ban')])
year_counter(None, CLK.p(1.95, 2.95, 1.25), [1964, 1970, 1976, 1982, 1988, 1994, 2000, 2006, 2012, 2018, 2022, 2024, 2025, 2026], f0 + 4, f1 - 16, 0.46)

f3d.collection('shot17')
# ---- 17  last country in Europe (replaced by the Remotion + three.js map clip; this is the fallback)
f0, f1 = SH[17]
sh = Shot(17, f0, f1, 44, CLK.o)
sh.path((2.4, -6.0, 2.4), (1.0, -5.0, 2.0), (0, 2.5, 2.2), (0, 2.2, 1.6))

f3d.collection('shot18')
# ---- 18  three o'clock: what do fans actually do?
f0, f1 = SH[18]
sh = Shot(18, f0, f1, 46, NOW.o)
sh.path((1.6, -4.0, 1.6), (0.9, -3.4, 1.6), (0.3, 1.5, 1.45), (0.2, 1.5, 1.55))
sh.tag('SATURDAY · 3 PM · TODAY', FONT)
tv_state(TV2, [(0, SH[19][0] - 1, 'ban'), (SH[19][0], SH[24][0] - 1, 'on'), (SH[24][0], 99999, 'on')])
fa18 = A('fan18', 'dia_casual', NOW, f0, f1); fa18.at(f0, 0.75, 0.55, 0.15)
fa18.play('idle_look_around_01', f0 - 60, f0 + 30); fa18.play('gestic_shrug_02', f0 + 16, f1 + 10, blend=10, loop=False)
show_between(stick, SH[19][0], SH[19][1])

f3d.collection('shot19')
# ---- 19  dodgy firestick, dodgy stream - frozen on 89 minutes
f0, f1 = SH[19]
sh = Shot(19, f0, f1, 44, NOW.o)
sh.path((0.9, -2.6, 1.35), (0.2, -1.9, 1.25), (-0.75, 0.3, 1.05), (-0.85, 0.32, 1.07))
tv_play(TV2, f0, f0 + 62)
ui = empty('ui19', (0, -0.02, 0), TV2['root'])
box('ui_bar', (0.40, 0.003, 0.13), (-0.34, 0, 0.23), M_BLK(), ui, bevel=0)
text('ui_min', "89:00", 0.11, (-0.34, -0.004, 0.23), mat('lbl_white', (1, 1, 1), emit=1.6), ui, rot=R90, font=FONT)
show_between(ui, f0, f1)
spin = empty('spin19', (0, -0.024, 0), TV2['root'])
box('spin_dim', (1.15, 0.002, 0.644), (0, 0.003, 0), mat('dim', (0, 0, 0), alpha=0.55), spin, bevel=0)
sp = empty('spinner', (0, 0, 0), spin)
for k in range(10):
    a = k * PI / 5
    box('spin_dot', (0.022, 0.003, 0.05), (0.085 * math.sin(a), 0, 0.085 * math.cos(a)), mat('spw%d' % k, (1, 1, 1), emit=0.3 + 0.25 * k), sp, bevel=0, rot=(0, a, 0))
show_between(spin, f0 + 62, f1)
with interp('LINEAR'):
    key(sp, 'rotation_euler', f0 + 62, (0, 0, 0)); key(sp, 'rotation_euler', f1, (0, (f1 - f0 - 62) * 0.21, 0))
fa19 = A('fan19', 'dia_casual', NOW, f0, f1); fa19.at(f0, 0.35, 0.95, 0.9)
fa19.play('idle_neutral_02', f0 - 40, f0 + 70); fa19.play('idle_angry_01', f0 + 58, f1 + 10, blend=10)

f3d.collection('shot20')
# ---- 20  the pub: watching blokes on the telly watch the football
f0, f1 = SH[20]
sh = Shot(20, f0, f1, 50, PUB.o)
tv_state(TVP, [(0, 99999, 'none')])
sh.path((0.2, -4.9, 1.5), (0.8, -4.3, 1.6), (0.95, 1.2, 1.72), (1.05, 1.2, 1.8))
PF = (('kitman', -0.25, 0.55), ('physio', 0.45, 0.95), ('shadow', 1.15, 1.30))
for k, (n, x, hd) in enumerate(PF):
    a_ = A('pub%d' % k, n, PUB, f0, f1); a_.at(f0, x, hd, PI / 2 - 0.55)
    a_.play(('idle_neutral_01', 'idle_waiting_01', 'idle_neutral_02')[k], f0 - 30 - k * 20, f1 + 10)
    a_.look(TVP['root'], [(f0, 0.8), (f1, 0.8)])
    pt = pint(None, PUB.p(x + 0.1, 1.72, 1.13)); show_between(pt, f0, f1)
bar20 = A('bar20', 'weah', PUB, f0, f1); bar20.at(f0, -0.4, 2.5, 0.3); bar20.play('idle_look_around_01', f0 - 10, f1 + 10)

f3d.collection('shot21')
# ---- 21  Premier League + EFL: talks about scrapping it
f0, f1 = SH[21]
sh = Shot(21, f0, f1, 40, OF2.o)
sh.path((1.9, -4.6, 1.6), (0.2, -4.2, 1.5), (0.5, 1.0, 1.25), (0.4, 1.4, 1.45))
sh.tag('LONDON · 2026', FONT)
e1 = A('pl21', 'dean', OF2, f0, f1); e1.at(f0, 0.0, 1.76, 0.0, z=0.02)
e1.play('sit_table_idle_look_around', f0 - 40, f1 + 10)
e2 = A('efl21', 'souness', OF2, f0, f1); e2.at(f0, 1.15, 0.75, -0.55)
e2.play('gestic_thoughtful_01', f0 - 10, f1 + 10)
e1.look(target(OF2, 1.15, 0.75, 1.6, 'tg21'), [(f0, 0.0), (f0 + 15, 0.5), (f1, 0.5)])

f3d.collection('shot22')
# ---- 22  fans' groups v broadcasters
f0, f1 = SH[22]
sh = Shot(22, f0, f1, 42, BLY.o)
sh.path((1.4, -1.2, 1.6), (-0.6, -0.2, 1.55), (0, 6.0, 1.30))
fr22 = A('fanrep', 'kitman', BLY, f0, f1); fr22.at(f0, -0.62, 6.0, PI / 2 - 0.5)
fr22.play('gestic_listen_deny_01', f0 - 6, f0 + 60, loop=False); fr22.play('idle_angry_01', f0 + 48, f1 + 10, blend=12)
bc22 = A('broad', 'weah', BLY, f0, f1); bc22.at(f0, 0.62, 6.0, -PI / 2 + 0.5)
bc22.play('idle_neutral_02', f0 - 30, f0 + 62); bc22.play('gestic_shrug_02', f0 + 50, f1 + 10, blend=10, loop=False)
sc22 = box('scarf22', (0.5, 0.05, 0.14), (0, 0, 0), stripes('scarf', CLARET, SKY, 40.0, 0), None, bevel=0.01)
cam22 = tv_camera(None, BLY.p(1.75, 7.2, 0), 0.5, 'TV'); show_between(cam22, f0, f1)
show_between(sc22, 0, 1)

f3d.collection('shot23')
# ---- 23  the Bob Lord Stand
f0, f1 = SH[23]
sh = Shot(23, f0, f1, 44, TURF.o)
sh.path((6.0, 22.0, 2.0), (3.0, 26.0, 5.0), (0, 50, 4.0), (0, 58, 10.6))
for k, n in enumerate(('burn10', 'burn6')):
    a_ = A('b23_%d' % k, n, TURF, f0, f1)
    a_.move(f0 - 6, f1 + 10, (-4.0 + k * 1.6, 38.0 + k * 2.5), (5.0 + k * 1.6, 40.0 + k * 2.5), 'run_slow_01', offset=k * 9)

f3d.collection('shot24')
# ---- 24  scrap it or keep it? the screen flicks between football and black
f0, f1 = SH[24]
sh = Shot(24, f0, f1, 52, NOW.o)
sh.path((0.3, -4.2, 1.45), (0.0, -3.7, 1.45), (-0.25, 0.6, 1.22), (-0.3, 0.6, 1.22))
tv_play(TV2, f0, f1)
sp24 = [(0, SH[19][0] - 1, 'ban'), (SH[19][0], f0 + 13, 'on')]
t = f0 + 14
while t < f1 - 24:
    sp24 += [(t, t + 13, 'ban'), (t + 14, t + 27, 'on')]
    t += 28
sp24.append((t, 99999, 'ban'))
tv_state(TV2, sp24)
fa24 = A('fan24', 'dia_casual', NOW, f0, f1); fa24.at(f0, 0.45, 0.85, 0.35)
fa24.play('idle_neutral_01', f0 - 30, f1 + 10)
fa24.look(sh.cam, [(f0, 0.0), (f0 + 20, 0.0), (f0 + 38, 0.7), (f1, 0.7)])
remote = empty('remote24')
box('remote', (0.045, 0.16, 0.02), (0, 0, 0), M_BLK(), remote, bevel=0.005)
box('remotebtn', (0.012, 0.012, 0.004), (0, 0.055, 0.011), mat('banred', (0.70, 0.0, 0.02), emit=0.45), remote, bevel=0)
fa24.reach('R', f0, f1, lambda fr: NOW.p(0.27, 0.52, 1.12), pole=(0.6, 0.4, -1), hand_dir=(-0.75, -0.55, 0.1), hand_up=(0, 0, 1), ramp=0, curl=0.5)
fa24._ev(f0 + 20)
PM, _sg = fa24.palm_matrix('R')
fa24.grip(remote, 'R Hand', PM)
show_between(remote, f0, f1)

# =================================================================== OUTPUT
SETOF = {1: 'liv60', 2: 'bloom', 3: 'shop', 4: 'office', 5: 'bloom', 6: 'bloomq', 7: 'office', 8: 'turf', 9: 'street', 10: 'gate',
         11: 'gate', 12: 'gate', 13: 'clock', 14: 'liv60', 15: 'small', 16: 'clock', 17: 'clock', 18: 'livnow', 19: 'livnow',
         20: 'pub', 21: 'office2', 22: 'bly', 23: 'turf', 24: 'livnow'}
for _i, _sh in f3d.SHOTS.items():
    _sh.cols.append('set_' + SETOF[_i])
RENDER = os.path.join(BASE, 'render')
AUDIO = os.path.join(BASE, 'glas', 'blackout_mix.wav')
NAME = 'blackout'
EXTERNAL = {17: os.path.join(RENDER, 'blackout_s17_map.mp4')}     # Remotion + three.js clip (used if the file exists)
MULT = 2


def reassemble(preview=False):
    import glob
    tag = 'prev' if preview else 'final60'
    d = os.path.join(RENDER, NAME + '_shots_' + tag)
    clips = {i: (glob.glob(os.path.join(d, 's%02d_*' % i)) or [None])[0] for i in f3d.SHOTS}
    if not preview:
        for i, p in EXTERNAL.items():
            if os.path.exists(p):
                clips[i] = p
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
    skip = [i for i, p in EXTERNAL.items() if os.path.exists(p)] if not preview else []
    todo = only or [i for i in f3d.SHOTS if i not in skip]
    clips = f3d.render_shots(os.path.join(RENDER, NAME + '_shots_' + tag), todo, prog, mult=m, blur=not preview)
    if not only:
        reassemble(preview)
        open(prog, 'a').write('FINAL DONE\n')
    return clips


rb.hide_sources()
f3d.finalize()
f3d.render_setup(os.path.join(BASE, 'render', NAME + '_'), preview=bool(os.environ.get('F3D_PREVIEW')))
f3d.activate(1)
scene.frame_set(1)
if not bpy.app.background:
    try:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'videi', NAME, NAME + '.blend'))
    except Exception as e:
        print('save', e)
print('BLACKOUT_BUILT frames', END, 'objects', len(bpy.data.objects))
