# Kanu video - scene i kadrovi (izvrsava se iz kanu.py, u istom prostoru imena)

# ------------------------------------------------------------------ svjetlo: toplo nisko sunce po sceni + hladnije nebo
SUN.data.energy = 0.0
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.50
WARM = (1.0, 0.74, 0.50)


def sun(name, az, elev=24, energy=4.0, color=WARM, col=None):
    """az: where the light comes FROM in set coordinates (0 = from -Y / camera side, 90 = from +X, 180 = from +Y)"""
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.color = color; d.angle = math.radians(3)
    o = bpy.data.objects.new(name, d)
    if col:
        _keep = f3d.COL
        f3d.collection(col); f3d.COL.objects.link(o); f3d.COL = _keep
    else:
        f3d.COL.objects.link(o)
    a, e = math.radians(az), math.radians(elev)
    o.rotation_euler = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    return o


def fill(name, S, loc, tgt, power=70, size=1.5, color=(1.0, 0.86, 0.70)):
    return f3d.area(name, S.p(*loc), power, size, color=color, target=S.p(*tgt))


# ------------------------------------------------------------------ kadrovi
CUTS = [0.00, 1.80, 2.74, 3.82, 5.10, 6.18, 7.54, 8.50, 9.52, 10.94, 11.74, 12.36, 13.08, 14.44, 15.86, 17.06, 18.02, 18.94,
        19.58, 21.00, 22.02, 23.38, 24.44, 25.30, 26.06, 26.80, 27.64, 28.68, 29.90, 30.84, 31.74, 33.02, 34.22, 34.88,
        35.34, 36.64, 37.14, 37.64, 39.36, 40.50, 42.04, 42.64, 43.76, 44.82, 46.34, 46.88, 48.18, 49.80, 50.32, 51.20,
        52.06, 52.58, 53.46, 54.76, 56.02, 56.92, 57.88, 59.26, 60.90, 62.02]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}


def S(idx, fov, SET, *cols):
    f0, f1 = C[idx]
    f3d.collection('k%03d' % idx)
    sh = Shot(idx, f0, f1, fov, SET.o)
    sh.cols += ['set_' + SET.name] + list(cols)
    return sh


def cam(sh, c0, c1, t0, t1=None, hh=1.0, fstop=None, ease=0.2, dof=True):
    glatko.path(sh, c0, c1, t0, t1 or t0, ease=ease)
    if dof:
        d = (Vector(c0) - Vector(t0)).length
        glatko.dof(sh, fstop or (2.8 if d < 1.2 else (3.5 if d < 2.2 else (5.6 if d < 5 else 9.0))))
    glatko.handheld(sh, hh, sh.idx)
    return sh


