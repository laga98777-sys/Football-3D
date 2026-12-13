# Boxing Day video - scene i kadrovi (izvrsava se iz boxing.py, u istom prostoru imena).  EEVEE, 30 fps.
# Pravila: bez natpisa, niko ne prolazi kroz nista, likovi ostri, udarac i gol se ne prikazuju, whoosh samo po potrebi.
import sets2, svijet
importlib.reload(sets2); importlib.reload(svijet)
_vs = open(os.path.join(BASE, 'videi', 'vardy', 'vardy_sc.py'), encoding='utf-8').read()
exec(compile(_vs[:_vs.index('CUTS = [')], 'vardy_sc_head', 'exec'))                      # sun, fill, plight
_rs = open(os.path.join(BASE, 'videi', 'robertson', 'robertson_sc.py'), encoding='utf-8').read()

CUTS = [0.00, 1.62, 3.50, 5.24, 6.96, 8.06, 9.86, 11.58, 13.76, 15.30, 17.52, 18.82, 21.18, 23.46, 24.82, 25.40, 27.14, 28.06,
        30.10, 32.16, 34.10, 35.26, 36.36, 38.68, 40.34, 41.92, 43.38, 45.06, 47.32, 49.50, 50.66, 53.92, 54.90, 56.98,
        60.82, 61.94, 63.62]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
BGS = {}                                                    # world strength per shot (default 0.22 = outdoors)
for _i in (2, 5, 9, 14, 17, 21, 33):
    BGS[_i] = 0.03                                          # interiors without a view
for _i in (6, 13, 23):
    BGS[_i] = 0.30                                          # tunnel
for _i in (31,):
    BGS[_i] = float(os.environ.get('B_KANBG', '0.9'))       # office: the pitches through the window
for _i in (19, 20):
    BGS[_i] = float(os.environ.get('BD_EVE', '0.07'))       # an evening under the floodlights
NIGHT, EVENING = set(), set()
exec(compile(_vs[_vs.index('def use(name):'):_vs.index('# =================================================================== SETS')], 'vardy_sc_fn', 'exec'))
EX = EXL * 3
sets2.sky(strength=0.22, sun_obj=SUN)
SUN.data.energy = 0.0
exec(compile(_rs[_rs.index('def fly(sh, segs'):_rs.index('def ear_phone(')], 'rob_helpers', 'exec'))     # fly, loc, hold, smartphone
exec(compile(_rs[_rs.index('LINE = lambda'):_rs.index('FX = (2.0, 6.2, 2)')], 'rob_arena', 'exec'))       # arena()

# =================================================================== SETS
FX = (2.0, 6.2, 2)                                          # where the real 3D fans stand (x0, x1, rows)
FXC = 4.1
STA, QA = arena('sa', 3000, 'publika_02', None)   # crowd = cards only (11. 12.: no 3D fans)              # a full ground
STC, QC = arena('sc', 3800, None)                          # an empty ground
for _n, _az in (('sunA', -40), ('sunB', 40), ('sunC', 140), ('sunD', -140)):
    sun(_n, _az, 24, 5.0, col=_n)
sun('sunF', -40, 50, float(os.environ.get('BD_FL', '3.4')), color=(0.80, 0.88, 1.0), col='sunF')     # floodlights: cool and from high up

f3d.collection('set_tun')
TUN = Set('tun', (4200, 0))
sets2.tunel(TUN, sun=False, cams=False)

f3d.collection('set_svl')                                   # Ipswich's dressing room (blue shirts)
SVL = Set('svl', (4700, 0))
sets2.svlacionica(SVL, shirt='12309E', trim='F0F0EC', empty_bays=(6,))
SEATX = 0.335

f3d.collection('set_kan')
KAN = Set('kan', (5400, 0))
sets2.kancelarija(KAN, sky_on=False, cams=False)
GCH = (0.0, 2.95)                                           # a chair for the visitor
m_gch = sets2.wood('gchair', '5A3A22', 'XY', False, rough=0.5)
box('gch_seat', (0.46, 0.46, 0.05), (GCH[0], GCH[1], 0.455), sets2.cloth('gch_cloth', (0.16, 0.17, 0.20)), KAN.root, bevel=0.015)
box('gch_back', (0.44, 0.05, 0.50), (GCH[0], GCH[1] + 0.235, 0.78), m_gch, KAN.root, bevel=0.01)
many('gch_legs', [(GCH[0] + sx * 0.20, GCH[1] + sy * 0.20, 0.215, 0.04, 0.04, 0.43) for sx in (-1, 1) for sy in (-1, 1)], m_gch, KAN.root)

exec(compile(_rs[_rs.index("# ---------------------------------------------------------------- the family living room (evening)"):
                 _rs.index('# =================================================================== helpers')], 'rob_home', 'exec'))   # HOME, SOFA, LAP

# ---------------------------------------------------------------- the small ground (touchline y=5, rail y=9, houses behind)
f3d.collection('set_nl')
NL = Set('nl', (1000, 0))
SITR = (0.62, 0.05, 0.05)
sets.small_ground(NL, kit=SITR)
r = NL.root
for _o in list(r.children):
    _n = _o.name.split('.')[0]
    if _n == 'nl_grass':
        _o.data.materials[0] = sets2.grass_mat('nlpitch', stripe=6.0, light='5A8226', dark='4C7320')
    elif _n == 'hwin':
        _o.data.materials[0] = mat('nlglass', (0.10, 0.13, 0.17), rough=0.15)
    elif _n == 'house':
        _o.data.materials[0] = pbr('brick_wall', tile=2.0, fallback=(0.50, 0.30, 0.22))
box('nlpark', (64, 7.0, 0.05), (0, 13.2, 0.0), pbr('asphalt', tile=3.0, fallback=(0.20, 0.20, 0.22)), r, bevel=0)
box('nlwallS', (120, 0.25, 1.7), (0, -23.0, 0.85), pbr('brick_wall', tile=2.0, fallback=(0.50, 0.30, 0.22)), r, bevel=0)
sets.trees(NL, [(-56 + i * 7.0, -27 - (i % 2) * 2.5) for i in range(17)], seed=4)
box('nlrail2', (64, 0.05, 0.05), (0, 9.0, 0.55), mat('rail', (0.92, 0.92, 0.92), rough=0.5), r, bevel=0)
box('nlterr', (64, 2.6, 0.05), (0, 10.2, 0.0), mat('terrconc', (0.50, 0.50, 0.52), rough=0.9), r, bevel=0)

# ---------------------------------------------------------------- a railway compartment (he sits at x=-0.5, y=0.85, facing -Y; the window is on x=-1)
f3d.collection('set_trn')
TRN = Set('trn', (7000, 0))
r = TRN.root
m_pan = sets2.wood('trnpanel', '6B4226', 'YZ', False, rough=0.55)
m_pan2 = sets2.wood('trnpanel2', '6B4226', 'XZ', False, rough=0.55)
m_seat = sets2.cloth('trnseat', (0.36, 0.10, 0.09))
m_brass = mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3)
box('trfloor', (2.0, 2.7, 0.06), (0, 0, -0.03), pbr('wood_floor', tile=1.5, fallback=(0.30, 0.22, 0.15)), r, bevel=0)
box('trceil', (2.0, 2.7, 0.06), (0, 0, 2.33), mat('trnceil', (0.86, 0.82, 0.72), rough=0.9), r, bevel=0)
box('trwlow', (0.08, 2.7, 0.95), (-1.0, 0, 0.475), m_pan, r, bevel=0)
box('trwtop', (0.08, 2.7, 0.36), (-1.0, 0, 2.13), m_pan, r, bevel=0)
for sy in (-1, 1):
    box('trwpil', (0.08, 0.50, 1.0), (-1.0, sy * 1.10, 1.45), m_pan, r, bevel=0)
    box('trend', (2.0, 0.08, 2.3), (0, sy * 1.33, 1.15), m_pan2, r, bevel=0)
    box('trbseat', (1.84, 0.65, 0.50), (0, sy * 0.925, 0.25), m_seat, r, bevel=0.04)
    box('trbback', (1.84, 0.16, 0.95), (0, sy * 1.25, 0.95), m_seat, r, bevel=0.05)
    many('trrack%d' % sy, [(0, sy * (1.24 - k * 0.07), 1.86, 1.84, 0.015, 0.015) for k in range(5)], m_brass, r)
    many('trrackb%d' % sy, [(sx, sy * 1.10, 1.80, 0.02, 0.34, 0.02) for sx in (-0.9, 0.0, 0.9)], m_brass, r)
