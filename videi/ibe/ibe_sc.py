# Ibe video - scene i kadrovi (izvrsava se iz ibe.py, u istom prostoru imena)
# Pravila: bez natpisa, niko ne prolazi kroz nista, likovi ostri, udarac i gol se ne prikazuju.
# Kamera: sirok objektiv blizu lika, dugi kadrovi, kamera preleti s lica na predmet i nazad (fly).
import sets2, svijet
importlib.reload(sets2); importlib.reload(svijet)
_vs = open(os.path.join(BASE, 'videi', 'vardy', 'vardy_sc.py'), encoding='utf-8').read()
exec(compile(_vs[:_vs.index('CUTS = [')], 'vardy_sc_head', 'exec'))                      # sun, fill, plight
_rs = open(os.path.join(BASE, 'videi', 'robertson', 'robertson_sc.py'), encoding='utf-8').read()

CUTS = [0.00, 2.42, 5.34, 6.98, 9.44, 12.22, 15.18, 17.28, 19.34, 21.86, 24.76, 26.58, 30.08, 30.78, 32.48, 33.92, 34.96, 35.72,
        37.74, 40.44, 41.16, 43.16, 44.40, 47.20, 49.58, 51.50, 54.34, 56.04, 57.98, 61.28]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
BGS = {}                                                    # world strength per shot (default 0.22 = outdoors)
for _i in (3, 11, 12, 14, 27):
    BGS[_i] = 0.03                                          # interiors without a view
for _i in (4, 10):
    BGS[_i] = 0.30                                          # tunnel
for _i in (7, 18):
    BGS[_i] = float(os.environ.get('B_KANBG', '0.9'))       # office: the pitches through the window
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
STA, QA = arena('sa', 3000, 'publika_02', FX)              # a full ground (Anfield, Bournemouth)
STC, QC = arena('sc', 3800, None)                          # an empty ground
for _n, _az in (('sunA', -40), ('sunB', 40), ('sunC', 140), ('sunD', -140)):
    sun(_n, _az, 24, 5.0, col=_n)

f3d.collection('set_tun')
TUN = Set('tun', (4200, 0))
sets2.tunel(TUN, sun=False, cams=False)

f3d.collection('set_svl')                                   # a dressing room with red shirts
SVL = Set('svl', (4700, 0))
sets2.svlacionica(SVL, shirt='AF1C27', trim='151515', empty_bays=(6,))
f3d.collection('set_svw')                                   # Derby's dressing room (white shirts)
SVW = Set('svw', (5000, 0))
sets2.svlacionica(SVW, shirt='F0F0EC', trim='151515', empty_bays=(6,))
SEATX = 0.335

f3d.collection('set_kan')
KAN = Set('kan', (5400, 0))
sets2.kancelarija(KAN, sky_on=False, cams=False)
GCH = (0.0, 2.95)                                           # a chair for the visitor
CHR = (0.0, 1.07)
m_gch = sets2.wood('gchair', '5A3A22', 'XY', False, rough=0.5)
box('gch_seat', (0.46, 0.46, 0.05), (GCH[0], GCH[1], 0.455), sets2.cloth('gch_cloth', (0.16, 0.17, 0.20)), KAN.root, bevel=0.015)
box('gch_back', (0.44, 0.05, 0.50), (GCH[0], GCH[1] + 0.235, 0.78), m_gch, KAN.root, bevel=0.01)
many('gch_legs', [(GCH[0] + sx * 0.20, GCH[1] + sy * 0.20, 0.215, 0.04, 0.04, 0.43) for sx in (-1, 1) for sy in (-1, 1)], m_gch, KAN.root)

exec(compile(_rs[_rs.index("# ---------------------------------------------------------------- the family living room (evening)"):
                 _rs.index('# =================================================================== helpers')], 'rob_home', 'exec'))   # HOME, SOFA, LAP

# ---------------------------------------------------------------- the non-league ground (touchline y=5, rail y=9, houses behind)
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
box('nlstandroof', (22, 4.5, 0.2), (8, -20.6, 4.0), mat('nlroof', SITR, rough=0.6), r, bevel=0)
box('nlstandback', (22, 0.2, 4.0), (8, -22.6, 2.0), mat('nlback', (0.82, 0.82, 0.80), rough=0.8), r, bevel=0)
many('nlsteps', [(8, -19.4 - k * 0.8, 0.2 + k * 0.4, 22, 0.8, 0.4) for k in range(4)], mat('terrconc', (0.50, 0.50, 0.52), rough=0.9), r)
many('nlseats', [(-2.4 + i * 0.6, -19.4 - k * 0.8, 0.55 + k * 0.4, 0.45, 0.4, 0.3) for k in range(4) for i in range(36) if (i * 7 + k * 3) % 5],
     mat('nlseat', (0.10, 0.10, 0.11), rough=0.6), r)
many('nlposts', [(-2.5 + i * 7.0, -18.5, 2.0, 0.12, 0.12, 4.0) for i in range(4)], mat('railwhite', (0.90, 0.90, 0.88), rough=0.45), r)
box('nlrail2', (64, 0.05, 0.05), (0, 9.0, 0.55), mat('rail', (0.92, 0.92, 0.92), rough=0.5), r, bevel=0)
box('nlterr', (64, 2.6, 0.05), (0, 10.2, 0.0), mat('terrconc', (0.50, 0.50, 0.52), rough=0.9), r, bevel=0)