def on_phone(actor, kind, f0, f1, phase=75):
    n = f1 - f0
    phase = max(75, min(phase, 226 - n))
    actor.play('cell_phone_listen_01', f0 - phase, f1 + 2, blend=0)
    if kind == 'mobile':
        p = empty(actor.name + '_mob')
        mk = mat('phonesilver', (0.55, 0.56, 0.60), rough=0.3, metal=0.6)
        box('mbody', (0.046, 0.018, 0.10), (0, 0, 0), mk, p, bevel=0.006)
        box('mscreen', (0.036, 0.004, 0.04), (0, -0.010, 0.02), mat('phonescr2', (0.35, 0.6, 0.9), emit=1.2), p, bevel=0)
        h = empty(actor.name + '_mobh'); p.parent = h; p.rotation_euler = (PI / 2, 0, 0)
        p, length = h, 0.10
    else:
        p = sets.handset(None, (0, 0, 0), None)
        length = 0.20
    show_between_e(p, actor.f0, actor.f1)
    actor._ev((f0 + f1) // 2)
    actor.grip(p, 'R Hand', actor.ear_matrix('R', length, out=0.03 if kind != 'mobile' else 0.02))
    return p


def show_between_e(o, f0, f1):
    """show_between for an object that must keep its own transform: hide through a parent-free scale key on a wrapper"""
    show_between(o, f0, f1)


def stadium(S, crowd, wall, tiers=12, density=0.93, seeds=(3, 7, 9), hoard=None):
    sets.pitch(S)
    for sy in (-1, 1):
        sets.goal(S, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
    sets.stand(S, 'standW', (-41, 0, 0), PI / 2, 104, tiers=tiers, crowd=crowd, wall=wall, density=density, seed=seeds[0])
    sets.stand(S, 'standE', (41, 0, 0), -PI / 2, 104, tiers=tiers, crowd=crowd, wall=wall, density=density, seed=seeds[1])
    sets.stand(S, 'standN', (0, 59, 0), 0, 70, tiers=tiers, crowd=crowd, wall=wall, density=density, seed=seeds[2])
    sets.stand(S, 'standS', (0, -59, 0), PI, 70, tiers=tiers, crowd=crowd, wall=wall, density=density, seed=seeds[2] + 5)
    for sx in (-1, 1):
        sets.hoardings(S, sx * 37.6, -50, 50, cols=hoard or ((0.06, 0.08, 0.25), WHT, (0.20, 0.45, 0.85), WHT))


def cheer(a, clip, f0, f1, x, y, hd=0.0, off=40):
    a.at(f0, x, y, hd)
    a.play(clip, f0 - off, f1 + 10)


def mates(pre, S, f0, f1, spots, kit='pom', clip='run_slow_01'):
    out = []
    TM = ('blyth12', 'leeds6', 'saint4', 'bolton5', 'burn10', 'leeds11', 'blyth15', 'saint8')
    for k, (p0, p1) in enumerate(spots):
        a_ = A('%s_%d' % (pre, k), TM[k % len(TM)], S, f0, f1, kit)
        move(a_, f0 - 8, f1 + 12, p0, p1, clip, offset=k * 7)
        out.append(a_)
    return out


# =================================================================== SETS
BLUE_W = (0.05, 0.12, 0.45)

# ---------------------------------------------------------------- office
f3d.collection('set_off')
OFF = Set('off', (200, 0))
sets.office(OFF, wall=(0.58, 0.62, 0.68), accent=BLUE_W)
sets.injury_board(OFF, (-0.2, 3.1, 2.02), 0, n_out=6, shirt=POM)
dphone, dhandset = sets.desk_phone(OFF.root, (-0.62, 0.85, 0.78), 0.2)
sun('sun_off', 150, 30, 2.2)
BKX, BKY = -0.06, 1.14
bk = empty('book', OFF.p(BKX, BKY, 0.782))
box('bkcover', (0.46, 0.32, 0.016), (0, 0, 0.0), mat('bookcover', (0.10, 0.14, 0.30), rough=0.6), bk, bevel=0.004)
for sx in (-1, 1):
    box('bkpage', (0.215, 0.30, 0.014), (sx * 0.112, 0, 0.014), mat('paper', (0.97, 0.97, 0.95), rough=0.8), bk, bevel=0.002)
    for j in range(9):
        box('bkline', (0.16, 0.005, 0.001), (sx * 0.112, 0.115 - j * 0.028, 0.0215), mat('ink', (0.1, 0.1, 0.2)), bk, bevel=0)
box('mug', (0.01, 0.01, 0.01), OFF.p(5, 5, -1), None, None, bevel=0)
cyl('mugc', 0.04, 0.09, OFF.p(0.62, 0.72, 0.825), mat('mugblue', POM, rough=0.4), None, seg=16)

# ---------------------------------------------------------------- street
f3d.collection('set_st')
ST = Set('st', (400, 0))
sets.phone_box(ST, (-4.6, 1.6))
sun('sun_st', -55, 22, 4.0)

# ---------------------------------------------------------------- training ground
f3d.collection('set_trn')
TRN = Set('trn', (650, 0))
sets.pitch(TRN, 80, 70, lines=False)
box('tline', (80, 0.12, 0.004), TRN.p(0, -2.0, 0.024), mat('line', (0.96, 0.96, 0.96), rough=0.8), None, bevel=0)
sets.trees(TRN, [(-22 + i * 4.5, 26 + (i % 2) * 2) for i in range(11)])
box('fence', (80, 0.1, 1.4), TRN.p(0, 24, 0.7), mat('fence', (0.20, 0.35, 0.22), rough=0.7), None, bevel=0)
sets.goal(TRN, (2, 18, 0), 0)
box('pav', (14, 5, 3.2), TRN.p(-16, -9, 1.6), pbr('brick_wall', tile=2.0, fallback=(0.55, 0.27, 0.20)), None, bevel=0)
box('pavroof', (15, 6, 0.3), TRN.p(-16, -9, 3.3), mat('slate', (0.22, 0.22, 0.26)), None, bevel=0)
sets.trees(TRN, [(-9, -12), (9, -13), (16, -10), (24, -12)], seed=8)
sets.cones(TRN, [(-6 + i * 1.5, -0.6) for i in range(4)])
sun('sun_trn', 140, 24, 4.0)

# ---------------------------------------------------------------- stadiums
f3d.collection('set_frat')
FRAT = Set('frat', (0, 0))
stadium(FRAT, ((0.05, 0.15, 0.62), (0.95, 0.95, 0.95), (0.08, 0.20, 0.50)), BLUE_W)
sets.bench(FRAT, (-36.3, -8, 0), PI / 2, 4.2, col=POM)
sets.scoreboard(FRAT, (0, 58.5, 15.0), FONT, home='PORTSMOUTH', away='BLACKBURN', score=(3, 0))
sun('sun_frat', -40, 24, 4.0)

f3d.collection('set_boro')
BORO = Set('boro', (1200, 0))
stadium(BORO, ((0.80, 0.05, 0.08), (0.95, 0.95, 0.95), (0.60, 0.05, 0.08)), (0.6, 0.05, 0.08), seeds=(13, 17, 19),
        hoard=((0.75, 0.05, 0.08), WHT, (0.1, 0.1, 0.12), WHT))
sets.scoreboard(BORO, (0, 58.5, 15.0), FONT, home='MIDDLESBROUGH', away='PORTSMOUTH', score=(0, 4))
sun('sun_boro', 45, 20, 4.0)

f3d.collection('set_wem')
WEM = Set('wem', (2400, 0))
stadium(WEM, ((0.05, 0.15, 0.62), (0.95, 0.95, 0.95), (0.08, 0.20, 0.50), (0.75, 0.06, 0.08)), (0.72, 0.05, 0.07), tiers=26,
        density=0.96, seeds=(23, 27, 29), hoard=((0.05, 0.10, 0.45), WHT, (0.75, 0.05, 0.08), WHT))
SB1 = sets.scoreboard(WEM, (0, 58.5, 21.0), FONT, home='PORTSMOUTH', away='WEST BROM', score=(1, 0))
SB2 = sets.scoreboard(WEM, (0, -58.5, 21.0), FONT, home='PORTSMOUTH', away='CARDIFF', score=(1, 0), rot=PI)
_bm = bmesh.new()
_tube(_bm, [Vector((95 * math.cos(math.radians(t)), 82, 95 * math.sin(math.radians(t)) - 22)) for t in range(14, 167, 4)], 1.5,
      Vector((0, 0, 1)), Vector((0, 1, 0)), closed=False, sides=8)
_me = bpy.data.meshes.new('arch'); _bm.to_mesh(_me); _bm.free()
_ar = bpy.data.objects.new('arch', _me); f3d.COL.objects.link(_ar); _ar.location = WEM.p(0, 0, 0)
_ar.data.materials.append(mat('archwhite', (0.95, 0.95, 0.96), rough=0.35))
sun('sun_wem', -35, 26, 4.2, col='wsunA')          # north-end shots (camera on the -Y side)
sun('sun_wem2', 145, 26, 4.2, col='wsunB')         # touchline and cup shots (camera on the +Y / +X side)

# ---------------------------------------------------------------- airport baggage hall
f3d.collection('set_air')
AIR = Set('air', (1800, 0))
r = AIR.root
box('afloor', (30, 22, 0.06), (0, 0, -0.026), pbr('tiles_white', tile=1.6, fallback=(0.80, 0.80, 0.82)), r, bevel=0)
m_aw = mat('airwall', (0.80, 0.82, 0.84), rough=0.8)
box('awn', (30, 0.2, 5), (0, 8, 2.5), m_aw, r, bevel=0)
box('aww', (0.2, 22, 5), (-13, 0, 2.5), m_aw, r, bevel=0)
box('aceil', (30, 22, 0.2), (0, 0, 5.0), mat('airceil', (0.88, 0.88, 0.88), rough=0.9), r, bevel=0)
box('aband', (30, 0.06, 0.6), (0, 7.88, 3.3), mat('airband', (0.98, 0.78, 0.05), rough=0.5), r, bevel=0)
text('asign', 'BAGGAGE RECLAIM', 0.36, (-3.2, 7.84, 3.3), mat('signblk', (0.02, 0.02, 0.02)), r, rot=R90, font=FONT)
# glass exit on the east side, car outside
box('aglass', (0.06, 9, 3.2), (13, -2, 1.6), mat('airglass', (0.75, 0.88, 0.95), alpha=0.18, rough=0.05), r, bevel=0)
for yy_ in (-6.5, -3.5, -0.5, 2.5):
    box('aglfr', (0.10, 0.10, 3.3), (13, yy_, 1.65), M_MET(), r, bevel=0)
box('aglt', (0.12, 9.2, 0.16), (13, -2, 3.25), M_MET(), r, bevel=0)
box('awe1', (0.2, 6.6, 5), (13, 5.7, 2.5), m_aw, r, bevel=0)
box('awe2', (0.2, 5, 5), (13, -9.0, 2.5), m_aw, r, bevel=0)
box('awe3', (0.2, 9.2, 1.7), (13, -2, 4.15), m_aw, r, bevel=0)
box('aexit', (0.05, 1.2, 0.32), (12.86, -2, 3.55), mat('exitgreen', (0.05, 0.55, 0.20), emit=1.2), r, bevel=0)
box('aroad', (14, 30, 0.05), (20.2, 0, -0.03), pbr('asphalt', tile=3.0, fallback=(0.25, 0.25, 0.27)), r, bevel=0)
car = empty('car', AIR.p(16.4, -2.2, 0))
mc_ = mat('carsilver', (0.55, 0.57, 0.60), rough=0.25, metal=0.7)
box('carb', (1.85, 4.5, 0.62), (0, 0, 0.62), mc_, car, bevel=0.12)
box('carc', (1.65, 2.3, 0.55), (0, -0.2, 1.18), mat('carglass', (0.10, 0.13, 0.16), rough=0.08), car, bevel=0.18)
for sx in (-1, 1):
    for sy in (-1.45, 1.45):
        cyl('carw', 0.34, 0.24, (sx * 0.86, sy, 0.34), M_BLK(), car, rot=(0, PI / 2, 0), seg=20)
        cyl('carh', 0.19, 0.25, (sx * 0.86, sy, 0.34), M_CHR(), car, rot=(0, PI / 2, 0), seg=14)
# carousel: a long oval belt along X at y = 3.2
BY = 3.2
box('belt', (14.0, 1.25, 0.08), (-2, BY, 0.42), mat('beltblk', (0.06, 0.06, 0.07), rough=0.55), r, bevel=0)
box('beltside1', (14.2, 0.10, 0.50), (-2, BY - 0.66, 0.25), M_CHR(), r, bevel=0.02)
box('beltside2', (14.2, 0.10, 0.50), (-2, BY + 0.66, 0.25), M_CHR(), r, bevel=0.02)
box('beltcore', (14.0, 1.2, 0.36), (-2, BY, 0.19), mat('beltcore', (0.25, 0.26, 0.28), rough=0.6), r, bevel=0)
box('belthood', (1.6, 1.6, 2.2), (-9.4, BY, 1.1), M_CHR(), r, bevel=0.03)
BAGC = ((0.70, 0.08, 0.08), (0.08, 0.10, 0.12), (0.10, 0.22, 0.55), (0.12, 0.38, 0.20), (0.45, 0.30, 0.15), (0.05, 0.05, 0.06))
BAGS = []
for k in range(9):
    e_ = empty('bag%d' % k, AIR.p(0, BY, 0.46))
    w_, d_, h_ = (0.72, 0.46, 0.26) if k % 3 else (0.55, 0.38, 0.34)
    box('bagb%d' % k, (w_, d_, h_), (0, 0, h_ / 2), mat('bagc%d' % (k % 6), BAGC[k % 6], rough=0.55), e_, bevel=0.05)
    box('bagh%d' % k, (0.16, 0.03, 0.03), (0, 0, h_ + 0.02), M_BLK(), e_, bevel=0.01)
    e_.rotation_euler = (0, 0, (k * 0.7) % 0.6 - 0.3)
    BAGS.append(e_)
# bench by the belt (Kanu's seat) and a few more seats
def seats(name, x, y, n=3, rot=0.0):
    e = empty(name, AIR.p(x, y, 0)); e.rotation_euler = (0, 0, rot)
    for i in range(n):
        xx_ = (i - (n - 1) / 2) * 0.58
        box(name + 's', (0.52, 0.48, 0.05), (xx_, 0, 0.445), mat('seatgrey', (0.20, 0.22, 0.26), rough=0.45), e, bevel=0.02)
        box(name + 'b', (0.52, 0.05, 0.46), (xx_, 0.26, 0.70), mat('seatgrey', (0.20, 0.22, 0.26), rough=0.45), e, bevel=0.02)
    box(name + 'bar', (n * 0.58 + 0.1, 0.06, 0.06), (0, 0, 0.38), M_CHR(), e, bevel=0.01)
    for sx in (-1, 1):
        box(name + 'leg', (0.06, 0.44, 0.38), (sx * (n * 0.29 - 0.05), 0, 0.19), M_CHR(), e, bevel=0.01)
    return e


SEAT = (1.0, 0.9)                                           # Kanu's seat (centre of a row of three), facing -Y
seats('seatsA', SEAT[0], SEAT[1] + 0.05, 3)
seats('seatsB', -3.2, 0.95, 3)
for k, (x_, y_) in enumerate(((-6, -3.5), (6.5, -5.5), (-9, 0.5))):
    cyl('apil%d' % k, 0.28, 5, AIR.p(x_, y_, 2.5), mat('airpil', (0.86, 0.86, 0.88), rough=0.5), None, seg=18)
for k, x_ in enumerate((-8, -2, 4, 10)):
    f3d.area('airl%d' % k, AIR.p(x_, 0.5, 4.8), 260, 3.0, target=AIR.p(x_, 0.5, 0), color=(1.0, 0.97, 0.92))
    box('airlamp%d' % k, (2.4, 0.5, 0.04), AIR.p(x_, 0.5, 4.88), mat('lampw', (1, 1, 0.96), emit=2.5), None, bevel=0)
sun('sun_air', 100, 18, 2.0)


def wheelchair(name):
    """origin on the floor under the seat centre, facing -Y"""
    e = empty(name)
    mk = mat('wcblack', (0.04, 0.04, 0.05), rough=0.5)
    box(name + 'seat', (0.46, 0.44, 0.05), (0, 0, 0.47), mk, e, bevel=0.015)
    box(name + 'back', (0.46, 0.04, 0.46), (0, 0.24, 0.74), mk, e, bevel=0.015)
    for sx in (-1, 1):
        w = cyl(name + 'wh', 0.30, 0.035, (sx * 0.28, 0.14, 0.30), mk, e, rot=(0, PI / 2, 0), seg=28)
        cyl(name + 'rim', 0.265, 0.038, (sx * 0.28, 0.14, 0.30), mat('wcrim', (0.42, 0.43, 0.46), rough=0.55, metal=0.3), e, rot=(0, PI / 2, 0), seg=28)
        cyl(name + 'hub', 0.05, 0.05, (sx * 0.28, 0.14, 0.30), mk, e, rot=(0, PI / 2, 0), seg=14)
        for j in range(4):
            box(name + 'sp', (0.042, 0.50, 0.012), (sx * 0.28, 0.14, 0.30), mk, e, bevel=0, rot=(j * PI / 4, 0, 0))
        cyl(name + 'fw', 0.075, 0.03, (sx * 0.22, -0.34, 0.075), mk, e, rot=(0, PI / 2, 0), seg=14)
        box(name + 'arm', (0.04, 0.34, 0.03), (sx * 0.25, 0.02, 0.68), mk, e, bevel=0.01)
        box(name + 'armp', (0.03, 0.03, 0.22), (sx * 0.25, -0.13, 0.58), M_CHR(), e, bevel=0)
        box(name + 'fr1', (0.03, 0.03, 0.98), (sx * 0.23, 0.26, 0.52), M_CHR(), e, bevel=0)
        box(name + 'han', (0.03, 0.16, 0.03), (sx * 0.23, 0.33, 0.99), mk, e, bevel=0.01)
        box(name + 'fr2', (0.03, 0.62, 0.03), (sx * 0.23, -0.05, 0.42), M_CHR(), e, bevel=0)
        box(name + 'fr3', (0.03, 0.03, 0.36), (sx * 0.23, -0.34, 0.26), M_CHR(), e, bevel=0)
        box(name + 'foot', (0.14, 0.16, 0.02), (sx * 0.13, -0.42, 0.10), mk, e, bevel=0.005)
    return e


def fa_cup(name):
    """silver cup with lid, two handles and blue ribbons; origin = bottom of the base"""
    e = empty(name)
    ms = mat('cupsilver', (0.80, 0.80, 0.82), metal=1.0, rough=0.30)
    cyl(name + 'b1', 0.105, 0.035, (0, 0, 0.018), ms, e, seg=28)
    cyl(name + 'b2', 0.075, 0.05, (0, 0, 0.06), ms, e, seg=28, r2=0.04)
    cyl(name + 'st', 0.03, 0.06, (0, 0, 0.11), ms, e, seg=20)
    f3d.loft(name + 'bowl', [(0.14, 0.035, 0.035), (0.18, 0.10, 0.10), (0.26, 0.135, 0.135), (0.36, 0.125, 0.125), (0.43, 0.105, 0.105), (0.46, 0.125, 0.125)],
             ms, e, seg=28, subsurf=1)
    f3d.loft(name + 'lid', [(0.46, 0.125, 0.125), (0.50, 0.10, 0.10), (0.55, 0.05, 0.05), (0.58, 0.02, 0.02)], ms, e, seg=28, subsurf=1)
    sphere(name + 'knob', 0.03, (0, 0, 0.61), ms, e, seg=14)
    for sx in (-1, 1):
        bm_ = bmesh.new()
        _tube(bm_, [Vector((sx * (0.12 + 0.075 * math.sin(t)), 0, 0.34 + 0.085 * math.cos(t))) for t in [PI * i / 10 for i in range(11)]],
              0.011, Vector((0, 0, 1)), Vector((0, 1, 0)), closed=False, sides=6)
        me_ = bpy.data.meshes.new(name + 'hd'); bm_.to_mesh(me_); bm_.free(); f3d._smooth(me_)
        o_ = bpy.data.objects.new(name + 'hd', me_); f3d.COL.objects.link(o_); o_.parent = e; o_.data.materials.append(ms)
        for j, col_ in enumerate(()):
            rb_ = box(name + 'rib', (0.030, 0.003, 0.17 - j * 0.03), (sx * (0.207 + j * 0.012), 0.016 + 0.004 * j, 0.335 + j * 0.015), mat('rib%d' % j, col_, rough=0.5), e, bevel=0)
            rb_.rotation_euler = (0, sx * (0.04 + 0.05 * j), 0)
    return e


def cup_grip(actor, side, sx, f0, f1, cpos, t, pole, curl=0.8, back=0.072, dy=-0.022):
    """close `side` hand round the cup handle on the sx side. cpos(fr) = cup origin (world). t = angle on the handle arc from its top.
    The hand sits behind the handle (palm to +Y, the camera side), fingers come round the tube."""
    P = Vector((sx * (0.12 + 0.075 * math.sin(t)), 0, 0.34 + 0.085 * math.cos(t)))
    T = Vector((sx * 0.075 * math.cos(t), 0, -0.085 * math.sin(t))).normalized()
    D = Vector((T.z, 0, -T.x))
    if D.z < 0:
        D = -D
    U = T.copy()
    palm = U.cross(D) if side == 'R' else -(U.cross(D))
    if palm.y < 0:
        U = -U
    off = P - D * back + Vector((0, dy, 0))
    actor.reach(side, f0, f1, lambda fr: tuple(Vector(cpos(fr)) + off), pole=pole, hand_dir=tuple(D), hand_up=tuple(U), curl=curl)


def clipboard(name, S, loc, tilt=0.9, rz=0.0):
    """clipboard held flat-ish: paper up, top edge away (+Y local). Returns (root, cross, tick)"""
    e = empty(name, S.p(*loc)); e.rotation_euler = (tilt, 0, rz)
    box(name + 'bd', (0.24, 0.33, 0.006), (0, 0, 0), mat('clipbrown', (0.30, 0.19, 0.10), rough=0.6), e, bevel=0.003)
    box(name + 'pp', (0.21, 0.295, 0.003), (0, -0.008, 0.005), mat('paper', (0.97, 0.97, 0.95), rough=0.8), e, bevel=0)
    box(name + 'cl', (0.10, 0.03, 0.014), (0, 0.150, 0.010), M_CHR(), e, bevel=0.004)
    box(name + 'hd', (0.15, 0.022, 0.001), (0, 0.105, 0.0075), mat('formblue', (0.10, 0.20, 0.55)), e, bevel=0)
    for j in range(7):
        box(name + 'ln', (0.11, 0.004, 0.001), (-0.035, 0.07 - j * 0.026, 0.0075), mat('ink', (0.1, 0.1, 0.2)), e, bevel=0)
        box(name + 'bx', (0.016, 0.016, 0.001), (0.075, 0.07 - j * 0.026, 0.0075), mat('formbox', (0.75, 0.78, 0.85)), e, bevel=0)
    cr = empty(name + 'cross', (0, -0.02, 0.009), e)
    for a_ in (0.785, -0.785):
        box(name + 'x', (0.24, 0.028, 0.002), (0, 0, 0), mat('stampred', (0.85, 0.03, 0.05), emit=0.4), cr, bevel=0, rot=(0, 0, a_))
    tk = empty(name + 'tick', (0, -0.02, 0.009), e)
    mg = mat('stampgreen', (0.05, 0.62, 0.16), emit=0.4)
    box(name + 't1', (0.085, 0.028, 0.002), (-0.045, -0.035, 0), mg, tk, bevel=0, rot=(0, 0, -0.85))
    box(name + 't2', (0.19, 0.028, 0.002), (0.035, 0.0, 0), mg, tk, bevel=0, rot=(0, 0, 0.95))
    return e, cr, tk


def pop(o, f, f_end):
    """stamp appears at f with a small overshoot"""
    with interp('CONSTANT'):
        key(o, 'scale', max(0, f - 1), (0.0001,) * 3)
    key(o, 'scale', f, (1.5,) * 3)
    key(o, 'scale', f + 4, (1.0,) * 3)
    with interp('CONSTANT'):
        key(o, 'scale', f_end - 1, (1.0,) * 3)
        key(o, 'scale', f_end, (0.0001,) * 3)


# =================================================================== ACT: FRATTON PARK (hook, debut, 2012)
KX, KY = 14.0, 44.0                                        # celebration spot in front of the north stand
f3d.collection('act_frat')
fill('fr_fill', FRAT, (KX - 1.6, KY - 2.4, 1.9), (KX, KY, 1.75), 260, 2.0)
fill('fr_fill2', FRAT, (-33.0, -7.0, 1.8), (-36.2, -8, 1.2), 220, 2.0)
# hook: Kanu celebrates (shots 1 and 3)
a0, a1 = C[1][0], C[3][1]
k1 = A('kn1', 'kanu', FRAT, a0, a1)
cheer(k1, 'cheer_04', a0, a1, KX, KY, 0.0, off=58)
mates('m1', FRAT, a0, a1, [((KX + 9, KY - 7), (KX + 2.6, KY - 1.0)), ((KX - 9, KY - 4), (KX - 2.8, KY + 0.6))])
# 15: on the bench, then stood on the touchline with the fourth official
a0, a1 = C[31]
kb = A('kn15', 'kanu', FRAT, a0, a1)
kb.at(a0, -36.26, -8.0, PI / 2, z=-0.06); kb.play('sit_chair_idle_neutral_01', a0 - 50, a1 + 10)
for k, (yy_, act_, off_) in enumerate(((-9.15, 'blyth12', 60), (-6.85, 'leeds6', 130))):
    s_ = A('sub15_%d' % k, act_, FRAT, C[31][0], C[32][1], 'pom')
    s_.at(C[31][0], -36.28, yy_, PI / 2, z=-0.03); s_.play(('sit_chair_idle_neutral_01', 'sit_chair_idle_look_around')[k], C[31][0] - off_, C[32][1] + 10)
h15 = A('hr15', 'harry', FRAT, C[31][0], C[32][1])
h15.at(C[31][0], -34.9, -10.4, PI / 2 - 0.35); h15.play('idle_neutral_01', C[31][0] - 30, C[32][1] + 10)
a0, a1 = C[32]
kt = A('kn15b', 'kanu', FRAT, a0, a1)
kt.at(a0, -34.2, -5.95, PI / 2); kt.play('idle_neutral_02', a0 - 40, a1 + 10)


def official(n, S, f0, f1, x, y, num, col, heading=PI / 2):
    o = A(n, 'official', S, f0, f1)
    o.at(f0, x, y, heading)
    o.play('idle_neutral_01', f0 - 25, f1 + 10)
    fx, fy = math.sin(heading), -math.cos(heading)
    lx, ly = -fy, fx
    bz = 2.03 * o.height
    bw = S.p(x + fx * 0.24, y + fy * 0.24, bz)
    b = sets.sub_board(None, bw, num, col, FONT, rot=heading, handle=False)
    hb_ = empty(n + '_bh', bw); b.parent = hb_; b.location = (0, 0, 0)
    show_between(hb_, f0, f1)
    for side, sg in (('L', 1), ('R', -1)):
        p = (bw[0] + lx * sg * 0.315, bw[1] + ly * sg * 0.315, bz - 0.12)
        o.reach(side, f0 - 1, f1 + 1, p, pole=(lx * sg + fx * 0.3, ly * sg + fy * 0.3, -0.6),
                hand_dir=(-sg * 0.15 * lx, -sg * 0.15 * ly, 1), hand_up=(-fx, -fy, 0))
    return o


official('off15', FRAT, a0, a1, -34.2, -4.95, 27, (0.1, 0.9, 0.2))
# 16: two goals - celebration
a0, a1 = C[33]
k16 = A('kn16', 'kanu', FRAT, a0, a1)
cheer(k16, 'cheer_02', a0, a1, KX, KY, 0.0, off=44)
mates('m16', FRAT, a0, a1, [((KX + 7, KY - 6), (KX + 2.2, KY - 0.6)), ((KX - 8, KY - 3), (KX - 2.4, KY + 0.4)), ((KX + 3, KY + 8), (KX + 1.2, KY + 2.6))])
# 26: still playing in 2012
a0, a1 = C[55][0], C[56][1]
k26 = A('kn26', 'kanu', FRAT, a0, a1)
P26a, P26b = (-6.0, 8.0), (-1.2, -1.5)
move(k26, a0 - 6, a1 + 10, P26a, P26b, 'run_slow_01')
b26 = sets.ball(FRAT, (0, 0, 0.11)); show_between(b26, a0, a1)
_d = math.hypot(P26b[0] - P26a[0], P26b[1] - P26a[1]); _ux, _uy = (P26b[0] - P26a[0]) / _d, (P26b[1] - P26a[1]) / _d
with interp('LINEAR'):
    for fr in range(a0 - 6, a1 + 11, 4):
        t_ = (fr - (a0 - 6)) / float(a1 + 16 - a0)
        ld = 0.75 + 0.30 * abs(math.sin(t_ * PI * 5))
        key(b26, 'location', fr, FRAT.p(P26a[0] + (P26b[0] - P26a[0]) * t_ + _ux * ld, P26a[1] + (P26b[1] - P26a[1]) * t_ + _uy * ld, 0.11))
        key(b26, 'rotation_euler', fr, (-(fr - a0) * 0.45, 0, 0))

# 1  HOOK: Kanu in a Pompey shirt, arms up in front of the crowd
sh = S(1, 40, FRAT, 'act_frat')
cam(sh, (KX + 1.5, KY - 5.2, 0.95), (KX + 0.9, KY - 3.9, 1.15), (KX, KY, 1.45), (KX, KY, 1.6), hh=1.2, fstop=4.0)
# 3  "...forty-eight years old"
sh = S(3, 30, FRAT, 'act_frat')
cam(sh, (KX - 0.75, KY - 1.75, 1.72), (KX - 0.55, KY - 1.45, 1.76), (KX, KY, 1.86), hh=0.8, fstop=2.8)
glatko.punch(sh, F(2.80), amount=1.07)
# 31  Blackburn at home: on the bench
sh = S(31, 40, FRAT, 'act_frat')
cam(sh, (-31.6, -10.4, 1.25), (-32.6, -9.6, 1.15), (-36.2, -8.0, 1.05), hh=1.0, fstop=5.0)
# 32  off the bench at half-time
sh = S(32, 40, FRAT, 'act_frat')
cam(sh, (-28.2, -6.3, 1.35), (-28.8, -5.9, 1.45), (-34.2, -5.45, 1.50), (-34.2, -5.45, 1.58), hh=1.0, fstop=6.5)
# 33  two goals
sh = S(33, 36, FRAT, 'act_frat')
cam(sh, (KX - 1.3, KY - 4.4, 1.0), (KX - 0.9, KY - 3.6, 1.1), (KX, KY, 1.5), (KX, KY, 1.6), hh=1.3, fstop=4.0)
# 34  three-nil
sh = S(34, 34, FRAT)
cam(sh, (0.6, 25.0, 9.0), (0.3, 27.5, 9.6), (0, 58.5, 15.0), hh=0.8, dof=False)
# 55 / 56  ...until 2012
sh = S(55, 40, FRAT, 'act_frat')
cam(sh, (-1.6, -6.5, 1.2), (-0.9, -6.9, 1.25), (-4.6, 5.2, 1.3), (-2.4, 0.8, 1.35), hh=1.2, fstop=5.6)
sh = S(56, 32, FRAT, 'act_frat')
cam(sh, (-0.2, -5.6, 1.6), (0.3, -6.0, 1.62), (-2.6, 1.2, 1.80), (-1.6, -0.7, 1.82), hh=1.0, fstop=4.0)
glatko.punch(sh, F(56.98), amount=1.06)

# =================================================================== ACT: OFFICE 1 (hook inserts, the book, "he's 48")
f3d.collection('act_off1')
a0, a1 = 1, C[13][1]
fill('of_fill', OFF, (-1.4, -0.6, 1.9), (0, 1.6, 1.2), 60, 1.5)
fill('of_fill2', OFF, (2.2, -0.9, 1.9), (1.3, 1.1, 1.6), 55, 1.5)
HD = (0.0, 1.76)                                           # Harry on his chair
AD = (1.30, 1.25)                                          # Adams stood by the desk
h1 = A('hr1', 'harry', OFF, a0, a1)
h1.at(a0, HD[0], HD[1], 0.0, z=0.02); h1.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
t1 = A('ad1', 'adams', OFF, a0, a1)
t1.at(a0, AD[0], AD[1], -1.15)
f_no = C[13][0]
t1.play('idle_neutral_01', a0 - 20, f_no + 4)
t1.play('gestic_listen_deny_01', f_no - 4, a1 + 10, blend=8)
f_bk, f_up = C[9][0], C[12][0]
# Harry's finger runs down the list, pages turn; then he looks up at Adams
h1.reach('R', f_bk - 16, f_up + 8, lambda fr: OFF.p(BKX - 0.11 + 0.02 * math.sin(fr * 0.5), BKY + 0.13 - 0.10 * (((fr - f_bk) % 24) / 24.0), 0.845),
         pole=(-1, 0.5, -0.4), hand_dir=(0.15, -1, -0.35), hand_up=(1, 0, 0), ramp=12, curl=0.2)
tgb = target(OFF, BKX, BKY, 0.78, 'tg_book'); tga = target(OFF, AD[0], AD[1], 1.42, 'tg_adams'); tgc = target(OFF, -0.6, -3.0, 1.3, 'tg_camh')
h1.look(tgc, [(a0, 0.5), (C[5][0], 0.5), (C[6][0], 0.0)])
h1.look(tgb, [(a0, 0.0), (C[6][0], 0.0), (C[6][0] + 1, 0.25), (f_bk - 20, 0.25), (f_bk - 6, 0.6), (f_up - 3, 0.6), (f_up + 5, 0.0)])
h1.look(tga, [(a0, 0.0), (f_up - 3, 0.0), (f_up + 6, 0.75), (a1, 0.75)])
tgh = target(OFF, HD[0], HD[1], 0.95, 'tg_harry')
t1.look(tgh, [(a0, 0.0), (C[5][0], 0.0), (C[6][0], 0.55), (a1, 0.55)])
pg = box('bkturn', (0.215, 0.30, 0.002), (0, 0, 0), mat('paper2', (0.99, 0.99, 0.97), rough=0.8), None, bevel=0)
pgh = empty('bkturn_h', OFF.p(BKX, BKY, 0.805)); pg.parent = pgh; pg.location = (0.108, 0, 0)
show_between(pgh, a0, a1)
for k in range(5):
    ft = f_bk + 8 + k * 24
    key(pg, 'location', ft, (0.108, 0, 0)); key(pgh, 'rotation_euler', ft, (0, 0, 0)); key(pgh, 'rotation_euler', ft + 9, (0, -PI, 0))
    with interp('CONSTANT'):
        key(pgh, 'rotation_euler', ft + 10, (0, 0, 0))

# 2  the coach who said it: Tony Adams
sh = S(2, 30, OFF, 'act_off1')
cam(sh, (0.0, 0.42, 1.66), (0.10, 0.50, 1.68), (AD[0], AD[1], 1.70), hh=0.8, fstop=2.8)
# 4  the manager with a secret plan
sh = S(4, 30, OFF, 'act_off1')
cam(sh, (-0.62, -0.20, 1.36), (-0.50, 0.02, 1.34), (HD[0], HD[1], 1.27), hh=0.8, fstop=2.8)
# 6  August 2006, the office
sh = S(6, 46, OFF, 'act_off1')
cam(sh, (-1.1, -3.6, 1.75), (-0.7, -2.9, 1.65), (0.62, 1.5, 1.25), hh=1.1, fstop=6.5)
# 7  not one fit striker: the injury board
sh = S(7, 34, OFF, 'act_off1')
cam(sh, (-1.1, 0.2, 1.85), (-0.7, 0.5, 1.95), (-0.2, 3.1, 2.02), hh=0.9, fstop=4.0)
# 8  Harry
sh = S(8, 32, OFF, 'act_off1')
cam(sh, (0.75, -0.15, 1.42), (0.62, 0.05, 1.38), (HD[0], HD[1], 1.26), hh=0.8, fstop=2.8)
# 9  flicking through the book
sh = S(9, 34, OFF, 'act_off1')
cam(sh, (-0.62, 0.38, 1.32), (-0.50, 0.46, 1.24), (BKX - 0.02, BKY, 0.82), hh=0.7, fstop=3.5)
# 10  with his assistant
sh = S(10, 46, OFF, 'act_off1')
cam(sh, (-0.9, -2.3, 1.55), (-0.5, -1.9, 1.5), (0.65, 1.45, 1.30), hh=1.1, fstop=5.6)
# 11  Tony Adams
sh = S(11, 32, OFF, 'act_off1')
cam(sh, (-0.25, 0.62, 1.50), (-0.12, 0.70, 1.56), (AD[0], AD[1], 1.68), hh=0.8, fstop=2.8)
# 12  "What about Kanu?"
sh = S(12, 30, OFF, 'act_off1')
cam(sh, (1.05, -0.05, 1.38), (0.95, 0.10, 1.36), (HD[0], HD[1], 1.27), hh=0.8, fstop=2.8)
# 13  "Harry... he's forty-eight."
sh = S(13, 28, OFF, 'act_off1')
cam(sh, (0.30, 1.02, 1.64), (0.40, 1.05, 1.67), (AD[0], AD[1], 1.71), hh=0.7, fstop=2.8)
glatko.punch(sh, F(13.62), amount=1.07)

# =================================================================== ACT: STREET (Kanu, released by West Brom; the call)
f3d.collection('act_st')
fill('st_fill', ST, (0.5, -2.6, 1.9), (1.0, 0.4, 1.7), 200, 2.0)
a0, a1 = C[14][0], C[15][1]
k7 = A('kn7', 'kanu_cas', ST, a0, a1)
W0, W1 = (3.6, 0.3), (-0.6, 0.0)
move(k7, a0 - 6, a1 + 10, W0, W1, 'walk_neutral_01')
k7.look(target(ST, -6, -0.2, 1.5, 'tg_k7'), [(a0, 0.3), (a1, 0.3)])
a0, a1 = C[18]
k9 = A('kn9', 'kanu_cas', ST, a0, a1)
k9.at(a0, 0.4, 0.2, 0.35)
on_phone(k9, 'mobile', a0, a1, 110)


def w7(fr):
    t_ = (fr - (C[14][0] - 6)) / float(C[15][1] + 16 - C[14][0])
    return (W0[0] + (W1[0] - W0[0]) * t_, W0[1] + (W1[1] - W0[1]) * t_)


sh = S(14, 40, ST, 'act_st')
f0, f1 = C[14]
cam(sh, (w7(f0)[0] - 2.6, -3.4, 1.45), (w7(f1)[0] - 2.2, -3.1, 1.5), (w7(f0)[0], 0.3, 1.25), (w7(f1)[0], 0.2, 1.25), hh=1.2, fstop=5.0)
sh = S(15, 32, ST, 'act_st')
f0, f1 = C[15]
cam(sh, (w7(f0)[0] - 1.7, -1.5, 1.70), (w7(f1)[0] - 1.5, -1.4, 1.74), (w7(f0)[0], 0.2, 1.86), (w7(f1)[0], 0.1, 1.86), hh=1.0, fstop=3.2)
sh = S(18, 30, ST, 'act_st')
cam(sh, (-0.25, -1.55, 1.74), (-0.10, -1.35, 1.78), (0.4, 0.2, 1.86), hh=0.8, fstop=2.8)

# =================================================================== ACT: OFFICE 2 (the phone call)
f3d.collection('act_off2')
a0, a1 = C[16][0], C[17][1]
fill('of2_fill', OFF, (-2.4, -1.6, 1.9), (-1.3, 0.3, 1.6), 60, 1.5)
h8 = A('hr8', 'harry', OFF, a0, a1)
h8.at(a0, -1.3, 0.3, 0.25)
on_phone(h8, 'handset', a0, a1, 80)
t8 = A('ad8', 'adams', OFF, a0, a1)
t8.at(a0, 1.2, 1.5, -0.9); t8.play('idle_neutral_01', a0 - 60, a1 + 10)
t8.look(target(OFF, -1.3, 0.3, 1.6, 'tg_t8'), [(a0, 0.6), (a1, 0.6)])
sh = S(16, 40, OFF, 'act_off2')
cam(sh, (0.2, -2.9, 1.5), (-0.2, -2.5, 1.48), (-1.25, 0.3, 1.40), hh=1.0, fstop=4.0)
sh = S(17, 30, OFF, 'act_off2')
cam(sh, (-1.95, -1.25, 1.60), (-1.80, -1.05, 1.62), (-1.3, 0.3, 1.64), hh=0.8, fstop=2.8)

# =================================================================== ACT: OFFICE 3 (Monday morning: Kanu walks in, handshake)
f3d.collection('act_off3')
a0, a1 = C[19][0], C[20][1]
fill('of3_fill', OFF, (0.0, -3.6, 2.0), (0.0, -1.0, 1.4), 80, 2.0)
h10 = A('hr10', 'harry', OFF, a0, a1)
h10.at(a0, -0.42, -1.0, PI / 2); h10.play('idle_neutral_01', a0 - 20, a1 + 10)
k10 = A('kn10', 'kanu_cas', OFF, a0, a1)
f_arr = C[20][0] - 8
move(k10, a0 - 6, f_arr, (3.3, -1.0), (0.44, -1.0), 'walk_neutral_01')
k10.play('idle_neutral_02', f_arr - 4, a1 + 10, blend=10)
k10.at(f_arr + 1, 0.44, -1.0, -PI / 2)


HS_DX, HS_DY, HS_CURL, HS_DZ = 0.092, 0.025, 0.12, -0.22


def _hs(sx):
    def f(fr):
        i = fr - (f_arr + 6)
        return OFF.p(sx * HS_DX, -1.0 + sx * HS_DY, 1.09 + (0.025 * math.sin(i * 0.5) if 0 < i < 40 else 0.0))
    return f


h10.reach('R', f_arr - 14, a1 + 1, _hs(-1), pole=(0, -0.5, -1), hand_dir=(1, 0, HS_DZ), hand_up=(0, 0, 1), ramp=16, curl=HS_CURL)
k10.reach('R', f_arr - 6, a1 + 1, _hs(1), pole=(0, 0.5, -1), hand_dir=(-1, 0, HS_DZ), hand_up=(0, 0, 1), ramp=12, curl=0.02)
h10.look(target(OFF, 0.44, -1.0, 1.50, 'tg_h10'), [(a0, 0.6), (a1, 0.6)])
k10.look(target(OFF, -0.42, -1.0, 1.40, 'tg_k10'), [(a0, 0.0), (f_arr - 10, 0.0), (f_arr + 4, 0.5), (a1, 0.5)])
sh = S(19, 44, OFF, 'act_off3')
cam(sh, (-0.9, -5.6, 1.5), (-0.5, -5.0, 1.45), (1.5, -1.0, 1.25), (0.2, -1.0, 1.25), hh=1.1, fstop=5.6)
sh = S(20, 30, OFF, 'act_off3')
cam(sh, (0.35, -2.5, 1.25), (0.15, -2.3, 1.22), (0.0, -1.0, 1.12), (0.0, -1.0, 1.10), hh=0.8, fstop=3.2)

# =================================================================== ACT: TRAINING GROUND (reserve game, the medical)
f3d.collection('act_trn')
HT, DT = (0.0, -3.0), (0.78, -3.1)                           # Harry and the physio on the touchline, facing the pitch (+Y)
CB = (DT[0] - 0.02, DT[1] + 0.34, 1.16)                      # clipboard in the physio's hands
fill('tr_fill', TRN, (0.4, -0.2, 2.0), (0.4, -3.0, 1.6), 240, 2.0)
fill('tr_fill2', TRN, (3.0, 5.0, 2.0), (2.0, 9.0, 1.7), 300, 2.5)


def touchline(pre, a0, a1, harry_clip='idle_neutral_01'):
    h = A(pre + 'hr', 'harry', TRN, a0, a1)
    h.at(a0, HT[0], HT[1], PI - 0.25); h.play(harry_clip, a0 - 30, a1 + 10)
    d = A(pre + 'dc', 'doc', TRN, a0, a1)
    d.at(a0, DT[0], DT[1], PI + 0.2); d.play('idle_neutral_02', a0 - 50, a1 + 10)
    # the physio faces +Y, so his right hand is on +X.  Hands under the side edges, palms up, thumbs away from him
    for side, sg in (('R', 1), ('L', -1)):
        wl = CBM @ Vector((sg * 0.20, -0.07, -0.045))
        d.reach(side, a0 - 2, a1 + 1, TRN.p(CB[0] + wl.x, CB[1] + wl.y, CB[2] + wl.z), pole=(sg * 1.0, -0.6, -0.6),
                hand_dir=tuple(CBM @ Vector((-sg, 0.12, -0.10))), hand_up=tuple(CBM @ Vector((0, 1, 0))), curl=0.0)
    return h, d


CB_TILT, CB_RZ = 0.45, 0.2
from mathutils import Euler
CBM = Euler((CB_TILT, 0, CB_RZ)).to_matrix()
cbe, cbx, cbt = clipboard('cb', TRN, CB, tilt=CB_TILT, rz=CB_RZ)
CBCAM = ((CB[0], CB[1] - 0.09, CB[2] + 0.98), (CB[0], CB[1] - 0.08, CB[2] + 0.88), (CB[0], CB[1] + 0.10, CB[2]))
# 5: "...to fail his medical" (hook insert)
a0, a1 = C[5]
touchline('t5', a0, a1)
pop(cbx, F(5.36), C[5][1])
# 22-26: don't do the medical until after the match
a0, a1 = C[22][0], C[26][1]
h11, d11 = touchline('t11', a0, a1)
f_dont = F(24.44)
h11.reach('R', f_dont - 10, C[24][1], TRN.p(HT[0] + 0.34, HT[1] + 0.30, 1.36), pole=(-0.3, -0.3, -1), hand_dir=(0.5, 0.3, 0.8), hand_up=(-0.6, 0.7, 0), ramp=10, curl=0.05)
tgd = target(TRN, DT[0], DT[1], 1.42, 'tg_doc'); tgh2 = target(TRN, HT[0], HT[1], 1.40, 'tg_h11')
h11.look(tgd, [(a0, 0.0), (a0 + 8, 0.5), (a1, 0.5)])
d11.look(tgh2, [(a0, 0.0), (a0 + 14, 0.6), (C[26][0] - 4, 0.6), (C[26][0] + 4, 0.0)])
with interp('CONSTANT'):
    key(cbx, 'scale', C[22][0], (0.0001,) * 3)
pop(cbx, F(27.00), C[26][1])
# 29-30: no problem at all
a0, a1 = C[29][0], C[30][1]
h14, d14 = touchline('t14', a0, a1, 'claphands_01')
pop(cbt, F(30.90), C[30][1])
# 21: straight into a reserve game
a0, a1 = C[21]
k21 = A('kn21', 'kanu', TRN, a0, a1)
move(k21, a0 - 6, a1 + 10, (-3.5, 1.5), (0.8, 6.8), 'run_slow_01')
mates('m21', TRN, a0, a1, [((-6.5, 4.0), (-2.0, 9.5)), ((-1.0, -0.5), (3.2, 4.6))])
# 27-28: sixty minutes, two goals
a0, a1 = C[27][0], C[28][1]
k13 = A('kn13', 'kanu', TRN, a0, a1)
cheer(k13, 'cheer_04', a0, a1, 2.0, 9.0, 0.15, off=50)
mates('m13', TRN, a0, a1, [((8.5, 3.0), (3.9, 8.2)), ((-6.0, 6.0), (-0.3, 9.4))])

sh = S(5, 40, TRN, 'act_trn')
cam(sh, CBCAM[0], CBCAM[1], CBCAM[2], hh=0.5, fstop=5.6)
sh = S(21, 40, TRN, 'act_trn')
cam(sh, (2.6, 11.6, 1.2), (2.2, 11.0, 1.3), (-2.4, 3.0, 1.3), (0.2, 6.2, 1.35), hh=1.3, fstop=5.6)
sh = S(22, 42, TRN, 'act_trn')
cam(sh, (-0.6, 0.9, 1.5), (-0.2, 0.5, 1.55), (0.4, -3.0, 1.45), hh=1.1, fstop=5.0)
sh = S(23, 30, TRN, 'act_trn')
cam(sh, (1.00, -2.46, 1.62), (0.94, -2.52, 1.63), (HT[0], HT[1], 1.66), hh=0.8, fstop=2.8)
sh = S(24, 30, TRN, 'act_trn')
cam(sh, (0.18, -1.85, 1.62), (0.26, -2.0, 1.64), (DT[0], DT[1], 1.68), hh=0.8, fstop=2.8)
sh = S(25, 26, TRN, 'act_trn')
cam(sh, (0.90, -2.30, 1.58), (0.96, -2.38, 1.60), (HT[0], HT[1], 1.66), hh=0.7, fstop=2.8)
sh = S(26, 40, TRN, 'act_trn')
cam(sh, CBCAM[0], CBCAM[1], CBCAM[2], hh=0.5, fstop=5.6)
sh = S(27, 40, TRN, 'act_trn')
cam(sh, (3.4, 4.2, 1.0), (3.0, 5.0, 1.1), (2.0, 9.0, 1.5), (2.0, 9.0, 1.6), hh=1.3, fstop=4.5)
sh = S(28, 30, TRN, 'act_trn')
cam(sh, (1.2, 7.1, 1.66), (1.35, 7.4, 1.72), (2.0, 9.0, 1.88), hh=0.9, fstop=2.8)
glatko.punch(sh, F(29.30), amount=1.07)
sh = S(29, 34, TRN, 'act_trn')
cam(sh, (-0.9, -0.6, 1.45), (-0.7, -0.9, 1.5), (HT[0] + 0.1, HT[1], 1.55), hh=1.0, fstop=3.5)
sh = S(30, 40, TRN, 'act_trn')
cam(sh, CBCAM[0], CBCAM[1], CBCAM[2], hh=0.5, fstop=5.6)

# =================================================================== ACT: MIDDLESBROUGH
f3d.collection('act_boro')
BX, BY2 = -12.0, 43.0
fill('bo_fill', BORO, (BX + 1.8, BY2 - 2.6, 1.9), (BX, BY2, 1.7), 280, 2.0)
a0, a1 = C[35][0], C[36][1]
k17 = A('kn17', 'kanu', BORO, a0, a1)
f_st = C[36][0] - 6
move(k17, a0 - 8, f_st, (BX - 5.5, BY2 + 6.0), (BX, BY2), 'run_slow_01')
k17.play('cheer_02', f_st - 6, a1 + 10, blend=10, offset=30)
k17.at(f_st + 10, BX, BY2, 0.0)
mates('m17', BORO, a0, a1, [((BX - 9.5, BY2 + 8.0), (BX - 2.4, BY2 + 1.6)), ((BX + 7, BY2 + 7.0), (BX + 2.2, BY2 + 1.2)), ((BX - 2, BY2 + 12.0), (BX - 0.6, BY2 + 3.0))])
sh = S(35, 40, BORO, 'act_boro')
cam(sh, (BX + 1.2, BY2 - 5.4, 1.0), (BX + 0.8, BY2 - 4.4, 1.1), (BX - 3.0, BY2 + 3.4, 1.35), (BX, BY2, 1.5), hh=1.3, fstop=5.0)
sh = S(36, 32, BORO, 'act_boro')
cam(sh, (BX + 0.8, BY2 - 2.2, 1.55), (BX + 0.6, BY2 - 1.9, 1.62), (BX, BY2, 1.84), hh=0.9, fstop=2.8)
sh = S(37, 34, BORO)
cam(sh, (-0.6, 25.0, 9.0), (-0.3, 27.5, 9.6), (0, 58.5, 15.0), hh=0.8, dof=False)

# =================================================================== ACT: AIRPORT
f3d.collection('act_air')
fill('ai_fill', AIR, (0.0, -1.4, 1.9), (SEAT[0], SEAT[1], 1.2), 90, 1.5)
fill('ai_fill2', AIR, (4.5, -3.0, 2.0), (5.0, -0.5, 1.5), 90, 1.5)
A0, A1 = C[38][0], C[44][1]
for k, e_ in enumerate(BAGS):                                # bags ride the belt for the whole scene
    with interp('LINEAR'):
        x0_ = -8.4 + k * 1.45
        key(e_, 'location', A0 - 2, AIR.p(x0_, BY + (0.12 if k % 2 else -0.15), 0.46))
        key(e_, 'location', A1 + 2, AIR.p(x0_ + 0.35 * (A1 - A0) / FPS, BY + (0.12 if k % 2 else -0.15), 0.46))
# bystanders
for k, (act_, x_, y_, hd_, clip_) in enumerate((('shadow', -3.4, 1.9, 0.6, 'idle_waiting_01'), ('souness', -5.4, 1.5, -0.5, 'idle_look_around_01'),
                                                ('weah', 7.6, 2.0, 0.4, 'idle_neutral_02'))):
    b_ = A('by%d' % k, act_, AIR, A0, A1)
    b_.at(A0, x_, y_, hd_); b_.play(clip_, A0 - 30 - k * 17, A1 + 10)
# 38: Kanu walks stiffly to the seats; 39-40: sat down, the body locks
a0, a1 = C[38]
k18 = A('kn18', 'kanu_cas', AIR, a0, a1)
K18a, K18b = (5.2, -2.3), (2.6, -0.5)
move(k18, a0 - 6, a1 + 14, K18a, K18b, 'walk_bruised')
h18 = A('hr18', 'harry', AIR, A0, C[40][1])
h18.at(A0, 3.6, 1.8, -PI / 2 + 0.5); h18.play('idle_look_around_01', A0 - 20, C[40][1] + 10)
a0, a1 = C[39][0], C[40][1]
k19 = A('kn19', 'kanu_cas', AIR, a0, a1)
k19.at(a0, SEAT[0], SEAT[1], 0.0, z=-0.065)
k19.play('sit_chair_idle_neutral_01', a0 - 40, C[40][0] + 12, speed=1.0)
k19.play('sit_chair_idle_neutral_01', C[40][0] + 4, a1 + 10, blend=10, speed=0.08, offset=40 + C[40][0] - a0)
# 41: Harry looks down at him
a0, a1 = C[41]
h19 = A('hr19', 'harry', AIR, a0, a1)
h19.at(a0, 2.5, 0.25, math.atan2(SEAT[0] - 2.5, -(SEAT[1] - 0.25))); h19.play('idle_neutral_02', a0 - 30, a1 + 10)
h19.look(target(AIR, SEAT[0], SEAT[1], 1.0, 'tg_h19'), [(a0, 0.7), (a1, 0.7)])
k19b = A('kn19b', 'kanu_cas', AIR, a0, a1)
k19b.at(a0, SEAT[0], SEAT[1], 0.0, z=-0.065); k19b.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10, speed=0.08)
# 42: into the wheelchair   43: pushed out to the car
WC0, WC1, WC2 = (4.6, -1.2), (5.6, -1.4), (6.9, -1.66)
a0, a1 = C[42][0], C[43][1]
fpush = C[43][0] - 4
wc = wheelchair('wc')
wcs = empty('wc_s'); wc.parent = wcs
show_between(wcs, a0, a1)
k20 = A('kn20', 'kanu_cas', AIR, a0, a1)
k20.play('sit_chair_idle_neutral_01', a0 - 60, a1 + 10, speed=0.08)
hdw = math.atan2(WC2[0] - WC1[0], -(WC2[1] - WC1[1]))
for fr, p_ in ((a0, WC0), (fpush, WC0), (a1 + 6, WC2)):
    with interp('LINEAR'):
        key(wc, 'location', fr, AIR.p(p_[0], p_[1], 0)); key(wc, 'rotation_euler', fr, (0, 0, hdw))
    k20.at(fr, p_[0], p_[1], hdw, z=-0.045, kind='LINEAR')


def wcp(fr):
    t_ = max(0.0, (fr - fpush) / float(a1 + 6 - fpush))
    return (WC0[0] + (WC2[0] - WC0[0]) * t_, WC0[1] + (WC2[1] - WC0[1]) * t_)


_fx, _fy = math.sin(hdw), -math.cos(hdw)                     # chair's forward
_lx, _ly = -_fy, _fx
km = A('km20', 'kitman', AIR, a0, a1)
km.at(a0, WC0[0] - _fx * 0.78, WC0[1] - _fy * 0.78, hdw); km.play('idle_neutral_01', a0 - 30, fpush + 4)
move(km, fpush, a1 + 6, (WC0[0] - _fx * 0.78, WC0[1] - _fy * 0.78), (WC2[0] - _fx * 0.78, WC2[1] - _fy * 0.78), 'walk_neutral_01', blend=8)
for side, sg in (('L', 1), ('R', -1)):
    km.reach(side, a0 - 1, a1 + 1, lambda fr, sg=sg: AIR.p(wcp(fr)[0] - _fx * 0.40 + _lx * sg * 0.23, wcp(fr)[1] - _fy * 0.40 + _ly * sg * 0.23, 1.0),
             pole=(_lx * sg * 0.6 - _fx * 0.4, _ly * sg * 0.6 - _fy * 0.4, -0.8), hand_dir=(_fx, _fy, -0.1), hand_up=(-_lx * sg, -_ly * sg, 0.3), curl=0.5)
dc20 = A('dc20', 'doc', AIR, a0, C[42][1])
_dp = (WC0[0] + _lx * 0.85 - _fx * 0.25, WC0[1] + _ly * 0.85 - _fy * 0.25)
dc20.at(a0, _dp[0], _dp[1], math.atan2(WC0[0] - _dp[0], -(WC0[1] - _dp[1]))); dc20.play('idle_neutral_02', a0 - 30, a1 + 10)
dc20.look(target(AIR, WC0[0], WC0[1], 0.95, 'tg_dc20'), [(a0, 0.6), (a1, 0.6)])
h20 = A('hr20', 'harry', AIR, a0, a1)
h20.at(a0, 3.4, -0.2, 0.88); h20.play('idle_neutral_01', a0 - 30, a1 + 10)
h20.look(target(AIR, WC0[0], WC0[1], 0.95, 'tg_h20'), [(a0, 0.6), (a1, 0.6)])
# 44: "that's it, he's finished"
a0, a1 = C[44]
h21 = A('hr21', 'harry', AIR, a0, a1)
H21 = (3.4, -0.2)
h21.at(a0, H21[0], H21[1], 0.75); h21.play('idle_touch_face_01', a0 - 30, a1 + 10)

sh = S(38, 46, AIR, 'act_air')
cam(sh, (-1.6, -5.2, 1.5), (-1.2, -4.7, 1.45), (K18a[0] - 0.5, K18a[1] + 0.3, 1.2), (K18b[0] + 0.2, K18b[1] - 0.1, 1.2), hh=1.2, fstop=6.5, ease=0.0)
sh = S(39, 40, AIR, 'act_air')
cam(sh, (2.6, -2.4, 1.25), (2.2, -2.1, 1.2), (SEAT[0], SEAT[1], 0.95), hh=1.0, fstop=4.0)
sh = S(40, 30, AIR, 'act_air')
cam(sh, (0.45, -0.95, 1.30), (0.60, -0.70, 1.32), (SEAT[0], SEAT[1] - 0.05, 1.36), hh=0.7, fstop=2.8)
glatko.punch(sh, F(41.46), amount=1.07)
sh = S(41, 30, AIR, 'act_air')
cam(sh, (1.50, 0.50, 1.28), (1.56, 0.46, 1.33), (2.5, 0.25, 1.64), hh=0.8, fstop=2.8)
sh = S(42, 42, AIR, 'act_air')
cam(sh, (6.9, -4.4, 1.35), (6.6, -4.0, 1.3), (WC0[0], WC0[1], 1.0), hh=1.1, fstop=5.0)
sh = S(43, 40, AIR, 'act_air')
f0, f1 = C[43]
cam(sh, (9.6, -3.5, 1.2), (9.9, -3.3, 1.25), (wcp(f0)[0], wcp(f0)[1], 1.0), (wcp(f1)[0], wcp(f1)[1], 1.0), hh=1.2, fstop=5.6, ease=0.0)
sh = S(44, 30, AIR, 'act_air')
cam(sh, (4.6, -1.75, 1.58), (4.5, -1.6, 1.60), (H21[0], H21[1], 1.66), hh=0.8, fstop=2.8)

# =================================================================== ACT: WEMBLEY
f3d.collection('act_wem')
WX, WY = 6.0, 40.0                                          # in front of the north end
CX, CY = -4.0, -40.0                                        # cup lift, south end behind them (Cardiff scoreboard)
fill('we_fill', WEM, (WX - 1.6, WY - 2.6, 1.9), (WX, WY, 1.7), 280, 2.0)
fill('we_fill2', WEM, (CX + 1.8, CY + 3.0, 2.2), (CX, CY, 1.9), 140, 2.0)
_kc = f3d.COL; f3d.collection('act_wem_ad'); fill('we_fill3', WEM, (-31.0, -1.2, 2.0), (-33.5, 0.0, 1.6), 200, 2.0); f3d.COL = _kc
# 45: "He wasn't."  46-47: walking out for the semi-final
a0, a1 = C[45]
k45 = A('kn45', 'kanu', WEM, a0, a1)
k45.at(a0, WX, WY, 0.1); k45.play('idle_neutral_02', a0 - 40, a1 + 10)
a0, a1 = C[46][0], C[47][1]
TMW = ('blyth12', 'leeds6', 'saint4', 'bolton5', 'burn10')
k46 = A('kn46', 'kanu', WEM, a0, a1)
WK0 = -26.5
move(k46, a0 - 6, a1 + 10, (WK0, 0.8), (WK0 + 7.4, 0.8), 'walk_neutral_01')
for k in range(4):
    m_ = A('w46_%d' % k, TMW[k], WEM, a0, a1, 'pom')
    move(m_, a0 - 6, a1 + 10, (WK0 - 2.0 - k * 2.1, 0.8), (WK0 + 5.4 - k * 2.1, 0.8), 'walk_neutral_01', offset=(k * 9 + 4) % 30)
    o_ = A('o46_%d' % k, TMW[(k + 2) % 5], WEM, a0, a1, 'opp')
    move(o_, a0 - 6, a1 + 10, (WK0 - k * 2.1, -1.1), (WK0 + 7.4 - k * 2.1, -1.1), 'walk_neutral_01', offset=(k * 13 + 7) % 30)


def k46p(fr):
    t_ = (fr - (C[46][0] - 6)) / float(C[47][1] + 16 - C[46][0])
    return WK0 + 7.4 * t_


# 49: semi-final winner   52: final winner
a0, a1 = C[49]
k23 = A('kn23', 'kanu', WEM, a0, a1)
cheer(k23, 'cheer_04', a0, a1, WX, WY, 0.0, off=90)
mates('m23', WEM, a0, a1, [((WX + 8, WY - 6), (WX + 2.4, WY - 0.4)), ((WX - 7, WY - 2), (WX - 2.4, WY + 0.6))])
a0, a1 = C[50]
k24 = A('kn24', 'kanu', WEM, a0, a1)
k24.at(a0, WX - 12, WY - 6, 0.25); k24.play('idle_neutral_01', a0 - 40, a1 + 10)
b24 = sets.ball(WEM, (WX - 12.15, WY - 6.5, 0.11)); show_between(b24, a0, a1)
a0, a1 = C[52]
k24c = A('kn24c', 'kanu', WEM, a0, a1)
cheer(k24c, 'cheer_04', a0, a1, WX - 12, WY - 2, 0.0, off=62)
mates('m24', WEM, a0, a1, [((WX - 5, WY - 9), (WX - 9.8, WY - 2.6)), ((WX - 20, WY - 5), (WX - 14.4, WY - 1.6)), ((WX - 13, WY + 6), (WX - 12.6, WY + 0.6))])


# the cup lift: Kanu (camera left) and Harry (camera right), facing +Y so that the south end is behind them
CUP_DX, CUP_Z, CUP_T = 0.50, 1.66, 2.75


def cup_lift(pre, a0, a1):
    k = A(pre + 'kn', 'kanu', WEM, a0, a1)
    k.at(a0, CX + CUP_DX, CY, PI); k.play('idle_neutral_02', a0 - 60, a1 + 10)
    h = A(pre + 'hr', 'harry', WEM, a0, a1)
    h.at(a0, CX - CUP_DX, CY, PI); h.play('idle_neutral_01', a0 - 90, a1 + 10)
    cu = fa_cup(pre + 'cup'); cs = empty(pre + 'cup_s'); cu.parent = cs; show_between(cs, a0, a1)
    cz = lambda fr: CUP_Z + 0.03 * math.sin(fr * 0.22)
    for fr in range(a0 - 2, a1 + 3, 3):
        key(cu, 'location', fr, WEM.p(CX, CY + 0.16, cz(fr)))
        key(cu, 'rotation_euler', fr, (0, 0.05 * math.sin(fr * 0.15), 0))
    # facing +Y: right hand is on +X.  Kanu (at +X) holds with his LEFT (inner, -X side); Harry with his RIGHT (inner)
    cp = lambda fr: WEM.p(CX, CY + 0.16, cz(fr))
    cup_grip(k, 'L', 1, a0 - 2, a1 + 1, cp, CUP_T, (0.8, 0.6, -0.2))
    cup_grip(h, 'R', -1, a0 - 2, a1 + 1, cp, CUP_T, (-0.8, 0.6, -0.2))
    tg = target(WEM, CX, CY + 0.16, 2.0, pre + 'tg_cup')
    k.look(tg, [(a0, 0.35), (a1, 0.35)]); h.look(tg, [(a0, 0.35), (a1, 0.35)])
    return k, h, cu


cup_lift('c25', C[53][0], C[54][1])
cup_lift('c28', C[59][0], C[60][1])
# 57: Tony Adams shrugs    58: Kanu, cup above his head
a0, a1 = C[57]
t27 = A('ad27', 'adams', WEM, a0, a1)
t27.at(a0, -33.5, 0.0, PI / 2 - 0.2)
t27.play('gestic_shrug_02', a0 - 26, a1 + 10)
a0, a1 = C[58]
k27 = A('kn27', 'kanu', WEM, a0, a1)
SXY = (CX + 9.0, CY + 2.0)
k27.at(a0, SXY[0], SXY[1], PI); k27.play('idle_neutral_02', a0 - 30, a1 + 10)
CUP27_Z, CUP27_T = 1.94, 2.6
cu27 = fa_cup('cup27'); cs27 = empty('cup27_s'); cu27.parent = cs27; show_between(cs27, a0, a1)
cz27 = lambda fr: CUP27_Z + 0.03 * math.sin((fr - a0) * 0.20)
for fr in range(a0 - 2, a1 + 3, 3):
    key(cu27, 'location', fr, WEM.p(SXY[0], SXY[1] + 0.06, cz27(fr)))
for side, sg in (('R', 1), ('L', -1)):
    cup_grip(k27, side, sg, a0 - 2, a1 + 1, lambda fr: WEM.p(SXY[0], SXY[1] + 0.06, cz27(fr)), CUP27_T, (sg * 0.9, 0.3, -0.3))
k27.look(target(WEM, SXY[0], SXY[1] + 0.5, 2.4, 'tg_k27'), [(a0, 0.4), (a1, 0.4)])
fill('we_fill4', WEM, (SXY[0] - 1.6, SXY[1] + 3.0, 2.0), (SXY[0], SXY[1], 1.9), 300, 2.0)

sh = S(45, 30, WEM, 'act_wem', 'wsunA')
cam(sh, (WX + 0.8, WY - 1.9, 1.35), (WX + 0.6, WY - 1.6, 1.45), (WX, WY, 1.84), hh=0.8, fstop=2.8)
glatko.punch(sh, C[45][0] + 3, amount=1.07)
sh = S(46, 46, WEM, 'act_wem', 'wsunB')
cam(sh, (-11.5, -9.0, 2.2), (-13.0, -7.5, 1.9), (-23.0, 0.0, 4.2), (-22.5, 0.0, 2.4), hh=1.2, dof=False)
sh = S(47, 34, WEM, 'act_wem', 'wsunB')
f0, f1 = C[47]
cam(sh, (k46p(f0) + 4.2, 1.9, 1.5), (k46p(f1) + 3.6, 1.8, 1.55), (k46p(f0), 0.8, 1.72), (k46p(f1), 0.8, 1.74), hh=1.1, fstop=4.0, ease=0.0)
sh = S(48, 34, WEM, 'wsunA')
cam(sh, (0.6, 22.0, 12.0), (0.3, 24.5, 12.8), (0, 58.5, 21.0), hh=0.8, dof=False)
sh = S(49, 36, WEM, 'act_wem', 'wsunA')
cam(sh, (WX - 1.2, WY - 4.3, 1.0), (WX - 0.9, WY - 3.5, 1.1), (WX, WY, 1.5), (WX, WY, 1.62), hh=1.3, fstop=4.0)
sh = S(50, 38, WEM, 'act_wem', 'wsunA')
cam(sh, (WX - 11.2, WY - 9.7, 1.15), (WX - 11.5, WY - 9.3, 1.45), (WX - 12.05, WY - 6.1, 1.30), (WX - 12, WY - 6, 1.52), hh=0.9, fstop=4.0)
sh = S(51, 34, WEM, 'wsunB')
cam(sh, (-0.6, -22.0, 12.0), (-0.3, -24.5, 12.8), (0, -58.5, 21.0), hh=0.8, dof=False)
sh = S(52, 36, WEM, 'act_wem', 'wsunA')
cam(sh, (WX - 11.0, WY - 6.2, 1.0), (WX - 11.3, WY - 5.5, 1.1), (WX - 12, WY - 2, 1.55), (WX - 12, WY - 2, 1.65), hh=1.3, fstop=4.0)
sh = S(53, 44, WEM, 'act_wem', 'wsunB')
cam(sh, (CX + 0.5, CY + 4.9, 1.35), (CX + 0.3, CY + 4.3, 1.45), (CX, CY, 1.72), (CX, CY, 1.82), hh=1.1, fstop=5.0)
sh = S(54, 34, WEM, 'act_wem', 'wsunB')
cam(sh, (CX - 0.55, CY + 2.9, 1.55), (CX - 0.40, CY + 2.6, 1.62), (CX, CY + 0.1, 1.98), hh=0.9, fstop=4.0)
glatko.punch(sh, F(54.80), amount=1.06)
sh = S(57, 36, WEM, 'act_wem', 'wsunB', 'act_wem_ad')
cam(sh, (-31.3, -0.55, 1.50), (-31.5, -0.45, 1.52), (-33.5, 0.0, 1.50), hh=0.8, fstop=3.5)
sh = S(58, 38, WEM, 'act_wem', 'wsunB')
cam(sh, (SXY[0] + 0.6, SXY[1] + 4.6, 1.25), (SXY[0] + 0.4, SXY[1] + 3.8, 1.4), (SXY[0], SXY[1] + 0.1, 1.95), (SXY[0], SXY[1] + 0.1, 2.05), hh=1.0, fstop=4.5)
glatko.punch(sh, F(60.40), amount=1.07)
sh = S(59, 36, WEM, 'act_wem', 'wsunB')
cam(sh, (CX + 0.7, CY + 4.4, 1.6), (CX + 0.55, CY + 4.1, 1.64), (CX + 0.06, CY, 1.80), hh=0.9, fstop=4.5)
sh = S(60, 46, WEM, 'act_wem', 'wsunB')
cam(sh, (CX + 0.6, CY + 4.6, 1.5), (CX + 1.6, CY + 9.0, 2.4), (CX, CY, 1.8), (CX, CY, 2.3), hh=1.2, fstop=8.0, ease=0.3)

# =================================================================== OUTPUT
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
    prog = os.path.join(RENDER, 'progress_k_%s.txt' % tag)
    open(prog, 'w').write('start\n')
    if preview:
        scene.render.resolution_percentage = 30
        scene.eevee.taa_render_samples = 8
    else:
        scene.render.resolution_percentage = 100
        scene.eevee.taa_render_samples = 32
    m = 1 if preview else MULT
    clips = f3d.render_shots(os.path.join(RENDER, NAME + '_shots_' + tag), only or list(f3d.SHOTS), prog, mult=m, blur=not preview)
    reassemble(preview)
    open(prog, 'a').write('FINAL DONE\n')
    return clips


rb.hide_sources()
f3d.finalize()
f3d.render_setup(os.path.join(BASE, 'render', NAME + '_'), preview=bool(os.environ.get('F3D_PREVIEW')))
glatko.izgled()
f3d.activate(1)
scene.frame_set(1)
print('KANU_BUILT frames', END, 'shots', len(f3d.SHOTS), 'objects', len(bpy.data.objects))
