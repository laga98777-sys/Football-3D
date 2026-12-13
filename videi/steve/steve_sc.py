# Steve video - scene i kadrovi (izvrsava se iz steve.py, u istom prostoru imena)
# Pravila: bez oznaka u cosku, bez suta i gola (samo slavlje), niko ne prolazi kroz ogradu, likovi ostri.

SUN.data.energy = 0.0
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.55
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


CUTS = [0.00, 1.06, 2.26, 3.66, 5.06, 6.56, 7.52, 8.36, 9.16, 10.00, 11.00, 12.48, 13.94, 15.20, 16.40, 17.38, 18.70, 19.54, 19.96,
        21.20, 22.30, 23.38, 24.34, 25.02, 26.16, 27.28, 28.10, 28.82, 30.10, 31.30, 32.26, 33.46, 34.30, 35.22, 36.50, 37.86,
        39.28, 40.74, 42.22, 43.22, 44.58, 46.00, 46.64, 47.56, 49.26, 50.68, 52.16, 53.04, 53.66, 54.40, 55.20, 56.30, 57.18,
        58.86, 60.00, 61.36, 63.02, 64.24, 65.56]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}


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


WH = ('burn6', 'saint6', 'bpool9', 'burn10', 'bpool4', 'blyth8')
OX = ('leeds8', 'bpool7', 'leeds2', 'saint4', 'leeds4')
NUMS = (7, 4, 8, 2, 10, 11)


def squad(pre, S, f0, f1, spots, kit='whu', clip='run_slow_01', faces=None):
    """spots: (p0, u) runs along u;  (x, y, heading) stands"""
    out = []
    faces = faces or (WH if kit == 'whu' else OX)
    for k, sp in enumerate(spots):
        kt = ('whu%d' % NUMS[k % len(NUMS)]) if kit == 'whu' else kit
        a_ = A('%s_%d' % (pre, k), faces[k % len(faces)], S, f0, f1, kt)
        if len(sp) == 3:
            a_.at(f0, sp[0], sp[1], sp[2]); a_.play(('idle_neutral_01', 'idle_neutral_02', 'idle_breathe_01')[k % 3], f0 - 20 - k * 13, f1 + 10)
        else:
            go(a_, f0 - 8, f1 + 12, sp[0], sp[1], clip, offset=k * 7)
        out.append(a_)
    return out


FANS = (('dia_casual', None), ('bpool4', 'whu'), ('dean', None), ('burn6', 'whu'), ('weah', None), ('souness', None),
        ('saint6', 'whu'), ('dia_grad', None), ('leeds2', 'whu'), ('blyth8', 'whu'), ('kitman', None), ('official', None))
FCLIPS = ('idle_angry_01', 'idle_neutral_02', 'claphands_01', 'idle_look_around_01', 'idle_waiting_01', 'idle_neutral_01')
CHEERS = ('cheer_01', 'cheer_02', 'cheer_04', 'claphands_01', 'cheer_03')
RAILX = -37.6
FANX = -38.12


def fans(pre, f0, f1, ys, clips=FCLIPS, skip=(), k0=0):
    """a group of real fans behind the west rail; ys = positions along the rail (front row), a second row stands between them"""
    out = []
    spots = [(FANX, y) for y in ys] + [(FANX - 1.15, (ys[i] + ys[i + 1]) / 2) for i in range(len(ys) - 1)]
    for k, (x, y) in enumerate(spots):
        if k in skip:
            out.append(None); continue
        act_, kit_ = FANS[(k + k0) % len(FANS)]
        a_ = A('%s_%d' % (pre, k), act_, GR, f0, f1, kit_)
        a_.at(f0, x, y, PI / 2 + ((k * 37) % 9 - 4) * 0.04)
        a_.play(clips[(k + k0) % len(clips)], f0 - 20 - (k * 29) % 90, f1 + 10)
        out.append(a_)
    return out