# =================================================================== helpers
CALM = ('idle_neutral_01', 'claphands_01', 'idle_waiting_01', 'idle_neutral_02', 'claphands_01', 'idle_look_around_01')
JOY = ('cheer_02', 'cheer_04', 'cheer_01', 'claphands_01', 'cheer_02', 'cheer_03')
CLAP = ('claphands_01', 'cheer_02', 'claphands_01', 'idle_neutral_02', 'claphands_01')
RAILY = 9.62


def fans3(pre, S_, Q, f0, f1, clips, exs=None, talk=None):
    """real 3D supporters (men, ordinary clothes) on the seats the stadium left empty"""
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


def railfans(pre, f0, f1, xs, clips=CALM, exs=('neutral', 'smile', 'neutral'), k0=0):
    """a handful of men behind the rail of the small ground, facing the pitch"""
    out = []
    for k, x in enumerate(xs):
        a_ = A('%s_%d' % (pre, k), FSRC[(k + k0) % len(FSRC)], NL, f0, f1)
        a_.at(f0, x, RAILY + ((k * 37) % 5) * 0.05, ((k * 37) % 9 - 4) * 0.05)
        a_.play(clips[(k * 5 + k0) % len(clips)], f0 - 20 - (k * 29) % 90, f1 + 10)
        lice.expr(a_, f0, exs[k % len(exs)])
        out.append(a_)
    return out


def home_sit(pre, f0, f1, actor='itr', x=0.0):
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


def dribble(S_, pf, f0, f1, ahead=0.95):
    b = sets.ball(S_, (0, 0, 0.11)); show_between(b, f0, f1)
    with interp('LINEAR'):
        for fr in range(f0 - 2, f1 + 4, 3):
            key(b, 'location', fr, S_.p(pf(fr)[0] + ahead + 0.25 * math.sin(fr * 0.5), pf(fr)[1] - 0.22, 0.11))
            key(b, 'rotation_euler', fr, (0, (fr - f0) * 0.5, 0))
    return b


MB = (FXC, 0.75)                                            # in front of the 3D fans of the full ground
N0 = (0.0, 4.3)                                             # in front of the rail of the small ground
RX = [-4.1 + k * 0.63 for k in range(14)]

