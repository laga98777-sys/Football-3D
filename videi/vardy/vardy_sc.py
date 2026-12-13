# Vardy video - scene i kadrovi (izvrsava se iz vardy.py, u istom prostoru imena)
# Pravila: bez natpisa preko slike, niko ne prolazi kroz nista, likovi ostri, kamera se stalno krece, glavni likovi su prioritet.

SUN.data.energy = 0.0
BG = scene.world.node_tree.nodes['Background']
BG.inputs['Strength'].default_value = 0.55
WARM = (1.0, 0.76, 0.52)


def sun(name, az, elev=24, energy=4.0, color=WARM, col=None):
    """az: where the light comes FROM in set coordinates (0 = from -Y, 90 = from +X, 180 = from +Y)"""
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


def plight(name, loc, power, color, parent=None, r=0.08):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = power; d.color = color; d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d)
    f3d.COL.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


CUTS = [0.00, 1.52, 3.28, 4.08, 5.94, 7.24, 9.52, 10.94, 12.50, 13.98, 15.00, 16.94, 18.50, 19.66, 20.96, 22.32, 23.86, 24.94, 26.06,
        27.00, 28.00, 29.00, 29.90, 30.76, 32.04, 32.80, 33.60, 34.36, 35.32, 36.28, 36.98, 38.12, 39.52, 40.38, 41.28, 42.24,
        42.78, 44.12, 45.62, 46.74, 48.16, 49.80, 51.00, 51.64, 52.82, 53.46, 54.14, 54.92, 56.50, 57.50, 58.74, 59.70, 60.62,
        62.28, 63.50, 64.62, 65.48, 66.36, 67.20, 67.92]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
NIGHT = set((19, 20, 21))
EVENING = set((11, 31, 32))


def use(name):
    """go back to an existing collection (f3d.collection always makes a new one)"""
    c = bpy.data.collections.get(name)
    if c is None:
        return f3d.collection(name)
    f3d.COL = c
    return c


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


def go(a, f0, f1, p0, u, clip='walk_neutral_01', blend=8, offset=0, z=0.0):
    """walk / run from p0 along direction u at the clip's own speed (feet don't slide). Returns pos(fr) -> (x, y)"""
    sp = rb.CLIPS['m_' + clip]['speed'] * a.height
    n = math.hypot(u[0], u[1]); u = (u[0] / n, u[1] / n)
    d = sp * (f1 - f0) / FPS
    move(a, f0, f1, p0, (p0[0] + u[0] * d, p0[1] + u[1] * d), clip, blend=blend, offset=offset, z0=z, z1=z)
    return lambda fr: (p0[0] + u[0] * sp * (fr - f0) / FPS, p0[1] + u[1] * sp * (fr - f0) / FPS)


def track(sh, pf, o0, o1, tz, **kw):
    """camera that travels with a moving actor: offsets o0 -> o1 from his position, looking at him at height tz"""
    f0, f1 = sh.f0, sh.f1
    return cam(sh, (pf(f0)[0] + o0[0], pf(f0)[1] + o0[1], o0[2]), (pf(f1)[0] + o1[0], pf(f1)[1] + o1[1], o1[2]),
               (pf(f0)[0], pf(f0)[1], tz), (pf(f1)[0], pf(f1)[1], tz), ease=0.0, **kw)


