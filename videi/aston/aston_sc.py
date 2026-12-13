# Aston video - scene i kadrovi (izvrsava se iz aston.py, u istom prostoru imena)
# Pravila: bez oznaka u cosku, niko ne prolazi kroz nista, likovi ostri, glavni likovi su prioritet.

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


CUTS = [0.00, 1.10, 2.28, 3.66, 5.20, 6.82, 8.50, 9.64, 11.48, 12.80, 14.28, 15.66, 17.34, 18.22, 19.30, 20.58, 21.82, 22.84, 23.48,
        24.28, 25.62, 26.78, 28.02, 29.26, 29.92, 30.58, 31.88, 33.46, 35.18, 35.98, 37.12, 38.06, 39.54, 40.40, 41.48, 42.08,
        43.16, 44.14, 44.98, 45.50, 46.08, 46.96, 48.42, 49.62, 50.30, 51.34, 52.10, 53.30, 53.84, 54.44, 55.58, 56.30, 57.44,
        58.42, 59.10, 59.94, 61.36, 62.36, 63.40, 64.52]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
NIGHT = set((1, 2, 59, 60)) | set(range(33, 43))
EVENING = set(range(43, 50))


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


def go(a, f0, f1, p0, u, clip='walk_neutral_01', blend=8, offset=0):
    """walk / run from p0 along direction u at the clip's own speed (feet don't slide). Returns pos(fr) -> (x, y)"""
    sp = rb.CLIPS['m_' + clip]['speed'] * a.height
    n = math.hypot(u[0], u[1]); u = (u[0] / n, u[1] / n)
    d = sp * (f1 - f0) / FPS
    move(a, f0, f1, p0, (p0[0] + u[0] * d, p0[1] + u[1] * d), clip, blend=blend, offset=offset)
    return lambda fr: (p0[0] + u[0] * sp * (fr - f0) / FPS, p0[1] + u[1] * sp * (fr - f0) / FPS)


def hdto(p, q):
    return math.atan2(q[0] - p[0], -(q[1] - p[1]))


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


FANS = ('dean', 'souness', 'dia_casual', 'official', 'weah', 'redknapp', 'physio', 'dia_grad', 'kitman', 'adams')
FCLIPS = ('idle_neutral_02', 'idle_look_around_01', 'idle_waiting_01', 'idle_neutral_01', 'idle_angry_01')
CHEERS = ('claphands_01', 'cheer_02', 'claphands_01', 'cheer_04', 'claphands_01')
RAILX = -37.6
FANX = -38.12


def fans(pre, f0, f1, ys, clips=FCLIPS, k0=0):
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
# ---------------------------------------------------------------- Wembley (and, with another sun, Mexico 1970)
f3d.collection('set_gr')
GR = Set('gr', (0, 0))
sets.pitch(GR)
for sy in (-1, 1):
    sets.goal(GR, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
CROWD = ((0.15, 0.16, 0.20), (0.36, 0.33, 0.30), (0.85, 0.85, 0.82), (0.42, 0.20, 0.16), (0.24, 0.30, 0.42), (0.62, 0.55, 0.42))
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
SB = (41.0, 63.0, 8.0)
f3d.collection('sb'); sets.scoreboard(GR, SB, FONT, home='ENGLAND', away='ARGENTINA', score=(0, 0), rot=-0.55)
f3d.collection('set_gr')
sun('sunA', 65, 26, 4.0, col='sunA')            # from the east (+X)
sun('sunB', -65, 26, 4.0, col='sunB')           # from the west (-X)
sun('sunS', 8, 28, 4.0, col='sunS')             # from the south (-Y)
sun('sunN', 172, 28, 4.0, col='sunN')           # from the north (+Y)
sun('sunM', -55, 52, 5.2, color=(1.0, 0.93, 0.80), col='sunM')      # Mexico: high, hard sun from the west
sun('sunME', 55, 52, 5.2, color=(1.0, 0.93, 0.80), col='sunME')     # ...and from the east

# ---------------------------------------------------------------- office (after the match)
f3d.collection('set_off')
OFF = Set('off', (200, 0))
sets.office(OFF, wall=(0.56, 0.54, 0.48), accent=(0.20, 0.24, 0.34))
box('plate', (0.50, 0.05, 0.11), OFF.p(-0.55, 0.60, 0.835), mat('platewood', (0.20, 0.11, 0.05), rough=0.4), None, bevel=0.008)
box('offceil', (9, 8, 0.1), OFF.p(0, 0, 3.45), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), None, bevel=0)
box('offfront', (9, 0.15, 3.4), OFF.p(0, -4.0, 1.7), mat('offfrontw', (0.56, 0.54, 0.48), rough=0.9), None, bevel=0)
text('platetxt', 'REFEREES', 0.075, OFF.p(-0.55, 0.572, 0.835), mat('plategold', (0.95, 0.78, 0.25), emit=0.6), None, rot=R90, font=FONT)

# ---------------------------------------------------------------- Kensington High Street at dusk
f3d.collection('set_car')
CARS = Set('car', (400, 0))
r = CARS.root
LANE = 1.8
box('road', (150, 10, 0.08), (0, 0, -0.05), pbr('asphalt', tile=3.0, fallback=(0.16, 0.16, 0.18)), r, bevel=0)
many('dashes', [(x, 0, 0.0, 2.2, 0.12, 0.012) for x in range(-70, 71, 6)], mat('roadwhite', (0.80, 0.80, 0.76), rough=0.7), r)
box('stopline', (0.30, 4.6, 0.012), (19.4, 2.5, 0.0), mat('roadwhite', (0.80, 0.80, 0.76), rough=0.7), r, bevel=0)
for sy in (-1, 1):
    box('pave', (150, 3.4, 0.14), (0, sy * 6.7, 0.02), pbr('stone_paving', tile=1.5, fallback=(0.45, 0.45, 0.46)), r, bevel=0)
    box('bwall', (150, 0.4, 13), (0, sy * 8.6, 6.5), pbr('brick_wall', tile=2.2, fallback=(0.40, 0.24, 0.18)), r, bevel=0)
    wins, lit, shops, frames = [], [], [], []
    rnd_ = random.Random(5 + sy)
    for i in range(34):
        x_ = -72 + i * 4.4
        shops.append((x_, sy * 8.38, 1.45, 3.2, 0.06, 2.1))
        frames.append((x_, sy * 8.36, 2.75, 3.6, 0.10, 0.45))
        for fl in range(3):
            for dx_ in (-1.0, 1.0):
                (lit if rnd_.random() < 0.45 else wins).append((x_ + dx_, sy * 8.38, 4.6 + fl * 2.7, 1.1, 0.06, 1.6))
    many('shop%d' % sy, shops, mat('shopglow', (1.0, 0.82, 0.55), emit=0.55), r)
    many('shopf%d' % sy, frames, mat('shopfascia', (0.10, 0.16, 0.14), rough=0.5), r)
    many('win%d' % sy, wins, mat('windark', (0.05, 0.06, 0.08), rough=0.15), r)
    many('wlit%d' % sy, lit, mat('winlit', (1.0, 0.72, 0.40), emit=0.45), r)
m_pole = mat('lamppole', (0.10, 0.11, 0.12), rough=0.5)
for i, x_ in enumerate(range(-60, 61, 20)):
    sy = 1 if i % 2 == 0 else -1
    cyl('lpole', 0.07, 6.0, (x_, sy * 5.3, 3.0), m_pole, r, seg=10)
    box('larm', (0.10, 1.6, 0.08), (x_, sy * 4.6, 6.0), m_pole, r, bevel=0)
    box('lhead', (0.30, 0.55, 0.10), (x_, sy * 3.9, 5.95), mat('lampglow', (1.0, 0.80, 0.50), emit=6.0), r, bevel=0.02)
    f3d.area('lamp%d' % i, CARS.p(x_, sy * 3.9, 5.8), 900, 1.2, color=(1.0, 0.78, 0.50), target=CARS.p(x_, sy * 2.0, 0))