# =================================================================== SETS
f3d.collection('set_gr')
GR = Set('gr', (0, 0))
sets.pitch(GR)
for sy in (-1, 1):
    sets.goal(GR, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
CROWD = (CLARET, SKY, (0.92, 0.92, 0.92), (0.15, 0.16, 0.20), (0.75, 0.72, 0.60))
GREYW = (0.32, 0.34, 0.38)
sets.stand(GR, 'standW', (-43.2, 0, 0), PI / 2, 84, tiers=6, crowd=CROWD, density=0.82, seed=3, wall=GREYW)
sets.stand(GR, 'standE', (41.5, 0, 0), -PI / 2, 60, tiers=4, crowd=CROWD, density=0.5, roof=False, seed=7, wall=GREYW)
sets.hoardings(GR, 37.8, -48, 48, cols=((0.06, 0.10, 0.40), WHT, (0.75, 0.62, 0.05), WHT, (0.10, 0.40, 0.18)))
r = GR.root
box('terr', (5.7, 88, 0.06), (-40.4, 0, 0.0), mat('terrconc', (0.50, 0.50, 0.52), rough=0.9), r, bevel=0)
mr_ = mat('railwhite', (0.90, 0.90, 0.88), rough=0.45)
box('rail1', (0.06, 88, 0.06), (RAILX, 0, 1.06), mr_, r, bevel=0.01)
box('rail2', (0.05, 88, 0.05), (RAILX, 0, 0.56), mr_, r, bevel=0.01)
many('railposts', [(RAILX, y, 0.53, 0.06, 0.06, 1.06) for y in range(-42, 43, 3)], mr_, r)
sets.bench(GR, (-36.45, -11.2, 0), PI / 2, 4.2, col=CLARET)
sets.bench(GR, (-36.45, 11.2, 0), PI / 2, 4.2, col=(0.06, 0.12, 0.45))
# north end: clubhouse with the club name;  south end: fence, trees and houses
box('club', (24, 7, 5.2), (-16, 63.6, 2.6), pbr('brick_wall', tile=2.0, fallback=(0.55, 0.27, 0.20)), r, bevel=0)
box('clubroof', (25, 8, 0.4), (-16, 63.6, 5.4), mat('slate', (0.22, 0.22, 0.26)), r, bevel=0)
box('clubsign', (14.5, 0.12, 1.7), (-16, 60.0, 3.9), mat('signblue', (0.05, 0.12, 0.45), rough=0.5), r, bevel=0.02)
text('clubtxt', 'OXFORD CITY F.C.', 1.15, (-16, 59.90, 3.9), mat('signwhite', (1, 1, 1), emit=1.0), r, rot=R90, font=FONT)
for i in range(5):
    box('clubwin', (1.6, 0.1, 1.2), (-25 + i * 4.5, 60.05, 1.7), mat('clubglass', (0.10, 0.14, 0.18), rough=0.1), r, bevel=0)
box('fenceS', (90, 0.12, 2.2), (0, -59.5, 1.1), mat('fence', (0.20, 0.35, 0.22), rough=0.7), r, bevel=0)
box('fenceN', (90, 0.12, 2.2), (30, 60.5, 1.1), mat('fence', (0.20, 0.35, 0.22), rough=0.7), r, bevel=0)
sets.trees(GR, [(-40 + i * 6.5, -64 - (i % 2) * 2.5) for i in range(14)], seed=4)
sets.trees(GR, [(6 + i * 6.0, 65 + (i % 2) * 2) for i in range(8)], seed=5)
sets.trees(GR, [(49 + (i % 2) * 3, -45 + i * 7.5) for i in range(13)], seed=6)
for i in range(6):
    hx = -36 + i * 14
    box('house', (9, 7, 6), (hx, -74, 3), pbr('brick_wall', tile=2.0, fallback=(0.55, 0.30, 0.22)), r, bevel=0)
    box('houseroof', (9.6, 7.6, 1.6), (hx, -74, 6.8), mat('slate', (0.22, 0.22, 0.26)), r, bevel=0)
f3d.collection('sb2'); sets.scoreboard(GR, (15, 61.2, 7.4), FONT, home='OXFORD CITY', away='WEST HAM', score=(0, 2))
f3d.collection('sb4'); sets.scoreboard(GR, (15, 61.2, 7.4), FONT, home='OXFORD CITY', away='WEST HAM', score=(0, 4))
f3d.collection('set_gr')
sun('sunA', 65, 24, 4.0, col='sunA')            # from the pitch side (+X): lights everyone who looks at the pitch
sun('sunB', -65, 24, 4.0, col='sunB')           # from the stand side (-X): lights everyone who looks at the fans

# ---------------------------------------------------------------- dressing room
f3d.collection('set_dr')
DR = Set('dr', (600, 0))
sets.dressing_room(DR, FONT, n=7, empty_idx=3, shirt=(CLARET, SKY))
r = DR.root
m_dw = mat('drwall', (0.93, 0.93, 0.90), rough=0.9)
box('drwl', (0.15, 7.4, 3.2), (-6.0, -0.9, 1.6), m_dw, r, bevel=0)
box('drwr', (0.15, 7.4, 3.2), (6.0, -0.9, 1.6), m_dw, r, bevel=0)
box('drwf', (12, 0.15, 3.2), (0, -4.5, 1.6), m_dw, r, bevel=0)
box('drceil', (12, 7.4, 0.1), (0, -0.9, 3.25), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('drstripe2', (12, 0.03, 0.35), (0, -4.41, 2.75), mat('whuclaret', CLARET, rough=0.85), r, bevel=0)
box('drdoor', (1.0, 0.06, 2.1), (-3.6, -4.40, 1.05), mat('drdoor', (0.25, 0.28, 0.33), rough=0.5), r, bevel=0.01)
box('drboard', (1.8, 0.05, 1.1), (1.2, -4.40, 1.75), mat('tacgreen', (0.10, 0.36, 0.18), rough=0.6), r, bevel=0.01)
box('drboardl', (1.7, 0.052, 0.02), (1.2, -4.395, 1.75), mat('line', (0.96, 0.96, 0.96), rough=0.8), r, bevel=0)
for k, x_ in enumerate((-3.5, 0.0, 3.5)):
    f3d.area('drl%d' % k, DR.p(x_, -1.2, 3.1), 85, 2.5, target=DR.p(x_, -0.6, 0), color=(1.0, 0.96, 0.90))
    box('drlamp%d' % k, (1.6, 0.4, 0.04), DR.p(x_, -1.2, 3.18), mat('lampw', (1, 1, 0.96), emit=2.5), None, bevel=0)

# ---------------------------------------------------------------- street (the courier)
f3d.collection('set_str')
STR = Set('str', (400, 0))
r = STR.root
box('pave', (40, 4.2, 0.1), (0, 0.4, -0.03), pbr('stone_paving', tile=1.5, fallback=(0.55, 0.55, 0.55)), r, bevel=0)
box('road', (40, 9, 0.08), (0, -6.2, -0.05), pbr('asphalt', tile=3.0, fallback=(0.22, 0.22, 0.24)), r, bevel=0)
box('swall', (40, 0.3, 7), (0, 2.65, 3.5), pbr('brick_wall', tile=2.0, fallback=(0.55, 0.30, 0.22)), r, bevel=0)
for k, x_ in enumerate((-9.0, -2.6, 3.8, 10.2)):
    box('sdoor', (1.0, 0.08, 2.1), (x_, 2.47, 1.05), mat('sdoor%d' % (k % 2), ((0.08, 0.22, 0.14), (0.35, 0.08, 0.08))[k % 2], rough=0.4), r, bevel=0.01)
    box('sdfr', (1.2, 0.06, 2.25), (x_, 2.49, 1.12), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
    box('swin', (1.3, 0.06, 1.3), (x_ + 2.4, 2.48, 1.75), mat('clubglass', (0.10, 0.14, 0.18), rough=0.1), r, bevel=0)
    box('swfr', (1.5, 0.05, 1.5), (x_ + 2.4, 2.50, 1.75), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
van = empty('van', STR.p(5.0, -2.5, 0))
mv_ = mat('vanwhite', (0.92, 0.92, 0.90), rough=0.35)
box('vanb', (3.3, 1.95, 1.75), (0.75, 0, 1.25), mv_, van, bevel=0.06)
box('vanc', (1.5, 1.9, 1.15), (-1.6, 0, 0.95), mv_, van, bevel=0.10)
box('vanws', (0.06, 1.7, 0.6), (-2.33, 0, 1.25), mat('carglass', (0.10, 0.13, 0.16), rough=0.08), van, bevel=0)
box('vansw', (0.9, 0.04, 0.5), (-1.7, 0.96, 1.22), mat('carglass', (0.10, 0.13, 0.16), rough=0.08), van, bevel=0)
box('vanstripe', (3.2, 0.03, 0.32), (0.75, 0.985, 1.45), mat('vanred', (0.80, 0.08, 0.08), rough=0.4), van, bevel=0)
text('vantxt', 'EXPRESS PARCELS', 0.24, (0.75, 1.01, 1.45), mat('signwhite', (1, 1, 1), emit=1.0), van, rot=(PI / 2, 0, PI), font=FONT)
for sx in (-1.55, 1.6):
    for sy in (-0.9, 0.9):
        cyl('vanw', 0.36, 0.26, (sx, sy, 0.36), M_BLK(), van, rot=(PI / 2, 0, 0), seg=20)
        cyl('vanh', 0.20, 0.27, (sx, sy, 0.36), M_CHR(), van, rot=(PI / 2, 0, 0), seg=14)
sun('sun_str', 20, 30, 3.6)

# ---------------------------------------------------------------- manager's office
f3d.collection('set_off')
OFF = Set('off', (200, 0))
sets.office(OFF, wall=(0.62, 0.58, 0.54), accent=CLARET)
box('plate', (0.44, 0.05, 0.11), OFF.p(0.0, 0.58, 0.835), mat('platewood', (0.20, 0.11, 0.05), rough=0.4), None, bevel=0.008)
text('platetxt', 'MANAGER', 0.075, OFF.p(0.0, 0.552, 0.835), mat('plategold', (0.95, 0.78, 0.25), emit=0.6), None, rot=R90, font=FONT)
box('whuscarf', (1.6, 0.03, 0.26), OFF.p(-0.4, 3.10, 2.35), mat('whuclaret', CLARET, rough=0.85), None, bevel=0.01)
box('whuscarf2', (1.6, 0.032, 0.07), OFF.p(-0.4, 3.098, 2.35), mat('whusky', SKY, rough=0.85), None, bevel=0)
sun('sun_off', 150, 30, 2.2)

# ---------------------------------------------------------------- announcer's box
f3d.collection('set_pa')
PA = Set('pa', (800, 0))
r = PA.root
m_wood = mat('pawood', (0.42, 0.28, 0.16), rough=0.6)
box('pafloor', (5, 5, 0.06), (0, 0, 0), mat('pafl', (0.25, 0.25, 0.27), rough=0.7), r, bevel=0)
box('paback', (5, 0.12, 3), (0, 1.5, 1.5), m_wood, r, bevel=0)
box('pal', (0.12, 5, 3), (-2.2, 0, 1.5), m_wood, r, bevel=0)
box('par', (0.12, 5, 3), (2.2, 0, 1.5), m_wood, r, bevel=0)
box('paceil', (5, 5, 0.1), (0, 0, 2.7), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('padesk', (2.6, 0.7, 0.06), (0, -0.25, 0.80), mat('deskwood', (0.36, 0.20, 0.10), rough=0.4), r, bevel=0.01)
box('padeskf', (2.6, 0.05, 0.80), (0, -0.60, 0.40), m_wood, r, bevel=0)
cyl('micb', 0.07, 0.025, (0.12, -0.20, 0.845), M_BLK(), r, seg=18)
cyl('mics', 0.009, 0.30, (0.12, -0.15, 0.99), M_CHR(), r, rot=(-0.35, 0, 0), seg=8)
sphere('mich', 0.036, (0.12, -0.10, 1.14), mat('micgrey', (0.25, 0.25, 0.27), rough=0.7, metal=0.4), r, seg=14)
box('pasheet', (0.21, 0.30, 0.004), (-0.42, -0.22, 0.833), mat('paper', (0.97, 0.97, 0.95), rough=0.8), r, bevel=0)
for j in range(9):
    box('pashl', (0.15, 0.005, 0.001), (-0.42, -0.10 - j * 0.027, 0.836), mat('ink', (0.1, 0.1, 0.2)), r, bevel=0)
box('paamp', (0.55, 0.32, 0.20), (0.85, -0.20, 0.93), mat('ampgrey', (0.18, 0.18, 0.20), rough=0.5), r, bevel=0.01)
for j in range(4):
    cyl('paknob', 0.022, 0.02, (0.68 + j * 0.11, -0.365, 0.95), M_CHR(), r, rot=(PI / 2, 0, 0), seg=12)
box('pawin', (1.6, 0.05, 0.9), (0.4, 1.43, 1.75), mat('winsky', (0.42, 0.62, 0.90), emit=0.55), r, bevel=0)
box('papost', (2.0, 0.03, 1.2), (-1.2, 1.43, 1.7), mat('whuclaret', CLARET, rough=0.85), r, bevel=0)
f3d.area('pal1', PA.p(0.6, -1.8, 2.4), 70, 2.0, target=PA.p(0, 0.4, 1.4), color=(1.0, 0.94, 0.86))
f3d.area('pal2', PA.p(-1.5, 0.2, 2.3), 30, 1.5, target=PA.p(0, 0.4, 1.5), color=(0.9, 0.95, 1.0))

# =================================================================== ACT 1: THE TERRACE, FIRST HALF (shots 1-4, 9-23)
STV = (-38.05, -4.6)                                       # Steve at the rail, facing the pitch (+X)
HAR = (-35.4, -4.1)                                        # Harry in his technical area
FY = (-7.3, -6.4, -5.5, -3.7, -2.8, -1.9)                  # fans along the rail (Steve stands in the gap)
f3d.collection('act_ter')
a0, a1 = C[1][0], C[23][1]
fill('te_fill', GR, (-36.6, -3.2, 2.0), (STV[0], STV[1], 1.6), 170, 2.0)
fill('te_fill2', GR, (-37.2, -5.6, 2.0), (HAR[0], HAR[1], 1.6), 150, 2.0)
F1 = fans('fa', a0, a1, FY)
f_laugh = C[20][0]
for k_ in (2, 3, 7, 8):
    F1[k_].play(('gestic_laugh_loud', 'gestic_laugh_extreme')[k_ % 2], f_laugh - 6, a1 + 10, blend=10, offset=20)
    lice.expr(F1[k_], f_laugh - 6, 'neutral'); lice.expr(F1[k_], f_laugh + 4, 'joy')
sub_ = squad('sb1', GR, a0, a1, [(-36.5, -12.3, PI / 2), (-36.5, -10.6, PI / 2)])
for s_ in sub_:
    s_.at(a0, None, None, None, z=-0.03); s_.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)


TG_PITCH = target(GR, -30.0, -4.3, 1.55, 'tg_pitch')


def steve_terr(pre, f0, f1, clip='idle_neutral_02', x=None, look=0.85):
    a = A(pre, 'steve', GR, f0, f1)
    a.at(f0, x or STV[0], STV[1], PI / 2)
    a.play(clip, f0 - 30, f1 + 10)
    if look:
        a.look(TG_PITCH, [(f0, look), (f1, look)])
    return a


def cupped(a, f0, f1, ramp=0):
    """right hand beside the mouth (shouting): fingers up, palm to the mouth"""
    fw, lf = dirs(PI / 2)
    off = fw * 0.075 - lf * 0.088 + Vector((0, 0, -0.035))
    a.reach('R', f0, f1, lambda fr: tuple(hw(a, fr, 0.0) + off), pole=tuple(-lf * 0.6 + Vector((0, 0, -1))),
            hand_dir=tuple(fw * 0.25 + Vector((0, 0, 1))), hand_up=tuple(-fw + Vector((0, 0, 0.2))), ramp=ramp, curl=0.08)


def shouting(a, f0, f1, step=7):
    for k, fr in enumerate(range(int(f0), int(f1), step)):
        lice.expr(a, fr, 'shout', 0.8 if k % 2 == 0 else 0.4)


# shots 1-2: the hook - Steve giving it plenty
st1 = steve_terr('st1', C[1][0], C[2][1], 'idle_angry_01')
cupped(st1, C[1][0] - 1, C[2][1] + 1)
shouting(st1, C[1][0] - 2, C[2][1] + 2)
# shots 2-4: Harry watches the game, turns round, points
hr1 = A('hr1', 'harry', GR, C[2][0], C[4][1])
f_t0, f_t1 = F(2.80), F(3.34)
hr1.at(C[2][0], HAR[0], HAR[1], PI / 2); hr1.at(f_t0, HAR[0], HAR[1], PI / 2); hr1.at(f_t1, HAR[0], HAR[1], -PI / 2 - 0.12)
hr1.play('idle_neutral_01', C[2][0] - 30, f_t0 + 6); hr1.play('idle_angry_01', f_t0 - 4, C[4][1] + 10, blend=10)
face(hr1, f_t0 - 6, 'neutral'); face(hr1, f_t0 + 6, 'angry')
TG_ST = Vector(GR.p(STV[0], STV[1], 1.66))
point(hr1, 'R', f_t1 - 4, C[4][1] + 1, TG_ST, ramp=9)
hr1.look(target(GR, STV[0], STV[1], 1.66, 'tg_st'), [(f_t0, 0.0), (f_t1 + 2, 0.7), (C[4][1], 0.7)])
talk(hr1, 4.36, 5.06, 'angry', 'angry_talk')
# shots 9-10: who he was
st2 = steve_terr('st2', C[9][0], C[10][1])
face(st2, C[9][0], 'neutral'); face(st2, F(10.3), 'neutral'); face(st2, F(10.7), 'smile', 0.5)
# shots 11-12: shouting about Chapman
st3 = steve_terr('st3', C[11][0], C[12][1], 'idle_angry_01')
cupped(st3, C[11][0] - 1, C[12][1] + 1)
shouting(st3, C[11][0] - 2, C[12][1] + 2)
# shots 14-20: Harry spins round; Steve freezes, answers, laughs
st4 = steve_terr('st4', C[14][0], C[20][1], 'idle_angry_01', look=0)
st4.look(target(GR, HAR[0], HAR[1], 1.66, 'tg_har'), [(C[14][0], 0.85), (C[20][1], 0.85)])
f_oi = F(17.12)
st4.play('idle_neutral_01', f_oi - 12, C[20][0] + 2, blend=10)
st4.play('gestic_laugh_loud', C[20][0] - 6, C[20][1] + 10, blend=10, offset=24)
shouting(st4, C[14][0] - 2, f_oi - 14)
face(st4, f_oi - 8, 'shout', 0.4); face(st4, f_oi - 2, 'surprised')
face(st4, F(19.50), 'surprised'); face(st4, F(19.56), 'surprised_shut'); face(st4, F(19.64), 'surprised'); face(st4, F(19.80), 'surprised')
face(st4, F(19.94), 'surprised_shut'); face(st4, C[20][0] - 8, 'surprised_shut')
for k, fr in enumerate(range(C[20][0] - 2, C[20][1] + 2, 6)):
    lice.expr(st4, fr, 'joy' if k % 2 == 0 else 'smile_talk')
hr2 = A('hr2', 'harry', GR, C[14][0], C[19][1])
f_t0, f_t1 = F(15.62), F(16.18)
hr2.at(C[14][0], HAR[0], HAR[1], PI / 2); hr2.at(f_t0, HAR[0], HAR[1], PI / 2); hr2.at(f_t1, HAR[0], HAR[1], -PI / 2 - 0.12)
hr2.play('idle_neutral_01', C[14][0] - 30, f_t0 + 6); hr2.play('idle_angry_01', f_t0 - 4, C[19][1] + 10, blend=10)
face(hr2, f_t0 - 6, 'neutral'); face(hr2, f_t0 + 6, 'angry'); face(hr2, f_oi - 2, 'angry'); face(hr2, f_oi + 2, 'shout'); face(hr2, F(17.34), 'shout', 0.7)
talk(hr2, 17.38, 19.50, 'angry', 'angry_talk')
face(hr2, F(19.56), 'stern'); face(hr2, F(19.94), 'stern')
talk(hr2, 19.96, 21.20, 'stern', 'angry_talk')
point(hr2, 'R', F(16.75), C[19][1] + 1, TG_ST, ramp=9)
hr2.look(target(GR, STV[0], STV[1], 1.66, 'tg_st2'), [(f_t0, 0.0), (f_t1 + 2, 0.7), (C[19][1], 0.7)])
# shots 20-23: the kit man and the shirt
hr3 = A('hr3', 'harry', GR, C[20][0], C[23][1])
hr3.at(C[20][0], HAR[0] + 0.3, HAR[1] + 1.5, -PI / 2 + 0.25); hr3.play('idle_neutral_02', C[20][0] - 40, C[23][1] + 10)
face(hr3, C[20][0], 'smile', 0.6)
st5 = steve_terr('st5', C[21][0], C[22][1], look=0)
face(st5, C[21][0], 'surprised_shut'); face(st5, F(23.30), 'surprised_shut'); face(st5, F(23.50), 'surprised')
KM = (-37.12, -4.6)
km1 = A('km1', 'kitman', GR, C[21][0], C[23][1])
km1.at(C[21][0], KM[0], KM[1], -PI / 2); km1.play('idle_neutral_01', C[21][0] - 30, C[23][1] + 10)
face(km1, C[21][0], 'smile', 0.7)
SHK = ((22.30, -37.43, 1.40), (22.60, -37.43, 1.40), (23.00, -37.44, 1.50), (23.40, -37.52, 1.50), (25.10, -37.52, 1.50))


def shp(fr):
    t = (fr - 1) / FPS
    for (ta, xa, za), (tb, xb, zb) in zip(SHK, SHK[1:]):
        if t <= tb:
            u = max(0.0, min(1.0, (t - ta) / (tb - ta))); u = u * u * (3 - 2 * u)
            return Vector(GR.p(xa + (xb - xa) * u, STV[1], za + (zb - za) * u))
    return Vector(GR.p(SHK[-1][1], STV[1], SHK[-1][2]))


shr = shirt_prop('shirt3'); shs = empty('shirt3_s'); shr.parent = shs; show_between(shs, C[21][0], C[23][1])
shr.rotation_euler = (0, 0, -PI / 2)                         # the number faces Steve (-X)
for fr in range(C[21][0] - 1, C[23][1] + 2):
    key(shr, 'location', fr, tuple(shp(fr)))
# kit man faces -X: his left hand is on -Y.  Hands on the shoulders of the shirt, from above
for side, sg in (('L', -1), ('R', 1)):
    km1.reach(side, C[21][0] - 1, C[23][1] + 1, lambda fr, sg=sg: tuple(shp(fr) + Vector((0.035, sg * 0.20, 0.0))),
              pole=(0.2, sg * 0.8, -0.6), hand_dir=(-0.8, 0, -0.6), hand_up=(0, -sg, 0), curl=0.6)
# Steve takes it by the bottom corners
for side, sg in (('L', 1), ('R', -1)):
    st5.reach(side, F(22.95), C[22][1] + 1, lambda fr, sg=sg: tuple(shp(fr) + Vector((-0.045, sg * 0.238, -0.25))),
              pole=(-0.2, sg * 0.7, -0.7), hand_dir=(1, 0, 0.15), hand_up=(0, 0, 1), ramp=13, curl=0.5)
st5.look(target(GR, -37.5, STV[1], 1.28, 'tg_shirt'), [(C[21][0], 0.0), (F(22.9), 0.0), (F(23.3), 0.55), (C[22][1], 0.55)])

# 1  HOOK: Steve in the crowd, shouting
sh = S(1, 30, GR, 'act_ter', 'sunA')
cam(sh, (-36.85, -4.05, 1.60), (-36.95, -4.18, 1.62), hp(st1, C[1][0] + 8), hh=1.0, fstop=2.8)
# 2  the friendly: Harry watching, the fans behind him
sh = S(2, 40, GR, 'act_ter', 'sunA')
squad('p2', GR, C[2][0], C[2][1], [((-30.5, -9.5), (0.2, 1)), ((-28.5, -1.0), (-0.1, -1))])
cam(sh, (-31.0, -6.6, 1.50), (-31.5, -6.3, 1.52), (-36.3, -3.85, 1.45), hh=1.2, fstop=8.0)
# 3  Harry turns round
sh = S(3, 34, GR, 'act_ter', 'sunB')
cam(sh, (-36.95, -5.75, 1.58), (-36.85, -5.55, 1.60), hp(hr1, f_t0 - 20 + (F(2.80) - f_t0)), hp(hr1, F(3.5)), hh=1.0, fstop=3.5)
# 4  ...and points straight at me (Steve's eyes)
sh = S(4, 32, GR, 'act_ter', 'sunB')
cam(sh, (-38.0, -4.62, 1.66), (-37.86, -4.60, 1.66), hp(hr1, F(4.2), 0.02), hh=0.9, fstop=4.0)
glatko.punch(sh, F(4.70), amount=1.08)
# 9  a courier among the fans
sh = S(9, 38, GR, 'act_ter', 'sunA')
cam(sh, (-35.9, -6.5, 1.52), (-36.1, -6.2, 1.54), hp(st2, C[9][0] + 10, 0.0), hh=1.1, fstop=4.5)
# 10  never played a professional match
sh = S(10, 30, GR, 'act_ter', 'sunA')
cam(sh, (-36.9, -5.15, 1.64), (-36.98, -5.02, 1.66), hp(st2, C[10][0] + 12), hh=0.8, fstop=2.8)
# 11  shouting all first half
sh = S(11, 34, GR, 'act_ter', 'sunA')
cam(sh, (-36.25, -3.55, 1.48), (-36.40, -3.75, 1.52), hp(st3, C[11][0] + 14, 0.02), hh=1.1, fstop=3.5)
# 12  "...better than our striker" (over his shoulder, the pitch)
sh = S(12, 26, GR, 'act_ter', 'sunB')
squad('p12', GR, C[12][0], C[12][1], [((-27.0, -7.0), (1, 0.5)), ((-22.0, 1.5), (1, -0.3)), ((-17.0, -9.0), (0.6, 1))])
squad('o12', GR, C[12][0], C[12][1], [((-24.0, -2.5), (1, 0.2)), ((-19.0, -6.0), (1, 0.6))], kit='oxf')
ch12 = A('ch12', 'chapman', GR, C[12][0], C[12][1])
go(ch12, C[12][0] - 8, C[12][1] + 12, (-29.5, -3.2), (1, 0.1), 'walk_slow_01')
cam(sh, (-38.72, -4.02, 1.80), (-38.66, -4.08, 1.79), (-27.5, -3.25, 1.05), hh=0.9, dof=False)
# 13  Lee Chapman
sh = S(13, 30, GR, 'sunB')
CHP = (-15.0, -1.5)
ch13 = A('ch13', 'chapman', GR, C[13][0], C[13][1])
ch13.at(C[13][0], CHP[0], CHP[1], -PI / 2 + 0.35); ch13.play('idle_breathe_01', C[13][0] - 20, C[13][1] + 10)
face(ch13, C[13][0], 'sad', 0.8)
fill('ch_fill', GR, (CHP[0] - 2.0, CHP[1] - 1.6, 2.0), (CHP[0], CHP[1], 1.7), 240, 2.0)
squad('o13', GR, C[13][0], C[13][1], [((-9.0, 1.0), (1, 0.3))], kit='oxf')
cam(sh, (CHP[0] - 1.35, CHP[1] - 0.75, 1.66), (CHP[0] - 1.22, CHP[1] - 0.62, 1.70), hp(ch13, C[13][0] + 15), hh=0.8, fstop=2.8)
# 14  Harry spins round (from the pitch)
sh = S(14, 38, GR, 'act_ter', 'sunA')
cam(sh, (-33.5, -2.7, 1.52), (-33.7, -2.95, 1.54), (HAR[0], HAR[1], 1.52), hh=1.1, fstop=5.6)
# 15  "Oi!"
sh = S(15, 28, GR, 'act_ter', 'sunB')
cam(sh, (-36.72, -4.52, 1.64), (-36.62, -4.48, 1.66), hp(hr2, F(17.0)), hh=0.8, fstop=2.8)
glatko.punch(sh, f_oi, amount=1.08)
# 16  "Can you play as good as you talk?"
sh = S(16, 36, GR, 'act_ter', 'sunB')
cam(sh, (-37.25, -5.25, 1.50), (-37.15, -5.10, 1.52), hp(hr2, F(18.0), -0.06), hh=1.0, fstop=3.5)
# 17  "What's your name, son?"
sh = S(17, 30, GR, 'act_ter', 'sunB')
cam(sh, (-36.78, -5.18, 1.62), (-36.68, -5.08, 1.64), hp(hr2, F(19.1)), hh=0.8, fstop=2.8)
# 18  "Steve."
sh = S(18, 28, GR, 'act_ter', 'sunA')
cam(sh, (-36.95, -4.95, 1.64), (-37.0, -4.9, 1.65), hp(st4, F(19.7)), hh=0.7, fstop=2.8)
# 19  "What size boots are you, Steve?" (over Harry's shoulder)
sh = S(19, 38, GR, 'act_ter', 'sunA')
cam(sh, (-34.15, -5.15, 1.78), (-34.30, -5.05, 1.76), (-37.3, -4.45, 1.50), hh=1.0, fstop=6.0)
# 20  I thought he was joking
sh = S(20, 34, GR, 'act_ter', 'sunA')
cam(sh, (-36.35, -3.95, 1.56), (-36.50, -4.05, 1.58), hp(st4, C[20][0] + 14, 0.0), hh=1.0, fstop=3.5)
# 21  the kit man with a shirt
sh = S(21, 38, GR, 'act_ter', 'sunA')
cam(sh, (-36.10, -6.55, 1.55), (-36.25, -6.35, 1.56), (-37.55, -4.6, 1.40), hh=1.0, fstop=5.0)
# 22  handed me a West Ham shirt
sh = S(22, 34, GR, 'act_ter', 'sunA')
cam(sh, (-36.42, -3.72, 1.72), (-36.50, -3.80, 1.70), (-37.86, -4.62, 1.52), hh=0.8, fstop=5.6)
# 23  number three (Steve's eyes)
sh = S(23, 48, GR, 'act_ter', 'sunB')
cam(sh, (-38.60, -4.57, 1.62), (-38.50, -4.60, 1.61), (-37.5, -4.6, 1.37), hh=0.6, fstop=5.6)
glatko.punch(sh, F(24.42), amount=1.08)

# =================================================================== ACT 2: THE GROUND (shots 5-7), the scoreboards (24, 52)
# 5  July 1994: the ground
sh = S(5, 46, GR, 'act_ter', 'sunA')
squad('p5', GR, C[5][0], C[5][1], [((-12, -14), (1, 0.4)), ((-4, -4), (1, 0.1)), ((-18, 4), (0.8, -0.5)), ((4, -16), (-1, 0.5)), ((-8, 10), (1, -0.2))])
squad('o5', GR, C[5][0], C[5][1], [((-9, -9), (1, 0.3)), ((2, -1), (-1, 0.1)), ((-14, -1), (1, 0.2)), ((6, 8), (-1, -0.4))], kit='oxf')
cam(sh, (26, -40, 13.0), (23.5, -37, 12.2), (-20, -2, 1.5), hh=1.2, dof=False)
# 6  West Ham
sh = S(6, 40, GR, 'sunA')
squad('p6', GR, C[6][0], C[6][1], [((-3.5, -11.5), (0.45, 1)), ((-6.5, -13.5), (0.4, 1)), ((0.5, -15.0), (0.3, 1))], clip='run_neutral_01')
squad('o6', GR, C[6][0], C[6][1], [((-5.0, -9.0), (0.5, 1))], kit='oxf', clip='run_neutral_01')
cam(sh, (2.2, -4.6, 1.0), (2.6, -3.4, 1.05), (-2.6, -9.6, 1.25), (-1.2, -6.6, 1.25), hh=1.3, fstop=6.5, ease=0.0)
# 7  away at Oxford City
sh = S(7, 34, GR, 'sunA')
cam(sh, (-11.5, 38.0, 2.0), (-12.3, 40.5, 2.2), (-16, 60.0, 3.9), hh=0.9, dof=False)
# 24  half-time: two-nil up
sh = S(24, 30, GR, 'sunA', 'sb2')
cam(sh, (15.7, 31.0, 4.6), (15.4, 33.5, 5.0), (15, 61.2, 7.4), hh=0.8, dof=False)
# 52  four-nil
sh = S(52, 30, GR, 'sunA', 'sb4')
cam(sh, (14.3, 31.0, 4.6), (14.6, 33.5, 5.0), (15, 61.2, 7.4), hh=0.8, dof=False)

# =================================================================== ACT 3: THE COURIER (shots 8, 56)
def courier(pre, f0, f1, x0):
    a = A(pre, 'steve', STR, f0, f1)
    pos = go(a, f0 - 8, f1 + 10, (x0, 0.2), (-1, 0), 'walk_neutral_01')
    bx = box(pre + 'box', (0.34, 0.40, 0.26), (0, 0, 0), mat('cardboard', (0.55, 0.40, 0.24), rough=0.85), None, bevel=0.008)
    box(pre + 'tape', (0.345, 0.06, 0.262), (0, 0, 0), mat('tape', (0.72, 0.60, 0.40), rough=0.5), bx, bevel=0)
    box(pre + 'lbl', (0.004, 0.14, 0.09), (-0.171, 0.06, 0.02), mat('paper', (0.97, 0.97, 0.95), rough=0.8), bx, bevel=0)
    bs = empty(pre + 'box_s'); bx.parent = bs; show_between(bs, f0, f1)
    bp = lambda fr: Vector(STR.p(pos(fr)[0] - 0.36, 0.2, 1.10 + 0.012 * math.sin(fr * 0.68)))
    for fr in range(f0 - 9, f1 + 11):
        key(bx, 'location', fr, tuple(bp(fr)))
    # walking towards -X: his left is -Y.  Hands flat on the two sides, fingers forward, thumbs up
    for side, sg in (('L', -1), ('R', 1)):
        a.reach(side, f0 - 8, f1 + 9, lambda fr, sg=sg: tuple(bp(fr) + Vector((0.02, sg * 0.225, -0.02))),
                pole=(0.3, sg * 0.7, -0.7), hand_dir=(-1, 0, 0.05), hand_up=(0, 0, 1), curl=0.15)
    return a, pos


f3d.collection('act_str')
fill('str_fill', STR, (-2.0, -1.8, 2.0), (0.5, 0.2, 1.5), 260, 2.5)
cr8, p8 = courier('cr8', C[8][0], C[8][1], 1.9)
face(cr8, C[8][0], 'neutral')
sh = S(8, 40, STR, 'act_str')
f0, f1 = C[8]
cam(sh, (p8(f0)[0] - 2.5, 1.25, 1.42), (p8(f1)[0] - 2.35, 1.15, 1.44), (p8(f0)[0] + 0.25, 0.0, 1.32), (p8(f1)[0] + 0.25, 0.0, 1.32), hh=1.1, fstop=4.5, ease=0.0)
use('act_str')
cr56, p56 = courier('cr56', C[56][0], C[56][1], 2.4)
face(cr56, C[56][0], 'neutral'); face(cr56, F(62.2), 'neutral'); face(cr56, F(62.6), 'smile', 0.6)
sh = S(56, 36, STR, 'act_str')
f0, f1 = C[56]
cam(sh, (p56(f0)[0] - 2.3, 1.2, 1.50), (p56(f1)[0] - 2.0, 1.1, 1.54), (p56(f0)[0] + 0.1, 0.1, 1.46), (p56(f1)[0] + 0.1, 0.1, 1.50), hh=1.1, fstop=4.0, ease=0.0)

# =================================================================== ACT 4: THE DRESSING ROOM (shots 25-31, 53)
f3d.collection('act_dr')
D0, D1 = C[25][0], C[31][1]
HD_ = (0.1, -1.0)                                          # Harry, facing the bench (+Y)
CD_ = (-1.0, 1.80)                                         # Chapman, sat on the bench
SD_ = (1.0, 0.55)                                          # Steve, stood in his new shirt
MD_ = (1.32, 0.97)                                         # Alvin Martin, right behind him
fill('dr_fill', DR, (-1.4, -2.6, 2.2), (0.3, 0.6, 1.4), 60, 2.0)
fill('dr_fill2', DR, (2.6, -1.8, 2.0), (1.0, 0.6, 1.6), 50, 1.5)
fill('dr_fill3', DR, (-0.9, 1.3, 1.9), (HD_[0], HD_[1], 1.65), 55, 1.2)
hd1 = A('hd1', 'harry', DR, D0, D1)
hd1.at(D0, HD_[0], HD_[1], PI + 0.15); hd1.play('idle_neutral_01', D0 - 30, D1 + 10)
tg_c = target(DR, CD_[0], CD_[1], 1.25, 'tg_chap'); tg_s = target(DR, SD_[0], SD_[1], 1.66, 'tg_stv')
hd1.look(tg_c, [(D0, 0.7), (F(27.95), 0.7), (F(28.15), 0.0)])
hd1.look(tg_s, [(D0, 0.0), (F(27.95), 0.0), (F(28.15), 0.7), (D1, 0.7)])
face(hd1, D0, 'stern')
talk(hd1, 27.28, 28.82, 'stern', 'angry_talk')
face(hd1, F(29.2), 'smile', 0.5)
cd1 = A('cd1', 'chapman', DR, D0, D1)
cd1.at(D0, CD_[0], CD_[1], 0.0, z=-0.04); cd1.play('sit_chair_idle_neutral_01', D0 - 40, D1 + 10)
cd1.look(target(DR, HD_[0], HD_[1], 1.62, 'tg_hd'), [(D0, 0.3), (F(27.3), 0.3), (F(27.5), 0.75), (D1, 0.75)])
face(cd1, D0, 'neutral'); face(cd1, F(27.42), 'neutral'); face(cd1, F(27.62), 'surprised'); face(cd1, F(28.6), 'surprised', 0.7)
for k, (x_, clip_) in enumerate(((-3.0, 'sit_chair_idle_look_around'), (-2.0, 'sit_chair_idle_neutral_01'), (2.6, 'sit_chair_idle_look_around'), (3.3, 'sit_chair_idle_neutral_01'))):
    m_ = A('dm%d' % k, WH[k], DR, D0, D1, 'whu%d' % NUMS[k])
    m_.at(D0, x_, 1.80, 0.0, z=-0.04); m_.play(clip_, D0 - 30 - k * 31, D1 + 10)
sd1 = A('sd1', 'steve_k', DR, D0, C[29][1])
sd1.at(D0, SD_[0], SD_[1], 0.0); sd1.play('idle_neutral_02', D0 - 30, C[29][1] + 10)
face(sd1, D0, 'neutral'); face(sd1, F(28.02), 'neutral'); face(sd1, F(28.20), 'surprised'); face(sd1, F(28.86), 'surprised')
face(sd1, F(29.10), 'surprised_shut'); face(sd1, F(30.4), 'surprised_shut', 0.6); face(sd1, F(30.8), 'smile', 0.5)
sd1.look(tg_d := target(DR, SD_[0], SD_[1] - 0.45, 1.05, 'tg_down'), [(D0, 0.0), (F(28.9), 0.0), (F(29.3), 0.55), (F(30.0), 0.55), (F(30.3), 0.0)])
md1 = A('md1', 'martin', DR, D0, C[29][1])
md1.at(D0, MD_[0] + 0.9, MD_[1] + 0.25, -0.5); md1.play('idle_neutral_01', D0 - 50, C[29][1] + 10)
face(md1, D0, 'smile', 0.5)
# 30-31: Alvin Martin taps him on the back of the head (twice), Steve's head nods
E0, E1 = C[30][0], C[31][1]
sd2 = A('sd2', 'steve_k', DR, E0, E1)
sd2.at(E0, SD_[0], SD_[1], 0.0); sd2.play('idle_neutral_02', E0 - 30 + (E0 - D0), E1 + 10)
md2 = A('md2', 'martin', DR, E0, E1)
hd_m = math.atan2(SD_[0] - MD_[0], -(SD_[1] - MD_[1]))
md2.at(E0, MD_[0], MD_[1], hd_m); md2.play('idle_neutral_01', E0 - 50, E1 + 10)
fw_m, lf_m = dirs(hd_m)
f_c1, f_c2 = F(32.52), F(32.90)
HB = hw(sd2, f_c1, 0.0) + Vector((0.0, 0.118, -0.035))        # back of Steve's head


def tap(fr):
    back = -fw_m * 0.20 + Vector((0, 0, 0.05))
    for fc in (f_c1, f_c2):
        if fc - 5 <= fr <= fc + 5:
            u = 1 - abs(fr - fc) / 5.0
            return tuple(HB + back * (1 - u * u * (3 - 2 * u)))
    return tuple(HB + back)


md2.reach('R', F(32.0), E1 + 1, tap, pole=tuple(-lf_m * 0.7 + Vector((0, 0, -0.7))), hand_dir=tuple(fw_m * 0.45 + Vector((0, 0, 1))),
          hand_up=tuple(lf_m), ramp=10, curl=0.1)
face(md2, E0, 'smile'); face(md2, f_c1 - 3, 'smile'); face(md2, f_c1 + 2, 'joy'); face(md2, E1, 'joy')
md2.look(tg_s, [(E0, 0.4), (E1, 0.4)])
nod = []
for fc in (f_c1, f_c2):
    nod += [(fc - 1, 0.0), (fc + 3, 0.42), (fc + 9, 0.05)]
sd2.look(tg_d, [(E0, 0.0)] + nod + [(E1, 0.0)])
face(sd2, E0, 'smile', 0.4); face(sd2, f_c1 - 2, 'smile', 0.4); face(sd2, f_c1 + 2, 'surprised'); face(sd2, f_c1 + 12, 'joy'); face(sd2, E1, 'joy')

# 25  half-time: Harry looked at Chapman
sh = S(25, 30, DR, 'act_dr')
cam(sh, (-0.72, 0.72, 1.46), (-0.60, 0.55, 1.50), hp(hd1, D0 + 16), hh=0.8, fstop=2.8)
# 26  "Lee, you're off."
sh = S(26, 32, DR, 'act_dr')
cam(sh, (-0.42, -0.10, 1.16), (-0.52, 0.10, 1.18), hp(cd1, F(27.7)), hh=0.8, fstop=2.8)
glatko.punch(sh, F(27.72), amount=1.06)
# 27  "Steve, you're on."
sh = S(27, 30, DR, 'act_dr')
cam(sh, (0.52, -1.05, 1.56), (0.60, -0.85, 1.60), hp(sd1, F(28.4)), hh=0.8, fstop=2.8)
glatko.punch(sh, F(28.48), amount=1.07)
# 28  I didn't think I'd get on (looking down at the shirt)
sh = S(28, 34, DR, 'act_dr')
cam(sh, (1.78, -0.72, 1.30), (1.62, -0.62, 1.34), hp(sd1, F(29.5), -0.08), hh=0.9, fstop=3.2)
# 29  the dressing room
sh = S(29, 40, DR, 'act_dr')
cam(sh, (-2.6, -3.4, 1.50), (-2.35, -3.15, 1.50), (0.9, 0.1, 1.30), hh=1.1, fstop=8.0)
# 30  Alvin Martin
sh = S(30, 30, DR, 'act_dr')
cam(sh, (1.62, -0.72, 1.70), (1.55, -0.60, 1.71), hp(md2, E0 + 12), hh=0.8, fstop=2.8)
# 31  ...smacked me on the back of the head
sh = S(31, 36, DR, 'act_dr')
cam(sh, (3.45, -0.95, 1.62), (3.28, -0.80, 1.64), (1.16, 0.78, 1.60), hh=1.0, fstop=5.0)

# 53  the kit man took my shirt back
f3d.collection('act_dr2')
a0, a1 = C[53]
fill('dr2_fill', DR, (-0.2, -2.4, 2.2), (0.1, 0.3, 1.4), 60, 2.0)
SB_, KB_ = (-0.42, 0.3), (0.52, 0.3)
sb53 = A('sb53', 'steve', DR, a0, a1)
sb53.at(a0, SB_[0], SB_[1], PI / 2); sb53.play('idle_neutral_02', a0 - 30, a1 + 10)
kb53 = A('kb53', 'kitman', DR, a0, a1)
kb53.at(a0, KB_[0], KB_[1], -PI / 2); kb53.play('idle_neutral_01', a0 - 30, a1 + 10)
fsh = folded_shirt('fold53'); fss = empty('fold53_s'); fsh.parent = fss; show_between(fss, a0, a1)
f_gv = F(57.80)


def fsp(fr):
    u = max(0.0, min(1.0, (fr - (f_gv - 8)) / 12.0)); u = u * u * (3 - 2 * u)
    return Vector(DR.p(-0.12 + 0.22 * u, 0.3, 1.14))


for fr in range(a0 - 1, a1 + 2):
    key(fsh, 'location', fr, tuple(fsp(fr)))
for side, sg in (('L', 1), ('R', -1)):                        # Steve faces +X: his left is +Y.  Hands under the shirt, palms up
    sb53.reach(side, a0 - 1, a1 + 1, lambda fr, sg=sg: tuple(fsp(fr) + Vector((-0.10, sg * 0.10, -0.045))),
               pole=(-0.3, sg * 0.6, -0.7), hand_dir=(1, -sg * 0.25, 0.0), hand_up=(0, sg, 0.15) if side == 'R' else (0, sg, 0.15), curl=0.15)
for side, sg in (('L', -1), ('R', 1)):                        # kit man faces -X: takes it from the far edge
    kb53.reach(side, f_gv - 14, a1 + 1, lambda fr, sg=sg: tuple(fsp(fr) + Vector((0.13, sg * 0.10, -0.045))),
               pole=(0.3, sg * 0.6, -0.7), hand_dir=(-1, -sg * 0.25, 0.0), hand_up=(0, sg, 0.15), ramp=12, curl=0.15)
face(sb53, a0, 'sad', 0.6); face(sb53, F(58.3), 'sad', 0.6); face(sb53, F(58.7), 'smile', 0.4)
face(kb53, a0, 'smile', 0.5)
sb53.look(target(DR, 0.0, 0.3, 1.12, 'tg_fold'), [(a0, 0.5), (F(58.2), 0.5), (F(58.6), 0.0)])
sh = S(53, 44, DR, 'act_dr2')
cam(sh, (-0.55, -2.35, 1.42), (-0.35, -2.20, 1.40), (0.03, 0.3, 1.30), hh=1.0, fstop=4.0)

# =================================================================== ACT 5: SECOND HALF - fans (three groups along the rail)
f3d.collection('fansA'); FA = fans('fb', C[32][0], END + 1, (-7.6, -6.5, -5.6, -4.6, -3.7, -2.7, -1.8), k0=3)
fill('fa_fill', GR, (-36.4, -4.6, 2.2), (FANX, -4.6, 1.5), 200, 3.0)
f3d.collection('fansB'); FB = fans('fc', C[43][0], C[51][1], (-19.4, -18.4, -17.5, -16.6, -15.6, -14.7, -13.8, -12.8), clips=CHEERS, k0=5)
fill('fb_fill', GR, (-36.2, -16.0, 2.2), (FANX, -16.0, 1.5), 240, 3.5)
for a_ in FB:
    lice.expr(a_, C[43][0], 'joy')
f3d.collection('fansC'); FC = fans('fd', C[48][0], C[50][1], (-33.4, -32.3, -31.2, -29.0, -27.9, -26.8), k0=8)

# =================================================================== ACT 6: WALKING OUT (shots 32-33, 58)
def walkout(pre, f0, f1, x0=-31.5):
    s = A(pre + 'st', 'steve_k', GR, f0, f1)
    pos = go(s, f0 - 8, f1 + 10, (x0, 2.0), (1, 0), 'walk_neutral_01')
    m = A(pre + 'mt', 'martin', GR, f0, f1)
    go(m, f0 - 8, f1 + 10, (x0 - 1.2, 3.35), (1, 0), 'walk_neutral_01', offset=11)
    for k, (dx, y) in enumerate(((-2.6, 1.9), (-4.0, 3.3), (-5.3, 2.0), (-6.8, 3.3))):
        w_ = A('%sw%d' % (pre, k), WH[k], GR, f0, f1, 'whu%d' % NUMS[k])
        go(w_, f0 - 8, f1 + 10, (x0 + dx, y), (1, 0), 'walk_neutral_01', offset=(k * 9 + 4) % 30)
    for k, dx in enumerate((-0.6, -2.7, -4.8)):
        o_ = A('%so%d' % (pre, k), OX[k], GR, f0, f1, 'oxf')
        go(o_, f0 - 8, f1 + 10, (x0 + dx, -0.6), (1, 0), 'walk_neutral_01', offset=(k * 13 + 7) % 30)
    return s, pos, m


f3d.collection('act_walk')
ws, wp, wm = walkout('wo', C[32][0], C[33][1])
face(ws, C[32][0], 'surprised_shut', 0.7); face(ws, F(34.1), 'smile', 0.6)
face(wm, C[32][0], 'smile', 0.6)
# 32  walking out for the second half
sh = S(32, 34, GR, 'act_walk', 'fansA', 'sunA')
f0, f1 = C[32]
cam(sh, (wp(f0)[0] + 3.5, 1.45, 1.52), (wp(f1)[0] + 3.2, 1.50, 1.54), (wp(f0)[0], 2.0, 1.70), (wp(f1)[0], 2.0, 1.70), hh=1.1, fstop=4.0, ease=0.0)
# 33  ...onto the pitch
sh = S(33, 38, GR, 'act_walk', 'fansA', 'sunA')
f0, f1 = C[33]
cam(sh, (-23.6, -2.6, 0.60), (-24.0, -2.3, 0.65), (wp(f0)[0] - 1.6, 2.5, 1.05), (wp(f1)[0] - 1.6, 2.5, 1.05), hh=1.2, fstop=9.0)
f3d.collection('act_walk2')
ws2, wp2, wm2 = walkout('wq', C[58][0], C[58][1], x0=-24.0)
face(ws2, C[58][0], 'smile', 0.7)
# 58  for forty-five minutes I played for West Ham
sh = S(58, 30, GR, 'act_walk2', 'fansA', 'sunA')
f0, f1 = C[58]
cam(sh, (wp2(f0)[0] + 2.6, -2.6, 1.20), (wp2(f1)[0] + 2.2, -2.4, 1.25), (wp2(f0)[0] - 0.5, 2.5, 1.15), (wp2(f1)[0] - 0.5, 2.5, 1.15), hh=1.2, fstop=6.5, ease=0.0)

# =================================================================== ACT 7: THE ANNOUNCER (shots 34-35) and the lad (36-38)
f3d.collection('act_pa')
a0, a1 = C[34][0], C[35][1]
an = A('an', 'announcer', PA, a0, a1)
an.at(a0, 0.0, 0.48, 0.0)
an.play('idle_neutral_01', a0 - 30, C[35][0] + 4); an.play('idle_scratch_head_01', C[35][0] - 6, a1 + 10, blend=10, offset=20)
face(an, a0, 'surprised_shut', 0.7); face(an, F(37.0), 'surprised_shut', 0.8)
ld = A('ld', 'lad', PA, a0, a1)
ld.at(a0, 1.05, 0.62, -PI / 2 + 0.3); ld.play('idle_neutral_02', a0 - 30, a1 + 10)
an.look(target(PA, -0.42, -0.22, 0.85, 'tg_sheet'), [(a0, 0.55), (F(36.1), 0.55), (F(36.4), 0.0)])
an.look(target(PA, 1.05, 0.62, 1.60, 'tg_lad'), [(a0, 0.0), (F(37.5), 0.0), (F(37.8), 0.6), (a1, 0.6)])
# 34  up in the stand, the announcer
sh = S(34, 36, PA, 'act_pa')
cam(sh, (0.55, -2.55, 1.50), (0.40, -2.25, 1.52), (0.05, 0.40, 1.50), hh=1.0, fstop=4.5)
# 35  had no idea who I was
sh = S(35, 30, PA, 'act_pa')
cam(sh, (-0.50, -0.95, 1.62), (-0.40, -0.85, 1.64), hp(an, F(37.2)), hh=0.8, fstop=2.8)

f3d.collection('act_lad')
a0, a1 = C[36][0], C[38][1]
fill('ladfill', GR, (-33.6, -3.0, 2.2), (HAR[0], HAR[1], 1.6), 220, 2.5)
hr4 = A('hr4', 'harry', GR, a0, a1)
hr4.at(a0, HAR[0], HAR[1], PI / 2 + 0.1); hr4.play('idle_neutral_01', a0 - 60, a1 + 10)
LDP = (-35.45, -2.95)
ld36 = A('ld36', 'lad', GR, C[36][0], C[36][1])
lp = go(ld36, C[36][0] - 8, C[36][1] + 10, (-35.35, 5.2), (0, -1), 'run_neutral_01')
ld38 = A('ld38', 'lad', GR, C[37][0], a1)
ld38.at(C[37][0], LDP[0], LDP[1], 0.12); ld38.play('idle_neutral_01', C[37][0] - 30, a1 + 10)
tg_ld = target(GR, LDP[0], LDP[1], 1.62, 'tg_ld38')
hr4.look(tg_ld, [(a0, 0.0), (F(40.5), 0.0), (F(40.9), 0.6), (a1, 0.6)])
face(hr4, a0, 'neutral')
talk(hr4, 40.74, 43.22, 'neutral', 'talk')
ld38.look(target(GR, HAR[0], HAR[1], 1.64, 'tg_hr4'), [(C[37][0], 0.5), (a1, 0.5)])
face(ld38, C[37][0], 'neutral'); face(ld38, F(41.9), 'neutral'); face(ld38, F(42.1), 'surprised')
# 36  so he sent someone down to ask
sh = S(36, 38, GR, 'act_lad', 'fansA', 'sunA')
f0, f1 = C[36]
cam(sh, (-34.35, -2.6, 1.30), (-34.45, -2.9, 1.34), (lp(f0)[0], lp(f0)[1], 1.35), (lp(f1)[0], lp(f1)[1], 1.35), hh=1.2, fstop=5.0, ease=0.0)
# 37  Harry didn't even blink
sh = S(37, 28, GR, 'act_lad', 'fansA', 'sunA')
cam(sh, (-34.25, -4.62, 1.62), (-34.36, -4.55, 1.64), hp(hr4, F(40.0)), hh=0.7, fstop=2.8)
# 38  he told him I was a Bulgarian star
sh = S(38, 38, GR, 'act_lad', 'fansA', 'sunA')
cam(sh, (-30.9, -3.30, 1.50), (-31.3, -3.45, 1.52), (-35.42, -3.52, 1.50), hh=1.0, fstop=5.6)

# =================================================================== ACT 8: ON THE PITCH (shots 39-51, 57, 59)
HERO = (-10.0, -18.0)
BD = (-9.0, -31.0)                                          # where the ball drops (he faces the south goal, -Y)
CEL = (-31.0, -16.0)                                        # celebration in front of the fans he stood with
LN = (-34.6, -30.0)                                         # the linesman on the touchline
# 39  ...from the World Cup
sh = S(39, 38, GR, 'sunA')
k39 = A('k39', 'steve_k', GR, C[39][0], C[39][1])
k39.at(C[39][0], HERO[0], HERO[1], PI / 2 - 0.5); k39.play('idle_neutral_01', C[39][0] - 30, C[39][1] + 10)
face(k39, C[39][0], 'stern', 0.7)
fill('k39_fill', GR, (HERO[0] + 2.0, HERO[1] - 2.0, 1.2), (HERO[0], HERO[1], 1.6), 260, 2.0)
squad('o39', GR, C[39][0], C[39][1], [(-13.0, -13.5, 2.2), (-6.0, -12.0, 2.6)], kit='oxf')
cam(sh, (HERO[0] + 1.25, HERO[1] - 1.55, 0.80), (HERO[0] + 1.05, HERO[1] - 1.35, 0.90), hp(k39, C[39][0] + 14, -0.10), hh=0.9, fstop=3.5)
glatko.punch(sh, F(42.56), amount=1.06)
# 40  the seventy-first minute
sh = S(40, 38, GR, 'sunA')
k40 = A('k40', 'steve_k', GR, C[40][0], C[40][1])
kp40 = go(k40, C[40][0] - 8, C[40][1] + 10, (-13.5, -21.0), (0.55, -1), 'run_neutral_01')
face(k40, C[40][0], 'stern')
o40 = A('o40', OX[0], GR, C[40][0], C[40][1], 'oxf')
go(o40, C[40][0] - 8, C[40][1] + 10, (-15.4, -19.6), (0.55, -1), 'run_neutral_01', offset=9)
f0, f1 = C[40]
cam(sh, (kp40(f0)[0] + 2.9, kp40(f0)[1] - 3.4, 1.15), (kp40(f1)[0] + 2.5, kp40(f1)[1] - 3.0, 1.20),
    (kp40(f0)[0], kp40(f0)[1], 1.40), (kp40(f1)[0], kp40(f1)[1], 1.40), hh=1.3, fstop=5.0, ease=0.0)
# 41  the ball dropped at my feet
sh = S(41, 40, GR, 'sunA')
k41 = A('k41', 'steve_k', GR, C[41][0], C[41][1])
k41.at(C[41][0], BD[0], BD[1], 0.0); k41.play('idle_breathe_01', C[41][0] - 20, C[41][1] + 10)
bl = sets.ball(GR, (0, 0, 0.11)); show_between(bl, C[41][0], C[41][1])
BXY = (BD[0] + 0.10, BD[1] - 0.62)
with interp('LINEAR'):
    for t_, z_ in ((44.50, 3.3), (44.62, 2.6), (44.78, 1.55), (44.92, 0.11), (45.03, 0.34), (45.14, 0.42), (45.25, 0.34), (45.36, 0.11),
                   (45.45, 0.20), (45.54, 0.11), (46.10, 0.11)):
        key(bl, 'location', F(t_), GR.p(BXY[0], BXY[1], z_))
        key(bl, 'rotation_euler', F(t_), (t_ * 5.0, 0, t_ * 1.3))
k41.look(target(GR, BXY[0], BXY[1], 0.4, 'tg_ball'), [(C[41][0], 0.0), (F(44.8), 0.5), (C[41][1], 0.6)])
cam(sh, (BD[0] + 1.25, BD[1] - 2.25, 0.24), (BD[0] + 1.10, BD[1] - 2.05, 0.28), (BXY[0], BXY[1] + 0.15, 0.62), (BXY[0], BXY[1] + 0.15, 0.48), hh=0.8, fstop=5.6)
# 42  I swung my boot (his face - the shot itself is never shown)
sh = S(42, 28, GR, 'sunA')
k42 = A('k42', 'steve_k', GR, C[42][0], C[42][1])
k42.at(C[42][0], BD[0], BD[1], 0.0); k42.play('idle_breathe_01', C[42][0] - 50, C[42][1] + 10)
face(k42, C[42][0], 'stern'); face(k42, F(46.3), 'stern'); face(k42, F(46.5), 'surprised')
k42.look(target(GR, BXY[0], BXY[1] - 1.0, 0.9, 'tg_ball2'), [(C[42][0], 0.5), (F(46.3), 0.5), (F(46.5), 0.0)])
fill('k42_fill', GR, (BD[0] + 1.6, BD[1] - 2.0, 1.8), (BD[0], BD[1], 1.7), 220, 2.0)
cam(sh, (BD[0] + 0.55, BD[1] - 1.30, 1.60), (BD[0] + 0.48, BD[1] - 1.18, 1.62), hp(k42, C[42][0] + 8), hh=0.8, fstop=2.8)
# 43  bottom corner: he wheels away to the fans, arms up
f3d.collection('act_cel')
a0, a1 = C[43][0], C[46][1]
fill('cel_fill', GR, (CEL[0] - 2.2, CEL[1] + 1.2, 2.0), (CEL[0], CEL[1], 1.7), 260, 2.0)
k43 = A('k43', 'steve_k', GR, C[43][0], C[43][1])
k43.at(C[43][0], CEL[0], CEL[1], -PI / 2); k43.play('cheer_04', C[43][0] - 58, C[43][1] + 10)
face(k43, C[43][0], 'joy')
m43 = squad('m43', GR, C[43][0], C[43][1], [((-29.6, -10.4), (-0.15, -1)), ((-29.0, -22.4), (-0.2, 1))], clip='run_neutral_01')
sh = S(43, 40, GR, 'act_cel', 'fansB', 'sunA')
cam(sh, (-25.9, -14.7, 1.15), (-26.6, -15.0, 1.25), (-32.6, -16.0, 1.75), hh=1.3, fstop=8.0)
# 44  it was like time stopped still (slow motion)
use('act_cel')
k44 = A('k44', 'steve_k', GR, C[44][0], C[44][1])
k44.at(C[44][0], CEL[0], CEL[1], -PI / 2); k44.play('cheer_04', C[44][0] - 8, C[44][1] + 10, speed=0.22, offset=92)
face(k44, C[44][0], 'joy')
for k, (x_, y_, hd_) in enumerate(((-29.9, -14.2, -2.2), (-29.6, -17.9, -1.0))):
    m_ = A('m44_%d' % k, WH[k], GR, C[44][0], C[44][1], 'whu%d' % NUMS[k])
    m_.at(C[44][0], x_, y_, hd_); m_.play('cheer_02', C[44][0] - 6, C[44][1] + 10, speed=0.22, offset=40 + k * 30)
    lice.expr(m_, C[44][0], 'joy')
sh = S(44, 30, GR, 'act_cel', 'sunB')
cam(sh, (-32.35, -16.55, 1.56), (-32.42, -15.75, 1.62), hp(k44, C[44][0] + 20, 0.03), hh=0.5, fstop=2.8, ease=0.3)
# 45  an hour earlier I'd been stood with those fans
sh = S(45, 40, GR, 'fansB', 'sunA')
cam(sh, (-34.3, -14.4, 1.42), (-34.5, -15.0, 1.46), (-38.2, -16.1, 1.58), hh=1.2, fstop=5.6)
# 46  just watching  /  47  that's when I saw the linesman
use('act_cel')
k46 = A('k46', 'steve_k', GR, C[46][0], C[47][1])
k46.at(C[46][0], CEL[0], CEL[1], -PI / 2 + 0.15); k46.play('idle_breathe_01', C[46][0] - 30, C[47][1] + 10)
f_see = F(52.50)
face(k46, C[46][0], 'joy'); face(k46, F(51.3), 'smile'); face(k46, f_see - 4, 'smile'); face(k46, f_see + 5, 'surprised_shut')
k46.look(target(GR, LN[0], LN[1], 1.7, 'tg_ln'), [(C[46][0], 0.0), (f_see - 3, 0.0), (f_see + 8, 0.75), (C[47][1], 0.75)])
sh = S(46, 30, GR, 'act_cel', 'sunB')
cam(sh, (-32.25, -15.55, 1.62), (-32.32, -15.70, 1.64), hp(k46, C[46][0] + 16), hh=0.8, fstop=2.8)
sh = S(47, 30, GR, 'act_cel', 'sunB')
cam(sh, (-32.15, -16.75, 1.60), (-32.05, -16.60, 1.62), hp(k46, f_see + 6), hh=0.8, fstop=2.8)
# 48-50  the linesman, flag up
f3d.collection('act_ln')
a0, a1 = C[48][0], C[50][1]
ln = A('ln', 'lino', GR, a0, a1)
ln.at(a0, LN[0], LN[1], PI / 2); ln.play('idle_neutral_01', a0 - 30, a1 + 10)
face(ln, a0, 'stern')
fw_l, lf_l = dirs(PI / 2)
ln._ev(a0 + 10)
shl = ln.arm.matrix_world @ ln.bone('R UpperArm').head
WR = shl + Vector((0.03, -0.02, 0.535 * ln.height))
ln.reach('R', a0 - 1, a1 + 1, tuple(WR), pole=(0, -1, 0.2), hand_dir=(0.25, 0, 1), hand_up=(-1, 0, 0.25), curl=1.0)
fl = flag('flag'); fls = empty('flag_s'); fl.parent = fls; show_between(fls, a0, a1)
fl.rotation_euler = (0, 0, -PI / 2)                           # cloth along the touchline (-Y)
fl.location = tuple(WR + Vector((0.035, 0.0, -0.03)))
fill('linofill', GR, (LN[0] + 2.4, LN[1] + 1.6, 2.2), (LN[0], LN[1], 1.8), 130, 2.0)
sh = S(48, 38, GR, 'act_ln', 'fansC', 'sunA')
cam(sh, (-31.0, -28.7, 1.45), (-31.4, -28.95, 1.50), (LN[0], LN[1], 1.80), hh=1.0, fstop=5.0)
sh = S(49, 30, GR, 'act_ln', 'fansC', 'sunA')
cam(sh, (-33.35, -29.0, 1.50), (-33.45, -29.15, 1.56), (WR.x + 0.03, WR.y - 0.18, WR.z + 0.42), hh=0.7, fstop=4.0)
glatko.punch(sh, F(53.80), amount=1.08)
sh = S(50, 28, GR, 'act_ln', 'fansC', 'sunA')
cam(sh, (-33.45, -30.55, 1.64), (-33.52, -30.45, 1.66), hp(ln, a0 + 30), hh=0.7, fstop=2.8)
# 51  goal disallowed: hands on his head
sh = S(51, 30, GR, 'fansB', 'sunA')
k51 = A('k51', 'steve_k', GR, C[51][0], C[51][1])
k51.at(C[51][0], CEL[0] + 1.5, CEL[1] - 0.5, 0.25); k51.play('idle_breathe_01', C[51][0] - 30, C[51][1] + 10)
fw_k, lf_k = dirs(0.25)
HT = hw(k51, C[51][0] + 10, 0.0)
for side, sg in (('L', 1), ('R', -1)):
    k51.reach(side, C[51][0] - 1, C[51][1] + 1, tuple(HT + lf_k * sg * 0.100 + fw_k * 0.01 + Vector((0, 0, 0.055))),
              pole=tuple(fw_k * 0.7 + lf_k * sg * 0.55 + Vector((0, 0, -0.5))), hand_dir=tuple(-fw_k * 0.22 - lf_k * sg * 0.18 + Vector((0, 0, 1))),
              hand_up=tuple(-fw_k), curl=0.18)
face(k51, C[51][0], 'sad')
fill('k51_fill', GR, (CEL[0] + 3.0, CEL[1] - 2.6, 2.0), (CEL[0] + 1.5, CEL[1] - 0.5, 1.7), 220, 2.0)
cam(sh, (CEL[0] + 2.0, CEL[1] - 1.95, 1.60), (CEL[0] + 1.92, CEL[1] - 1.80, 1.62), hp(k51, C[51][0] + 12, 0.10), hh=0.8, fstop=2.8)
# 57  the number three on his back
sh = S(57, 34, GR, 'fansA', 'sunA')
BK = (-22.0, -3.0)
k57 = A('k57', 'steve_k', GR, C[57][0], C[57][1])
k57.at(C[57][0], BK[0], BK[1], -PI / 2 + 0.1); k57.play('idle_neutral_01', C[57][0] - 30, C[57][1] + 10)
cam(sh, (BK[0] + 2.15, BK[1] + 0.45, 1.42), (BK[0] + 1.85, BK[1] + 0.38, 1.44), (BK[0], BK[1], 1.40), hh=0.9, fstop=3.5)
# 59  the greatest moment of my life
sh = S(59, 28, GR, 'fansA', 'sunA')
FIN = (-24.0, -4.0)
k59 = A('k59', 'steve_k', GR, C[59][0], C[59][1])
k59.at(C[59][0], FIN[0], FIN[1], PI / 2 - 0.3); k59.play('idle_breathe_01', C[59][0] - 30, C[59][1] + 10)
face(k59, C[59][0], 'smile', 0.3); face(k59, F(66.0), 'smile', 0.5); face(k59, F(66.6), 'smile')
fill('k59_fill', GR, (FIN[0] + 2.2, FIN[1] - 1.8, 1.9), (FIN[0], FIN[1], 1.7), 240, 2.0)
cam(sh, (FIN[0] + 1.42, FIN[1] - 0.72, 1.62), (FIN[0] + 1.18, FIN[1] - 0.60, 1.65), hp(k59, C[59][0] + 20), hh=0.6, fstop=2.8, ease=0.3)

# =================================================================== ACT 9: HARRY, THE MANAGER (shots 54-55)
f3d.collection('act_off')
a0, a1 = C[54][0], C[55][1]
fill('of_fill', OFF, (-1.4, -0.6, 1.9), (0, 1.6, 1.2), 60, 1.5)
fill('of_fill2', OFF, (2.2, -0.9, 1.9), (0.3, 1.6, 1.3), 45, 1.5)
ho = A('ho', 'harry', OFF, a0, a1)
ho.at(a0, 0.0, 1.76, 0.0, z=0.02); ho.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
face(ho, a0, 'neutral'); face(ho, F(60.1), 'neutral'); face(ho, F(60.5), 'smile')
sh = S(54, 36, OFF, 'act_off')
cam(sh, (-0.9, -2.9, 1.62), (-0.65, -2.45, 1.56), (0.05, 1.5, 1.12), hh=1.1, fstop=6.5)
sh = S(55, 30, OFF, 'act_off')
cam(sh, (-0.58, -0.05, 1.36), (-0.48, 0.10, 1.34), hp(ho, F(60.6)), hh=0.8, fstop=2.8)

# =================================================================== blinks (after every expression key), output
NOBLINK = ('hr4', 'k44')                                    # "Harry didn't even blink"; slow motion
for a_ in ACTORS:
    if getattr(a_, '_faceplan', None) is not None and a_.name not in NOBLINK and (a_.f1 - a_.f0) > 24:
        lice.blinks(a_, a_.f0, a_.f1, seed=len(a_.name) * 7 + a_.f0)

RENDER = os.path.join(BASE, 'render')
AUDIO = os.path.join(BASE, 'glas', NAME + '_mix.wav')
MULT = 2


def reassemble(preview=False):
    import glob
    tag = 'prev' if preview else 'final60'
    d = os.path.join(RENDER, NAME + '_shots_' + tag)
    clips = {i: (glob.glob(os.path.join(d, 's%02d_*' % i)) or [None])[0] for i in f3d.SHOTS}
    scene.render.resolution_percentage = 30 if preview else 100
    vs = scene.view_settings                       # the clips already carry the AgX look: joining them must not apply it again (it darkens)
    old = (vs.view_transform, vs.look, vs.exposure)
    vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0.0
    try:
        f3d.assemble(clips, AUDIO, os.path.join(RENDER, '%s_%s_' % (NAME, tag)), 1 if preview else MULT)
    finally:
        vs.view_transform = old[0]; vs.look = old[1]; vs.exposure = old[2]
    return clips


def render_final(only=None, preview=False):
    tag = 'prev' if preview else 'final60'
    prog = os.path.join(RENDER, 'progress_s_%s.txt' % tag)
    open(prog, 'w').write('start\n')
    if preview:
        scene.render.resolution_percentage = 30
        scene.eevee.taa_render_samples = 8
    else:
        scene.render.resolution_percentage = 100
        scene.eevee.taa_render_samples = int(os.environ.get('K_SMP', '32'))
    m = 1 if preview else MULT
    clips = f3d.render_shots(os.path.join(RENDER, NAME + '_shots_' + tag), only or list(f3d.SHOTS), prog, mult=m, blur=not preview)
    reassemble(preview)
    open(prog, 'a').write('FINAL DONE\n')
    return clips


# only the actors that live inside a shot are evaluated when it renders (the others are hidden: 3.6 s -> 0.7 s per frame)
for a_ in ACTORS:
    os_ = set([a_.root]) | set(a_.root.children_recursive)
    for o_ in bpy.data.objects:
        if o_.name.startswith(a_.name + '_'):
            os_.add(o_); os_ |= set(o_.children_recursive)
    a_._objs = list(os_)
_activate0 = f3d.activate


def _activate(idx):
    sh = _activate0(idx)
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
print('STEVE_BUILT frames', END, 'shots', len(f3d.SHOTS), 'objects', len(bpy.data.objects))