# =================================================================== 1  Jordon Ibe cost fifteen million pounds
f3d.collection('act_hook')
a0, a1 = C[1]
fans3('hk1f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
i1 = stand('hk1', 'ibou', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
face(i1, a0, 'stern', 0.4)
fill('hk1_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h1 = hp(i1, a0 + 10)
sh = S(1, 60, STA, 'act_hook', 'sunA')
cam(sh, (MB[0] + 0.22, MB[1] - 0.80, h1[2] - 0.10), (MB[0] + 0.50, MB[1] - 1.45, h1[2] - 0.28), h1, hh=1.2, fstop=5.6, ease=0.0)
glatko.punch(sh, F(0.80), amount=1.07)

# =================================================================== 2  and he lasted seventeen days in the eighth tier of English football
f3d.collection('act_hook2')
a0, a1 = C[2]
railfans('hk2f', a0, a1, RX)
i2 = stand('hk2', 'isit', NL, a0, a1, N0[0], N0[1], 0.0, 'idle_breathe_01')
face(i2, a0, 'sad', 0.6)
fill('hk2_fill', NL, (N0[0] - 1.6, N0[1] - 2.6, 1.9), (N0[0], N0[1], 1.6), 220, 2.0)
h2 = hp(i2, a0 + 10)
sh = S(2, 60, NL, 'act_hook2', 'sunA')
cam(sh, (N0[0] + 0.50, N0[1] - 1.45, h2[2] - 0.28), (N0[0] + 0.95, N0[1] - 2.45, h2[2] - 0.45), h2, hh=1.2, fstop=6.5, ease=0.0)
glatko.punch(sh, F(2.74), amount=1.06)

# =================================================================== 3  And almost nobody knows how it got there
f3d.collection('act_how')
a0, a1 = C[3]
u3 = A('hw3', 'itr', SVL, a0, a1)
u3.at(a0, SEATX, -0.30, 0.0)
u3.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
u3.look(target(SVL, SEATX, -1.3, 0.1, 'tg_hw3'), [(a0, 0.6), (a1, 0.6)])
face(u3, a0, 'sad')
fill('hw3_fill', SVL, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
hu3 = hp(u3, a1 - 8)
sh = S(3, 60, SVL, 'act_how')
cam(sh, (SEATX + 0.52, -1.62, 0.24), (SEATX + 0.46, -1.36, hu3[2] - 0.08), (SEATX, -0.62, 0.10), hu3, hh=0.8, fstop=4.0, ease=0.2)

# =================================================================== 4  At seventeen, he walked out at Anfield for Liverpool
f3d.collection('act_anf')
a0, a1 = C[4]
v4 = A('an4', 'iliv', TUN, a0, a1)
p4 = go(v4, a0 - 8, a1 + 12, (0.1, 9.4), (0, -1), 'walk_neutral_01')
face(v4, a0, 'stern', 0.5)
for k_, (dx_, dy_) in enumerate(((-0.95, 1.6), (0.95, 3.0))):
    a_ = A('an4m%d' % k_, EX[k_ * 2 + 1], TUN, a0, a1, 'iliv')
    go(a_, a0 - 8, a1 + 12, (0.1 + dx_, 9.4 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
    lice.expr(a_, a0, 'stern')
fill('an4_fill', TUN, (0.7, 3.0, 1.9), (0.1, 6.0, 1.5), 90, 1.2)
sh = S(4, 58, TUN, 'act_anf', 'sunA')
track(sh, p4, (0.42, -2.30, 0.85), (0.34, -1.95, 0.95), 1.38, hh=1.2, fstop=5.6)

# =================================================================== 5  Only three players in the club's history had ever done it younger
f3d.collection('act_young')
a0, a1 = C[5]
P5 = (-8.0, -30.0)
y5 = stand('yg5', 'iliv', STA, a0, a1, P5[0], P5[1], 0.0, 'idle_breathe_01')
y5.look(target(STA, P5[0] - 6.0, P5[1] - 8.0, 2.6, 'tg_yg5a'), [(a0, 0.4), (F(10.5), 0.4), (F(11.0), 0.0)])
y5.look(target(STA, P5[0] + 6.0, P5[1] - 8.0, 2.6, 'tg_yg5b'), [(a0, 0.0), (F(10.5), 0.0), (F(11.1), 0.4), (a1, 0.4)])
face(y5, a0, 'surprised_shut', 0.4); face(y5, F(10.6), 'smile', 0.8)
lineup('yg5m', STA, a0, a1, [(P5[0] - 2.1, P5[1] + 2.6, 0.3), (P5[0] + 1.9, P5[1] + 3.4, -0.2), (P5[0] + 0.3, P5[1] + 5.2, 0.1)], 'iliv')
fill('yg5_fill', STA, (P5[0] - 1.6, P5[1] - 2.4, 1.6), (P5[0], P5[1], 1.5), 200, 2.0)
h5 = hp(y5, a0 + 30)
sh = S(5, 60, STA, 'act_young', 'sunA')
cam(sh, (P5[0] + 0.95, P5[1] - 1.20, 0.85), (P5[0] - 0.55, P5[1] - 1.35, 1.25), h5, hh=1.1, fstop=5.6, ease=0.0)

# =================================================================== 6  Fifty-eight games in red, and everyone thought they knew what came next
f3d.collection('act_wing')
a0, a1 = C[6]
fans3('wg6f', STA, QA, a0, a1, CLAP, ('smile', 'joy', 'neutral'))
v6 = A('wg6', 'iliv', STA, a0, a1)
p6 = go(v6, a0 - 8, a1 + 12, (-9.0, -2.4), (1, 0.03), 'run_fast_01')
face(v6, a0, 'stern')
sh = S(6, 60, STA, 'act_wing', 'sunA')
track(sh, p6, (2.6, -2.2, 0.50), (2.2, -1.9, 0.60), 1.18, hh=1.8, fstop=6.5)

# =================================================================== 7  Then Bournemouth broke their transfer record for him
f3d.collection('act_sign')
a0, a1 = C[7]
g7 = A('sg7', 'iytr', KAN, a0, a1)
g7.at(a0, GCH[0], GCH[1], 0.0, z=0.0)
g7.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
pp7 = empty('sg7_pp')
box('sg7_sheet', (0.21, 0.297, 0.002), (0, 0, 0), mat('contract', (0.95, 0.94, 0.90), rough=0.8), pp7, bevel=0)
many('sg7_lines', [(0.0, 0.11 - k * 0.018, 0.0016, 0.16, 0.005, 0.0006) for k in range(11)], mat('newsgrey', (0.36, 0.36, 0.36), rough=0.8), pp7)
box('sg7_head', (0.10, 0.012, 0.0006), (-0.03, 0.132, 0.0016), mat('newsink', (0.05, 0.05, 0.055), rough=0.8), pp7, bevel=0)
pc7 = hold(g7, a0, a1, pp7, 0.21, dist=0.34, up=0.26, sheet=(0.07, 0.02, 0.06, 0.0))
g7.look(target(KAN, pc7[0], pc7[1], pc7[2], 'tg_sg7'), [(a0, 0.5), (F(16.25), 0.5), (F(16.6), 0.0)])
m7 = A('sg7m', 'iboss', KAN, a0, a1)
m7.at(a0, CHR[0], CHR[1], PI, z=float(os.environ.get('R_CHZ', '0.08')))
m7.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
face(m7, a0, 'smile', 0.7)
hm7 = hp(m7, a0 + 20)
g7.look(target(KAN, hm7[0], hm7[1], hm7[2], 'tg_sg7m'), [(a0, 0.0), (F(16.25), 0.0), (F(16.7), 0.5), (a1, 0.5)])
face(g7, a0, 'surprised_shut', 0.4); face(g7, F(16.0), 'smile'); face(g7, F(16.6), 'joy')
hg7 = hp(g7, F(16.8))
fill('sg7_fill', KAN, (0.9, 2.0, 1.7), (GCH[0], GCH[1], 1.2), 90, 1.2)
bpy.data.lights['sg7_fill'].use_shadow = False
sh = S(7, 60, KAN, 'act_sign')
fly(sh, [(15.18, 16.15, (0.58, 3.36, hg7[2] + 0.22), (0.54, 3.30, hg7[2] + 0.18), pc7, pc7),
         (16.35, 17.28, (0.50, 2.34, hg7[2] - 0.06), (0.42, 2.40, hg7[2] - 0.04), hg7, hg7)], hh=0.8, fstop=4.0)

# =================================================================== 8  Fifteen million pounds, for a twenty-year-old
f3d.collection('act_fee')
a0, a1 = C[8]
fans3('fe8f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
v8 = stand('fe8', 'ibou', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_neutral_02')
face(v8, a0, 'stern', 0.4); face(v8, F(18.6), 'smile', 0.7)
fill('fe8_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
hv8 = hp(v8, a1 - 10)
sh = S(8, 60, STA, 'act_fee', 'sunA')
cam(sh, (MB[0] - 0.45, MB[1] - 1.55, 0.50), (MB[0] - 0.30, MB[1] - 1.05, hv8[2] - 0.12), (MB[0], MB[1], 0.95), hv8, hh=1.0, fstop=5.6, ease=0.2)
glatko.punch(sh, F(17.56), amount=1.06)

# =================================================================== 9  It took him a year and a half to score his first goal for them
f3d.collection('act_wait')
a0, a1 = C[9]
W9 = (-6.0, -1.2)
w9 = stand('wt9', 'ibou', STA, a0, a1, W9[0], W9[1], 0.0, 'idle_waiting_01')
face(w9, a0, 'sad', 0.7)
squad('wt9m', STA, a0, a1, [((-9.5, -8.0), (1, 0.1)), ((-7.5, -11.0), (1, -0.05)), ((-11.0, -13.0), (1, 0.08))], 'ibou')
hw9 = hp(w9, a1 - 10)
fill('wt9_fill', STA, (W9[0] - 1.8, W9[1] - 2.6, 1.8), (W9[0], W9[1], 1.6), 200, 2.0)
sh = S(9, 58, STA, 'act_wait', 'sunA')
fly(sh, [(19.34, 20.40, (-6.62, 0.35, 1.74), (-6.58, 0.25, 1.72), (-5.2, -10.0, 1.1), (-4.8, -10.0, 1.1)),
         (20.60, 21.86, (-6.80, -2.75, hw9[2] - 0.10), (-6.70, -2.60, hw9[2] - 0.08), hw9, hw9)], hh=1.0, fstop=5.6)

# =================================================================== 10  Four years later his contract ran out, and they let him walk for nothing
f3d.collection('act_out')
a0, a1 = C[10]
b10 = A('ou10', 'iytr', TUN, a0, a1)
p10 = go(b10, a0 - 8, a1 + 12, (0.1, 0.6), (0, 1), 'walk_slow_01')
b10.look(target(TUN, 0.1, 9.0, 0.2, 'tg_ou10'), [(a0, 0.35), (a1, 0.35)])
face(b10, a0, 'sad')
fill('ou10_fill', TUN, (-0.6, 8.0, 1.9), (0.1, 3.5, 1.4), 70, 1.0)
sh = S(10, 46, TUN, 'act_out', 'sunA')
cam(sh, (0.50, p10(a0)[1] + 4.6, 1.05), (0.45, p10(a1)[1] + 2.4, 1.12), (0.1, p10(a0)[1], 1.12), (0.1, p10(a1)[1], 1.30), hh=1.0, fstop=5.6, ease=0.0)

# =================================================================== 11  But that wasn't the fall. That was only the start of it
f3d.collection('act_fall')
a0, a1 = C[11]
u11 = A('fl11', 'iytr', SVL, a0, a1)
u11.at(a0, SEATX, -0.30, 0.0)
u11.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
face(u11, a0, 'sad', 0.7); face(u11, F(25.7), 'stern', 0.6)
hu11 = hp(u11, a0 + 20)
c11 = (SEATX - 0.12, -1.00, hu11[2] - 0.06)
u11.look(target(SVL, SEATX, -1.3, 0.3, 'tg_fl11d'), [(a0, 0.5), (F(25.6), 0.5), (F(25.95), 0.0)])
u11.look(target(SVL, c11[0], c11[1], c11[2], 'tg_fl11'), [(a0, 0.0), (F(25.6), 0.0), (F(26.0), 0.6), (a1, 0.6)])
fill('fl11_fill', SVL, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
sh = S(11, 58, SVL, 'act_fall')
cam(sh, (SEATX - 0.34, -1.45, hu11[2] - 0.12), c11, hu11, hh=0.8, fstop=4.0, ease=0.1)
glatko.punch(sh, F(26.08), amount=1.06)

# =================================================================== 12  Derby gave him two years. That season, he played one league game
f3d.collection('act_derby')
a0, a1 = C[12]
u12 = A('db12', 'ider', SVW, a0, a1)
u12.at(a0, SEATX, -0.30, 0.0)
u12.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
u12.look(target(SVW, SEATX, -1.3, 0.1, 'tg_db12'), [(a0, 0.55), (a1, 0.55)])
face(u12, a0, 'stern', 0.5); face(u12, F(28.3), 'sad')
m12 = A('db12m', EX[4], SVW, a0, a1, 'ider')
m12.at(a0, SEATX - 1.9, -0.30, 0.0)
m12.play('sit_chair_idle_look_around', a0 - 60, a1 + 10)
fill('db12_fill', SVW, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
hu12 = hp(u12, a0 + 30)
sh = S(12, 60, SVW, 'act_derby')
fly(sh, [(26.58, 28.10, (SEATX + 0.70, -1.25, 0.95), (SEATX + 0.56, -1.08, 1.00), hu12, hu12),
         (28.28, 30.08, (SEATX - 0.24, -1.30, hu12[2] - 0.12), (SEATX - 0.16, -1.04, hu12[2] - 0.08), hu12, hu12)], hh=0.8, fstop=4.0)

# =================================================================== 13  Then Turkey
sh = S(13, 58, STC, 'sunB')
f0, f1 = C[13]
P13 = (5.0, -26.0)
t13 = stand('tk13', 'iada', STC, f0, f1, P13[0], P13[1], 0.0, 'idle_neutral_02')
face(t13, f0, 'stern', 0.6)
fill('tk13_fill', STC, (P13[0] + 1.6, P13[1] - 2.4, 1.8), (P13[0], P13[1], 1.6), 200, 2.0)
ht13 = hp(t13, f0 + 8)
cam(sh, (P13[0] - 0.55, P13[1] - 1.50, 0.70), (P13[0] - 0.40, P13[1] - 1.15, 1.05), (P13[0], P13[1], 1.15), ht13, hh=1.0, fstop=5.6, ease=0.0)

# =================================================================== 14  Then a full year without a club at all
f3d.collection('act_year')
a0, a1 = C[14]
t14 = home_sit('yr14', a0, a1)
PH14 = (0.14, -0.22, 0.449)
ph14 = smartphone('yr14_ph', glow=0.0)
ph14.location = HOME.p(*PH14); ph14.rotation_euler = (0, 0, 0.35)
t14.look(target(HOME, PH14[0], PH14[1], PH14[2], 'tg_yr14'), [(a0, 0.55), (a1, 0.55)])
face(t14, a0, 'sad')
h14 = hp(t14, a0 + 20)
sh = S(14, 60, HOME, 'act_year')
fly(sh, [(30.78, 31.42, (-0.30, -0.80, 0.74), (-0.24, -0.74, 0.72), PH14, PH14),
         (31.58, 32.48, (0.36, -0.02, h14[2] - 0.10), (0.28, 0.06, h14[2] - 0.07), h14, h14)], hh=0.8, fstop=4.0)

# =================================================================== 15-17  Then non-league. Ebbsfleet. Hayes and Yeading. Hungerford Town
P15 = (-5.0, -1.0)
_A15 = C[15][0]
_TH = lambda fr: -0.75 + 1.5 * (fr - C[15][0]) / float(C[17][1] - C[15][0])
_OR = lambda fr, z: (P15[0] + 1.35 * math.sin(_TH(fr)), P15[1] - 1.35 * math.cos(_TH(fr)), z)
for _i, _act in ((15, 'iebb'), (16, 'ihay'), (17, 'ihun')):
    f3d.collection('act_nl%d' % _i)
    a0, a1 = C[_i]
    n_ = stand('nl%d' % _i, _act, NL, a0, a1, P15[0], P15[1], 0.0, 'idle_neutral_01', pre=a0 - _A15 + 30)
    face(n_, a0, 'stern', 0.5)
    ball(NL, a0, a1, P15[0] + 0.16, P15[1] - 0.42)
    fill('nl%d_fill' % _i, NL, (P15[0] - 1.6, P15[1] - 2.4, 1.8), (P15[0], P15[1], 1.6), 200, 2.0)
    hn_ = hp(n_, a0 + 4)
    sh = S(_i, 60, NL, 'act_nl%d' % _i, 'sunA')
    cam(sh, _OR(a0, 1.05), _OR(a1, 1.20), (hn_[0], hn_[1], hn_[2] - 0.22), hh=1.0, fstop=5.6, ease=0.0)

# =================================================================== 18  A move to Sweden collapsed over a work permit
f3d.collection('act_swe')
a0, a1 = C[18]
g18 = A('sw18', 'itr', KAN, a0, a1)
g18.at(a0, GCH[0], GCH[1], 0.0, z=0.0)
g18.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
m18 = A('sw18m', 'iboss', KAN, a0, a1)
m18.at(a0, CHR[0], CHR[1], PI, z=float(os.environ.get('R_CHZ', '0.08')))
m18.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
chat(m18, a0 + 2, F(36.7), 'stern', 'talk', step=6)
hm18 = hp(m18, a0 + 12); hg18 = hp(g18, a1 - 10)
m18.look(target(KAN, hg18[0], hg18[1], hg18[2], 'tg_sw18m'), [(a0, 0.5), (a1, 0.5)])
g18.look(target(KAN, hm18[0], hm18[1], hm18[2], 'tg_sw18'), [(a0, 0.5), (F(36.9), 0.5), (F(37.2), 0.0)])
g18.look(target(KAN, 0.1, 2.3, 0.3, 'tg_sw18d'), [(a0, 0.0), (F(36.9), 0.0), (F(37.25), 0.55), (a1, 0.55)])
face(g18, a0, 'stern', 0.4); face(g18, F(36.5), 'sad'); face(g18, F(37.2), 'sad', 0.9)
fill('sw18_fill', KAN, (0.9, 2.0, 1.7), (GCH[0], GCH[1], 1.2), 90, 1.2)
bpy.data.lights['sw18_fill'].use_shadow = False
sh = S(18, 60, KAN, 'act_swe')
fly(sh, [(35.72, 36.60, (0.50, 3.42, hg18[2] + 0.12), (0.46, 3.36, hg18[2] + 0.10), hm18, hm18),
         (36.78, 37.74, (0.50, 2.34, hg18[2] - 0.06), (0.42, 2.40, hg18[2] - 0.04), hg18, hg18)], hh=0.8, fstop=4.0)

# =================================================================== 19  Was that fifteen million pound fee the best thing that ever happened to him
f3d.collection('act_q')
a0, a1 = C[19]
fans3('q19f', STA, QA, a0, a1, CLAP, ('smile', 'joy', 'neutral'))
v19 = stand('q19', 'ibou', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
face(v19, a0, 'neutral'); face(v19, F(39.0), 'smile', 0.6)
fill('q19_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h19 = hp(v19, a0 + 20)
sh = S(19, 58, STA, 'act_q', 'sunA')
cam(sh, (MB[0] - 0.62, MB[1] - 0.95, h19[2] - 0.06), (MB[0] + 0.50, MB[1] - 0.98, h19[2] - 0.06), h19, hh=1.0, fstop=4.0, ease=0.0)

# =================================================================== 20  or the worst?
f3d.collection('act_q2')
a0, a1 = C[20]
railfans('q20f', a0, a1, RX, k0=3)
v20 = stand('q20', 'isit', NL, a0, a1, N0[0], N0[1], 0.0, 'idle_breathe_01')
face(v20, a0, 'sad', 0.8)
fill('q20_fill', NL, (N0[0] - 1.6, N0[1] - 2.6, 1.9), (N0[0], N0[1], 1.6), 220, 2.0)
h20 = hp(v20, a0 + 8)
sh = S(20, 58, NL, 'act_q2', 'sunA')
cam(sh, (N0[0] + 0.50, N0[1] - 0.98, h20[2] - 0.06), (N0[0] + 0.80, N0[1] - 0.86, h20[2] - 0.06), h20, hh=1.0, fstop=4.0, ease=0.0)

# =================================================================== 21  And then a small club in Kent signed him
f3d.collection('act_shake')
a0, a1 = C[21]
HY = 1.6
f_arr = a0 + 4
c21 = stand('sk21c', 'iclub', NL, a0, a1, -0.40, HY, PI / 2, 'idle_neutral_01')
i21 = stand('sk21', 'itr', NL, a0, a1, 0.40, HY, -PI / 2, 'idle_neutral_02')
HS_DX, HS_DY, HS_CURL, HS_DZ = 0.092, 0.025, 0.12, -0.22


def _hs(sx):
    def f(fr):
        i = fr - (f_arr + 6)
        return NL.p(sx * HS_DX, HY + sx * HS_DY, 1.07 + (0.025 * math.sin(i * 0.5) if 0 < i < 40 else 0.0))
    return f


c21.reach('R', f_arr - 18, a1 + 1, _hs(-1), pole=(0, -0.5, -1), hand_dir=(1, 0, HS_DZ), hand_up=(0, 0, 1), ramp=18, curl=HS_CURL)
i21.reach('R', f_arr - 18, a1 + 1, _hs(1), pole=(0, 0.5, -1), hand_dir=(-1, 0, HS_DZ), hand_up=(0, 0, 1), ramp=18, curl=0.02)
hi21 = hp(i21, a1 - 10); hc21 = hp(c21, a0 + 10)
c21.look(target(NL, hi21[0], hi21[1], hi21[2], 'tg_sk21c'), [(a0, 0.6), (a1, 0.6)])
i21.look(target(NL, hc21[0], hc21[1], hc21[2], 'tg_sk21'), [(a0, 0.5), (a1, 0.5)])
face(c21, a0, 'smile', 0.8)
face(i21, a0, 'neutral'); face(i21, F(42.2), 'smile')
fill('sk21_fill', NL, (0.0, HY - 2.6, 1.8), (0.0, HY, 1.3), 220, 2.0)
sh = S(21, 58, NL, 'act_shake', 'sunA')
fly(sh, [(41.16, 42.05, (0.06, HY - 1.08, 1.18), (0.00, HY - 0.98, 1.16), (-0.12, HY, 1.08), (-0.12, HY, 1.08)),
         (42.22, 43.16, (-0.34, HY - 0.74, hi21[2] - 0.02), (-0.30, HY - 0.68, hi21[2] - 0.02), hi21, hi21)], hh=0.8, fstop=4.0)

# =================================================================== 22  Sittingbourne. Eighth tier
f3d.collection('act_sit')
a0, a1 = C[22]
railfans('st22f', a0, a1, RX, k0=5)
v22 = stand('st22', 'isit', NL, a0, a1, N0[0], N0[1], 0.0, 'idle_neutral_01')
face(v22, a0, 'smile', 0.6)
ball(NL, a0, a1, N0[0] + 0.16, N0[1] - 0.42)
fill('st22_fill', NL, (N0[0] - 1.6, N0[1] - 2.6, 1.9), (N0[0], N0[1], 1.4), 220, 2.0)
sh = S(22, 64, NL, 'act_sit', 'sunA')
cam(sh, (N0[0] + 1.25, N0[1] - 2.75, 0.34), (N0[0] + 0.95, N0[1] - 2.40, 0.42), (N0[0], N0[1], 1.02), (N0[0], N0[1], 1.08), hh=1.2, fstop=8.0, ease=0.0)

# =================================================================== 23  They said they were proud to help him rediscover the joy of football
f3d.collection('act_joy')
a0, a1 = C[23]
railfans('jy23f', a0, a1, [-7.5 + k * 1.15 for k in range(12)], k0=2)
q23 = A('jy23', 'isit', NL, a0, a1)
p23 = go(q23, a0 - 8, a1 + 12, (-8.0, 3.2), (1, 0.0), 'run_neutral_01')
face(q23, a0, 'smile'); face(q23, F(45.6), 'joy', 0.8)
dribble(NL, p23, a0, a1)
sh = S(23, 60, NL, 'act_joy', 'sunA')
track(sh, p23, (2.3, -2.6, 0.50), (1.9, -2.2, 0.62), 1.05, hh=1.6, fstop=6.5)

# =================================================================== 24  Send this to the mate who still says he could've made it pro
f3d.collection('act_mate')
a0, a1 = C[24]
FA, FB = (-0.42, RAILY), (0.42, RAILY)
fa = stand('mt24a', 'fan_t', NL, a0, a1, FA[0], FA[1], 0.45, 'gestic_shrug_01', pre=10)
fb = stand('mt24b', 'fan_u', NL, a0, a1, FB[0], FB[1], -0.45, 'gestic_laugh_loud', pre=4)
hfa = hp(fa, a0 + 16); hfb = hp(fb, a1 - 14)
fa.look(target(NL, hfb[0], hfb[1], hfb[2], 'tg_mt24a'), [(a0, 0.5), (a1, 0.5)])
fb.look(target(NL, hfa[0], hfa[1], hfa[2], 'tg_mt24b'), [(a0, 0.5), (a1, 0.5)])
chat(fa, a0 + 2, F(48.5), 'smile', 'talk', step=5)
face(fb, a0, 'smile'); face(fb, F(48.4), 'joy')
railfans('mt24f', a0, a1, [-3.0, -2.1, -1.3, 1.35, 2.2, 3.1], k0=4)
fill('mt24_fill', NL, (0.0, RAILY - 2.4, 1.9), (0.0, RAILY, 1.6), 200, 2.0)
sh = S(24, 58, NL, 'act_mate', 'sunA')
fly(sh, [(47.20, 48.30, (0.10, RAILY - 1.42, hfa[2] - 0.04), (0.04, RAILY - 1.34, hfa[2] - 0.03), hfa, hfa),
         (48.46, 49.58, (-0.14, RAILY - 1.40, hfb[2] - 0.04), (-0.08, RAILY - 1.32, hfb[2] - 0.03), hfb, hfb)], hh=0.9, fstop=4.0)

# =================================================================== 25  Seventeen days later, he was gone
f3d.collection('act_gone')
a0, a1 = C[25]
g25 = A('gn25', 'itr', NL, a0, a1)
p25 = go(g25, a0 - 8, a1 + 12, (1.2, 2.6), (0.12, -1), 'walk_neutral_01')
sh = S(25, 54, NL, 'act_gone', 'sunB')
cam(sh, (0.55, 5.6, 1.30), (0.70, 5.2, 1.36), (p25(a0)[0], p25(a0)[1], 1.20), (p25(a1)[0], p25(a1)[1], 1.20), hh=1.0, fstop=8.0, ease=0.0)

# =================================================================== 26  Bulgaria. His thirteenth club. A handful of games, then released
f3d.collection('act_bul')
a0, a1 = C[26]
P26 = (-8.0, -30.0)
b26 = stand('bl26', 'ilok', STC, a0, a1, P26[0], P26[1], 0.0, 'idle_waiting_01')
face(b26, a0, 'stern', 0.5); face(b26, F(53.2), 'sad')
b26.look(target(STC, P26[0] + 0.2, P26[1] - 1.4, 0.2, 'tg_bl26'), [(a0, 0.0), (F(53.3), 0.0), (F(53.8), 0.5), (a1, 0.5)])
squad('bl26m', STC, a0, a1, [((-13.0, -22.0), (1, 0.05)), ((-15.5, -24.5), (1, 0.02))], 'ilok')
fill('bl26_fill', STC, (P26[0] - 1.6, P26[1] - 2.4, 1.8), (P26[0], P26[1], 1.5), 200, 2.0)
hb26 = hp(b26, a1 - 20)
sh = S(26, 60, STC, 'act_bul', 'sunA')
fly(sh, [(51.50, 52.72, (P26[0] - 1.25, P26[1] - 2.40, 0.40), (P26[0] - 1.05, P26[1] - 2.15, 0.48), (P26[0], P26[1], 1.05), (P26[0], P26[1], 1.10)),
         (52.90, 54.34, (P26[0] + 0.40, P26[1] - 1.05, hb26[2] - 0.10), (P26[0] + 0.30, P26[1] - 0.90, hb26[2] - 0.08), hb26, hb26)], hh=1.0, fstop=5.6)

# =================================================================== 27  Jordon Ibe turned thirty-one this week
f3d.collection('act_31')
a0, a1 = C[27]
t27 = home_sit('b27', a0, a1)
t27.look(target(HOME, -1.9, 3.3, 1.7, 'tg_b27w'), [(a0, 0.0), (F(55.1), 0.0), (F(55.6), 0.25), (a1, 0.25)])
face(t27, a0, 'neutral'); face(t27, F(55.2), 'sad', 0.7)
h27 = hp(t27, a0 + 20)
sh = S(27, 58, HOME, 'act_31')
cam(sh, (-0.40, -0.06, h27[2] - 0.12), (-0.26, 0.10, h27[2] - 0.07), h27, hh=0.8, fstop=4.0, ease=0.1)

# =================================================================== 28  One of the youngest players Liverpool ever picked
f3d.collection('act_was')
a0, a1 = C[28]
fans3('ws28f', STA, QA, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
v28 = stand('ws28', 'iliv', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
face(v28, a0, 'smile'); face(v28, F(57.2), 'joy', 0.7)
fill('ws28_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
h28 = hp(v28, a0 + 20)
sh = S(28, 60, STA, 'act_was', 'sunA')
cam(sh, (MB[0] + 0.55, MB[1] - 1.40, 0.85), (MB[0] + 0.30, MB[1] - 0.98, h28[2] - 0.10), h28, hh=1.0, fstop=5.6, ease=0.1)

# =================================================================== 29  is still out there, looking for the one thing a club in Kent offered him
f3d.collection('act_alone')
a0, a1 = C[29]
q29 = A('al29', 'itr', NL, a0, a1)
p29 = go(q29, a0 - 8, a1 + 12, (-9.0, -4.0), (1, 0.04), 'run_slow_01')
face(q29, a0, 'stern', 0.5)
dribble(NL, p29, a0, a1, ahead=0.85)
sh = S(29, 60, NL, 'act_alone', 'sunB')
track(sh, p29, (2.2, -2.5, 0.48), (1.7, -2.0, 0.66), 1.05, hh=1.5, fstop=6.5)

# =================================================================== 30  Not a contract. Just the joy
f3d.collection('act_end')
a0, a1 = C[30]
P30 = (2.0, -3.0)
e30 = stand('en30', 'itr', NL, a0, a1, P30[0], P30[1], 0.0, 'idle_breathe_01')
ball(NL, a0, a1, P30[0] + 0.16, P30[1] - 0.42)
c30 = frn(P30, 0.0, 1.25, 0.18, 1.60)
e30.look(target(NL, c30[0], c30[1], 1.62, 'tg_en30'), [(a0, 0.6), (a1, 0.6)])
face(e30, a0, 'stern', 0.3); face(e30, F(62.0), 'smile', 0.8)
fill('en30_fill', NL, (P30[0] - 1.6, P30[1] - 2.6, 1.9), (P30[0], P30[1], 1.6), 220, 2.0)
sh = S(30, 50, NL, 'act_end', 'sunA')
cam(sh, c30, frn(P30, 0.0, 0.85, 0.08, 1.64), hp(e30, a0 + 10), hh=0.7, fstop=3.5, ease=0.3)

# =================================================================== blinks, output (same tail as the Vardy video)
_tail = _vs[_vs.index('# =================================================================== blinks (after every expression key), output'):]
_bgx = "BG.inputs['Strength'].default_value = 0.13 if idx in NIGHT else (0.20 if idx in EVENING else 0.55)"
assert _tail.count(_bgx) == 1
_tail = _tail.replace(_bgx, "BG.inputs['Strength'].default_value = BGS.get(idx, 0.22)\n    _smp(idx)")
_SM = dict(base=None, cur=None)


def _smp(idx):
    # interiors: soft lamps need more samples or the shadows turn grainy
    v = scene.eevee.taa_render_samples
    if _SM['cur'] is None or v != _SM['cur']:
        _SM['base'] = v
    _SM['cur'] = _SM['base'] * (3 if idx in BGS else 1)
    scene.eevee.taa_render_samples = _SM['cur']

_tail = _tail.replace("'progress_v_%s.txt'", "'progress_i_%s.txt'").replace("'VARDY_BUILT frames'", "'IBE_BUILT frames'")
if not os.environ.get('B_NODORADA'):
    assert _tail.count("rb.hide_sources()\nf3d.finalize()\n") == 1
    _tail = _tail.replace("rb.hide_sources()\nf3d.finalize()\n", "rb.hide_sources()\nf3d.finalize()\nsvijet.dorada()\n")
exec(compile(_tail, 'vardy_sc_tail', 'exec'))

# short black hair must stay black under office / sky light (it went grey in shots 7, 18, 26)
for _m in bpy.data.materials:
    if _m.name.startswith('vlasi_') and _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type == 'BSDF_PRINCIPLED':
                _n.inputs['Roughness'].default_value = 0.9
                _n.inputs['Specular IOR Level'].default_value = 0.04