# the traffic light (drivers heading +X see its face)
TLX, TLY, TLZ = 20.9, 4.35, 2.95
cyl('tlpole', 0.06, 3.5, (21.0, 4.95, 1.75), m_pole, r, seg=10)
box('tlarm', (0.08, 0.70, 0.08), (21.0, 4.65, 3.30), m_pole, r, bevel=0)
box('tlhead', (0.24, 0.32, 0.92), (TLX + 0.10, TLY, TLZ), mat('tlblack', (0.02, 0.02, 0.02), rough=0.5), r, bevel=0.03)
LAMPZ = {'R': TLZ + 0.28, 'A': TLZ, 'G': TLZ - 0.28}
LAMPC = {'R': (1.0, 0.02, 0.01), 'A': (1.0, 0.42, 0.0), 'G': (0.0, 1.0, 0.22)}
for k_, z_ in LAMPZ.items():
    cyl('tloff' + k_, 0.105, 0.02, (TLX - 0.025, TLY, z_), mat('tloff' + k_, tuple(c * 0.04 for c in LAMPC[k_]), rough=0.3), r, rot=(0, PI / 2, 0), seg=24)
    box('tlhood' + k_, (0.16, 0.25, 0.02), (TLX - 0.09, TLY, z_ + 0.12), mat('tlblack', (0.02, 0.02, 0.02), rough=0.5), r, bevel=0)
# street name plate on a low post by the lights
box('snpost1', (0.05, 0.05, 1.0), (22.6, 5.5, 0.5), m_pole, r, bevel=0)
box('snpost2', (0.05, 0.05, 1.0), (24.4, 5.5, 0.5), m_pole, r, bevel=0)
box('snplate', (2.1, 0.04, 0.42), (23.5, 5.47, 1.02), mat('snwhite', (0.92, 0.92, 0.90), rough=0.5), r, bevel=0.01)
text('sntxt', 'KENSINGTON HIGH ST W8', 0.17, (23.5, 5.445, 1.02), mat('snblack', (0.02, 0.02, 0.02)), r, rot=R90, font=FONT)
sun('sun_dusk', -120, 30, 1.1, color=(0.55, 0.66, 1.0))


def lamp_on(k_, glow_x=None, power=1.0, name='tl'):
    """the lit lens + a halo, and (glow_x = x of the car) the coloured light it throws into the car. Returns the objects."""
    c_ = LAMPC[k_]
    o1 = cyl(name + 'on' + k_, 0.105, 0.022, CARS.p(TLX - 0.03, TLY, LAMPZ[k_]), mat('tlon' + k_, c_, emit=1.9), None, rot=(0, PI / 2, 0), seg=24)
    o2 = plight(name + 'halo' + k_, CARS.p(TLX - 0.5, TLY, LAMPZ[k_]), 40 * power, c_)
    out = [o1, o2]
    if glow_x is not None:
        out.append(plight(name + 'glow' + k_, CARS.p(glow_x + 1.75, LANE - 0.10, 1.62), 170 * power, c_, r=0.25))
    return out


XS = 16.0                                                   # where the car waits at the lights
for k_ in 'RAG':
    f3d.collection('lamp' + k_); lamp_on(k_, XS)

M_CAR = lambda: mat('carpaint', (0.03, 0.10, 0.07), rough=0.25, metal=0.3)
M_INT = lambda: mat('carint', (0.30, 0.18, 0.10), rough=0.7)


def build_car(name, dash=1.2):
    """1960s saloon: root on the ground at the middle of the car, the nose towards +X, right-hand drive"""
    e = empty(name)
    mp, mi, mc, mk = M_CAR(), M_INT(), M_CHR(), M_BLK()
    box(name + 'body', (4.1, 1.62, 0.50), (0, 0, 0.55), mp, e, bevel=0.06)
    box(name + 'bonnet', (1.45, 1.56, 0.17), (1.30, 0, 0.86), mp, e, bevel=0.05)
    box(name + 'boot', (0.95, 1.56, 0.17), (-1.58, 0, 0.86), mp, e, bevel=0.05)
    for sy in (-1, 1):
        box(name + 'door', (1.80, 0.07, 0.18), (-0.25, sy * 0.775, 0.87), mp, e, bevel=0.01)
        box(name + 'pa', (0.06, 0.06, 0.60), (0.56, sy * 0.745, 1.22), mp, e, bevel=0.01, rot=(0, 0.22, 0))
        box(name + 'pb', (0.05, 0.05, 0.58), (-0.28, sy * 0.752, 1.22), mp, e, bevel=0.01)
        box(name + 'pc', (0.07, 0.06, 0.60), (-1.08, sy * 0.745, 1.22), mp, e, bevel=0.01, rot=(0, -0.18, 0))
        box(name + 'tail', (0.04, 0.22, 0.12), (-2.06, sy * 0.60, 0.72), mat('tailred', (0.9, 0.03, 0.02), emit=2.5), e, bevel=0.01)
        cyl(name + 'head', 0.10, 0.05, (2.05, sy * 0.56, 0.70), mat('headglow', (1.0, 0.92, 0.70), emit=5.0), e, rot=(0, PI / 2, 0), seg=18)
        for sx in (-1.30, 1.32):
            cyl(name + 'wh', 0.31, 0.20, (sx, sy * 0.76, 0.31), mk, e, rot=(PI / 2, 0, 0), seg=22)
            cyl(name + 'hub', 0.16, 0.21, (sx, sy * 0.76, 0.31), mc, e, rot=(PI / 2, 0, 0), seg=14)
    box(name + 'rearp', (0.07, 1.50, 0.18), (-1.10, 0, 0.87), mp, e, bevel=0.01)
    box(name + 'roof', (1.62, 1.54, 0.06), (-0.28, 0, 1.54), mp, e, bevel=0.025)
    box(name + 'dash', (0.30, 1.48, 0.18), (0.50, 0, 0.87), mi, e, bevel=0.03)
    box(name + 'seat', (0.50, 1.36, 0.14), (-0.42, 0, 0.40), mi, e, bevel=0.04)
    box(name + 'seatb', (0.12, 1.36, 0.62), (-0.72, 0, 0.80), mi, e, bevel=0.04)
    box(name + 'floor', (1.7, 1.5, 0.04), (-0.25, 0, 0.32), mk, e, bevel=0)
    box(name + 'under', (3.7, 1.50, 0.24), (0, 0, 0.20), mk, e, bevel=0)
    box(name + 'bumpf', (0.08, 1.66, 0.10), (2.08, 0, 0.42), mc, e, bevel=0.02)
    box(name + 'bumpr', (0.08, 1.66, 0.10), (-2.08, 0, 0.42), mc, e, bevel=0.02)
    box(name + 'grille', (0.04, 0.70, 0.22), (2.06, 0, 0.66), mc, e, bevel=0.01)
    box(name + 'plate', (0.02, 0.42, 0.11), (2.11, 0, 0.44), mat('plateblk', (0.02, 0.02, 0.02), rough=0.4), e, bevel=0)
    # steering wheel (driver on the right = -Y)
    w_ = f3d.ring(name + 'wheel', 0.17, 0.028, (0.12, -0.36, 0.98), mk, e, seg=40, h=0.028)
    w_.rotation_euler = (0, -1.12, 0)
    cyl(name + 'col', 0.02, 0.36, (0.28, -0.36, 0.905), mk, e, rot=(0, -1.12, 0), seg=10)
    cyl(name + 'whub', 0.045, 0.03, (0.125, -0.36, 0.982), mk, e, rot=(0, -1.12, 0), seg=14)
    box(name + 'spoke', (0.02, 0.32, 0.02), (0.12, -0.36, 0.98), mk, e, bevel=0)
    dl = f3d.area(name + 'dashl', (0.42, -0.30, 1.00), dash, 0.35, color=(1.0, 0.80, 0.55), target=(-0.45, -0.36, 1.30))
    dl.parent = e
    mg = mat('carglass', (0.10, 0.14, 0.16), rough=0.05, alpha=0.28)
    for sy in (-1, 1):
        box(name + 'gls', (1.60, 0.012, 0.50), (-0.26, sy * 0.775, 1.23), mg, e, bevel=0)
    box(name + 'glr', (0.012, 1.42, 0.50), (-1.10, 0, 1.23), mg, e, bevel=0)
    box(name + 'wst', (0.05, 1.50, 0.05), (0.62, 0, 1.50), mp, e, bevel=0.01)
    return e


SEATX, SEATY, SEATZ = -0.42, -0.36, 0.0


def driver(pre, f0, f1, cx):
    """Aston at the wheel; cx(frame) -> x of the car in set coordinates"""
    a = A(pre, 'aston', CARS, f0, f1)
    for fr in (f0 - 2, f1 + 2):
        a.at(fr, cx(fr) + SEATX, LANE + SEATY, PI / 2, z=SEATZ, kind='LINEAR')
    a.play('sit_chair_idle_neutral_01', f0 - 30, f1 + 10)
    for side, sg in (('L', 1), ('R', -1)):
        a.reach(side, f0 - 1, f1 + 1, lambda fr, sg=sg: CARS.p(cx(fr) + 0.085, LANE + SEATY + sg * 0.155, 1.035),
                pole=(-0.2, sg * 0.7, -0.8), hand_dir=(0.6, 0, 0.8), hand_up=(-0.8, 0, 0.6), curl=0.9)
    return a