box('trwin', (0.02, 1.70, 1.0), (-1.03, 0, 1.45), mat('trnsky', (0.78, 0.86, 1.0), emit=float(os.environ.get('BD_WIN', '0.5'))), r, bevel=0)
box('trwinbar', (0.05, 0.04, 1.0), (-0.98, 0, 1.45), m_pan, r, bevel=0)
box('trwinsill', (0.14, 1.70, 0.04), (-0.94, 0, 0.95), m_pan, r, bevel=0.005)
box('trcorr', (0.08, 2.7, 2.3), (1.0, 0, 1.15), m_pan, r, bevel=0)
box('trdoor', (0.02, 0.70, 1.05), (0.955, 0, 1.45), mat('trnglass', (0.10, 0.13, 0.17), rough=0.15), r, bevel=0)
box('trcase', (0.62, 0.30, 0.20), (0.35, 1.10, 1.98), pbr('leather', tile=0.6, tint=(0.45, 0.28, 0.16), fallback=(0.36, 0.22, 0.12)), r, bevel=0.02)
box('trbag', (0.46, 0.28, 0.26), (0.30, 0.92, 0.63), pbr('leather', tile=0.6, tint=(0.30, 0.20, 0.13), fallback=(0.25, 0.17, 0.10)), r, bevel=0.05)
box('trlamp', (0.30, 0.30, 0.04), (0, 0, 2.28), mat('lampw', (1, 1, 0.96), emit=2.5), r, bevel=0)
f3d.area('trn_win', TRN.p(-0.86, 0.15, 1.55), 150, 1.2, target=TRN.p(0.1, 0.7, 1.1), color=(1.0, 0.93, 0.82))
f3d.area('trn_front', TRN.p(0.55, -0.85, 1.55), 110, 1.4, target=TRN.p(-0.5, 0.85, 1.15), color=(1.0, 0.86, 0.70)).data.use_shadow = False
f3d.area('trn_top', TRN.p(0, 0, 2.2), 60, 1.0, target=TRN.p(0, 0, 0), color=(1.0, 0.90, 0.76))
TS = (-0.50, 0.85)

# ---------------------------------------------------------------- the mill gate, 1871 (wall on y=6, gate |x| < 1.6, street runs towards -Y)
f3d.collection('set_mill')
MILL = Set('mill', (7400, 0))
r = MILL.root
m_brick = pbr('brick_wall', tile=2.0, fallback=(0.50, 0.30, 0.22))
m_brick2 = pbr('brick_wall', tile=2.0, tint=(0.80, 0.74, 0.70), fallback=(0.42, 0.26, 0.20))
m_cob = pbr('stone_paving', tile=2.0, fallback=(0.38, 0.37, 0.36))
m_dark = mat('millwin', (0.06, 0.07, 0.09), rough=0.2)
m_gate = sets2.wood('millgate', '3E2A1A', 'XZ', False, rough=0.6)
m_stone = mat('millstone', (0.62, 0.60, 0.55), rough=0.85)
box('mground', (60, 70, 0.06), (0, 5, -0.03), m_cob, r, bevel=0)
for sx in (-1, 1):
    box('mwall', (14.4, 0.45, 5.2), (sx * 8.8, 6.0, 2.6), m_brick, r, bevel=0)
    box('mcap', (14.6, 0.60, 0.16), (sx * 8.8, 6.0, 5.28), m_stone, r, bevel=0.01)
    box('mpier', (0.70, 0.70, 5.6), (sx * 1.95, 6.0, 2.8), m_brick2, r, bevel=0.02)
    box('mpiercap', (0.90, 0.90, 0.22), (sx * 1.95, 6.0, 5.71), m_stone, r, bevel=0.02)
    box('mleaf', (0.10, 1.55, 3.3), (sx * 1.55, 6.95, 1.65), m_gate, r, bevel=0.01)
    many('mleafb%d' % sx, [(sx * 1.49, 6.95, 0.5 + k * 1.15, 0.03, 1.5, 0.10) for k in range(3)], mat('iron', (0.06, 0.06, 0.07), rough=0.5, metal=0.6), r)
    box('mhouse', (7.0, 22, 6.4), (sx * 8.0, -7.0, 3.2), m_brick2, r, bevel=0)
    box('mroof', (7.6, 22.4, 0.30), (sx * 8.0, -7.0, 6.55), mat('slate', (0.16, 0.17, 0.19), rough=0.7), r, bevel=0)
    many('mhwin%d' % sx, [(sx * 4.49, -16.0 + k * 2.2, zz, 0.04, 0.80, 1.20) for k in range(9) for zz in (1.75, 4.5) if not (zz < 2 and k % 3 == 1)], m_dark, r)
    many('mhsill%d' % sx, [(sx * 4.46, -16.0 + k * 2.2, zz - 0.66, 0.10, 0.96, 0.08) for k in range(9) for zz in (1.75, 4.5) if not (zz < 2 and k % 3 == 1)], m_stone, r)
    many('mhdoor%d' % sx, [(sx * 4.48, -16.0 + k * 2.2, 1.05, 0.05, 0.90, 2.10) for k in range(9) if k % 3 == 1], m_gate, r)
    many('mhstep%d' % sx, [(sx * 4.35, -16.0 + k * 2.2, 0.06, 0.30, 1.10, 0.12) for k in range(9) if k % 3 == 1], m_stone, r)
    many('mchim%d' % sx, [(sx * 8.0, -16.0 + k * 4.4, 7.2, 0.7, 0.5, 1.1) for k in range(5)], m_brick, r)
    cyl('mlamp', 0.045, 3.0, (sx * 3.6, -3.0, 1.5), mat('iron', (0.06, 0.06, 0.07), rough=0.5, metal=0.6), r, seg=10)
    box('mlamph', (0.26, 0.26, 0.34), (sx * 3.6, -3.0, 3.15), mat('lampglass', (1.0, 0.84, 0.55), emit=0.8), r, bevel=0.02)