def hdto(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


def frn(p, hd, d, s=0.0, z=1.6):
    """a point d metres in front of somebody at p who faces hd, s metres to his left"""
    fw, lf = dirs(hd)
    return (p[0] + fw.x * d + lf.x * s, p[1] + fw.y * d + lf.y * s, z)


def stand(name, actor, S_, f0, f1, x, y, hd, clip='idle_neutral_01', z=0.0, pre=30, kit=None, **kw):
    a = A(name, actor, S_, f0, f1, kit)
    a.at(f0, x, y, hd, z=z)
    a.play(clip, f0 - pre, f1 + 10, **kw)
    return a


EX = ('bolton8', 'leeds8', 'burn10', 'leeds6', 'letiss', 'leeds11', 'burn6', 'saint4', 'bpool7', 'blyth12')
IDLES = ('idle_neutral_01', 'idle_neutral_02', 'idle_breathe_01', 'idle_waiting_01')


def squad(pre, S, f0, f1, spots, kit, clip='run_slow_01', k0=0):
    """spots: (p0, u) runs along u;  (x, y, heading) stands"""
    out = []
    for k, sp in enumerate(spots):
        a_ = A('%s_%d' % (pre, k), EX[(k + k0) % len(EX)], S, f0, f1, kit)
        if len(sp) == 3:
            a_.at(f0, sp[0], sp[1], sp[2]); a_.play(IDLES[(k + k0) % len(IDLES)], f0 - 20 - k * 13, f1 + 10)
        else:
            go(a_, f0 - 8, f1 + 12, sp[0], sp[1], clip, offset=k * 7)
        out.append(a_)
    return out


FANS = ('dean', 'souness', 'dia_casual', 'official', 'weah', 'dia_grad', 'kitman', 'adams')
CHEERS = ('claphands_01', 'cheer_02', 'claphands_01', 'cheer_04', 'claphands_01')
RAILX = -37.6
FANX = -38.12


def fans(pre, f0, f1, ys, clips=CHEERS, k0=0):
    """real fans behind the west rail; ys = positions along the rail (front row), a second row stands between them"""
    out = []
    spots = [(FANX, y) for y in ys] + [(FANX - 1.15, (ys[i] + ys[i + 1]) / 2) for i in range(len(ys) - 1) if ys[i + 1] - ys[i] < 1.5]
    for k, (x, y) in enumerate(spots):
        a_ = A('%s_%d' % (pre, k), FANS[(k + k0) % len(FANS)], GR, f0, f1)
        a_.at(f0, x, y, PI / 2 + ((k * 37) % 9 - 4) * 0.04)
        a_.play(clips[(k + k0) % len(clips)], f0 - 20 - (k * 29) % 90, f1 + 10)
        out.append(a_)
    return out


# =================================================================== SETS
# ---------------------------------------------------------------- the big stadium (Leicester)
f3d.collection('set_gr')
GR = Set('gr', (0, 0))
sets.pitch(GR)
for sy in (-1, 1):
    sets.goal(GR, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
CROWD = ((0.05, 0.15, 0.55), (0.90, 0.90, 0.92), (0.10, 0.22, 0.65), (0.20, 0.20, 0.25), (0.75, 0.75, 0.80), (0.03, 0.08, 0.35))
GREYW = (0.86, 0.86, 0.84)
sets.stand(GR, 'standW', (-43.2, 0, 0), PI / 2, 100, tiers=14, crowd=CROWD, density=0.93, seed=3, wall=GREYW)
sets.stand(GR, 'standE', (43.2, 0, 0), -PI / 2, 100, tiers=14, crowd=CROWD, density=0.93, seed=7, wall=GREYW)
sets.stand(GR, 'standN', (0, 60.0, 0), 0.0, 70, tiers=14, crowd=CROWD, density=0.93, seed=11, wall=GREYW)
sets.stand(GR, 'standS', (0, -60.0, 0), PI, 70, tiers=14, crowd=CROWD, density=0.93, seed=13, wall=GREYW)
r = GR.root
box('terr', (5.7, 100, 0.06), (-40.4, 0, 0.0), mat('terrconc', (0.50, 0.50, 0.52), rough=0.9), r, bevel=0)
mr_ = mat('railwhite', (0.90, 0.90, 0.88), rough=0.45)
box('rail1', (0.06, 100, 0.06), (RAILX, 0, 1.06), mr_, r, bevel=0.01)
box('rail2', (0.05, 100, 0.05), (RAILX, 0, 0.56), mr_, r, bevel=0.01)
many('railposts', [(RAILX, y, 0.53, 0.06, 0.06, 1.06) for y in range(-48, 49, 3)], mr_, r)
sun('sunA', 65, 26, 4.0, col='sunA')            # from the east (+X)
sun('sunB', -65, 26, 4.0, col='sunB')           # from the west (-X)
sun('sunS', 8, 28, 4.0, col='sunS')             # from the south (-Y)
sun('sunN', 172, 28, 4.0, col='sunN')           # from the north (+Y)

# ---------------------------------------------------------------- street, car and living room: taken from the Aston video
_as = open(os.path.join(BASE, 'videi', 'aston', 'aston_sc.py'), encoding='utf-8').read()
exec(compile(_as[_as.index('# ---------------------------------------------------------------- Kensington High Street at dusk'):
                 _as.index('# =================================================================== ACT 1')], 'aston_sets', 'exec'))
M_CAR = lambda: mat('carsilver', (0.55, 0.57, 0.60), rough=0.30, metal=0.6)
PZ = 0.09                                                   # top of the pavement
use('set_liv')
r = LIV.root
CLK = (-0.05, 2.90, 2.08)
cyl('clockrim', 0.215, 0.03, (CLK[0], CLK[1] + 0.005, CLK[2]), mat('clockrim', (0.05, 0.05, 0.06), rough=0.4), r, rot=(PI / 2, 0, 0), seg=40)
cyl('clockface', 0.195, 0.04, CLK, mat('clockface', (0.95, 0.94, 0.90), rough=0.6), r, rot=(PI / 2, 0, 0), seg=40)
m_hand = mat('clockhand', (0.03, 0.03, 0.03), rough=0.5)
box('clockmin', (0.014, 0.008, 0.16), (CLK[0], CLK[1] - 0.026, CLK[2] + 0.075), m_hand, r, bevel=0)
box('clockhr', (0.022, 0.008, 0.11), (CLK[0], CLK[1] - 0.026, CLK[2] - 0.050), m_hand, r, bevel=0)
many('clockticks', [(CLK[0] + 0.17 * math.sin(k * PI / 6), CLK[1] - 0.024, CLK[2] + 0.17 * math.cos(k * PI / 6), 0.016, 0.006, 0.016) for k in range(12)], m_hand, r)

# ---------------------------------------------------------------- non-league ground
f3d.collection('set_nl')
NL = Set('nl', (1000, 0))
sets.small_ground(NL, kit=ROY)
r = NL.root
box('nlpark', (64, 7.0, 0.05), (0, 13.2, 0.0), pbr('asphalt', tile=3.0, fallback=(0.20, 0.20, 0.22)), r, bevel=0)
box('nlwallS', (120, 0.25, 1.7), (0, -23.0, 0.85), pbr('brick_wall', tile=2.0, fallback=(0.50, 0.30, 0.22)), r, bevel=0)
sets.trees(NL, [(-56 + i * 7.0, -27 - (i % 2) * 2.5) for i in range(17)], seed=4)
box('nlstandroof', (22, 4.5, 0.2), (8, -20.6, 4.0), mat('nlroof', ROY, rough=0.6), r, bevel=0)
box('nlstandback', (22, 0.2, 4.0), (8, -22.6, 2.0), mat('nlback', (0.82, 0.82, 0.80), rough=0.8), r, bevel=0)
many('nlsteps', [(8, -19.4 - k * 0.8, 0.2 + k * 0.4, 22, 0.8, 0.4) for k in range(4)], mat('terrconc', (0.50, 0.50, 0.52), rough=0.9), r)
many('nlseats', [(-2.4 + i * 0.6, -19.4 - k * 0.8, 0.55 + k * 0.4, 0.45, 0.4, 0.3) for k in range(4) for i in range(36) if (i * 7 + k * 3) % 5],
     mat('nlseat', YEL, rough=0.6), r)
many('nlposts', [(-2.5 + i * 7.0, -18.5, 2.0, 0.12, 0.12, 4.0) for i in range(4)], mat('railwhite', (0.90, 0.90, 0.88), rough=0.45), r)
f3d.collection('nlcar')
build_car('nlc').location = NL.p(3.0, 13.9, 0)
f3d.collection('board60')
m_b60 = mat('b60blk', (0.02, 0.02, 0.02), rough=0.5)
for sx in (-0.6, 0.6):
    box('b60post', (0.06, 0.06, 1.45), NL.p(-8.0 + sx, 6.85, 0.72), m_b60, None, bevel=0)
box('b60', (1.55, 0.10, 0.64), NL.p(-8.0, 6.8, 1.76), m_b60, None, bevel=0.01)
text('b60t', '60:00', 0.44, NL.p(-8.0, 6.742, 1.76), mat('b60yel', (1.0, 0.72, 0.05), emit=1.8), None, rot=R90, font=FONT)

# ---------------------------------------------------------------- office
f3d.collection('set_off')
OFF = Set('off', (200, 0))
sets.office(OFF, wall=(0.56, 0.54, 0.48), accent=(0.20, 0.24, 0.34))
box('offceil', (9, 8, 0.1), OFF.p(0, 0, 3.45), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), None, bevel=0)
box('offfront', (9, 0.15, 3.4), OFF.p(0, -4.0, 1.7), mat('offfrontw', (0.56, 0.54, 0.48), rough=0.9), None, bevel=0)

# ---------------------------------------------------------------- dressing room
f3d.collection('set_dr')
DR = Set('dr', (600, 0))
sets.dressing_room(DR, FONT, n=7, empty_idx=3, shirt=(LEI, LEI))
r = DR.root
m_dw = mat('drwall', (0.93, 0.93, 0.90), rough=0.9)
box('drwl', (0.15, 7.4, 3.2), (-6.0, -0.9, 1.6), m_dw, r, bevel=0)
box('drwr', (0.15, 7.4, 3.2), (6.0, -0.9, 1.6), m_dw, r, bevel=0)
box('drwf', (12, 0.15, 3.2), (0, -4.5, 1.6), m_dw, r, bevel=0)
box('drceil', (12, 7.4, 0.1), (0, -0.9, 3.25), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('drstripe2', (12, 0.03, 0.35), (0, -4.41, 2.75), mat('leiblue', LEI, rough=0.85), r, bevel=0)
box('drdoor', (1.0, 0.06, 2.1), (-3.6, -4.40, 1.05), mat('drdoor', (0.25, 0.28, 0.33), rough=0.5), r, bevel=0.01)
for k, x_ in enumerate((-3.5, 0.0, 3.5)):
    f3d.area('drl%d' % k, DR.p(x_, -1.2, 3.1), 85, 2.5, target=DR.p(x_, -0.6, 0), color=(1.0, 0.96, 0.90))
    box('drlamp%d' % k, (1.6, 0.4, 0.04), DR.p(x_, -1.2, 3.18), mat('lampw', (1, 1, 0.96), emit=2.5), None, bevel=0)

# ---------------------------------------------------------------- the factory
f3d.collection('set_fac')
FAC = Set('fac', (800, 0))
r = FAC.root
box('ffloor', (14, 10, 0.06), (0, 0, -0.03), pbr('concrete_floor', tile=2.0, fallback=(0.45, 0.45, 0.46)), r, bevel=0)
m_fw = mat('facwall', (0.66, 0.68, 0.70), rough=0.9)
box('fback', (14, 0.15, 4.2), (0, 4.6, 2.1), m_fw, r, bevel=0)
box('ffront', (14, 0.15, 4.2), (0, -4.6, 2.1), m_fw, r, bevel=0)
box('fleft', (0.15, 10, 4.2), (-7.0, 0, 2.1), m_fw, r, bevel=0)
box('fright', (0.15, 10, 4.2), (7.0, 0, 2.1), m_fw, r, bevel=0)
box('fceil', (14, 10, 0.1), (0, 0, 4.25), mat('facceil', (0.50, 0.50, 0.52), rough=0.9), r, bevel=0)
box('fstripe', (14, 0.03, 0.45), (0, -4.51, 1.15), mat('facblue', (0.08, 0.20, 0.50), rough=0.7), r, bevel=0)
box('fline', (12, 0.12, 0.004), (0, -1.6, 0.004), mat('facyel', (0.90, 0.70, 0.05), rough=0.6), r, bevel=0)
box('fbench', (2.6, 0.80, 0.06), (0, 1.20, 0.90), mat('benchtop', (0.52, 0.40, 0.26), rough=0.5), r, bevel=0.01)
many('fblegs', [(sx, 1.20 + sy, 0.435, 0.07, 0.07, 0.87) for sx in (-1.2, 1.2) for sy in (-0.32, 0.32)], M_MET(), r)
m_cf = mat('carbon', (0.022, 0.022, 0.026), rough=0.22, metal=0.3)
box('fsheet', (0.62, 0.40, 0.012), (0, 1.04, 0.937), m_cf, r, bevel=0.003)
box('fstack', (0.50, 0.36, 0.10), (0.90, 1.28, 0.98), m_cf, r, bevel=0.004)
cyl('froll', 0.09, 0.60, (-0.88, 1.32, 1.02), m_cf, r, rot=(0, PI / 2, 0), seg=24)
m_mach = mat('facmach', (0.20, 0.30, 0.38), rough=0.5, metal=0.3)
for k, x_ in enumerate((-4.6, -1.6, 1.4, 4.4)):
    box('fmach', (1.7, 1.0, 1.9), (x_, -3.7, 0.95), m_mach, r, bevel=0.03)
    box('fmachp', (0.5, 0.04, 0.35), (x_ - 0.3, -3.18, 1.45), mat('facpanel', (0.75, 0.76, 0.74), rough=0.5), r, bevel=0.005)
    box('fmachl', (0.06, 0.02, 0.06), (x_ + 0.5, -3.18, 1.55), mat('facled%d' % (k % 2), ((0.1, 1.0, 0.2), (1.0, 0.5, 0.05))[k % 2], emit=3.0), r, bevel=0)
many('fshelf', [(sx, 3.2 - k * 0, 0.5 + k * 0.7, 2.2, 0.5, 0.05) for sx in (-5.0, 5.0) for k in range(4)], M_MET(), r)
many('fboxes', [(sx + dx, 3.2, 0.72 + k * 0.7, 0.45, 0.38, 0.34) for sx in (-5.0, 5.0) for k in range(3) for dx in (-0.7, 0.0, 0.7) if (k + int(dx * 3)) % 3],
     mat('cardboard', (0.55, 0.40, 0.24), rough=0.85), r)
for k, x_ in enumerate((-3.5, 0.0, 3.5)):
    f3d.area('facl%d' % k, FAC.p(x_, 0.6, 4.0), 170, 2.5, target=FAC.p(x_, 0.6, 0), color=(0.96, 0.98, 1.0))
    box('faclamp%d' % k, (1.8, 0.3, 0.05), FAC.p(x_, 0.6, 4.17), mat('lampw', (1, 1, 0.96), emit=2.5), None, bevel=0)
f3d.area('facfront', FAC.p(0.8, 3.4, 2.4), 90, 2.0, target=FAC.p(0, 0.6, 1.4), color=(1.0, 0.92, 0.82))

# ---------------------------------------------------------------- the trophy (Kanu video)
_ks = open(os.path.join(BASE, 'videi', 'kanu', 'kanu_sc.py'), encoding='utf-8').read()
exec(compile(_ks[_ks.index('def fa_cup(name):'):_ks.index('def clipboard(')], 'kanu_cup', 'exec'))


def sitter(pre, actor, f0, f1, cx, sy, wheel):
    """somebody in the front of the car: sy = -0.36 at the wheel (right-hand drive), +0.36 the passenger"""
    a = A(pre, actor, CARS, f0, f1)
    for fr in (f0 - 2, f1 + 2):
        a.at(fr, cx(fr) + SEATX, LANE + sy, PI / 2, z=SEATZ, kind='LINEAR')
    a.play('sit_chair_idle_neutral_01', f0 - 30, f1 + 10)
    if wheel:
        for side, sg in (('L', 1), ('R', -1)):
            a.reach(side, f0 - 1, f1 + 1, lambda fr, sg=sg: CARS.p(cx(fr) + 0.085, LANE + sy + sg * 0.155, 1.035),
                    pole=(-0.2, sg * 0.7, -0.8), hand_dir=(0.6, 0, 0.8), hand_up=(-0.8, 0, 0.6), curl=0.9)
    return a


# =================================================================== ACT 1: THE HOOK (shots 1-6)
HK = (6.0, 6.3)
# 1  I had to be subbed off after sixty minutes (he sprints straight at the camera)
sh = S(1, 36, NL, 'nlcar', 'sunN')
f0, f1 = C[1]
v1 = A('v1', 'vst', NL, f0, f1)
p1 = go(v1, f0 - 8, f1 + 12, (0.0, -9.0), (0, 1), 'run_fast_01')
ankle_tag(v1, f0 + 5)
face(v1, f0, 'stern')
squad('n1', NL, f0, f1, [(-1.9, -13.5, 0.3), (1.7, -16.5, -0.3)], 'stock0')
squad('o1', NL, f0, f1, [(-0.8, -19.0, 0.1)], 'opw', k0=4)
cam(sh, (0.6, p1(f0)[1] + 4.4, 1.12), (0.6, p1(f1)[1] + 3.4, 1.22), (0, p1(f0)[1], 1.30), (0, p1(f1)[1], 1.36), hh=1.4, fstop=5.6, ease=0.0)

# 2-3  ...because of a police tag on my ankle / I'm Jamie Vardy
f3d.collection('act_hk')
a0, a1 = C[2][0], C[3][1]
v2 = stand('v2', 'vst', NL, a0, a1, HK[0], HK[1], 0.0, 'idle_breathe_01')
ankle_tag(v2, a0 + 10)
v2.look(target(NL, HK[0] - 0.30, HK[1] - 1.6, 1.62, 'tg_c3'), [(a0, 0.0), (C[3][0] - 4, 0.0), (C[3][0] + 4, 0.7), (a1, 0.7)])
face(v2, a0, 'stern'); face(v2, C[3][0], 'neutral')
talk(v2, 3.28, 4.08)
fill('hk_fill', NL, (HK[0] - 1.6, HK[1] - 2.2, 1.9), (HK[0], HK[1], 1.6), 220, 2.0)
AK2 = bp(v2, a0 + 10, 'R Foot', 0.07)
sh = S(2, 30, NL, 'act_hk', 'nlcar', 'sunB')
cam(sh, (AK2[0] - 0.98, AK2[1] - 0.78, 0.32), (AK2[0] - 0.50, AK2[1] - 0.40, 0.21), AK2, hh=0.5, fstop=4.0, ease=0.1)
sh = S(3, 28, NL, 'act_hk', 'nlcar', 'sunS')
cam(sh, (HK[0] - 0.32, HK[1] - 1.28, 1.64), (HK[0] - 0.25, HK[1] - 1.08, 1.65), hp(v2, C[3][0] + 8), hh=0.8, fstop=2.8)

# 4  ...and if I missed my curfew I'd be arrested (sprint, from the side)
sh = S(4, 40, NL, 'nlcar', 'sunA')
f0, f1 = C[4]
v4 = A('v4', 'vst', NL, f0, f1)
p4 = go(v4, f0 - 8, f1 + 12, (-2.0, -6.5), (0, 1), 'run_fast_01')
ankle_tag(v4, f0 + 3)
face(v4, f0, 'stern')
track(sh, p4, (4.4, 1.9, 1.15), (4.4, 1.6, 1.22), 1.22, hh=1.5, fstop=5.6)

# 5  eight years later I broke a record
CEL = (-31.0, -16.0)
sh = S(5, 40, GR, 'sunB')
f0, f1 = C[5]
k5 = stand('k5', 'vardy', GR, f0, f1, CEL[0], CEL[1], -PI / 2, 'cheer_04', pre=58)
face(k5, f0, 'joy')
squad('m5', GR, f0, f1, [((-25.5, -12.5), (-1, -0.45)), ((-25.0, -20.5), (-1, 0.5))], 'lei0', clip='run_neutral_01')
fill('k5_fill', GR, (-34.0, -14.0, 2.0), (CEL[0], CEL[1], 1.7), 260, 2.0)
cam(sh, (-35.4, -14.9, 1.12), (-34.8, -15.2, 1.25), (CEL[0], CEL[1], 1.50), hh=1.3, fstop=5.6)
# 6  ...no Premier League striker had ever touched (slow motion)
sh = S(6, 30, GR, 'sunB')
f0, f1 = C[6]
k6 = A('k6', 'vardy', GR, f0, f1)
k6.at(f0, CEL[0], CEL[1], -PI / 2); k6.play('cheer_04', f0 - 8, f1 + 10, speed=0.22, offset=92)
face(k6, f0, 'joy')
fill('k6_fill', GR, (-33.6, -14.6, 2.0), (CEL[0], CEL[1], 1.7), 240, 2.0)
cam(sh, (-32.35, -16.55, 1.56), (-32.42, -15.75, 1.62), hp(k6, f0 + 30, 0.03), hh=0.5, fstop=2.8, ease=0.3)
glatko.punch(sh, F(8.90), amount=1.07)

# =================================================================== ACT 2: NOBODY WANTED ME (shots 7-11)
# 7  but back then, nobody wanted me
sh = S(7, 34, NL, 'sunS')
f0, f1 = C[7]
b7 = stand('b7', 'boy', NL, f0, f1, -6.0, -2.0, 0.5, 'idle_neutral_02')
b7.look(target(NL, -5.6, -3.2, 0.5, 'tg_b7'), [(f0, 0.45), (f1, 0.45)])
face(b7, f0, 'sad')
fill('b7_fill', NL, (-4.2, -3.6, 1.8), (-6.0, -2.0, 1.4), 200, 2.0)
cam(sh, (-4.5, -4.5, 1.22), (-5.25, -4.85, 1.28), hp(b7, f0 + 10, -0.10), hh=1.0, fstop=4.0)

# 8-10  at sixteen, Sheffield Wednesday ... let me go. They said I was too small.
f3d.collection('act_o1')
a0, a1 = C[8][0], C[10][1]
fill('o1_fill', OFF, (-1.6, -0.4, 1.9), (0, 1.6, 1.25), 60, 1.5)
fill('o1_fill2', OFF, (2.0, -1.4, 1.9), (0.4, 0.2, 1.5), 60, 1.5)
co = A('co', 'coach', OFF, a0, a1)
co.at(a0, 0.0, 1.76, 0.0, z=0.02); co.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
BS = (0.50, 0.05)
bo = stand('bo', 'boy', OFF, a0, a1, BS[0], BS[1], PI - 0.15)
co.look(target(OFF, BS[0], BS[1], 1.50, 'tg_bo'), [(a0, 0.5), (a1, 0.5)])
bo.look(target(OFF, 0.0, 1.76, 1.25, 'tg_co'), [(a0, 0.5), (F(13.3), 0.5), (F(13.8), 0.0)])
bo.look(target(OFF, 0.42, 0.75, 0.55, 'tg_bod'), [(a0, 0.0), (F(13.3), 0.0), (F(13.8), 0.45), (a1, 0.45)])
chat(co, C[8][0], C[8][1]); face(co, C[9][0], 'stern'); chat(co, C[10][0], C[10][1], 'stern', 'talk')
face(bo, a0, 'neutral'); face(bo, F(12.3), 'neutral'); face(bo, F(12.8), 'sad')
sh = S(8, 56, OFF, 'act_o1')
cam(sh, (4.0, 0.15, 1.45), (3.7, 0.35, 1.46), (0.25, 0.80, 1.20), hh=1.0, fstop=6.5)
sh = S(9, 30, OFF, 'act_o1')
hb = hp(bo, C[9][0] + 10)
cam(sh, (-0.28, 1.22, hb[2] + 0.03), (-0.20, 1.08, hb[2] + 0.03), hb, hh=0.8, fstop=2.8)
sh = S(10, 30, OFF, 'act_o1')
cam(sh, (-0.50, 0.26, 1.34), (-0.40, 0.40, 1.35), hp(co, C[10][0] + 14), hh=0.8, fstop=2.8)

# 11  I stopped playing football for almost a year (the ball stays, he walks away)
sh = S(11, 36, NL, 'sunB')
f0, f1 = C[11]
sets.ball(NL, (3.0, -2.0, 0.11))
b11 = A('b11', 'boyc', NL, f0, f1)
go(b11, f0 - 8, f1 + 12, (3.5, -0.9), (0.25, 1), 'walk_slow_01')
cam(sh, (2.3, -3.7, 0.30), (2.6, -3.2, 0.36), (3.2, -0.6, 0.72), (3.5, 0.6, 0.78), hh=0.8, fstop=8.0)

# =================================================================== ACT 3: STOCKSBRIDGE AND THE FACTORY (shots 12-18)
# 12  then Stocksbridge Park Steels offered me
sh = S(12, 38, NL, 'sunA')
f0, f1 = C[12]
v12 = A('v12', 'vst', NL, f0, f1)
p12 = go(v12, f0 - 8, f1 + 12, (-9.0, 2.5), (1, -0.45), 'run_neutral_01')
face(v12, f0, 'smile', 0.4)
squad('n12', NL, f0, f1, [(-12.5, -3.0, 1.2), (-15.0, 1.5, 1.4)], 'stock0')
track(sh, p12, (2.9, -2.6, 1.15), (2.5, -2.3, 1.20), 1.40, hh=1.3, fstop=5.0)
# 13  thirty pounds a week
sh = S(13, 28, NL, 'sunS')
f0, f1 = C[13]
v13 = stand('v13', 'vst', NL, f0, f1, 2.0, -3.0, 0.3)
c13 = frn((2.0, -3.0), 0.3, 1.15, 0.12, 1.64)
v13.look(target(NL, c13[0], c13[1], 1.62, 'tg_c13'), [(f0, 0.7), (f1, 0.7)])
face(v13, f0, 'smile', 0.4); face(v13, f0 + 8, 'smile')
fill('v13_fill', NL, (3.6, -5.0, 1.9), (2.0, -3.0, 1.6), 220, 2.0)
cam(sh, c13, frn((2.0, -3.0), 0.3, 0.98, 0.10, 1.65), hp(v13, f0 + 8), hh=0.8, fstop=2.8)
glatko.punch(sh, F(18.80), amount=1.07)


# 14-15  by day I worked in a factory, making carbon-fibre parts
def worker(pre, f0, f1):
    a = stand(pre, 'vcas', FAC, f0, f1, 0.0, 0.64, PI)
    for side, sg in (('R', 1), ('L', -1)):                  # he faces +Y, so his right hand is on the +X side
        a.reach(side, f0 - 1, f1 + 1, FAC.p(sg * 0.35, 0.93, 0.985), pole=(sg * 0.7, -0.6, -0.3), hand_dir=(0, 1, -0.05),
                hand_up=(0, 0, 1), curl=0.30)
    return a


f3d.collection('act_f1')
a0, a1 = C[14][0], C[15][1]
vf = worker('vf', a0, a1)
vf.look(target(FAC, 0.0, 1.05, 0.95, 'tg_sheet'), [(a0, 0.5), (a1, 0.5)])
face(vf, a0, 'neutral')
sh = S(14, 44, FAC, 'act_f1')
cam(sh, (1.9, 3.5, 1.78), (1.3, 3.1, 1.66), (0.0, 0.75, 1.18), hh=1.0, fstop=5.6)
sh = S(15, 30, FAC, 'act_f1')
cam(sh, (0.55, 1.95, 1.50), (0.40, 1.74, 1.52), hp(vf, C[15][0] + 10), hh=0.8, fstop=2.8)

# 16  by night I scored goals
sh = S(16, 40, NL, 'sunS')
f0, f1 = C[16]
v16 = stand('v16', 'vst', NL, f0, f1, -3.0, 1.0, 0.0, 'cheer_02', pre=40)
face(v16, f0, 'joy')
squad('m16', NL, f0, f1, [((-9.5, 3.4), (1, -0.3)), ((3.6, 3.6), (-1, -0.35))], 'stock0', clip='run_neutral_01')
cam(sh, (-2.3, -3.3, 1.02), (-2.75, -2.75, 1.15), (-3.0, 1.0, 1.50), hh=1.3, fstop=5.6)
# 17  and I honestly thought that was as far
sh = S(17, 28, NL, 'sunS')
f0, f1 = C[17]
v17 = stand('v17', 'vst', NL, f0, f1, 4.0, 2.0, 0.2, 'idle_neutral_02')
v17.look(target(NL, 1.0, -8.0, 1.5, 'tg_c17'), [(f0, 0.5), (f1, 0.5)])
face(v17, f0, 'smile', 0.3); face(v17, f0 + 14, 'neutral')
fill('v17_fill', NL, (5.4, 0.0, 1.9), (4.0, 2.0, 1.6), 200, 2.0)
cam(sh, frn((4.0, 2.0), 0.2, 1.30, -0.35, 1.62), frn((4.0, 2.0), 0.2, 1.15, -0.10, 1.64), hp(v17, f0 + 12), hh=0.7, fstop=2.8)
# 18  ...as I'd ever go (the little ground)
sh = S(18, 46, NL, 'nlcar', 'sunS')
f0, f1 = C[18]
v18 = stand('v18', 'vst', NL, f0, f1, 0.0, 3.0, 0.0, 'idle_neutral_02')
squad('n18', NL, f0, f1, [(-4.0, 0.5, 0.8), (3.5, -1.0, -0.6)], 'stock0')
cam(sh, (-7.0, -9.0, 2.7), (-5.2, -8.2, 2.3), (0.0, 6.0, 2.1), hh=1.0, dof=False)

# =================================================================== ACT 4: ONE NIGHT (shots 19-26)
# 19  then one night
sh = S(19, 40, CARS)
f0, f1 = C[19]
v19 = A('v19', 'vcas', CARS, f0, f1)
p19 = go(v19, f0 - 8, f1 + 12, (-27.0, 6.2), (1, 0), 'walk_neutral_01', z=PZ)
face(v19, f0, 'neutral')
fill('n19_fill', CARS, (-24.6, 3.4, 2.4), (-25.6, 6.2, 1.5), 320, 2.5)
track(sh, p19, (2.3, -2.7, 1.50), (2.0, -2.5, 1.55), 1.52, hh=1.2, fstop=4.0)
# 20  changed everything
sh = S(20, 30, CARS)
f0, f1 = C[20]
v20 = stand('v20', 'vcas', CARS, f0, f1, -22.0, 6.2, PI / 2, z=PZ)
v20.look(target(CARS, -20.4, 4.6, 1.66, 'tg_c20'), [(f0, 0.0), (f0 + 9, 0.7), (f1, 0.7)])
face(v20, f0, 'neutral'); face(v20, f0 + 6, 'neutral'); face(v20, f0 + 14, 'stern')
fill('n20_fill', CARS, (-20.2, 4.2, 2.2), (-22.0, 6.2, 1.6), 240, 2.0)
cam(sh, (-20.55, 5.15, 1.72), (-20.80, 5.35, 1.73), hp(v20, f0 + 16), hh=0.7, fstop=2.8)
glatko.punch(sh, F(27.22), amount=1.06)
# 21  I stepped in to defend a friend
sh = S(21, 34, CARS)
f0, f1 = C[21]
fr21 = stand('fr21', 'friend', CARS, f0, f1, -17.2, 6.95, PI / 2, 'idle_neutral_02', z=PZ)
face(fr21, f0, 'surprised_shut', 0.6)
v21 = A('v21', 'vcas', CARS, f0, f1)
go(v21, f0 - 8, f1 + 12, (-18.6, 6.0), (1, 0), 'walk_fast_01', z=PZ)
face(v21, f0, 'stern')
fill('n21_fill', CARS, (-14.6, 4.4, 2.4), (-17.0, 6.4, 1.6), 340, 2.5)
cam(sh, (-13.1, 6.30, 1.52), (-13.5, 6.36, 1.55), (-17.0, 6.42, 1.56), hh=1.0, fstop=5.6)

# 22-23  ...and walked away with a conviction
f3d.collection('act_o2')
a0, a1 = C[22][0], C[23][1]
fill('o2_fill', OFF, (-1.6, -0.4, 1.9), (0, 1.6, 1.25), 60, 1.5)
fill('o2_fill2', OFF, (2.0, -1.4, 1.9), (0.4, 0.2, 1.6), 60, 1.5)
ck = A('ck', 'clerk', OFF, a0, a1)
ck.at(a0, 0.0, 1.76, 0.0, z=0.02); ck.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
vo = stand('vo', 'vcas', OFF, a0, a1, BS[0], BS[1], PI - 0.15)
ck.look(target(OFF, BS[0], BS[1], 1.66, 'tg_vo'), [(a0, 0.5), (a1, 0.5)])
chat(ck, a0, C[22][1], 'stern', 'talk'); face(ck, C[23][0], 'stern')
vo.look(target(OFF, 0.42, 0.75, 0.55, 'tg_vod'), [(a0, 0.1), (C[23][0], 0.25), (a1, 0.5)])
face(vo, a0, 'stern', 0.6); face(vo, C[23][0], 'sad')
sh = S(22, 56, OFF, 'act_o2')
cam(sh, (3.7, 0.35, 1.46), (4.0, 0.15, 1.45), (0.25, 0.80, 1.22), hh=1.0, fstop=6.5)
sh = S(23, 30, OFF, 'act_o2')
hv = hp(vo, C[23][0] + 10)
cam(sh, (-0.30, 1.24, hv[2] + 0.02), (-0.20, 1.08, hv[2] + 0.02), hv, hh=0.7, fstop=2.8, ease=0.3)

# 24-26  six months with a tag on my ankle, and a curfew every evening
f3d.collection('act_liv')
a0, a1 = C[24][0], C[26][1]
vl = A('vl', 'vcas', LIV, a0, a1)
vl.at(a0, 2.30, 1.60, -PI / 2, z=-0.07); vl.play('sit_chair_idle_neutral_01', a0 - 30, a1 + 10)
ankle_tag(vl, a0 + 10, r=0.088, up_=0.105, front=True)
vl.look(target(LIV, CLK[0], CLK[1], CLK[2], 'tg_clk'), [(a0, 0.0), (C[26][0] - 2, 0.0), (C[26][0] + 8, 0.6), (a1, 0.6)])
face(vl, a0, 'sad', 0.7)
fill('liv_low', LIV, (1.4, 2.5, 0.9), (1.9, 1.7, 0.1), 40, 0.8)
AKL = bp(vl, a0 + 10, 'R Foot', 0.09)
sh = S(24, 30, LIV, 'act_liv')
cam(sh, (AKL[0] - 0.62, AKL[1] + 0.66, 0.34), (AKL[0] - 0.36, AKL[1] + 0.48, 0.24), AKL, hh=0.5, fstop=4.0, ease=0.1)
sh = S(25, 24, LIV, 'act_liv')
cam(sh, (0.75, 0.10, 1.55), (0.35, 0.90, 1.78), CLK, hh=0.6, fstop=5.6)
sh = S(26, 30, LIV, 'act_liv')
cam(sh, (1.12, 2.05, 1.10), (1.22, 1.95, 1.12), hp(vl, C[26][0] + 12), hh=0.7, fstop=2.8)

# =================================================================== ACT 5: ONE HOUR (shots 27-34)
# 27  so at away games
sh = S(27, 44, NL, 'sunA')
f0, f1 = C[27]
squad('s27', NL, f0, f1, [((-6.0, -6.0), (1, 0.3)), ((-2.0, -10.5), (1, 0.2)), ((3.0, -3.0), (1, 0.1))], 'stock0', clip='run_neutral_01')
squad('o27', NL, f0, f1, [((-4.5, -8.4), (1, 0.25)), ((0.8, -4.6), (1, 0.2))], 'opw', clip='run_neutral_01', k0=4)
v27 = A('v27', 'vst', NL, f0, f1)
go(v27, f0 - 8, f1 + 12, (-1.0, -7.0), (1, 0.2), 'run_neutral_01')
ankle_tag(v27, f0 + 3)
cam(sh, (9.0, -14.0, 2.2), (10.0, -13.0, 2.0), (0.0, -6.5, 1.2), (3.2, -6.0, 1.2), hh=1.2, dof=False, ease=0.0)
# 28  I played one hour
sh = S(28, 26, NL, 'board60', 'sunS')
cam(sh, (-7.0, 2.4, 1.42), (-7.5, 3.7, 1.56), (-8.0, 6.8, 1.76), hh=0.8, dof=False)
glatko.punch(sh, F(34.86), amount=1.07)
# 29  then I sprinted off (from behind, the rail and the car ahead of him)
sh = S(29, 40, NL, 'nlcar', 'board60', 'sunS')
f0, f1 = C[29]
v29 = A('v29', 'vst', NL, f0, f1)
p29 = go(v29, f0 - 8, f1 + 12, (1.0, -2.8), (0, 1), 'run_fast_01')
ankle_tag(v29, f0 + 3)
track(sh, p29, (0.9, -2.8, 0.85), (0.8, -3.5, 0.95), 1.10, hh=1.5, fstop=5.6)
# 30  jumped the fence (he is already over it, running for the car - the jump itself is never shown)
sh = S(30, 36, NL, 'nlcar', 'sunN')
f0, f1 = C[30]
v30 = A('v30', 'vst', NL, f0, f1)
p30 = go(v30, f0 - 8, f1 + 12, (1.55, 9.15), (0.08, 1), 'run_neutral_01')
ankle_tag(v30, f0 + 3)
face(v30, f0, 'stern')
fill('f30_fill', NL, (3.6, 12.3, 1.9), (1.8, 10.6, 1.4), 260, 2.0)
cam(sh, (2.9, 12.75, 1.05), (3.1, 12.6, 1.12), (p30(f0)[0], p30(f0)[1], 1.25), (p30(f1)[0], p30(f1)[1], 1.30), hh=1.3, fstop=5.6, ease=0.0)

# 31-32  my mum and dad raced me home, every single week
VD = 9.0
f3d.collection('act_drive')
a0, a1 = C[31][0], C[32][1]
cxd = lambda fr: -30.0 + VD * (fr - a0) / FPS
cv = car_at('carv', a0, a1, cxd, dash=4.5)
pl_ = f3d.area('carv_pl', (0.42, 0.30, 1.00), 30, 0.35, color=(1.0, 0.80, 0.55), target=(-0.45, 0.36, 1.30))
pl_.parent = cv
dd = sitter('dd', 'dad', a0, a1, cxd, SEATY, True)
vd = sitter('vd', 'vst', a0, a1, cxd, 0.36, False)
face(dd, a0, 'stern'); face(vd, a0, 'stern')
sh = S(31, 40, CARS, 'act_drive')
f0, f1 = C[31]
cam(sh, (cxd(f0) + 9.0, 0.1, 1.10), (cxd(f1) + 6.0, 0.3, 1.15), (cxd(f0), LANE, 1.05), (cxd(f1), LANE, 1.05), hh=0.8, dof=False, ease=0.0)
sh = S(32, 22, CARS, 'act_drive')
f0, f1 = C[32]
cam(sh, (cxd(f0) + 1.36, LANE + 0.44, 1.33), (cxd(f1) + 1.26, LANE + 0.40, 1.33), (cxd(f0) + SEATX, LANE + 0.36, 1.33), (cxd(f1) + SEATX, LANE + 0.36, 1.33),
    hh=0.3, fstop=2.8, ease=0.0)

# 33  but in that one hour (the ball drops at his feet)
BD = (-4.0, -6.0)
sh = S(33, 40, NL, 'sunS')
f0, f1 = C[33]
v33 = stand('v33', 'vst', NL, f0, f1, BD[0], BD[1], 0.0, 'idle_breathe_01', pre=20)
ankle_tag(v33, f0 + 4)
bl = sets.ball(NL, (0, 0, 0.11)); show_between(bl, f0, f1)
BXY = (BD[0] + 0.10, BD[1] - 0.62)
with interp('LINEAR'):
    for dt_, z_ in ((0.0, 2.6), (0.14, 1.9), (0.30, 0.9), (0.42, 0.11), (0.53, 0.34), (0.64, 0.42), (0.75, 0.34), (0.86, 0.11), (1.3, 0.11)):
        key(bl, 'location', F(39.52 + dt_), NL.p(BXY[0], BXY[1], z_))
        key(bl, 'rotation_euler', F(39.52 + dt_), (dt_ * 5.0, 0, dt_ * 1.3))
v33.look(target(NL, BXY[0], BXY[1], 0.4, 'tg_ball'), [(f0, 0.3), (f1, 0.6)])
cam(sh, (BD[0] + 1.25, BD[1] - 2.25, 0.24), (BD[0] + 1.10, BD[1] - 2.05, 0.28), (BXY[0], BXY[1] + 0.15, 0.62), (BXY[0], BXY[1] + 0.15, 0.48), hh=0.8, fstop=5.6)
# 34  I still scored (the shot is never shown: straight to the celebration)
sh = S(34, 36, NL, 'sunS')
f0, f1 = C[34]
v34 = stand('v34', 'vst', NL, f0, f1, -10.0, -2.0, 0.4, 'cheer_01', pre=50)
ankle_tag(v34, f0 + 4)
face(v34, f0, 'joy')
cam(sh, frn((-10.0, -2.0), 0.4, 3.6, 0.5, 0.95), frn((-10.0, -2.0), 0.4, 3.1, 0.3, 1.08), (-10.0, -2.0, 1.50), hh=1.3, fstop=5.6)
glatko.punch(sh, F(40.72), amount=1.07)

# =================================================================== ACT 6: UP THE LEAGUES (shots 35-39)
# 35  Halifax noticed
sh = S(35, 38, NL, 'sunS')
f0, f1 = C[35]
v35 = stand('v35', 'vhal', NL, f0, f1, -14.0, 2.5, 0.0, 'cheer_04', pre=58)
face(v35, f0, 'joy')
cam(sh, (-13.1, -1.3, 0.98), (-13.5, -0.8, 1.10), (-14.0, 2.5, 1.50), hh=1.3, fstop=5.6)
# 36  then Fleetwood
sh = S(36, 38, GR, 'sunA')
f0, f1 = C[36]
v36 = stand('v36', 'vfl', GR, f0, f1, 8.0, -20.0, PI / 2, 'cheer_03', pre=40)
face(v36, f0, 'joy')
cam(sh, (11.7, -19.3, 0.98), (11.2, -19.6, 1.10), (8.0, -20.0, 1.50), hh=1.3, fstop=5.6)
# 37  and at twenty-five, Leicester City
sh = S(37, 38, GR, 'sunA')
f0, f1 = C[37]
v37 = A('v37', 'vardy', GR, f0, f1)
p37 = go(v37, f0 - 8, f1 + 12, (-30.0, 2.0), (1, 0.05), 'walk_cool_01')
face(v37, f0, 'neutral'); face(v37, f0 + 20, 'smile', 0.4)
squad('m37', GR, f0, f1, [((-32.6, 3.3), (1, 0.05)), ((-33.2, 0.6), (1, 0.05))], 'lei0', clip='walk_neutral_01')
track(sh, p37, (3.0, -0.9, 1.25), (2.6, -0.8, 1.32), 1.48, hh=1.2, fstop=4.5)
# 38-39  paid one million pounds / for a non-league striker
f3d.collection('act_pr')
a0, a1 = C[38][0], C[39][1]
PR = (-20.0, 2.0)
v38 = stand('v38', 'vardy', GR, a0, a1, PR[0], PR[1], PI / 2)
v38.look(target(GR, -8.0, 2.6, 3.2, 'tg_c38'), [(a0, 0.45), (a1, 0.45)])
face(v38, a0, 'smile', 0.3); face(v38, F(44.5), 'smile', 0.8)
fill('v38_fill', GR, (-18.2, 0.4, 1.9), (PR[0], PR[1], 1.6), 220, 2.0)
sh = S(38, 28, GR, 'act_pr', 'sunA')
cam(sh, frn(PR, PI / 2, 1.20, 0.18, 1.62), frn(PR, PI / 2, 1.02, 0.12, 1.64), hp(v38, a0 + 10), hh=0.8, fstop=2.8)
glatko.punch(sh, F(44.34), amount=1.07)
sh = S(39, 36, GR, 'act_pr', 'sunB')
cam(sh, (-22.1, 0.8, 1.00), (-21.8, 3.1, 1.12), (PR[0], PR[1], 1.42), hh=1.0, fstop=5.6)

# =================================================================== ACT 7: THE DRESSING ROOM (shots 40-43)
SEAT = (0.0, 1.80)
MG = (0.75, 0.55)
f3d.collection('act_dr')
a0, a1 = C[40][0], C[41][1]
fill('dr_fill', DR, (-1.4, -2.6, 2.2), (0.3, 0.6, 1.4), 60, 2.0)
fill('dr_fill2', DR, (2.6, -1.8, 2.0), (1.0, 0.6, 1.6), 50, 1.5)
fill('dr_fill3', DR, (0.9, 0.2, 1.5), (SEAT[0], SEAT[1], 1.15), 45, 1.0)
vd1 = A('vd1', 'vardy', DR, a0, a1)
vd1.at(a0, SEAT[0], SEAT[1], 0.0, z=-0.04); vd1.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
vd1.look(target(DR, 0.0, 0.9, 0.2, 'tg_floor'), [(a0, 0.55), (a1, 0.55)])
face(vd1, a0, 'sad')
sh = S(40, 40, DR, 'act_dr')
cam(sh, (2.3, -2.0, 1.38), (1.6, -1.5, 1.30), (0.0, 1.8, 0.95), hh=1.0, fstop=5.6)
sh = S(41, 30, DR, 'act_dr')
cam(sh, (0.55, 0.72, 1.06), (0.40, 0.95, 1.10), hp(vd1, C[41][0] + 12), hh=0.6, fstop=2.8, ease=0.3)
f3d.collection('act_dr2')
b0, b1 = C[42][0], C[43][1]
fill('dr2_fill', DR, (-1.4, -2.6, 2.2), (0.3, 0.6, 1.4), 60, 2.0)
fill('dr2_fill2', DR, (2.6, -1.8, 2.0), (1.0, 0.6, 1.6), 50, 1.5)
fill('dr2_fill3', DR, (-0.6, 1.5, 1.5), (MG[0], MG[1], 1.6), 45, 1.0)
vd2 = A('vd2', 'vardy', DR, b0, b1)
vd2.at(b0, SEAT[0], SEAT[1], 0.0, z=-0.04); vd2.play('sit_chair_idle_neutral_01', b0 - 40, b1 + 10)
vd2.look(target(DR, MG[0], MG[1], 1.66, 'tg_mg'), [(b0, 0.6), (b1, 0.6)])
face(vd2, b0, 'sad', 0.7); face(vd2, C[43][0], 'sad', 0.4); face(vd2, C[43][0] + 8, 'smile', 0.5)
mg = stand('mg', 'harry', DR, b0, b1, MG[0], MG[1], hdto(MG, SEAT))
mg.look(target(DR, SEAT[0], SEAT[1], 1.22, 'tg_vd'), [(b0, 0.6), (b1, 0.6)])
chat(mg, b0, C[42][1], 'neutral', 'talk'); face(mg, C[43][0], 'smile', 0.5)
sh = S(42, 32, DR, 'act_dr2')
cam(sh, (0.10, 1.42, 1.12), (0.16, 1.34, 1.14), hp(mg, b0 + 10), hh=0.8, fstop=2.8)
sh = S(43, 30, DR, 'act_dr2')
cam(sh, (0.44, 0.92, 1.40), (0.36, 1.02, 1.37), hp(vd2, C[43][0] + 8), hh=0.6, fstop=2.8)

# =================================================================== ACT 8: ELEVEN IN A ROW (shots 44-50)
# 44  because in 2015
sh = S(44, 38, GR, 'sunN')
f0, f1 = C[44]
k44 = A('k44', 'vardy', GR, f0, f1)
p44 = go(k44, f0 - 8, f1 + 12, (-22.0, -22.0), (0.3, 1), 'run_neutral_01')
face(k44, f0, 'stern')
squad('o44', GR, f0, f1, [((-24.2, -23.5), (0.3, 1))], 'opw', clip='run_neutral_01', k0=3)
track(sh, p44, (1.9, 3.5, 1.15), (1.6, 3.1, 1.20), 1.40, hh=1.4, fstop=5.0)
# 45  I scored
sh = S(45, 38, GR, 'sunN')
f0, f1 = C[45]
k45 = stand('k45', 'vardy', GR, f0, f1, -12.0, -30.0, PI, 'cheer_01', pre=50)
face(k45, f0, 'joy')
cam(sh, (-11.3, -26.4, 0.98), (-11.7, -27.0, 1.10), (-12.0, -30.0, 1.50), hh=1.3, fstop=5.6)
glatko.punch(sh, F(52.90), amount=1.07)
# 46  and again
sh = S(46, 38, GR, 'sunA')
f0, f1 = C[46]
k46 = stand('k46', 'vardy', GR, f0, f1, 10.0, -28.0, PI / 2 + 0.3, 'cheer_04', pre=70)
face(k46, f0, 'joy')
cam(sh, frn((10.0, -28.0), PI / 2 + 0.3, 3.3, 1.3, 1.00), frn((10.0, -28.0), PI / 2 + 0.3, 3.0, 0.7, 1.10), (10.0, -28.0, 1.50), hh=1.3, fstop=5.6)
# 47  and again
sh = S(47, 38, GR, 'sunB')
f0, f1 = C[47]
k47 = stand('k47', 'vardy', GR, f0, f1, -8.0, 20.0, -PI / 2, 'cheer_02', pre=46)
face(k47, f0, 'joy')
cam(sh, (-11.7, 20.7, 1.00), (-11.2, 20.3, 1.15), (-8.0, 20.0, 1.50), hh=1.3, fstop=5.6)

f3d.collection('fansL')
FL = fans('fl', C[48][0], C[55][1], (-19.6, -18.7, -17.8, -16.9, -16.0, -15.1, -14.2, -13.3, -12.4))
for a_ in FL:
    lice.expr(a_, C[48][0], 'smile')
fill('fl_fill', GR, (-36.0, -16.0, 2.3), (FANX, -16.0, 1.5), 240, 3.5)
# 48  eleven Premier League games in a row (in front of the fans)
sh = S(48, 40, GR, 'fansL', 'sunA')
f0, f1 = C[48]
k48 = stand('k48', 'vardy', GR, f0, f1, CEL[0], CEL[1], -PI / 2, 'cheer_02', pre=40)
cam(sh, (-25.8, -14.7, 1.12), (-26.7, -15.0, 1.25), (-32.6, -16.0, 1.75), hh=1.3, fstop=8.0)
glatko.punch(sh, F(54.92) + 2, amount=1.06)
# 49  Ruud van Nistelrooy's record (slow motion)
sh = S(49, 30, GR, 'sunB')
f0, f1 = C[49]
k49 = A('k49', 'vardy', GR, f0, f1)
k49.at(f0, CEL[0], CEL[1], -PI / 2); k49.play('cheer_01', f0 - 8, f1 + 10, speed=0.25, offset=60)
face(k49, f0, 'joy')
fill('k49_fill', GR, (-33.6, -17.2, 2.0), (CEL[0], CEL[1], 1.7), 240, 2.0)
cam(sh, (-32.30, -15.35, 1.58), (-32.42, -16.15, 1.63), hp(k49, f0 + 15, 0.03), hh=0.5, fstop=2.8, ease=0.3)
# 50  ...was gone (team-mates arrive)
sh = S(50, 40, GR, 'fansL', 'sunA')
f0, f1 = C[50]
k50 = stand('k50', 'vardy', GR, f0, f1, CEL[0], CEL[1], -PI / 2 - 0.5, 'cheer_04', pre=58)
face(k50, f0, 'joy')
squad('m50', GR, f0, f1, [((-24.5, -11.5), (-1, -0.55)), ((-24.0, -16.5), (-1, 0.05))], 'lei0', clip='run_neutral_01')
cam(sh, (-27.5, -19.6, 0.70), (-28.2, -19.0, 0.82), (CEL[0], CEL[1], 1.40), hh=1.3, fstop=6.5)

# =================================================================== ACT 9: THE MATE (shots 51-52)
# 51  send this to the mate who thinks
sh = S(51, 28, GR, 'sunS')
f0, f1 = C[51]
TP = (-20.0, -6.0)
k51 = stand('k51', 'vardy', GR, f0, f1, TP[0], TP[1], 0.0)
c51 = frn(TP, 0.0, 1.12, 0.12, 1.63)
k51.look(target(GR, c51[0], c51[1], 1.62, 'tg_c51'), [(f0, 0.7), (f1, 0.7)])
face(k51, f0, 'smile', 0.5)
talk(k51, 58.74, 59.70, 'smile', 'smile_talk')
fill('k51_fill', GR, (TP[0] + 1.4, TP[1] - 2.2, 1.9), (TP[0], TP[1], 1.6), 220, 2.0)
cam(sh, c51, frn(TP, 0.0, 0.96, 0.10, 1.64), hp(k51, f0 + 8), hh=0.8, fstop=2.8)
glatko.punch(sh, F(59.12), amount=1.06)
# 52  ...it's too late for him (the lad at the factory bench looks up)
f3d.collection('act_f2')
f0, f1 = C[52]
vf2 = worker('vf2', f0, f1)
vf2.look(target(FAC, 0.0, 1.05, 0.95, 'tg_sheet2'), [(f0, 0.5), (f0 + 8, 0.5), (f0 + 16, 0.0)])
vf2.look(target(FAC, -0.42, 1.85, 1.54, 'tg_c52'), [(f0, 0.0), (f0 + 8, 0.0), (f0 + 16, 0.6), (f1, 0.6)])
face(vf2, f0, 'neutral'); face(vf2, f0 + 12, 'neutral'); face(vf2, f0 + 20, 'smile', 0.5)
sh = S(52, 30, FAC, 'act_f2')
cam(sh, (-0.50, 1.95, 1.52), (-0.38, 1.76, 1.54), hp(vf2, f0 + 18), hh=0.8, fstop=2.8)

# =================================================================== ACT 10: CHAMPIONS (shots 53-60)
# 53  that season everyone tipped Leicester for relegation
sh = S(53, 46, GR, 'sunA')
f0, f1 = C[53]
squad('r53', GR, f0, f1, [((2, -16), (-1, 0.5)), ((8, -6), (-1, 0.3)), ((-22, -12), (1, 0.6)), ((-12, 2), (0.4, -1))], 'lei0')
squad('q53', GR, f0, f1, [((-4, -4), (-1, 0.2)), ((-16, -2), (1, 0.4))], 'opr', k0=5)
cam(sh, (24, -36, 13.5), (21.0, -32.5, 12.4), (-10, 4, 1.5), hh=1.2, dof=False)
# 54  and somehow we
sh = S(54, 36, GR, 'sunS')
f0, f1 = C[54]
k54 = stand('k54', 'vardy', GR, f0, f1, 0.0, -10.0, 0.0, 'cheer_01', pre=44)
face(k54, f0, 'joy')
for k_, (x_, cl_) in enumerate(((-1.0, 'cheer_02'), (1.0, 'cheer_04'))):
    e_ = stand('e54_%d' % k_, EX[k_ + 1], GR, f0, f1, x_, -9.25, 0.0, cl_, pre=30 + k_ * 23, kit='lei0')
    lice.expr(e_, f0, 'joy')
cam(sh, (0.35, -17.2, 0.98), (0.20, -16.3, 1.10), (0.0, -10.0, 1.45), hh=1.3, fstop=8.0)
# 55  won the Premier League
sh = S(55, 40, GR, 'fansL', 'sunA')
cam(sh, (-34.3, -14.4, 1.42), (-34.5, -15.2, 1.46), (-38.2, -16.1, 1.58), hh=1.2, fstop=5.6)
glatko.punch(sh, F(63.88), amount=1.06)

# 56-60  I lifted the trophy on the same legs and the same ankle. Only this time there was no tag.
f3d.collection('act_cup')
a0, a1 = C[56][0], C[60][1]
SXY = (5.0, -38.0)
CUP_Z, CUP_T = 1.91, 2.6
kc = stand('kc', 'vardy', GR, a0, a1, SXY[0], SXY[1], PI, 'idle_neutral_02')
cu = fa_cup('pl_cup'); cs_ = empty('pl_cup_s'); cu.parent = cs_; show_between(cs_, a0, a1)
m_gold = mat('cupgold', (0.95, 0.70, 0.20), metal=1.0, rough=0.28)
cyl('pl_cupcrown', 0.062, 0.05, (0, 0, 0.605), m_gold, cu, seg=24, r2=0.075)
sphere('pl_cuporb', 0.028, (0, 0, 0.655), m_gold, cu, seg=14)
cz = lambda fr: CUP_Z + 0.03 * math.sin((fr - a0) * 0.20)
for fr in range(a0 - 2, a1 + 3, 3):
    key(cu, 'location', fr, GR.p(SXY[0], SXY[1] + 0.06, cz(fr)))
for side, sg in (('R', 1), ('L', -1)):                      # both hands round the base and the stem, fingers up, palms facing each other
    kc.reach(side, a0 - 2, a1 + 1, lambda fr, sg=sg: tuple(Vector(GR.p(SXY[0] + sg * 0.085, SXY[1] + 0.06, cz(fr) + 0.05))),
             pole=(sg * 0.9, 0.3, -0.3), hand_dir=(0, 0, 1), hand_up=(0, -1, 0), curl=0.55)
kc.look(target(GR, SXY[0], SXY[1] + 0.6, 2.3, 'tg_kc'), [(a0, 0.4), (C[59][0] - 4, 0.4), (C[59][0] + 6, 0.0)])
face(kc, a0, 'joy')
for k_, (x_, cl_) in enumerate(((-1.6, 'cheer_02'), (1.6, 'claphands_01'))):
    e_ = stand('e56_%d' % k_, EX[k_ + 4], GR, a0, a1, SXY[0] + x_, SXY[1] - 1.3, PI, cl_, pre=30 + k_ * 23, kit='lei0')
    lice.expr(e_, a0, 'joy')
fill('cup_fill', GR, (SXY[0] - 1.6, SXY[1] + 3.0, 2.0), (SXY[0], SXY[1], 1.9), 300, 2.0)
fill('cup_low', GR, (SXY[0] + 1.6, SXY[1] + 1.4, 0.8), (SXY[0], SXY[1], 0.3), 160, 1.2)
AKC = bp(kc, C[58][0] + 5, 'R Foot', 0.08)                 # he faces +Y, so his right leg is on the +X side
sh = S(56, 40, GR, 'act_cup', 'sunN')
cam(sh, (SXY[0] + 0.45, SXY[1] + 3.1, 0.92), (SXY[0] + 0.30, SXY[1] + 2.6, 1.05), (SXY[0], SXY[1], 1.82), hh=1.2, fstop=5.6)
glatko.punch(sh, F(65.02), amount=1.07)
sh = S(57, 40, GR, 'act_cup', 'sunN')
cam(sh, (SXY[0] + 0.35, SXY[1] + 2.4, 1.30), (SXY[0] + 0.35, SXY[1] + 2.1, 0.72), (SXY[0], SXY[1], 1.55), (SXY[0], SXY[1], 0.52), hh=0.6, fstop=4.0, ease=0.2)
sh = S(58, 34, GR, 'act_cup', 'sunA')
cam(sh, (AKC[0] + 1.25, AKC[1] + 0.95, 0.46), (AKC[0] + 0.85, AKC[1] + 0.62, 0.30), AKC, hh=0.6, fstop=4.0, ease=0.1)
sh = S(59, 28, GR, 'act_cup', 'sunN')
cam(sh, (SXY[0] - 0.30, SXY[1] + 1.25, 1.58), (SXY[0] - 0.22, SXY[1] + 1.05, 1.61), hp(kc, C[59][0] + 10), hh=0.7, fstop=2.8)
sh = S(60, 28, GR, 'act_cup', 'sunA')
cam(sh, (AKC[0] + 0.82, AKC[1] + 0.66, 0.27), (AKC[0] + 0.50, AKC[1] + 0.40, 0.20), AKC, hh=0.4, fstop=4.0, ease=0.1)

# =================================================================== blinks (after every expression key), output
for a_ in ACTORS:
    if getattr(a_, '_faceplan', None) is not None and (a_.f1 - a_.f0) > 24:
        lice.blinks(a_, a_.f0, a_.f1, seed=len(a_.name) * 7 + a_.f0)

RENDER = os.path.join(BASE, 'render')
AUDIO = os.path.join(BASE, 'glas', NAME + '_mix.wav')
MULT = 2


def render_final(only=None, preview=False):
    tag = 'prev' if preview else 'final60'
    prog = os.path.join(RENDER, 'progress_v_%s.txt' % tag)
    open(prog, 'w').write('start\n')
    if preview:
        scene.render.resolution_percentage = 30
        scene.eevee.taa_render_samples = 8
    else:
        scene.render.resolution_percentage = 100
        scene.eevee.taa_render_samples = int(os.environ.get('K_SMP', '16'))
    m = 1 if preview else MULT
    clips = f3d.render_shots(os.path.join(RENDER, NAME + '_shots_' + tag), only or list(f3d.SHOTS), prog, mult=m, blur=not preview)
    open(prog, 'a').write('FINAL DONE\n')
    return clips


# only the actors that live inside a shot are evaluated when it renders; the sky is dimmed for the night and evening shots
for a_ in ACTORS:
    os_ = set([a_.root]) | set(a_.root.children_recursive)
    for o_ in bpy.data.objects:
        if o_.name.startswith(a_.name + '_'):
            os_.add(o_); os_ |= set(o_.children_recursive)
    a_._objs = list(os_)
_activate0 = f3d.activate


def _activate(idx):
    sh = _activate0(idx)
    BG.inputs['Strength'].default_value = 0.13 if idx in NIGHT else (0.20 if idx in EVENING else 0.55)
    for a_ in ACTORS:
        hid = not (a_.f0 < sh.f1 and a_.f1 > sh.f0)
        for o_ in a_._objs:
            if o_.hide_render != hid:
                o_.hide_render = hid; o_.hide_viewport = hid
    return sh


f3d.activate = _activate

rb.hide_sources()
f3d.finalize()
f3d.render_setup(os.path.join(BASE, 'render', NAME + '_'), preview=bool(os.environ.get('F3D_PREVIEW')))
glatko.izgled()
f3d.activate(1)
scene.frame_set(1)
print('VARDY_BUILT frames', END, 'shots', len(f3d.SHOTS), 'objects', len(bpy.data.objects))