def car_at(name, f0, f1, cx, dash=1.2):
    e = build_car(name, dash)
    with interp('LINEAR'):
        for fr in (f0 - 2, f1 + 2):
            key(e, 'location', fr, CARS.p(cx(fr), LANE, 0))
    return e


# ---------------------------------------------------------------- the Astons' living room
f3d.collection('set_liv')
LIV = Set('liv', (600, 0))
r = LIV.root
m_wp = mat('wallpaper', (0.47, 0.53, 0.44), rough=0.9)
box('lfloor', (8, 8, 0.06), (0, 0, -0.03), pbr('carpet', tile=1.5, tint=(0.55, 0.30, 0.25), fallback=(0.40, 0.20, 0.16)), r, bevel=0)
box('lback', (8, 0.15, 3.0), (0, 3.0, 1.5), m_wp, r, bevel=0)
box('lright', (0.15, 8, 3.0), (3.6, 0, 1.5), m_wp, r, bevel=0)
box('lleft1', (0.15, 4.2, 3.0), (-3.6, -1.9, 1.5), m_wp, r, bevel=0)             # the door is at y 0.2 .. 1.2
box('lleft2', (0.15, 1.8, 3.0), (-3.6, 2.1, 1.5), m_wp, r, bevel=0)
box('llintel', (0.15, 1.0, 0.95), (-3.6, 0.7, 2.525), m_wp, r, bevel=0)
box('lhall', (0.15, 3.0, 3.0), (-5.2, 0.7, 1.5), mat('hallwall', (0.30, 0.27, 0.22), rough=0.9), r, bevel=0)
box('lhallfl', (1.8, 3.0, 0.06), (-4.4, 0.7, -0.03), mat('hallfloor', (0.22, 0.14, 0.08), rough=0.6), r, bevel=0)
box('ldoor', (0.9, 0.05, 2.02), (-4.05, 1.22, 1.01), mat('doorwhite', (0.85, 0.83, 0.78), rough=0.5), r, bevel=0.01)       # open, flat against the hall
box('lceil', (8, 8, 0.1), (0, 0, 3.05), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('lskirt', (8, 0.04, 0.14), (0, 2.91, 0.07), mat('skirtw', (0.88, 0.86, 0.80), rough=0.5), r, bevel=0)
m_wood = mat('darkwood', (0.22, 0.12, 0.06), rough=0.4)
box('sideboard', (1.8, 0.45, 0.85), (1.0, 2.68, 0.425), m_wood, r, bevel=0.015)
cyl('lampbase', 0.07, 0.34, (1.55, 2.66, 1.02), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=14)
cyl('lampshade', 0.20, 0.26, (1.55, 2.66, 1.32), mat('shadeglow', (1.0, 0.82, 0.55), emit=2.2), r, r2=0.13, seg=20)
box('radio', (0.46, 0.20, 0.28), (0.55, 2.66, 0.99), mat('radiowood', (0.36, 0.20, 0.10), rough=0.4), r, bevel=0.03)
box('radiof', (0.30, 0.01, 0.14), (0.55, 2.555, 1.00), mat('radiocloth', (0.62, 0.52, 0.34), rough=0.9), r, bevel=0)
for k_, (x_, w_, h_) in enumerate(((-0.9, 0.7, 0.9), (-1.9, 0.5, 0.6))):
    box('picf%d' % k_, (w_ + 0.08, 0.03, h_ + 0.08), (x_, 2.90, 1.75), m_wood, r, bevel=0.01)
    box('pic%d' % k_, (w_, 0.035, h_), (x_, 2.895, 1.75), mat('pic%d' % k_, ((0.50, 0.58, 0.48), (0.62, 0.52, 0.40))[k_], rough=0.7), r, bevel=0)
m_arm = mat('armchair', (0.42, 0.20, 0.16), rough=0.85)
box('chairs', (0.75, 0.75, 0.42), (2.35, 1.6, 0.21), m_arm, r, bevel=0.06)
box('chairb', (0.20, 0.75, 0.62), (2.72, 1.6, 0.72), m_arm, r, bevel=0.06)
for sy in (-1, 1):
    box('chaira', (0.75, 0.16, 0.24), (2.35, 1.6 + sy * 0.38, 0.52), m_arm, r, bevel=0.05)
box('lwinf', (1.9, 0.06, 1.5), (-2.2, 2.92, 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('lwin', (1.7, 0.07, 1.3), (-2.2, 2.915, 1.65), mat('windusk', (0.20, 0.30, 0.55), emit=0.45), r, bevel=0)
for sx in (-1, 1):
    box('lcurt', (0.42, 0.08, 1.8), (-2.2 + sx * 1.05, 2.86, 1.60), mat('curtain', (0.50, 0.16, 0.14), rough=0.9), r, bevel=0.03)
f3d.area('livl1', LIV.p(0.6, -0.8, 2.9), 110, 2.5, target=LIV.p(0.2, 0.9, 1.0), color=(1.0, 0.86, 0.66))
f3d.area('livl2', LIV.p(1.5, 2.2, 1.6), 45, 0.6, target=LIV.p(0.2, 0.9, 1.4), color=(1.0, 0.78, 0.50))
f3d.area('livl3', LIV.p(-2.4, -1.6, 2.2), 60, 2.0, target=LIV.p(0.0, 0.9, 1.3), color=(1.0, 0.90, 0.78))

# =================================================================== ACT 1: THE ARGUMENT (shots 3-4, 11-20, 32)
KP = (-12.45, 5.0)                                         # Kreitlein, facing +X
RP = (-11.55, 5.0)                                         # Rattin, facing -X
PAIR = (-12.0, 5.0)
TG_K = target(GR, KP[0], KP[1], 1.50, 'tg_k')
TG_R = target(GR, RP[0], RP[1], 1.72, 'tg_r')
OFFP = GR.p(KP[0] - 3.0, KP[1] - 6.0, 4.6)                # "off!": the referee points south


def pair(pre, f0, f1, point_at=None, rclip='idle_neutral_02', offp=None):
    kr = A(pre + 'kr', 'kreit', GR, f0, f1)
    kr.at(f0, KP[0], KP[1], PI / 2); kr.play('idle_neutral_01', f0 - 30, f1 + 10)
    kr.look(TG_R, [(f0, 0.6), (f1, 0.6)])
    ra = A(pre + 'ra', 'rattin', GR, f0, f1)
    ra.at(f0, RP[0], RP[1], -PI / 2); ra.play(rclip, f0 - 40, f1 + 10)
    ra.look(TG_K, [(f0, 0.5), (f1, 0.5)])
    if point_at is not None:
        point(kr, 'R', point_at, f1 + 1, offp or OFFP, ramp=8 if point_at > f0 else 0)
    return kr, ra


f3d.collection('pl66')
P66 = [(-17.0, 8.5), (-6.5, 9.0), (-15.5, -0.5), (-5.0, 2.0), (-19.5, 3.5)]
A66 = [(-8.6, 8.0), (-14.6, 9.6), (-7.6, 0.6), (-17.0, -3.0)]
squad('e66', GR, C[3][0], C[32][1], [(x, y, hdto((x, y), PAIR)) for x, y in P66], 'eng')
squad('a66', GR, C[3][0], C[32][1], [(x, y, hdto((x, y), PAIR)) for x, y in A66], 'arg', k0=5)

# ---- the hook (3-4): he is told to go, he will not
f3d.collection('act_h')
krh, rah = pair('h', C[3][0], C[4][1], point_at=C[3][0] - 1, rclip='idle_angry_01', offp=GR.p(KP[0] + 6.0, KP[1] - 3.2, 3.0))
face(krh, C[3][0], 'angry'); chat(krh, C[3][0], C[3][1], 'angry', 'angry_talk')
face(rah, C[3][0], 'stern'); face(rah, C[4][0], 'angry', 0.7)
rah.play('gestic_listen_deny_01', C[4][0] - 4, C[4][1] + 10, blend=8)
fill('h_fill', GR, (-13.6, 4.2, 1.9), (RP[0], RP[1], 1.7), 240, 2.0)
# 3  the referee points, the captain stands there
sh = S(3, 40, GR, 'act_h', 'pl66', 'sunN')
cam(sh, (-12.0, 8.5, 1.50), (-12.0, 8.1, 1.52), (-12.0, 5.0, 1.40), hh=1.1, fstop=5.6)
# 4  ...refused to leave the pitch
sh = S(4, 28, GR, 'act_h', 'pl66', 'sunB')
cam(sh, (-12.85, 4.45, 1.74), (-12.72, 4.50, 1.75), hp(rah, C[4][0] + 12), hh=0.8, fstop=2.8)

# ---- the language problem (11-15)
f3d.collection('act_b')
krb, rab = pair('b', C[11][0], C[15][1])
face(krb, C[11][0], 'stern'); chat(krb, C[14][0], C[14][1], 'stern', 'angry_talk')
face(krb, C[15][0] - 2, 'stern'); face(krb, C[15][0] + 4, 'surprised_shut'); chat(krb, F(19.70), C[15][1], 'surprised_shut', 'talk')
face(rab, C[11][0], 'stern'); chat(rab, C[13][0] - 2, C[14][1], 'angry', 'angry_talk'); face(rab, C[14][1] + 1, 'angry')
fill('b_fillk', GR, (-10.6, 4.0, 1.8), (KP[0], KP[1], 1.5), 220, 2.0)
fill('b_fillr', GR, (-13.5, 4.1, 1.9), (RP[0], RP[1], 1.7), 240, 2.0)
# 11  the ref that day was German
sh = S(11, 30, GR, 'act_b', 'pl66', 'sunA')
cam(sh, (-11.22, 4.42, 1.50), (-11.32, 4.47, 1.50), hp(krb, C[11][0] + 14), hh=0.8, fstop=2.8)
# 12  Argentina's captain, Antonio Rattin (from below: he is a head taller)
sh = S(12, 32, GR, 'act_b', 'pl66', 'sunB')
cam(sh, (-12.78, 4.42, 1.42), (-12.68, 4.47, 1.47), hp(rab, C[12][0] + 14, 0.02), hh=0.9, fstop=2.8)
# 13  spoke Spanish
sh = S(13, 28, GR, 'act_b', 'pl66', 'sunB')
cam(sh, (-12.62, 5.52, 1.72), (-12.55, 5.47, 1.73), hp(rab, C[13][0] + 10), hh=0.8, fstop=2.8)
# 14  neither of them understood a single word
sh = S(14, 40, GR, 'act_b', 'pl66', 'sunS')
cam(sh, (-12.0, 1.7, 1.45), (-12.0, 2.1, 1.47), (-12.0, 5.0, 1.42), hh=1.1, fstop=5.6)
# 15  ...the other was saying
sh = S(15, 30, GR, 'act_b', 'pl66', 'sunA')
cam(sh, (-11.28, 5.58, 1.48), (-11.38, 5.53, 1.49), hp(krb, C[15][0] + 14), hh=0.8, fstop=2.8)

# ---- sent off; he just stood there (16-20)
f3d.collection('act_c')
krc, rac = pair('c', C[16][0], C[20][1], point_at=F(20.90))
face(krc, C[16][0], 'stern'); chat(krc, C[16][0], F(21.80), 'stern', 'angry_talk'); face(krc, C[17][0], 'angry')
face(rac, C[16][0], 'stern')
rac.play('gestic_listen_deny_01', C[18][0] - 6, C[19][0] + 6, blend=8)
rac.play('idle_neutral_02', C[19][0], C[20][1] + 10, blend=10, offset=30)
f3d.collection('c_fills')
fill('c_fillk', GR, (-10.4, 3.9, 1.8), (KP[0], KP[1], 1.5), 220, 2.0)
fill('c_fillr', GR, (-13.6, 5.9, 1.9), (RP[0], RP[1], 1.7), 240, 2.0)
use('act_c')
bl19 = sets.ball(GR, (-10.2, 3.6, 0.11))
# 16  the ref sent him off
sh = S(16, 36, GR, 'act_c', 'c_fills', 'pl66', 'sunA')
cam(sh, (-10.50, 4.15, 1.56), (-10.66, 4.20, 1.55), hp(krc, C[16][0] + 20, -0.06), hh=1.0, fstop=4.0)
# 17  Rattin just stood there
sh = S(17, 30, GR, 'act_c', 'c_fills', 'pl66', 'sunB')
cam(sh, (-12.95, 5.80, 1.64), (-12.78, 5.72, 1.68), hp(rac, C[17][0] + 14), hh=0.6, fstop=2.8, ease=0.3)
# 18  he wouldn't go
sh = S(18, 26, GR, 'act_c', 'c_fills', 'pl66', 'sunB')
cam(sh, (-12.70, 4.38, 1.72), (-12.64, 4.42, 1.73), hp(rac, C[18][0] + 8), hh=0.8, fstop=2.8)
# 19  for seven minutes (the ball, nobody playing)
sh = S(19, 36, GR, 'act_c', 'pl66', 'sunA')
cam(sh, (-8.3, 1.9, 0.42), (-8.5, 2.1, 0.45), (-10.6, 4.0, 0.62), hh=0.8, fstop=5.6)
# 20  the World Cup stopped
sh = S(20, 40, GR, 'act_c', 'pl66', 'sunA')
cam(sh, (-2.5, -6.5, 3.3), (-3.4, -5.6, 3.1), (-12.0, 5.0, 1.2), hh=1.0, dof=False)

# ---- football had a language problem (32)
f3d.collection('act_f')
krf, raf = pair('f', C[32][0], C[32][1])
chat(krf, C[32][0], C[32][1], 'stern', 'angry_talk'); chat(raf, C[32][0] + 3, C[32][1], 'angry', 'angry_talk')
sh = S(32, 38, GR, 'act_f', 'pl66', 'sunN')
cam(sh, (-12.9, 8.5, 1.85), (-11.9, 8.3, 1.75), (-12.0, 5.0, 1.42), hh=1.0, fstop=5.6)
glatko.punch(sh, F(38.72), amount=1.06)

# =================================================================== ACT 2: WEMBLEY (shots 5-7), the crowd (21-22)
# 5  July 1966
sh = S(5, 46, GR, 'pl66', 'sunA')
squad('r5', GR, C[5][0], C[5][1], [((2, -16), (-1, 0.5)), ((8, -6), (-1, 0.3)), ((-22, -12), (1, 0.6))], 'eng')
cam(sh, (24, -36, 13.5), (21.5, -33, 12.6), (-10, 4, 1.5), hh=1.2, dof=False)
# 6  Wembley. England against Argentina
sh = S(6, 40, GR, 'sunA')
squad('e6', GR, C[6][0], C[6][1], [((-3.5, -11.5), (0.45, 1)), ((0.5, -15.0), (0.3, 1))], 'eng', clip='run_neutral_01')
squad('a6', GR, C[6][0], C[6][1], [((-5.2, -9.2), (0.5, 1)), ((-6.8, -13.8), (0.4, 1))], 'arg', clip='run_neutral_01', k0=4)
cam(sh, (2.2, -4.6, 1.0), (2.6, -3.4, 1.05), (-2.6, -9.6, 1.25), (-1.2, -6.6, 1.25), hh=1.3, fstop=6.5, ease=0.0)
# 7  World Cup quarter-final
sh = S(7, 30, GR, 'sunA', 'sb')
cam(sh, (26.0, 37.0, 4.4), (27.0, 39.0, 4.9), SB, hh=0.8, dof=False)

f3d.collection('fans66')
FY66 = (7.8, 8.7, 9.6, 10.5, 11.4, 12.3, 13.2, 14.1, 15.0, 15.9)
F66 = fans('fa', C[8][0], C[22][1], FY66)
for k_ in (3, 4, 5, 12, 13):
    F66[k_].play(('gestic_shrug_02', 'gestic_shrug_01', 'idle_look_around_01')[k_ % 3], C[22][0] - 8, C[22][1] + 10, blend=8)
    lice.expr(F66[k_], C[22][0] - 4, 'neutral'); lice.expr(F66[k_], C[22][0] + 4, 'surprised_shut')
fill('fa_fill', GR, (-36.0, 11.5, 2.3), (FANX, 11.5, 1.5), 220, 3.5)
# 21  ninety thousand people
sh = S(21, 40, GR, 'fans66', 'sunA')
cam(sh, (-19, -8, 2.4), (-19, -4, 2.6), (-44, 4, 5.0), (-44, 8, 5.0), hh=1.0, dof=False, ease=0.0)
# 22  nobody knew what was going on
sh = S(22, 38, GR, 'fans66', 'sunA')
cam(sh, (-35.0, 12.5, 1.56), (-35.2, 12.1, 1.58), (FANX, 11.4, 1.52), hh=1.1, fstop=5.6)

# =================================================================== ACT 3: KEN ASTON (shots 8-10, 23-26)
AT = (-33.0, 12.0)
f3d.collection('act_at')
as8 = A('as8', 'aston', GR, C[8][0], C[10][1])
as8.at(C[8][0], AT[0], AT[1], PI / 2); as8.play('idle_neutral_01', C[8][0] - 30, C[10][1] + 10)
TG_C8 = target(GR, -30.3, 11.2, 1.60, 'tg_c8')
as8.look(TG_C8, [(C[8][0], 0.7), (C[9][1], 0.7), (C[10][0] + 4, 0.2)])
face(as8, C[8][0], 'smile', 0.4)
talk(as8, 9.64, 12.80, 'smile', 'smile_talk')
face(as8, C[10][0], 'smile', 0.6)
fill('at_fill', GR, (-31.0, 10.6, 2.0), (AT[0], AT[1], 1.7), 200, 2.0)
REFS = squad('rf', GR, C[10][0], C[10][1], [(-34.4, y_, PI / 2) for y_ in (10.2, 11.2, 12.9, 13.9)], 'ref', k0=3)
# 8  I'm Ken Aston, a schoolteacher from Essex
sh = S(8, 36, GR, 'act_at', 'fans66', 'sunA')
cam(sh, (-30.2, 11.0, 1.52), (-30.5, 11.15, 1.54), hp(as8, C[8][0] + 12, -0.22), hh=1.0, fstop=4.0)
# 9  and that summer I was in charge
sh = S(9, 28, GR, 'act_at', 'fans66', 'sunA')
cam(sh, (-31.70, 11.55, 1.72), (-31.80, 11.60, 1.73), hp(as8, C[9][0] + 10), hh=0.8, fstop=2.8)
# 10  of every referee at the World Cup (a row of them behind him)
sh = S(10, 34, GR, 'act_at', 'fans66', 'sunA')
cam(sh, (-29.7, 10.0, 1.46), (-29.7, 13.8, 1.50), (-34.0, 10.4, 1.48), (-34.0, 13.6, 1.48), hh=1.0, fstop=8.0, ease=0.0)

# 23  in the end I walked onto the pitch myself
sh = S(23, 36, GR, 'pl66', 'sunA')
as23 = A('as23', 'aston', GR, C[23][0], C[23][1])
p23 = go(as23, C[23][0] - 8, C[23][1] + 10, (-19.5, 4.2), (1, 0.08), 'walk_fast_01')
face(as23, C[23][0], 'stern')
f0, f1 = C[23]
cam(sh, (p23(f0)[0] + 3.2, 3.3, 1.45), (p23(f1)[0] + 3.0, 3.4, 1.47), (p23(f0)[0], p23(f0)[1], 1.50), (p23(f1)[0], p23(f1)[1], 1.50), hh=1.2, fstop=4.5, ease=0.0)
# 24  ...and talked him off
f3d.collection('act_d')
a0, a1 = C[24]
ra24 = A('ra24', 'rattin', GR, a0, a1)
ra24.at(a0, RP[0], RP[1], -PI / 2); ra24.play('idle_neutral_02', a0 - 30, a1 + 10)
as24 = A('as24', 'aston', GR, a0, a1)
as24.at(a0, KP[0], KP[1], PI / 2); as24.play('idle_neutral_01', a0 - 30, a1 + 10)
kr24 = A('kr24', 'kreit', GR, a0, a1)
kr24.at(a0, -13.2, 6.5, 2.2); kr24.play('idle_waiting_01', a0 - 30, a1 + 10)
ra24.look(target(GR, KP[0], KP[1], 1.66, 'tg_as24'), [(a0, 0.5), (a1, 0.5)])
as24.look(TG_R, [(a0, 0.5), (a1, 0.5)])
chat(as24, a0, a1, 'neutral', 'talk'); face(ra24, a0, 'stern'); face(ra24, a1 - 4, 'sad', 0.7)
as24._ev(a0 + 4)
shp_ = as24.arm.matrix_world @ as24.bone('R UpperArm').head
as24.reach('R', a0 - 1, a1 + 1, tuple(shp_ + Vector((0.44, -0.16, -0.30))), pole=(0, -0.4, -1), hand_dir=(1, -0.2, -0.05), hand_up=(0, -1, 0), curl=0.05)
sh = S(24, 40, GR, 'act_d', 'pl66', 'sunS')
cam(sh, (-12.0, 2.0, 1.50), (-11.9, 2.3, 1.52), (-12.0, 5.0, 1.48), hh=1.0, fstop=5.6)
# 25  they walk off together
sh = S(25, 48, GR, 'pl66', 'sunA')
ra25 = A('ra25', 'rattin', GR, C[25][0], C[25][1])
rp25 = go(ra25, C[25][0] - 8, C[25][1] + 10, (-10.6, 5.0), (1, 0.1), 'walk_neutral_01')
as25 = A('as25', 'aston', GR, C[25][0], C[25][1])
go(as25, C[25][0] - 8, C[25][1] + 10, (-10.7, 4.05), (1, 0.1), 'walk_neutral_01', offset=11)
face(ra25, C[25][0], 'sad', 0.8); face(as25, C[25][0], 'neutral')
f0, f1 = C[25]
cam(sh, (rp25(f0)[0] + 3.3, 4.2, 1.50), (rp25(f1)[0] + 3.1, 4.3, 1.52), (rp25(f0)[0], 4.6, 1.52), (rp25(f1)[0], 4.6, 1.52), hh=1.2, fstop=5.0, ease=0.0)
# 26  but that's not even the maddest bit
sh = S(26, 28, GR, 'sunA')
AT2 = (-33.0, -8.0)
as26 = A('as26', 'aston', GR, C[26][0], C[26][1])
as26.at(C[26][0], AT2[0], AT2[1], PI / 2 + 0.2); as26.play('idle_neutral_01', C[26][0] - 30, C[26][1] + 10)
as26.look(target(GR, -31.9, -8.5, 1.70, 'tg_c26'), [(C[26][0], 0.7), (C[26][1], 0.7)])
talk(as26, 30.58, 31.88, 'smile', 'smile_talk')
fill('a26_fill', GR, (-31.2, -9.6, 2.0), (AT2[0], AT2[1], 1.7), 200, 2.0)
cam(sh, (-31.85, -8.55, 1.72), (-31.98, -8.48, 1.73), hp(as26, C[26][0] + 12), hh=0.8, fstop=2.8)
glatko.punch(sh, F(31.18), amount=1.07)

# =================================================================== ACT 4: THE OFFICE (shots 27-31)
f3d.collection('act_off')
a0, a1 = C[27][0], C[31][1]
fill('of_fill', OFF, (-1.6, -0.4, 1.9), (0, 1.6, 1.25), 60, 1.5)
fill('of_fill2', OFF, (2.0, -1.4, 1.9), (0.4, 0.2, 1.6), 60, 1.5)
ao = A('ao', 'aston', OFF, a0, a1)
ao.at(a0, 0.0, 1.76, 0.0, z=0.02); ao.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
CHS = (0.50, 0.05)                                          # where Charlton stops, in front of the desk
TG_CH = target(OFF, CHS[0], CHS[1], 1.74, 'tg_ch')
ao.look(TG_CH, [(a0, 0.0), (F(32.6), 0.0), (F(33.0), 0.5), (F(36.9), 0.5), (F(37.3), 0.0)])
face(ao, a0, 'neutral'); face(ao, F(35.9), 'neutral'); face(ao, F(36.2), 'surprised_shut'); face(ao, F(37.2), 'surprised_shut')
face(ao, F(37.5), 'stern', 0.8); face(ao, F(38.0), 'stern', 0.8)
ch27 = A('ch27', 'charlton', OFF, C[27][0], C[27][1])
cp27 = go(ch27, C[27][0] - 8, C[27][1] + 10, (0.55, -3.9), (-0.02, 1), 'walk_neutral_01')
face(ch27, C[27][0], 'neutral')
ch28 = A('ch28', 'charlton', OFF, C[28][0], C[29][1])
ch28.at(C[28][0], CHS[0], CHS[1], PI - 0.15); ch28.play('idle_neutral_01', C[28][0] - 30, C[29][0] - 4)
ch28.play('gestic_shrug_02', C[29][0] - 8, C[29][1] + 10, blend=8)
ch28.look(target(OFF, 0.0, 1.76, 1.25, 'tg_ao'), [(C[28][0], 0.5), (C[29][1], 0.5)])
chat(ch28, C[28][0], C[28][1], 'neutral', 'talk'); face(ch28, C[29][0], 'surprised_shut', 0.8)
# 27  after the match, England's Jack Charlton
sh = S(27, 40, OFF, 'act_off')
f0, f1 = C[27]
cam(sh, (-1.25, 0.9, 1.50), (-1.15, 0.8, 1.52), (cp27(f0)[0], cp27(f0)[1], 1.50), (cp27(f1)[0], cp27(f1)[1], 1.55), hh=1.0, fstop=4.5, ease=0.0)
# 28  had to ask us whether he'd been booked
sh = S(28, 56, OFF, 'act_off')
cam(sh, (4.0, 0.15, 1.45), (3.8, 0.30, 1.46), (0.25, 0.80, 1.22), hh=1.0, fstop=6.5)
# 29  he'd played the whole game
sh = S(29, 30, OFF, 'act_off')
cam(sh, (-0.25, 1.20, 1.74), (-0.20, 1.12, 1.75), hp(ch28, C[29][0] + 10), hh=0.8, fstop=2.8)
# 30  and had no idea
sh = S(30, 30, OFF, 'act_off')
cam(sh, (-0.48, 0.28, 1.36), (-0.42, 0.38, 1.36), hp(ao, C[30][0] + 14), hh=0.8, fstop=2.8)
# 31  that's when it hit me
sh = S(31, 30, OFF, 'act_off')
cam(sh, (-1.20, 1.10, 1.36), (-0.95, 1.22, 1.35), hp(ao, C[31][0] + 14), hh=0.6, fstop=2.8, ease=0.3)
glatko.punch(sh, F(37.58), amount=1.08)

# =================================================================== ACT 5: THE DRIVE HOME (shots 33-36)
VD = 8.0
cxd = lambda fr: -34.0 + VD * (fr - C[33][0]) / FPS
f3d.collection('act_drive')
car_at('card', C[33][0], C[35][1], cxd, dash=4.5)
ad = driver('ad', C[33][0], C[35][1], cxd)
face(ad, C[33][0], 'stern'); face(ad, C[35][0] - 4, 'stern'); face(ad, C[35][0] + 2, 'angry')
# 33  so I got in my car
sh = S(33, 40, CARS, 'act_drive')
f0, f1 = C[33]
cam(sh, (cxd(f0) + 9.0, 0.1, 1.10), (cxd(f1) + 6.0, 0.3, 1.15), (cxd(f0), LANE, 1.05), (cxd(f1), LANE, 1.05), hh=0.8, dof=False, ease=0.0)
# 34  and drove home through London
sh = S(34, 50, CARS, 'act_drive')
f0, f1 = C[34]
f3d.area('k34fill', CARS.p((cxd(f0) + cxd(f1)) / 2, -1.6, 2.4), 240, 2.5, color=(1.0, 0.82, 0.60), target=CARS.p((cxd(f0) + cxd(f1)) / 2, LANE, 0.8))
cam(sh, (cxd(f0) + 1.0, -6.6, 1.30), (cxd(f1) + 0.4, -6.6, 1.32), (cxd(f0), LANE, 1.0), (cxd(f1), LANE, 1.0), hh=0.6, dof=False, ease=0.0)
# 35  fuming
sh = S(35, 30, CARS, 'act_drive')
f0, f1 = C[35]
cam(sh, (cxd(f0) + 1.32, LANE - 0.28, 1.27), (cxd(f1) + 1.26, LANE - 0.30, 1.27), (cxd(f0) + SEATX, LANE + SEATY, 1.22), (cxd(f1) + SEATX, LANE + SEATY, 1.22),
    hh=0.3, fstop=2.8, ease=0.0)
# 36  and on Kensington High Street
sh = S(36, 30, CARS, 'lampG')
f0, f1 = C[36]
cx36 = lambda fr: 9.0 + 6.0 * (fr - f0) / max(1, f1 - f0)
car_at('car36', f0, f1, cx36)
a36 = driver('a36', f0, f1, cx36)
cam(sh, (26.0, 3.4, 1.15), (25.7, 3.3, 1.2), (cx36(f0) + 4, LANE + 0.6, 1.2), (cx36(f1) + 4, LANE + 0.6, 1.2), hh=0.8, dof=False, ease=0.0)

# =================================================================== ACT 6: AT THE LIGHTS (shots 1-2, 37-42, 59-60)
cxs = lambda fr: XS
f3d.collection('car_stop')
build_car('cars').location = CARS.p(XS, LANE, 0)
HEADC = (XS + SEATX, LANE + SEATY, 1.30)                    # roughly where his face is
TG_TL = target(CARS, TLX, TLY, TLZ, 'tg_tl')
TG_RD = target(CARS, XS + 8, LANE + SEATY, 1.3, 'tg_road')


def at_lights(pre, f0, f1):
    a = driver(pre, f0, f1, cxs)
    return a


f3d.collection('stopA')                                     # the hook
as1 = at_lights('as1', C[1][0], C[2][1])
as1.look(TG_TL, [(C[1][0], 0.45), (C[2][1], 0.45)])
face(as1, C[1][0], 'surprised_shut', 0.6); face(as1, F(0.6), 'surprised_shut', 0.6); face(as1, F(0.95), 'smile', 0.5)
f3d.collection('stopB')                                     # yellow, red, the idea
as2 = at_lights('as2', C[38][0], C[42][1])
as2.look(TG_TL, [(C[38][0], 0.45), (C[41][1], 0.45), (C[42][0] + 8, 0.0)])
face(as2, C[38][0], 'angry', 0.6); face(as2, F(44.5), 'stern'); face(as2, F(45.4), 'stern'); face(as2, F(45.75), 'surprised_shut')
face(as2, F(46.9), 'surprised_shut'); face(as2, F(47.3), 'smile', 0.5); face(as2, F(47.9), 'smile')
f3d.collection('stopC')                                     # the end
as3 = at_lights('as3', C[59][0], C[60][1])
as3.look(TG_TL, [(C[59][0], 0.35), (C[60][1], 0.35)])
talk(as3, 63.40, 64.52, 'smile', 'smile_talk'); face(as3, C[59][1], 'smile')

# 1  HOOK: I invented the red card...
sh = S(1, 30, CARS, 'car_stop', 'stopA', 'lampR')
cam(sh, (XS + 1.42, LANE - 0.22, 1.27), (XS + 1.24, LANE - 0.26, 1.28), hp(as1, C[1][0] + 8, -0.07), hh=0.7, fstop=2.8, ease=0.1)
# 2  ...sat at a traffic light
sh = S(2, 40, CARS, 'car_stop', 'stopA', 'lampR')
cam(sh, (XS - 6.8, LANE + 0.1, 1.95), (XS - 6.2, LANE + 0.15, 1.92), (TLX - 3.2, TLY - 1.3, 2.0), hh=0.8, dof=False)
glatko.punch(sh, F(1.70), amount=1.06)
# 37  the lights changed (green -> amber)
sh = S(37, 15, CARS)
f_ch = F(43.40)
for o_ in lamp_on('G', name='k37'):
    show_between(o_, C[37][0] - 1, f_ch)
for o_ in lamp_on('A', name='k37'):
    show_between(o_, f_ch, C[37][1] + 2)
cam(sh, (11.0, 1.6, 1.30), (12.4, 1.7, 1.32), (TLX, TLY, TLZ), hh=0.5, dof=False)
# 38  Yellow. Take it easy.
sh = S(38, 30, CARS, 'car_stop', 'stopB', 'lampA')
cam(sh, (XS + 1.36, LANE - 0.10, 1.25), (XS + 1.28, LANE - 0.16, 1.26), hp(as2, C[38][0] + 10, -0.07), hh=0.6, fstop=2.8)
# 39  Red. Stop.
sh = S(39, 13, CARS, 'lampR')
cam(sh, (12.6, 1.7, 1.30), (13.2, 1.75, 1.32), (TLX, TLY, LAMPZ['R'] - 0.10), hh=0.5, dof=False)
glatko.punch(sh, F(45.32), amount=1.08)
# 40  You're off.
sh = S(40, 24, CARS, 'car_stop', 'stopB', 'lampR')
cam(sh, (XS + 1.30, LANE - 0.34, 1.29), (XS + 1.22, LANE - 0.35, 1.29), hp(as2, C[40][0] + 8, -0.07), hh=0.5, fstop=2.8)
glatko.punch(sh, F(45.72), amount=1.08)
# 41  I sat there and thought
sh = S(41, 34, CARS, 'car_stop', 'stopB', 'lampR')
cam(sh, (XS - 0.02, LANE + 0.62, 1.24), (XS - 0.08, LANE + 0.60, 1.25), hp(as2, C[41][0] + 10), hh=0.6, fstop=2.8)
# 42  everyone on earth understands that
sh = S(42, 28, CARS, 'car_stop', 'stopB', 'lampR')
cam(sh, (XS + 1.34, LANE - 0.52, 1.30), (XS + 1.16, LANE - 0.48, 1.30), hp(as2, C[42][0] + 20, -0.07), hh=0.5, fstop=2.8, ease=0.3)
# 59  and it all started because I
sh = S(59, 30, CARS, 'car_stop', 'stopC', 'lampR')
cam(sh, (XS + 1.36, LANE + 0.10, 1.27), (XS + 1.26, LANE + 0.04, 1.28), hp(as3, C[59][0] + 10, -0.07), hh=0.6, fstop=2.8)
# 60  got stuck at a red light (red -> red+amber -> green)
sh = S(60, 16, CARS, 'car_stop', 'stopC')
f_ra, f_g = F(64.95), F(65.28)
for o_ in lamp_on('R', XS, name='k60'):
    show_between(o_, C[60][0] - 1, f_g)
for o_ in lamp_on('A', name='k60'):
    show_between(o_, f_ra, f_g)
for o_ in lamp_on('G', XS, name='k60'):
    show_between(o_, f_g, C[60][1] + 2)
cam(sh, (XS - 3.6, LANE + 0.5, 1.62), (XS - 4.6, LANE + 0.4, 1.66), (TLX - 1.2, TLY - 0.5, 2.55), hh=0.6, dof=False)

# =================================================================== ACT 7: HOME (shots 43-49)
LA = (0.30, 0.90)
WF = (-0.66, 0.90)
f3d.collection('act_l1')
al1 = A('al1', 'aston', LIV, C[43][0], C[44][1])
al1.at(C[43][0], LA[0], LA[1], -PI / 2 + 0.55); al1.play('idle_neutral_01', C[43][0] - 30, C[44][1] + 10)
al1.look(target(LIV, -1.5, -0.3, 1.55, 'tg_wife'), [(C[43][0], 0.6), (C[43][1] - 4, 0.6), (C[44][0] + 6, 0.0)])
al1.look(target(LIV, -3.5, 0.7, 1.55, 'tg_door'), [(C[43][0], 0.0), (C[43][1] - 4, 0.0), (C[44][0] + 6, 0.7), (C[44][1], 0.7)])
talk(al1, 48.42, 49.62, 'smile', 'smile_talk'); face(al1, C[44][0], 'smile', 0.3); face(al1, C[44][0] + 8, 'surprised_shut', 0.6)
# 43  I got home and told my wife
sh = S(43, 36, LIV, 'act_l1')
cam(sh, (-0.95, -1.65, 1.52), (-0.85, -1.45, 1.54), hp(al1, C[43][0] + 10, -0.10), hh=1.0, fstop=3.5)
# 44  she left the room
sh = S(44, 40, LIV, 'act_l1')
cam(sh, (-2.7, 0.05, 1.50), (-2.5, 0.10, 1.52), hp(al1, C[44][0] + 12, -0.12), hh=0.9, fstop=4.0)

f3d.collection('act_l2')
a0, a1 = C[45][0], C[46][1]
al2 = A('al2', 'aston', LIV, a0, a1)
al2.at(a0, LA[0], LA[1], -PI / 2); al2.play('idle_neutral_01', a0 - 30, a1 + 10)
wf = A('wf', 'wife', LIV, a0, a1)
wf.at(a0, WF[0], WF[1], PI / 2); wf.play('idle_neutral_02', a0 - 30, a1 + 10)
fwW, lfW = dirs(PI / 2)
wf._ev(a1 - 2)
CPW = {}
for side, sg, col_ in (('R', -1, CARDR), ('L', 1, CARDY)):
    shl_ = wf.arm.matrix_world @ wf.bone('%s UpperArm' % side).head
    WR_ = shl_ + fwW * 0.38 + lfW * (-sg * 0.125) + Vector((0, 0, -0.14))
    SHZ = shl_.z
    wf.reach(side, a0 - 1, a1 + 1, tuple(WR_), pole=tuple(lfW * sg * 0.8 + Vector((0, 0, -1))), hand_dir=tuple(fwW * 0.25 + Vector((0, 0, 1))),
             hand_up=tuple(-fwW + Vector((0, 0, 0.2))), ramp=11, curl=1.0)
    cd_ = card('cardw' + side, col_)
    CPW[side] = WR_ + fwW * 0.035 + Vector((0, 0, 0.125))
    show_between(wf.grip(cd_, side + ' Hand', Matrix.Translation(CPW[side]) @ Matrix.Rotation(0.45, 4, lfW) @ Matrix.Rotation(PI / 2, 4, 'Z'), frame=a1 - 2), a0, a1)
CW = (CPW['R'] + CPW['L']) / 2 - Vector((LIV.o[0], LIV.o[1], 0))
# 45  and came back with two bits
sh = S(45, 70, LIV, 'act_l2')
PV = Vector((WF[0], WF[1], 0)) + fwW * 0.18
cam(sh, tuple(PV + Vector((0.03, 0, SHZ + 0.30))), tuple(PV + Vector((0.0, 0, SHZ + 0.26))), tuple(CW + Vector((0, 0, 0.0))), hh=0.4, fstop=5.6)
# 46  of coloured paper
sh = S(46, 62, LIV, 'act_l2')
cam(sh, tuple(PV + Vector((-0.03, 0, SHZ + 0.25))), tuple(PV + fwW * 0.03 + Vector((-0.01, 0, SHZ + 0.22))), tuple(CW + Vector((0, 0, -0.04))), hh=0.4, fstop=5.6)

f3d.collection('act_l3')
a0, a1 = C[47][0], C[49][1]
al3 = A('al3', 'aston', LIV, a0, a1)
HD3 = -PI / 2 + 0.35
al3.at(a0, LA[0], LA[1], HD3); al3.play('idle_neutral_01', a0 - 30, a1 + 10)
face(al3, a0, 'smile', 0.6); face(al3, F(53.2), 'smile')
fw3, lf3 = dirs(HD3)
al3._ev(a0 + 6)
CP3 = {}
for side, sg, col_ in (('R', -1, CARDY), ('L', 1, CARDR)):
    shl_ = al3.arm.matrix_world @ al3.bone('%s UpperArm' % side).head
    WR_ = shl_ + fw3 * 0.30 + lf3 * (-sg * 0.045) + Vector((0, 0, -0.10))
    al3.reach(side, a0 - 1, a1 + 1, tuple(WR_), pole=tuple(lf3 * sg * 0.8 + Vector((0, 0, -1))), hand_dir=tuple(fw3 * 0.25 + Vector((0, 0, 1))),
              hand_up=tuple(-fw3 + Vector((0, 0, 0.2))), curl=1.0)
    cd_ = card('card3' + side, col_)
    CP3[side] = WR_ + fw3 * 0.035 + Vector((0, 0, 0.125))
    M_ = Matrix.Translation(CP3[side]) @ Matrix.Rotation(HD3, 4, 'Z')
    show_between(al3.grip(cd_, side + ' Hand', M_, frame=a0 + 6), a0, a1)
al3.look(target(LIV, *[(CP3['R'][i] + CP3['L'][i]) / 2 - LIV.o[i] if i < 2 else CP3['R'][i] for i in range(3)], name='tg_cards'), [(a0, 0.45), (a1, 0.45)])
# 47  cut to fit a shirt pocket
sh = S(47, 40, LIV, 'act_l3')
cam(sh, tuple(Vector((LA[0], LA[1], 1.50)) + fw3 * 1.55 + lf3 * 0.25), tuple(Vector((LA[0], LA[1], 1.52)) + fw3 * 1.40 + lf3 * 0.20), hp(al3, a0 + 10, -0.16), hh=0.8, fstop=4.0)
# 48  one yellow
sh = S(48, 22, LIV, 'act_l3')
cy_ = CP3['R'] - Vector((LIV.o[0], LIV.o[1], 0))
cam(sh, tuple(cy_ + fw3 * 0.75 - lf3 * 0.10 + Vector((0, 0, 0.03))), tuple(cy_ + fw3 * 0.68 - lf3 * 0.08 + Vector((0, 0, 0.03))), tuple(cy_), hh=0.4, fstop=4.0)
# 49  one red
sh = S(49, 22, LIV, 'act_l3')
cr_ = CP3['L'] - Vector((LIV.o[0], LIV.o[1], 0))
cam(sh, tuple(cr_ + fw3 * 0.75 + lf3 * 0.10 + Vector((0, 0, 0.03))), tuple(cr_ + fw3 * 0.68 + lf3 * 0.08 + Vector((0, 0, 0.03))), tuple(cr_), hh=0.4, fstop=4.0)
glatko.punch(sh, F(54.04), amount=1.08)

# =================================================================== ACT 8: MEXICO 1970 (shots 50-56) and today (57-58)
R70 = (14.0, -6.0)                                          # the referee, facing -X
P70 = (13.05, -6.0)                                         # the player, facing +X
MID70 = (13.5, -6.0)
f3d.collection('pl70')
M70 = [(8.5, -3.0), (17.5, -2.0), (10.0, -11.5), (19.0, -9.0)]
U70 = [(9.5, -8.0), (16.5, -11.0), (18.5, -4.5), (7.0, -5.5)]
squad('m70', GR, C[50][0], C[55][1], [(x, y, hdto((x, y), MID70)) for x, y in M70], 'mex')
squad('u70', GR, C[50][0], C[55][1], [(x, y, hdto((x, y), MID70)) for x, y in U70], 'rus', k0=5)
f3d.collection('act_m')
a0, a1 = C[50][0], C[55][1]
rf70 = A('rf70', 'ref70', GR, a0, a1)
rf70.at(a0, R70[0], R70[1], -PI / 2); rf70.play('idle_neutral_01', a0 - 30, a1 + 10)
pl70 = A('pl70a', 'rus', GR, a0, a1)
pl70.at(a0, P70[0], P70[1], PI / 2); pl70.play('idle_breathe_01', a0 - 30, a1 + 10)
rf70.look(target(GR, P70[0], P70[1], 1.62, 'tg_p70'), [(a0, 0.5), (a1, 0.5)])
pl70.look(target(GR, R70[0], R70[1], 1.64, 'tg_r70'), [(a0, 0.5), (F(57.0), 0.5), (F(57.5), 0.15), (a1, 0.15)])
face(rf70, a0, 'stern')
face(pl70, a0, 'angry', 0.5); face(pl70, F(56.9), 'angry', 0.5); face(pl70, F(57.3), 'surprised_shut'); face(pl70, F(58.5), 'surprised_shut', 0.6); face(pl70, F(59.0), 'sad', 0.5)
f_up = F(56.30)
WR70 = card_up(rf70, -PI / 2, f_up, a1 + 1, None, ramp=11)
c70 = card('card70', CARDY)
fw7, lf7 = dirs(-PI / 2)
CP70 = WR70 + fw7 * 0.035 + Vector((0, 0, 0.125))
h70 = rf70.grip(c70, 'R Hand', Matrix.Translation(CP70) @ Matrix.Rotation(-PI / 2, 4, 'Z'), frame=a1 - 2)
show_between(h70, f_up + 5, a1)
f3d.collection('m_fills')
fill('m_fillr', GR, (12.2, -7.6, 2.0), (R70[0], R70[1], 1.7), 200, 2.0)
fill('m_fillp', GR, (14.9, -7.4, 2.0), (P70[0], P70[1], 1.7), 200, 2.0)
# 50  four years later, at the World Cup
sh = S(50, 46, GR, 'act_m', 'pl70', 'sunM')
cam(sh, (-16, -36, 12.5), (-13.5, -33, 11.8), (10, -6, 1.5), hh=1.2, dof=False)
# 51  in Mexico
sh = S(51, 40, GR, 'sunME')
squad('m51', GR, C[51][0], C[51][1], [((20.5, -21.5), (-0.45, 1)), ((16.5, -25.0), (-0.3, 1))], 'mex', clip='run_neutral_01')
squad('u51', GR, C[51][0], C[51][1], [((22.2, -19.2), (-0.5, 1)), ((23.8, -23.8), (-0.4, 1))], 'rus', clip='run_neutral_01', k0=4)
cam(sh, (14.8, -14.6, 1.0), (14.4, -13.4, 1.05), (19.6, -19.6, 1.25), (18.2, -16.6, 1.25), hh=1.3, fstop=6.5, ease=0.0)
# 52  the whole world saw one (the arm goes up)
sh = S(52, 40, GR, 'act_m', 'm_fills', 'pl70', 'sunM')
cam(sh, (11.55, -7.75, 1.50), (11.75, -7.55, 1.56), (R70[0] - 0.1, R70[1], 1.78), hh=1.0, fstop=5.6)
# 53  for the first time (the card)
sh = S(53, 13, GR, 'act_m', 'sunM')
cam(sh, (12.75, -7.05, 1.62), (12.85, -6.95, 1.68), tuple(CP70 + Vector((0, 0, 0.03))), hh=0.6, fstop=5.6)
glatko.punch(sh, F(57.70), amount=1.08)
# 54  no shouting
sh = S(54, 28, GR, 'act_m', 'm_fills', 'pl70', 'sunME')
cam(sh, (14.42, -6.82, 1.66), (14.36, -6.72, 1.67), hp(pl70, C[54][0] + 8), hh=0.8, fstop=2.8)
# 55  no translator
sh = S(55, 40, GR, 'act_m', 'm_fills', 'pl70', 'sunM')
cam(sh, (12.55, -7.45, 1.55), (12.65, -7.35, 1.58), (R70[0] - 0.05, R70[1], 1.80), hh=0.9, fstop=4.0)

f3d.collection('fans70')
F70 = fans('fc', C[56][0], C[58][1], (-15.8, -14.9, -14.0, -13.1, -12.2, -10.3, -9.4, -8.5), clips=CHEERS, k0=2)
for a_ in F70:
    lice.expr(a_, C[56][0], 'smile')
fill('fc_fill', GR, (-36.0, -12.0, 2.3), (FANX, -12.0, 1.5), 240, 3.5)
as58 = A('as58', 'aston', GR, C[58][0], C[58][1])
as58.at(C[58][0], FANX, -11.25, PI / 2); as58.play('idle_neutral_02', C[58][0] - 30, C[58][1] + 10)
as58.look(target(GR, -30.0, -11.0, 1.6, 'tg_p58'), [(C[58][0], 0.8), (C[58][1], 0.8)])
face(as58, C[58][0], 'smile', 0.6); face(as58, F(63.0), 'smile')
# 56  the whole stadium understood
sh = S(56, 40, GR, 'fans70', 'sunA')
cam(sh, (-35.0, -14.3, 1.60), (-35.15, -13.9, 1.62), (FANX, -13.5, 1.55), hh=1.1, fstop=5.6)
# 57  today it's shown in every match
sh = S(57, 34, GR, 'sunS')
RT = (0.0, -20.0)
KITS['refy'] = _recol((0.80, 0.86, 0.10), (0.03, 0.03, 0.04))
rft = A('rft', 'leeds8', GR, C[57][0], C[57][1], 'refy')
rft.at(C[57][0], RT[0], RT[1], 0.0); rft.play('idle_neutral_01', C[57][0] - 30, C[57][1] + 10)
WRT = card_up(rft, 0.0, C[57][0] - 1, C[57][1] + 1, None)
cT = card('cardT', CARDR)
fwT, lfT = dirs(0.0)
CPT = WRT + fwT * 0.035 + Vector((0, 0, 0.125))
rft.grip(cT, 'R Hand', Matrix.Translation(CPT), frame=C[57][0] + 4)
fill('t_fill', GR, (1.2, -22.0, 1.6), (RT[0], RT[1], 1.8), 240, 2.0)
cam(sh, (0.75, -22.3, 1.05), (0.62, -22.1, 1.10), (RT[0] - 0.12, RT[1], 2.02), hh=0.9, fstop=5.6)
# 58  on the planet (an old referee in the crowd)
sh = S(58, 30, GR, 'fans70', 'sunA')
cam(sh, (-36.25, -11.95, 1.66), (-36.40, -11.80, 1.68), hp(as58, C[58][0] + 12), hh=0.8, fstop=2.8)

# =================================================================== blinks (after every expression key), output
for a_ in ACTORS:
    if getattr(a_, '_faceplan', None) is not None and (a_.f1 - a_.f0) > 24:
        lice.blinks(a_, a_.f0, a_.f1, seed=len(a_.name) * 7 + a_.f0)

RENDER = os.path.join(BASE, 'render')
AUDIO = os.path.join(BASE, 'glas', NAME + '_mix.wav')
MULT = 2


def render_final(only=None, preview=False):
    tag = 'prev' if preview else 'final60'
    prog = os.path.join(RENDER, 'progress_a_%s.txt' % tag)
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
print('ASTON_BUILT frames', END, 'shots', len(f3d.SHOTS), 'objects', len(bpy.data.objects))