box('mlintel', (4.6, 0.30, 0.30), (0, 6.0, 5.0), mat('iron', (0.06, 0.06, 0.07), rough=0.5, metal=0.6), r, bevel=0.01)
box('mmill', (26, 10, 11), (0, 22.0, 5.5), m_brick, r, bevel=0)
many('mmwin', [(-11.0 + i * 2.2, 16.98, 2.2 + k * 2.8, 1.1, 0.06, 1.8) for i in range(11) for k in range(3)], m_dark, r)
many('mmsill', [(-11.0 + i * 2.2, 16.94, 1.22 + k * 2.8, 1.3, 0.12, 0.10) for i in range(11) for k in range(3)], m_stone, r)
box('mmroof', (26.6, 10.6, 0.4), (0, 22.0, 11.2), mat('slate', (0.16, 0.17, 0.19), rough=0.7), r, bevel=0)
cyl('mstack', 1.25, 26.0, (8.5, 24.0, 13.0), m_brick2, r, r2=0.85, seg=24)
cyl('mstackrim', 0.98, 0.5, (8.5, 24.0, 26.2), m_stone, r, seg=24)
many('mcrates', [(-3.4 + (k % 2) * 0.75, 7.4 + (k // 2) * 0.8, 0.35 + (k % 3 == 0) * 0.0, 0.7, 0.7, 0.7) for k in range(4)], sets2.wood('crate', '8A6A42', 'XZ', False, rough=0.7), r)
cyl('mbarrel', 0.34, 0.9, (3.3, 7.6, 0.45), sets2.wood('barrel', '5A3A22', 'XZ', False, rough=0.6), r, seg=20)


# =================================================================== helpers
CALM = ('idle_neutral_01', 'claphands_01', 'idle_waiting_01', 'idle_neutral_02', 'claphands_01', 'idle_look_around_01')
COLD = ('idle_waiting_01', 'idle_neutral_02', 'idle_look_around_01')
JOY = ('cheer_02', 'cheer_04', 'cheer_01', 'claphands_01', 'cheer_02', 'cheer_03')
CLAP = ('claphands_01', 'cheer_02', 'claphands_01', 'idle_neutral_02', 'claphands_01')
RAILY = 9.62
WORK = ('fan_o', 'fan_s', 'fan_d', 'fan_w', 'fan_e', 'fan_s', 'fan_o')


def fans3(pre, S_, Q, f0, f1, clips, exs=None, talk=None):
    """11. 12.: the user does not need 3D supporters - the crowd is cards only (5x faster)"""
    return []
    out = []
    for k, (fx, fy, fz) in enumerate(Q['fans3d']):
        a_ = A('%s_%d' % (pre, k), FSRC[k % len(FSRC)], S_, f0, f1)
        a_.at(f0, fx, fy, random.Random(k).uniform(-0.15, 0.15), z=fz)
        a_.play(clips[(k * 5) % len(clips)], f0 - 20 - (k * 29) % 90, f1 + 10)
        if exs:
            lice.expr(a_, f0, exs[k % len(exs)])
        if talk and k % 2 == 0:
            chat(a_, f0 + (k % 5), f1, talk[0], talk[1], step=5 + k % 3)
        out.append(a_)
    return out


def railfans(pre, f0, f1, xs, clips=CALM, exs=('neutral', 'smile', 'neutral'), k0=0, src=None):
    """a handful of men behind the rail of the small ground, facing the pitch"""
    out = []
    src = src or FSRC
    for k, x in enumerate(xs):
        a_ = A('%s_%d' % (pre, k), src[(k + k0) % len(src)], NL, f0, f1)
        a_.at(f0, x, RAILY + ((k * 37) % 5) * 0.05, ((k * 37) % 9 - 4) * 0.05)
        a_.play(clips[(k * 5 + k0) % len(clips)], f0 - 20 - (k * 29) % 90, f1 + 10)
        lice.expr(a_, f0, exs[k % len(exs)])
        out.append(a_)
    return out


def home_sit(pre, f0, f1, actor, x=0.0):
    a = A(pre, actor, HOME, f0, f1)
    a.at(f0, SOFA[0] + x, SOFA[1], 0.0, z=-0.04)
    a.play('sit_chair_idle_neutral_01', f0 - 40, f1 + 10)
    return a


def lineup(pre, S_, f0, f1, spots, kit, clips=IDLES, ex=None, k0=0):
    out = []
    for k, (x, y, hd) in enumerate(spots):
        a_ = stand('%s_%d' % (pre, k), EX[(k + k0) % len(EX)], S_, f0, f1, x, y, hd, clips[(k + k0) % len(clips)], pre=20 + k * 17, kit=kit)
        if ex:
            lice.expr(a_, int(f0), ex)
        out.append(a_)
    return out


def ball(S_, f0, f1, x, y, z=0.11):
    b = sets.ball(S_, (x, y, z))
    show_between(b, f0, f1)
    return b


def fixture_sheet(pre):
    """a printed sheet with rows of grey lines (no readable text)"""
    pp = empty(pre + '_pp')
    box(pre + '_sheet', (0.21, 0.297, 0.002), (0, 0, 0), mat('contract', (0.95, 0.94, 0.90), rough=0.8), pp, bevel=0)
    many(pre + '_lines', [(sx * 0.048, 0.11 - k * 0.018, 0.0016, 0.075, 0.005, 0.0006) for k in range(12) for sx in (-1, 1)],
         mat('newsgrey', (0.36, 0.36, 0.36), rough=0.8), pp)
    box(pre + '_head', (0.12, 0.012, 0.0006), (0.0, 0.134, 0.0016), mat('newsink', (0.05, 0.05, 0.055), rough=0.8), pp, bevel=0)
    return pp


MB = (FXC, 0.75)                                            # in front of the 3D fans of the full ground
P5 = (-8.0, -30.0)                                          # out on the pitch
RX = [-4.1 + k * 0.63 for k in range(14)]

# =================================================================== 1  England makes its footballers work on Boxing Day
a0, a1 = C[1]
sh = S(1, 60, STA, 'sunA')
fans3('hk1f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
i1 = stand('hk1', 'pip', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
face(i1, a0, 'stern', 0.6)
fill('hk1_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h1 = hp(i1, a0 + 10)
cam(sh, (MB[0] + 0.55, MB[1] - 1.75, h1[2] - 0.34), (MB[0] + 0.20, MB[1] - 0.74, h1[2] - 0.08), h1, hh=1.2, fstop=5.6, ease=0.0)   # a quick push in on his face
glatko.punch(sh, F(0.82), amount=1.10)

# =================================================================== 2  while Germany, Spain and France send theirs home
a0, a1 = C[2]
sh = S(2, 60, HOME)
t2 = home_sit('hk2', a0, a1, 'pipc')
face(t2, a0, 'smile', 0.8)
h2 = hp(t2, a0 + 10)
t2.look(target(HOME, 0.3, -1.2, h2[2] - 0.1, 'tg_hk2'), [(a0, 0.5), (a1, 0.5)])
cam(sh, (0.20, SOFA[1] - 0.74, h2[2] - 0.08), (0.50, SOFA[1] - 1.20, h2[2] - 0.16), h2, hh=1.0, fstop=4.0, ease=0.0)
glatko.punch(sh, F(3.08), amount=1.06)

# =================================================================== 3  On Boxing Day 1963, ten First Division games
a0, a1 = C[3]
sh = S(3, 60, STA, 'sunA')
fans3('wg3f', STA, QA, a0, a1, CLAP, ('smile', 'joy', 'neutral'))
v3 = A('wg3', 'pful', STA, a0, a1)
p3 = go(v3, a0 - 8, a1 + 12, (-7.0, -2.4), (1, 0.03), 'run_fast_01')
face(v3, a0, 'stern')
track(sh, p3, (2.6, -2.2, 0.50), (2.2, -1.9, 0.60), 1.18, hh=1.8, fstop=6.5)

# =================================================================== 4  finished with sixty-six goals
a0, a1 = C[4]
sh = S(4, 58, STA, 'sunA')
G4 = (-6.0, -30.0)
v4 = stand('gl4', 'pful', STA, a0, a1, G4[0], G4[1], 0.0, 'cheer_04', pre=20)
face(v4, a0, 'joy', 0.8)
lineup('gl4m', STA, a0, a1, [(G4[0] - 1.05, G4[1] + 0.5, 0.2), (G4[0] + 1.05, G4[1] + 0.55, -0.2), (G4[0] + 0.2, G4[1] + 1.6, 0.0)], 'kful', clips=JOY, ex='joy')
fill('gl4_fill', STA, (G4[0] - 1.6, G4[1] - 2.6, 1.9), (G4[0], G4[1], 1.6), 240, 2.0)
h4 = hp(v4, a0 + 20)
cam(sh, (G4[0] - 0.95, G4[1] - 1.55, 1.40), (G4[0] + 0.70, G4[1] - 1.45, 1.52), (G4[0], G4[1], h4[2] - 0.12), hh=1.5, fstop=5.6, ease=0.0)
glatko.punch(sh, F(5.92), amount=1.07)

# =================================================================== 5  And Boxing Day was the easy shift
a0, a1 = C[5]
sh = S(5, 58, SVL)
u5 = A('ez5', 'pip', SVL, a0, a1)
u5.at(a0, SEATX, -0.30, 0.0)
u5.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
face(u5, a0, 'sad', 0.7); face(u5, F(7.66), 'stern', 0.6)
hu5 = hp(u5, a0 + 14)
c5 = (SEATX - 0.12, -1.00, hu5[2] - 0.06)
u5.look(target(SVL, SEATX, -1.3, 0.3, 'tg_ez5d'), [(a0, 0.5), (F(7.40), 0.5), (F(7.70), 0.0)])
u5.look(target(SVL, c5[0], c5[1], c5[2], 'tg_ez5'), [(a0, 0.0), (F(7.40), 0.0), (F(7.75), 0.6), (a1, 0.6)])
fill('ez5_fill', SVL, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
cam(sh, (SEATX - 0.34, -1.45, hu5[2] - 0.12), c5, hu5, hh=0.8, fstop=4.0, ease=0.1)
glatko.punch(sh, F(7.56), amount=1.06)

# =================================================================== 6  because those same players used to work Christmas Day too
a0, a1 = C[6]
sh = S(6, 58, TUN, 'sunA')
v6 = A('xm6', 'pip', TUN, a0, a1)
p6 = go(v6, a0 - 8, a1 + 12, (0.1, 9.4), (0, -1), 'walk_neutral_01')
face(v6, a0, 'stern', 0.5)
for k_, (dx_, dy_) in enumerate(((-0.95, 1.6), (0.95, 3.0))):
    a_ = A('xm6m%d' % k_, EX[k_ * 2 + 1], TUN, a0, a1, 'kips')
    go(a_, a0 - 8, a1 + 12, (0.1 + dx_, 9.4 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
    lice.expr(a_, a0, 'stern')
fill('xm6_fill', TUN, (0.7, 3.0, 1.9), (0.1, 6.0, 1.5), 90, 1.2)
track(sh, p6, (0.42, -2.30, 0.85), (0.34, -1.95, 0.95), 1.38, hh=1.2, fstop=5.6)

# =================================================================== 7  Fulham beat Ipswich ten-one that afternoon
a0, a1 = C[7]
sh = S(7, 60, STA, 'sunA')
fans3('fu7f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
v7 = stand('fu7', 'pful', STA, a0, a1, MB[0], MB[1], 0.0, 'cheer_02', pre=22)
face(v7, a0, 'joy', 0.8)
lineup('fu7m', STA, a0, a1, [(MB[0] - 0.95, MB[1] + 0.55, 0.15), (MB[0] + 0.95, MB[1] + 0.60, -0.15)], 'kful', clips=JOY, ex='joy')
fill('fu7_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h7 = hp(v7, a0 + 20)
cam(sh, (MB[0] - 0.55, MB[1] - 2.10, 0.60), (MB[0] + 0.40, MB[1] - 1.80, 0.85), (MB[0], MB[1], 1.35), (MB[0], MB[1], 1.50), hh=1.4, fstop=6.5, ease=0.0)
glatko.punch(sh, F(10.44), amount=1.06)

# =================================================================== 8  Ipswich had been champions of England only eighteen months earlier
a0, a1 = C[8]
sh = S(8, 58, STA, 'sunA')
W8 = (-6.0, -1.2)
w8 = stand('ch8', 'pip', STA, a0, a1, W8[0], W8[1], 0.0, 'idle_waiting_01')
face(w8, a0, 'sad', 0.7)
squad('ch8m', STA, a0, a1, [((-9.5, -8.0), (1, 0.1)), ((-7.5, -11.0), (1, -0.05)), ((-11.0, -13.0), (1, 0.08))], 'kful')
hw8 = hp(w8, a1 - 10)
fill('ch8_fill', STA, (W8[0] - 1.8, W8[1] - 2.6, 1.8), (W8[0], W8[1], 1.6), 200, 2.0)
fly(sh, [(11.58, 12.55, (-6.62, 0.35, 1.74), (-6.58, 0.25, 1.72), (-5.2, -10.0, 1.1), (-4.8, -10.0, 1.1)),
         (12.72, 13.76, (-6.80, -2.75, hw8[2] - 0.10), (-6.70, -2.60, hw8[2] - 0.08), hw8, hw8)], hh=1.0, fstop=5.6)

# =================================================================== 9  Nobody could explain it, and nobody had long to try
a0, a1 = C[9]
sh = S(9, 60, SVL)
u9 = A('no9', 'pip', SVL, a0, a1)
u9.at(a0, SEATX, -0.30, 0.0)
u9.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
u9.look(target(SVL, SEATX, -1.3, 0.1, 'tg_no9'), [(a0, 0.6), (a1, 0.6)])
face(u9, a0, 'sad')
m9 = A('no9m', EX[4], SVL, a0, a1, 'kips')
m9.at(a0, SEATX - 1.9, -0.30, 0.0)
m9.play('sit_chair_idle_look_around', a0 - 60, a1 + 10)
fill('no9_fill', SVL, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
hu9 = hp(u9, a1 - 8)
cam(sh, (SEATX + 0.52, -1.62, 0.24), (SEATX + 0.46, -1.36, hu9[2] - 0.08), (SEATX, -0.62, 0.10), hu9, hh=0.8, fstop=4.0, ease=0.2)

# =================================================================== 10  Two days later the fixture list sent the same two teams out again
a0, a1 = C[10]
sh = S(10, 60, STA, 'sunA')
y10 = stand('ag10', 'pip', STA, a0, a1, P5[0], P5[1], 0.0, 'idle_breathe_01')
y10.look(target(STA, P5[0] - 6.0, P5[1] - 8.0, 2.0, 'tg_ag10a'), [(a0, 0.4), (F(16.2), 0.4), (F(16.6), 0.0)])
y10.look(target(STA, P5[0] + 6.0, P5[1] - 8.0, 2.0, 'tg_ag10b'), [(a0, 0.0), (F(16.2), 0.0), (F(16.7), 0.4), (a1, 0.4)])
face(y10, a0, 'stern', 0.7)
lineup('ag10m', STA, a0, a1, [(P5[0] - 2.1, P5[1] + 2.6, 0.3), (P5[0] + 1.9, P5[1] + 3.4, -0.2), (P5[0] + 0.3, P5[1] + 5.2, 0.1)], 'kful', ex='stern')
fill('ag10_fill', STA, (P5[0] - 1.6, P5[1] - 2.4, 1.6), (P5[0], P5[1], 1.5), 200, 2.0)
h10 = hp(y10, a0 + 30)
cam(sh, (P5[0] + 0.95, P5[1] - 1.20, 0.85), (P5[0] - 0.55, P5[1] - 1.35, 1.25), h10, hh=1.1, fstop=5.6, ease=0.0)

# =================================================================== 11  This time Ipswich won four-two
a0, a1 = C[11]
sh = S(11, 60, STA, 'sunA')
fans3('wn11f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
v11 = stand('wn11', 'pip', STA, a0, a1, MB[0], MB[1], 0.0, 'cheer_04', pre=18)
face(v11, a0, 'smile'); face(v11, F(18.08), 'joy', 0.8)
fill('wn11_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h11 = hp(v11, a0 + 20)
cam(sh, (MB[0] + 0.75, MB[1] - 1.85, 0.85), (MB[0] + 0.45, MB[1] - 1.45, h11[2] - 0.20), (MB[0], MB[1], h11[2] - 0.15), hh=1.2, fstop=5.6, ease=0.1)
glatko.punch(sh, F(18.22), amount=1.07)

# =================================================================== 12  That was no accident of the calendar. For decades the league paired clubs up at Christmas
a0, a1 = C[12]
sh = S(12, 58, STA, 'sunA')
HX, HY = -8.0, -30.0
f_arr = a0 + 4
c12 = stand('pr12c', 'pful', STA, a0, a1, HX - 0.40, HY, PI / 2, 'idle_neutral_01')
i12 = stand('pr12', 'pip', STA, a0, a1, HX + 0.40, HY, -PI / 2, 'idle_neutral_02')
HS_DX, HS_DY, HS_CURL, HS_DZ = 0.092, 0.025, 0.12, -0.22


def _hs(sx):
    def f(fr):
        i = fr - (f_arr + 6)
        return STA.p(HX + sx * HS_DX, HY + sx * HS_DY, 1.07 + (0.025 * math.sin(i * 0.5) if 0 < i < 40 else 0.0))
    return f


c12.reach('R', f_arr - 18, a1 + 2, _hs(-1), pole=(0, -0.5, -1), hand_dir=(1, 0, HS_DZ), hand_up=(0, 0, 1), ramp=18, curl=HS_CURL)
i12.reach('R', f_arr - 18, a1 + 2, _hs(1), pole=(0, 0.5, -1), hand_dir=(-1, 0, HS_DZ), hand_up=(0, 0, 1), ramp=18, curl=0.02)
hi12 = hp(i12, a1 - 10); hc12 = hp(c12, a0 + 10)
c12.look(target(STA, hi12[0], hi12[1], hi12[2], 'tg_pr12c'), [(a0, 0.6), (a1, 0.6)])
i12.look(target(STA, hc12[0], hc12[1], hc12[2], 'tg_pr12'), [(a0, 0.5), (a1, 0.5)])
face(c12, a0, 'stern', 0.5)
face(i12, a0, 'stern', 0.6)
fill('pr12_fill', STA, (HX, HY - 2.6, 1.8), (HX, HY, 1.3), 220, 2.0)
fly(sh, [(18.82, 20.00, (HX + 0.06, HY - 1.08, 1.18), (HX + 0.00, HY - 0.98, 1.16), (HX - 0.12, HY, 1.08), (HX - 0.12, HY, 1.08)),
         (20.16, 21.18, (HX - 0.34, HY - 0.74, hi12[2] - 0.02), (HX - 0.30, HY - 0.68, hi12[2] - 0.02), hi12, hi12)], hh=0.8, fstop=4.0)

# =================================================================== 13  to play each other twice in two days, home and away
a0, a1 = C[13]
sh = S(13, 58, TUN, 'sunA')
v13 = A('tw13', 'pip', TUN, a0, a1)
p13 = go(v13, a0 - 8, a1 + 12, (-0.55, 9.4), (0, -1), 'walk_neutral_01')
face(v13, a0, 'stern', 0.5)
w13 = A('tw13f', 'pful', TUN, a0, a1)
go(w13, a0 - 8, a1 + 12, (0.75, 9.9), (0, -1), 'walk_neutral_01', offset=7)
face(w13, a0, 'stern', 0.5)
for k_, (x_, dy_, kit_) in enumerate(((-0.55, 2.2, 'kips'), (0.75, 2.8, 'kful'))):
    a_ = A('tw13m%d' % k_, EX[k_ * 2 + 1], TUN, a0, a1, kit_)
    go(a_, a0 - 8, a1 + 12, (x_, 9.4 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
    lice.expr(a_, a0, 'stern')
fill('tw13_fill', TUN, (0.7, 3.0, 1.9), (0.1, 6.0, 1.5), 90, 1.2)
pc13 = lambda fr: (0.1, p13(fr)[1])
track(sh, pc13, (0.30, -2.60, 0.95), (0.20, -2.25, 1.05), 1.38, hh=1.2, fstop=5.6)

# =================================================================== 14  A player could spend Christmas morning on a train
a0, a1 = C[14]
sh = S(14, 62, TRN)
t14 = A('tr14', 'pipc', TRN, a0, a1)
t14.at(a0, TS[0], TS[1], 0.0, z=-0.04)
t14.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
t14.look(target(TRN, -3.0, 0.1, 1.25, 'tg_tr14'), [(a0, 0.45), (a1, 0.45)])
face(t14, a0, 'sad', 0.7)
h14 = hp(t14, a0 + 15)
cam(sh, (0.42, -0.42, h14[2] - 0.20), (0.30, -0.22, h14[2] - 0.10), h14, hh=1.0, fstop=4.0, ease=0.0)

# =================================================================== 15  kick off at three
a0, a1 = C[15]
sh = S(15, 64, STA, 'sunA')
K15 = (0.0, -34.0)
v15 = stand('ko15', 'pip', STA, a0, a1, K15[0], K15[1], 0.0, 'idle_neutral_01')
face(v15, a0, 'stern', 0.5)
ball(STA, a0, a1, K15[0] + 0.16, K15[1] - 0.42)
fill('ko15_fill', STA, (K15[0] - 1.6, K15[1] - 2.6, 1.9), (K15[0], K15[1], 1.4), 220, 2.0)
cam(sh, (K15[0] + 1.25, K15[1] - 2.75, 0.34), (K15[0] + 1.00, K15[1] - 2.45, 0.40), (K15[0], K15[1], 1.02), (K15[0], K15[1], 1.08), hh=1.2, fstop=8.0, ease=0.0)

# =================================================================== 16  and face the same eleven men again on Boxing Day
a0, a1 = C[16]
sh = S(16, 58, STA, 'sunA')
L16 = (8.0, -30.0)
c16 = stand('sm16', 'pful', STA, a0, a1, L16[0], L16[1], 0.0, 'idle_neutral_01')
face(c16, a0, 'stern', 0.7)
lineup('sm16m', STA, a0, a1, [(L16[0] - 2.2, L16[1] + 0.10, 0.05), (L16[0] - 1.1, L16[1] + 0.05, 0.0), (L16[0] + 1.1, L16[1] + 0.05, 0.0), (L16[0] + 2.2, L16[1] + 0.10, -0.05)],
       'kful', ex='stern')
fill('sm16_fill', STA, (L16[0], L16[1] - 3.0, 1.9), (L16[0], L16[1], 1.5), 260, 3.0)
cam(sh, (L16[0] - 0.40, L16[1] - 2.60, 1.45), (L16[0] + 0.35, L16[1] - 2.45, 1.50), (L16[0] - 0.15, L16[1], 1.50), (L16[0] + 0.15, L16[1], 1.52), hh=1.0, fstop=6.5, ease=0.0)   # slow slide: a fast close slide = motion-blurred players

# =================================================================== 17  Was that tradition, or just cruelty?
a0, a1 = C[17]
sh = S(17, 56, TRN)
t17 = A('tr17', 'pipc', TRN, a0, a1)
t17.at(a0, TS[0], TS[1], 0.0, z=-0.04)
t17.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
face(t17, a0, 'sad', 0.9)
h17 = hp(t17, a0 + 10)
t17.look(target(TRN, -0.05, -0.30, h17[2] - 0.05, 'tg_tr17'), [(a0, 0.55), (a1, 0.55)])
cam(sh, (-0.14, 0.02, h17[2] - 0.02), (-0.20, 0.16, h17[2] - 0.01), h17, hh=0.7, fstop=3.5, ease=0.0)

# =================================================================== 18  Then Christmas Day football started to disappear
a0, a1 = C[18]
sh = S(18, 56, STC, 'sunB')
g18 = A('ds18', 'pip', STC, a0, a1)
p18 = go(g18, a0 - 8, a1 + 12, (1.2, -3.0), (0.12, -1), 'walk_slow_01')
ball(STC, a0, a1, -0.9, -5.5)
cam(sh, (0.55, 0.10, 1.30), (0.75, -0.50, 1.36), (p18(a0)[0], p18(a0)[1], 1.20), (p18(a1)[0], p18(a1)[1], 1.20), hh=1.0, fstop=8.0, ease=0.0)

# =================================================================== 19  Floodlights arrived in the fifties, so clubs could play on weekday evenings
a0, a1 = C[19]
sh = S(19, 60, STA, 'sunF')
y19 = stand('fl19', 'pip', STA, a0, a1, P5[0], P5[1], 0.0, 'idle_breathe_01')
y19.look(target(STA, P5[0] + 5.0, P5[1] - 7.0, 9.0, 'tg_fl19'), [(a0, 0.0), (F(30.3), 0.0), (F(30.8), 0.5), (a1, 0.5)])
face(y19, a0, 'neutral'); face(y19, F(30.5), 'surprised_shut', 0.5); face(y19, F(31.4), 'smile', 0.6)
lineup('fl19m', STA, a0, a1, [(P5[0] - 2.1, P5[1] + 2.6, 0.3), (P5[0] + 1.9, P5[1] + 3.4, -0.2)], 'kips')
fill('fl19_fill', STA, (P5[0] + 1.8, P5[1] - 2.4, 2.6), (P5[0], P5[1], 1.5), 260, 2.0, color=(0.84, 0.92, 1.0))
h19 = hp(y19, a0 + 30)
cam(sh, (P5[0] - 0.75, P5[1] - 1.30, 0.80), (P5[0] - 0.35, P5[1] - 1.05, 1.10), h19, hh=1.1, fstop=5.6, ease=0.0)

# =================================================================== 20  and no longer needed to cram two games into the holiday
a0, a1 = C[20]
sh = S(20, 60, STA, 'sunF')
fans3('ev20f', STA, QA, a0, a1, CLAP, ('smile', 'joy', 'neutral'))
v20 = A('ev20', 'pip', STA, a0, a1)
p20 = go(v20, a0 - 8, a1 + 12, (-7.0, -2.4), (1, 0.03), 'run_neutral_01')
face(v20, a0, 'stern', 0.5)
track(sh, p20, (2.5, -2.3, 0.55), (2.1, -1.9, 0.70), 1.18, hh=1.6, fstop=6.5)

# =================================================================== 21  Supporters began choosing a warm house
a0, a1 = C[21]
sh = S(21, 58, HOME)
t21 = home_sit('hm21', a0, a1, 'homer')
face(t21, a0, 'smile', 0.9)
h21 = hp(t21, a0 + 14)
t21.look(target(HOME, 0.0, -2.3, 1.0, 'tg_hm21'), [(a0, 0.4), (a1, 0.4)])
cam(sh, (-0.48, SOFA[1] - 1.02, h21[2] - 0.14), (-0.34, SOFA[1] - 0.80, h21[2] - 0.08), h21, hh=0.8, fstop=4.0, ease=0.1)

# =================================================================== 22  over a frozen terrace
a0, a1 = C[22]
sh = S(22, 58, NL, 'sunB')
r22 = railfans('cd22f', a0, a1, [-0.75, 0.10, 0.95], clips=COLD, exs=('sad', 'stern', 'sad'), k0=1)
h22 = hp(r22[1], a0 + 10)
cam(sh, (0.85, RAILY - 2.05, 1.42), (0.45, RAILY - 1.75, 1.50), (0.10, RAILY, h22[2] - 0.08), hh=1.0, fstop=5.6, ease=0.0)

# =================================================================== 23  The last full Christmas Day programme was played in 1957
a0, a1 = C[23]
sh = S(23, 46, TUN, 'sunA')
b23 = A('ls23', 'pip', TUN, a0, a1)
p23 = go(b23, a0 - 8, a1 + 12, (0.1, 0.6), (0, 1), 'walk_slow_01')
b23.look(target(TUN, 0.1, 9.0, 0.2, 'tg_ls23'), [(a0, 0.35), (a1, 0.35)])
face(b23, a0, 'sad')
fill('ls23_fill', TUN, (-0.6, 8.0, 1.9), (0.1, 3.5, 1.4), 70, 1.0)
cam(sh, (0.50, p23(a0)[1] + 4.6, 1.05), (0.45, p23(a1)[1] + 2.4, 1.12), (0.1, p23(a0)[1], 1.12), (0.1, p23(a1)[1], 1.30), hh=1.0, fstop=5.6, ease=0.0)

# =================================================================== 24  The last league game of all was Blackpool four
a0, a1 = C[24]
sh = S(24, 60, STA, 'sunA')
fans3('bp24f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
v24 = stand('bp24', 'pbla', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
face(v24, a0, 'smile'); face(v24, F(39.62), 'joy', 0.8)
fill('bp24_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h24 = hp(v24, a0 + 20)
cam(sh, (MB[0] - 0.62, MB[1] - 0.98, h24[2] - 0.10), (MB[0] + 0.45, MB[1] - 1.02, h24[2] - 0.06), h24, hh=1.0, fstop=4.0, ease=0.0)

# =================================================================== 25  Blackburn two, in 1965
a0, a1 = C[25]
sh = S(25, 62, STA, 'sunA')
B25 = (0.0, -30.0)
v25 = stand('bp25', 'pbla', STA, a0, a1, B25[0], B25[1], 0.0, 'cheer_02', pre=26)
face(v25, a0, 'joy', 0.8)
lineup('bp25m', STA, a0, a1, [(B25[0] - 1.15, B25[1] + 0.45, 0.2), (B25[0] + 1.20, B25[1] + 0.55, -0.2), (B25[0] - 0.45, B25[1] + 1.5, 0.1), (B25[0] + 0.6, B25[1] + 1.6, -0.1)],
       'kbla', clips=JOY, ex='joy')
fill('bp25_fill', STA, (B25[0] - 1.6, B25[1] - 2.8, 1.9), (B25[0], B25[1], 1.5), 260, 2.5)
cam(sh, (B25[0] + 0.45, B25[1] - 2.30, 0.50), (B25[0] + 0.75, B25[1] - 3.20, 0.62), (B25[0], B25[1], 1.25), (B25[0], B25[1], 1.30), hh=1.3, fstop=6.5, ease=0.0)

# =================================================================== 26  But Boxing Day refused to go the same way
a0, a1 = C[26]
sh = S(26, 60, STA, 'sunA')
v26 = stand('rf26', 'pip', STA, a0, a1, MB[0], MB[1], 0.0, 'cheer_02', pre=24)
face(v26, a0, 'joy', 0.8)
fill('rf26_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h26 = hp(v26, a0 + 20)
cam(sh, (MB[0] + 0.65, MB[1] - 1.75, 0.75), (MB[0] + 0.30, MB[1] - 1.25, 1.10), (MB[0], MB[1], h26[2] - 0.20), hh=1.4, fstop=5.6, ease=0.0)
glatko.punch(sh, F(42.28), amount=1.07)

# =================================================================== 27  and the reason was older than the Football League itself
a0, a1 = C[27]
sh = S(27, 62, MILL, 'sunA')
for k_, (x_, y_) in enumerate(((-0.70, 4.6), (0.65, 6.0), (-0.10, 7.8), (0.85, 9.4))):
    a_ = A('ml27_%d' % k_, WORK[k_], MILL, a0, a1)
    go(a_, a0 - 8, a1 + 12, (x_, y_), (0, -1), 'walk_neutral_01', offset=k_ * 9)
    lice.expr(a_, a0, ('neutral', 'smile', 'neutral', 'smile')[k_])
cam(sh, (1.55, -4.6, 0.45), (1.25, -3.6, 0.60), (0.3, 5.0, 3.0), (0.2, 4.0, 2.4), hh=1.3, fstop=8.0, ease=0.0)

# =================================================================== 28  In 1871, Parliament made Boxing Day a bank holiday
a0, a1 = C[28]
sh = S(28, 58, MILL, 'sunA')
W28 = (0.25, 1.2)
w28 = stand('bk28', 'fan_o', MILL, a0, a1, W28[0], W28[1], 0.0, 'idle_neutral_01')
face(w28, a0, 'neutral'); face(w28, F(45.9), 'surprised_shut', 0.6); face(w28, F(46.7), 'smile')
lineup_ = [stand('bk28m%d' % k_, WORK[k_ + 1], MILL, a0, a1, x_, y_, hd_, IDLES[k_ % 4], pre=20 + k_ * 13) for k_, (x_, y_, hd_) in
           enumerate(((-0.9, 3.4, 0.5), (0.1, 3.9, -0.4), (1.2, 4.6, -0.2)))]
fill('bk28_fill', MILL, (W28[0] - 1.6, W28[1] - 2.6, 1.9), (W28[0], W28[1], 1.6), 220, 2.0)
h28 = hp(w28, a0 + 20)
cam(sh, (W28[0] - 0.50, W28[1] - 1.40, h28[2] - 0.12), (W28[0] - 0.26, W28[1] - 0.88, h28[2] - 0.05), h28, hh=0.9, fstop=4.0, ease=0.1)
glatko.punch(sh, F(46.74), amount=1.06)

# =================================================================== 29  For working men it meant something rare: two days off in a row
a0, a1 = C[29]
sh = S(29, 58, MILL, 'sunA')
WY = 2.2
fa = stand('of29a', 'fan_o', MILL, a0, a1, -0.42, WY, 0.45, 'gestic_shrug_01', pre=10)
fb = stand('of29b', 'fan_s', MILL, a0, a1, 0.42, WY, -0.45, 'gestic_laugh_loud', pre=4)
hfa = hp(fa, a0 + 16); hfb = hp(fb, a1 - 14)
fa.look(target(MILL, hfb[0], hfb[1], hfb[2], 'tg_of29a'), [(a0, 0.5), (a1, 0.5)])
fb.look(target(MILL, hfa[0], hfa[1], hfa[2], 'tg_of29b'), [(a0, 0.5), (a1, 0.5)])
chat(fa, a0 + 2, F(48.5), 'smile', 'smile_talk', step=5)
face(fb, a0, 'smile'); face(fb, F(48.6), 'joy')
fill('of29_fill', MILL, (0.0, WY - 2.4, 1.9), (0.0, WY, 1.6), 200, 2.0)
fly(sh, [(47.32, 48.42, (0.10, WY - 1.42, hfa[2] - 0.04), (0.04, WY - 1.34, hfa[2] - 0.03), hfa, hfa),
         (48.58, 49.50, (-0.14, WY - 1.40, hfb[2] - 0.04), (-0.08, WY - 1.32, hfb[2] - 0.03), hfb, hfb)], hh=0.9, fstop=4.0)

# =================================================================== 30  They spent the second one at the football
a0, a1 = C[30]
sh = S(30, 60, NL, 'sunA')
r30 = railfans('ft30f', a0, a1, RX[4:10], clips=JOY, exs=('joy', 'smile', 'joy'), k0=0, src=WORK)
h30 = hp(r30[3], a0 + 8)
cam(sh, (h30[0] + 0.9, RAILY - 2.2, 1.30), (h30[0] + 0.3, RAILY - 1.75, 1.48), h30, hh=1.3, fstop=5.6, ease=0.0)

# =================================================================== 31  So when the Football League began in 1888, Boxing Day was in its very first fixture list
a0, a1 = C[31]
sh = S(31, 60, KAN)
g31 = A('lg31', 'league', KAN, a0, a1)
g31.at(a0, GCH[0], GCH[1], 0.0, z=0.0)
g31.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
pp31 = fixture_sheet('lg31')
pc31 = hold(g31, a0, a1, pp31, 0.21, dist=0.34, up=0.26, sheet=(0.07, 0.02, 0.06, 0.0))
g31.look(target(KAN, pc31[0], pc31[1], pc31[2], 'tg_lg31'), [(a0, 0.5), (a1, 0.5)])
face(g31, a0, 'stern', 0.4); face(g31, F(52.4), 'smile', 0.7)
hg31 = hp(g31, a0 + 20)
fill('lg31_fill', KAN, (0.9, 2.0, 1.7), (GCH[0], GCH[1], 1.2), 90, 1.2)
bpy.data.lights['lg31_fill'].use_shadow = False
fly(sh, [(50.66, 52.20, (0.50, 2.34, hg31[2] - 0.06), (0.42, 2.40, hg31[2] - 0.04), hg31, hg31),
         (52.36, 53.92, (0.58, 3.36, hg31[2] + 0.22), (0.54, 3.30, hg31[2] + 0.18), pc31, pc31)], hh=0.8, fstop=4.0)
glatko.punch(sh, F(53.06), amount=1.06)

# =================================================================== 32  It has barely left since
a0, a1 = C[32]
sh = S(32, 60, STA, 'sunA')
fans3('si32f', STA, QA, a0, a1, CLAP, ('smile', 'joy', 'neutral'))
v32 = A('si32', 'pip', STA, a0, a1)
p32 = go(v32, a0 - 8, a1 + 12, (-5.0, -2.4), (1, 0.03), 'run_fast_01')
face(v32, a0, 'stern')
track(sh, p32, (2.6, -2.2, 0.50), (2.3, -2.0, 0.58), 1.18, hh=1.8, fstop=6.5)

# =================================================================== 33  Send this to the mate who will be on the sofa all Boxing Day calling it tradition
a0, a1 = C[33]
sh = S(33, 58, HOME)
sa = home_sit('mt33a', a0, a1, 'fan_t', x=-0.48)
sb = home_sit('mt33b', a0, a1, 'fan_u', x=0.48)
hsa = hp(sa, a0 + 12); hsb = hp(sb, a1 - 12)
for s_ in (sa, sb):
    s_.look(target(HOME, 0.0, -2.3, 1.0, 'tg_' + s_.name), [(a0, 0.35), (a1, 0.35)])
chat(sa, a0 + 2, F(55.9), 'smile', 'smile_talk', step=5)
face(sb, a0, 'smile'); face(sb, F(56.1), 'joy', 0.8)
fly(sh, [(54.90, 55.92, (hsa[0] + 0.30, SOFA[1] - 1.00, hsa[2] - 0.06), (hsa[0] + 0.24, SOFA[1] - 0.92, hsa[2] - 0.04), hsa, hsa),
         (56.08, 56.98, (hsb[0] - 0.30, SOFA[1] - 1.00, hsb[2] - 0.06), (hsb[0] - 0.24, SOFA[1] - 0.92, hsb[2] - 0.04), hsb, hsb)], hh=0.8, fstop=4.0)

# =================================================================== 34  Last year it nearly did, when the Premier League put on just one Boxing Day match, the fewest in its history
a0, a1 = C[34]
sh = S(34, 60, STC, 'sunA')
P34 = (-8.0, -30.0)
b34 = stand('on34', 'pip', STC, a0, a1, P34[0], P34[1], 0.0, 'idle_waiting_01')
face(b34, a0, 'stern', 0.5); face(b34, F(59.0), 'sad')
b34.look(target(STC, P34[0] + 0.2, P34[1] - 1.4, 0.2, 'tg_on34'), [(a0, 0.0), (F(59.6), 0.0), (F(60.0), 0.5), (a1, 0.5)])
ball(STC, a0, a1, P34[0] + 0.18, P34[1] - 0.46)
fill('on34_fill', STC, (P34[0] - 1.6, P34[1] - 2.4, 1.8), (P34[0], P34[1], 1.5), 200, 2.0)
hb34 = hp(b34, a0 + 50)
fly(sh, [(56.98, 58.18, (P34[0] - 1.25, P34[1] - 2.40, 0.40), (P34[0] - 1.05, P34[1] - 2.15, 0.48), (P34[0], P34[1], 1.05), (P34[0], P34[1], 1.10)),
         (58.34, 59.60, (P34[0] + 0.40, P34[1] - 1.05, hb34[2] - 0.10), (P34[0] + 0.30, P34[1] - 0.90, hb34[2] - 0.08), hb34, hb34),
         (59.76, 60.82, (P34[0] - 0.42, P34[1] - 0.92, hb34[2] - 0.04), (P34[0] - 0.36, P34[1] - 0.80, hb34[2] - 0.03), hb34, hb34)], hh=1.0, fstop=5.6)

# =================================================================== 35  This year, seven came back
a0, a1 = C[35]
sh = S(35, 60, STA, 'sunA')
B35 = (8.0, -30.0)
v35 = stand('bk35', 'pip', STA, a0, a1, B35[0], B35[1], 0.0, 'cheer_04', pre=22)
face(v35, a0, 'joy', 0.8)
lineup('bk35m', STA, a0, a1, [(B35[0] - 1.15, B35[1] + 0.45, 0.2), (B35[0] + 1.20, B35[1] + 0.55, -0.2), (B35[0] - 0.45, B35[1] + 1.5, 0.1), (B35[0] + 0.6, B35[1] + 1.6, -0.1)],
       'kips', clips=JOY, ex='joy')
fill('bk35_fill', STA, (B35[0] - 1.6, B35[1] - 2.8, 1.9), (B35[0], B35[1], 1.5), 260, 2.5)
cam(sh, (B35[0] - 0.75, B35[1] - 3.10, 0.50), (B35[0] - 0.40, B35[1] - 2.20, 0.70), (B35[0], B35[1], 1.25), (B35[0], B35[1], 1.35), hh=1.4, fstop=6.5, ease=0.0)
glatko.punch(sh, F(61.20), amount=1.08)

# =================================================================== 36  Because a day off handed to working men in 1871
a0, a1 = C[36]
sh = S(36, 58, MILL, 'sunA')
w36 = A('do36', 'fan_o', MILL, a0, a1)
p36 = go(w36, a0 - 8, a1 + 12, (0.0, 4.2), (0, -1), 'walk_neutral_01')
face(w36, a0, 'smile')
for k_, (x_, y_) in enumerate(((-0.95, 5.6), (0.95, 6.3), (-0.2, 7.9))):
    a_ = A('do36_%d' % k_, WORK[k_ + 1], MILL, a0, a1)
    go(a_, a0 - 8, a1 + 12, (x_, y_), (0, -1), 'walk_neutral_01', offset=7 + k_ * 9)
    lice.expr(a_, a0, 'smile')
track(sh, p36, (0.50, -2.40, 1.15), (0.36, -1.90, 1.32), 1.50, hh=1.2, fstop=5.6)

# =================================================================== 37  is still the day England goes to the football
a0, a1 = C[37]
sh = S(37, 52, STA, 'sunA')
fans3('en37f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
e37 = stand('en37', 'pip', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
c37 = frn(MB, 0.0, 1.30, 0.18, 1.60)
e37.look(target(STA, c37[0], c37[1], 1.62, 'tg_en37'), [(a0, 0.6), (a1, 0.6)])
face(e37, a0, 'stern', 0.3); face(e37, F(64.26), 'smile', 0.9)
fill('en37_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
cam(sh, c37, frn(MB, 0.0, 0.85, 0.08, 1.64), hp(e37, a0 + 10), hh=0.7, fstop=3.5, ease=0.3)

# =================================================================== blinks, output (same tail as the Vardy video; 30 fps = no frame doubling)
_tail = _vs[_vs.index('# =================================================================== blinks (after every expression key), output'):]
_bgx = "BG.inputs['Strength'].default_value = 0.13 if idx in NIGHT else (0.20 if idx in EVENING else 0.55)"
assert _tail.count(_bgx) == 1
_tail = _tail.replace(_bgx, "BG.inputs['Strength'].default_value = BGS.get(idx, 0.22)\n    _smp(idx)")
assert _tail.count('MULT = 2') == 1 and _tail.count("'final60'") == 1
_tail = _tail.replace('MULT = 2', 'MULT = 1').replace("'final60'", "'final30'")
_SM = dict(base=None, cur=None)


def _smp(idx):
    # interiors: soft lamps need more samples or the shadows turn grainy
    v = scene.eevee.taa_render_samples
    if _SM['cur'] is None or v != _SM['cur']:
        _SM['base'] = v
    _SM['cur'] = _SM['base'] * (3 if (idx in BGS and idx not in (19, 20)) else 1)
    scene.eevee.taa_render_samples = _SM['cur']

_tail = _tail.replace("'progress_v_%s.txt'", "'progress_bd_%s.txt'").replace("'VARDY_BUILT frames'", "'BOXING_BUILT frames'")
if not os.environ.get('B_NODORADA'):
    assert _tail.count("rb.hide_sources()\nf3d.finalize()\n") == 1
    _tail = _tail.replace("rb.hide_sources()\nf3d.finalize()\n", "rb.hide_sources()\nf3d.finalize()\nsvijet.dorada()\n")
exec(compile(_tail, 'vardy_sc_tail', 'exec'))

for _m in bpy.data.materials:                               # short dark hair must stay dark under office / sky light
    if _m.name.startswith('vlasi_') and _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type == 'BSDF_PRINCIPLED':
                _n.inputs['Roughness'].default_value = 0.9
                _n.inputs['Specular IOR Level'].default_value = 0.04
