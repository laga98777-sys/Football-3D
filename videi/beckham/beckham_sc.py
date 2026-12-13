# Beckham video - scene i kadrovi (izvrsava se iz beckham.py, u istom prostoru imena)
# Pravila: bez natpisa preko slike, niko ne prolazi kroz nista, likovi ostri, kamera se stalno krece, udarac i gol se ne prikazuju.
import sets2, svijet
importlib.reload(sets2); importlib.reload(svijet)
_vs = open(os.path.join(BASE, 'videi', 'vardy', 'vardy_sc.py'), encoding='utf-8').read()
exec(compile(_vs[:_vs.index('CUTS = [')], 'vardy_sc_head', 'exec'))                      # sun, fill, plight
_ks = open(os.path.join(BASE, 'videi', 'kanu', 'kanu_sc.py'), encoding='utf-8').read()
exec(compile(_ks[_ks.index('def fa_cup(name):'):_ks.index('def cup_grip(')], 'kanu_cup', 'exec'))
exec(compile(_ks[_ks.index('def on_phone('):_ks.index('def stadium(')], 'kanu_phone', 'exec'))

CUTS = [0.00, 1.08, 2.40, 3.66, 4.88, 6.16, 7.34, 8.60, 10.16, 11.50, 12.68, 13.74, 15.42, 16.92, 17.72, 19.12, 20.90, 21.94, 23.08,
        24.54, 26.20, 27.94, 29.40, 30.52, 31.30, 32.40, 33.46, 34.46, 35.60, 37.10, 38.16, 39.50, 40.60, 41.64, 42.30, 43.46,
        44.20, 45.30, 46.30, 47.74, 49.10, 50.64, 51.76, 53.40, 54.74, 56.30, 57.50, 58.22, 59.34, 60.60, 62.10, 62.90, 63.90,
        64.86, 65.92, 67.12, 68.06, 69.26, 70.34, 71.56, 72.62, 73.52, 74.42, 76.30, 76.88, 78.40, 79.64]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
BGS = {}                                                    # world strength per shot (default 0.22 = outdoors)
for _i in (19, 20, 21, 22, 23, 24, 27, 31, 32):
    BGS[_i] = 0.03                                          # interiors without a view
for _i in (15, 16):
    BGS[_i] = 0.30                                          # tunnel
for _i in (25, 26, 28):
    BGS[_i] = float(os.environ.get('B_KANBG', '0.9'))       # office: the training ground through the window
NIGHT, EVENING = set(), set()
exec(compile(_vs[_vs.index('def use(name):'):_vs.index('# =================================================================== SETS')], 'vardy_sc_fn', 'exec'))
EX = EXL * 3
sets2.sky(strength=0.22, sun_obj=SUN)
SUN.data.energy = 0.0

# =================================================================== SETS
LINE = lambda: mat('std_line', sets2.hx('F1F2E8'), rough=0.7)


def arena(name, ox, crowd, fans3d=None):
    """sets2 stadium + the same stand mirrored on the far touchline (y = -68)"""
    f3d.collection('set_' + name)
    S_ = Set(name, (ox, 0))
    Q = sets2.stadion(S_, crowd=crowd, fans3d=fans3d, sun=False, cams=False)
    before = set(o.name for o in bpy.data.objects)
    sub = sets2._Sub(S_, S_.root, 0.0, -68.0, name + '_opp')
    sets2.stadion(sub, rows=26, crowd=crowd, sun=False, cams=False, seed=9)
    for o in list(bpy.data.objects):
        if o.name not in before and o.name.split('.')[0] in ('std_pitch', 'std_runoff', 'std_touch', 'std_half'):
            bpy.data.objects.remove(o)
    box(name + '_touch2', (105, 0.12, 0.004), (0, -67.94, 0.002), LINE(), S_.root, bevel=0)
    f3d.ring(name + '_cc', 9.15, 0.12, (0, -34, 0.003), LINE(), S_.root, seg=64)
    return S_, Q


FX = (2.0, 6.2, 2)                                          # where the real 3D fans stand (x0, x1, rows)
FXC = 4.1
STA, QA = arena('sa', 3000, 'publika_03', FX)              # the crowd watches
STB, QB = arena('sb', 3400, 'publika_02', FX)              # the crowd celebrates
STC, QC = arena('sc', 3800, None)                          # empty (training)
for _n, _az in (('sunA', -40), ('sunB', 40), ('sunC', 140), ('sunD', -140)):
    sun(_n, _az, 24, 5.0, col=_n)

f3d.collection('set_tun')
TUN = Set('tun', (4200, 0))
sets2.tunel(TUN, sun=False, cams=False)

f3d.collection('set_svl')
SVL = Set('svl', (4700, 0))
sets2.svlacionica(SVL, shirt='E9E9E6', trim='131C3A', empty_bays=(6,))
SEATX = 0.335

f3d.collection('set_kan')
KAN = Set('kan', (5400, 0))
sets2.kancelarija(KAN, sky_on=False, cams=False)

# ---------------------------------------------------------------- his living room
f3d.collection('set_home')
HOME = Set('home', (6200, 0))
r = HOME.root
m_hw = mat('homewall', (0.80, 0.78, 0.73), rough=0.9)
box('hfloor', (7.4, 6.4, 0.06), (0, 0.4, -0.03), pbr('wood_floor', tile=2.0, fallback=(0.42, 0.30, 0.20)), r, bevel=0)
box('hback', (7.4, 0.15, 3.0), (0, 3.5, 1.5), m_hw, r, bevel=0)
box('hfront', (7.4, 0.15, 3.0), (0, -2.7, 1.5), m_hw, r, bevel=0)
box('hleft', (0.15, 6.4, 3.0), (-3.6, 0.4, 1.5), m_hw, r, bevel=0)
box('hright', (0.15, 6.4, 3.0), (3.6, 0.4, 1.5), m_hw, r, bevel=0)
box('hceil', (7.4, 6.4, 0.1), (0, 0.4, 3.05), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('hskirt', (7.4, 0.04, 0.12), (0, 3.41, 0.06), mat('skirtw', (0.92, 0.91, 0.88), rough=0.5), r, bevel=0)
m_sofa = sets2.cloth('sofagrey', (0.30, 0.32, 0.36))
SOFA = (0.0, 0.85)
box('sofaseat', (2.3, 0.85, 0.50), (0, 1.0, 0.25), m_sofa, r, bevel=0.05)
box('sofaback', (2.3, 0.25, 1.0), (0, 1.52, 0.50), m_sofa, r, bevel=0.06)
for sx in (-1, 1):
    box('sofaarm', (0.22, 0.95, 0.68), (sx * 1.26, 1.07, 0.34), m_sofa, r, bevel=0.06)
    box('sofacush', (0.46, 0.14, 0.42), (sx * 0.78, 1.36, 0.74), sets2.cloth('cush%d' % sx, (0.62, 0.20, 0.14) if sx < 0 else (0.80, 0.74, 0.62)), r, bevel=0.06, rot=(-0.25, 0, 0))
m_oak = sets2.wood('homeoak', '8A5E38', 'XY', False, rough=0.5)
box('tvunit', (1.9, 0.42, 0.45), (0, -2.35, 0.225), m_oak, r, bevel=0.01)
box('tvbody', (1.42, 0.05, 0.82), (0, -2.38, 1.02), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), r, bevel=0.01)
box('tvfoot', (0.5, 0.2, 0.06), (0, -2.38, 0.50), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), r, bevel=0)
STAB = (1.75, 1.0)
box('stab', (0.5, 0.5, 0.04), (STAB[0], STAB[1], 0.56), m_oak, r, bevel=0.01)
many('stablegs', [(STAB[0] + sx * 0.2, STAB[1] + sy * 0.2, 0.27, 0.04, 0.04, 0.54) for sx in (-1, 1) for sy in (-1, 1)], m_oak, r)
cyl('stlampb', 0.07, 0.03, (STAB[0] + 0.12, STAB[1] + 0.14, 0.595), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=16)
cyl('stlampp', 0.012, 0.30, (STAB[0] + 0.12, STAB[1] + 0.14, 0.74), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=8)
cyl('stlamps', 0.13, 0.20, (STAB[0] + 0.12, STAB[1] + 0.14, 0.97), mat('shadecream', (0.95, 0.88, 0.72), emit=0.9), r, r2=0.09, seg=20)
WIN = (-1.9, 3.42)
box('hwinf', (1.7, 0.06, 1.5), (WIN[0], WIN[1], 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('hwin', (1.5, 0.07, 1.3), (WIN[0], WIN[1] - 0.005, 1.65), mat('winmorning', (0.86, 0.92, 1.0), emit=1.5), r, bevel=0)
box('hwinbar', (0.05, 0.08, 1.3), (WIN[0], WIN[1] - 0.01, 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('hwinbar2', (1.5, 0.08, 0.05), (WIN[0], WIN[1] - 0.01, 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
for sx in (-1, 1):
    box('hcurt', (0.34, 0.08, 1.9), (WIN[0] + sx * 0.98, WIN[1] - 0.06, 1.55), sets2.cloth('curtain', (0.72, 0.66, 0.54)), r, bevel=0.03)
box('hpicf', (0.9, 0.03, 0.65), (1.6, 3.41, 1.75), m_oak, r, bevel=0.01)
box('hpic', (0.8, 0.035, 0.55), (1.6, 3.405, 1.75), mat('hpic', (0.20, 0.42, 0.30), rough=0.7), r, bevel=0)
cyl('flamp', 0.025, 1.5, (-3.25, 1.5, 0.75), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=10)
cyl('flampsh', 0.22, 0.30, (-3.25, 1.5, 1.62), mat('shadeglow', (1.0, 0.82, 0.55), emit=1.6), r, r2=0.15, seg=20)
box('rug', (2.8, 2.0, 0.012), (0, -0.5, 0.006), pbr('carpet', tile=1.0, tint=(0.62, 0.52, 0.42), fallback=(0.55, 0.50, 0.42)), r, bevel=0)
box('bookcase', (1.2, 0.32, 1.9), (2.6, 3.26, 0.95), m_oak, r, bevel=0.01)
many('books', [(2.1 + k * 0.085, 3.08, 0.45 + (k % 4) * 0.42, 0.07, 0.03, 0.26 + (k % 3) * 0.03) for k in range(12)], mat('books', (0.45, 0.16, 0.12), rough=0.7), r)
LAP = (0.0, -0.05)
box('ctab', (1.1, 0.6, 0.05), (LAP[0], LAP[1], 0.42), m_oak, r, bevel=0.01)
many('ctablegs', [(LAP[0] + sx * 0.48, LAP[1] + sy * 0.24, 0.20, 0.05, 0.05, 0.40) for sx in (-1, 1) for sy in (-1, 1)], m_oak, r)
f3d.area('hd1', HOME.p(0.5, -1.0, 2.9), 200, 2.5, target=HOME.p(0.0, 0.5, 1.0), color=(1.0, 0.92, 0.82))
f3d.area('hd2', HOME.p(-1.9, 3.1, 1.8), 150, 1.4, target=HOME.p(0.0, 0.6, 1.2), color=(0.92, 0.96, 1.0))
f3d.area('hd3', HOME.p(2.6, -1.6, 2.0), 90, 2.0, target=HOME.p(0.0, 0.4, 1.4), color=(1.0, 0.90, 0.78))
f3d.collection('home_news')                                 # the morning paper on the coffee table (no letters: a photo and grey bars)
NP = empty('news_e', HOME.p(0.06, -0.03, 0.447))
NP.rotation_euler = (0, 0, 0.14)
box('newspaper', (0.31, 0.43, 0.006), (0, 0, 0.003), mat('newsprint', (0.86, 0.84, 0.78), rough=0.9), NP, bevel=0.002)
box('newsfold', (0.31, 0.43, 0.005), (0.012, -0.010, -0.002), mat('newsprint2', (0.80, 0.78, 0.72), rough=0.9), NP, bevel=0.002)
box('newsphoto', (0.19, 0.15, 0.001), (-0.04, 0.02, 0.0066), mat('newsphoto', (0.20, 0.33, 0.20), rough=0.8), NP, bevel=0)
box('newsfig', (0.045, 0.10, 0.001), (-0.05, 0.02, 0.0072), mat('newsfig', (0.85, 0.85, 0.82), rough=0.8), NP, bevel=0)
m_ink = mat('newsink', (0.05, 0.05, 0.055), rough=0.8)
many('newsbars', [(0.0, 0.185, 0.0068, 0.27, 0.030, 0.0008), (-0.03, 0.142, 0.0068, 0.21, 0.024, 0.0008), (0.0, -0.205, 0.0068, 0.27, 0.004, 0.0008)], m_ink, NP)
many('newslines', [(0.105, 0.085 - k * 0.013, 0.0068, 0.075, 0.004, 0.0008) for k in range(11)]
     + [(-0.045 + (k % 2) * 0.10, -0.085 - (k // 2) * 0.013, 0.0068, 0.085, 0.004, 0.0008) for k in range(16)], mat('newsgrey', (0.36, 0.36, 0.36), rough=0.8), NP)
f3d.collection('home_mail')                                 # a heap of letters
_rm = random.Random(5)
for k in range(16):
    e_ = box('letter%d' % k, (0.22, 0.11, 0.003), HOME.p(LAP[0] + _rm.uniform(-0.26, 0.26), LAP[1] + _rm.uniform(-0.14, 0.14), 0.448 + k * 0.0034),
             mat('envelope%d' % (k % 3), ((0.93, 0.92, 0.88), (0.86, 0.80, 0.66), (0.95, 0.95, 0.95))[k % 3], rough=0.85), None, bevel=0.001)
    e_.rotation_euler = (_rm.uniform(-0.02, 0.02), _rm.uniform(-0.02, 0.02), _rm.uniform(-1.4, 1.4))
f3d.collection('home_phone')                                # the phone on the side table
PH = empty('phone_e', HOME.p(STAB[0] - 0.08, STAB[1] - 0.08, 0.585))
box('phonebody', (0.050, 0.115, 0.020), (0, 0, 0.004), mat('phonesilver', (0.55, 0.56, 0.60), rough=0.3, metal=0.6), PH, bevel=0.006)
PHS = box('phonescr', (0.036, 0.040, 0.002), (0, 0.022, 0.0145), mat('phoneglow', (0.55, 0.85, 0.55), emit=4.0), PH, bevel=0)
many('phonekeys', [(-0.013 + (k % 3) * 0.013, -0.012 - (k // 3) * 0.012, 0.0145, 0.009, 0.007, 0.002) for k in range(12)], mat('phonekey', (0.80, 0.80, 0.82), rough=0.4), PH)
cyl('phoneant', 0.004, 0.03, (0.016, 0.07, 0.006), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), PH, rot=(PI / 2, 0, 0), seg=8)


# =================================================================== helpers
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


BOO = ('idle_angry_01', 'gestic_listen_deny_01', 'idle_angry_01', 'gestic_shrug_02', 'idle_angry_01')
JOY = ('cheer_02', 'cheer_04', 'cheer_01', 'claphands_01', 'cheer_02', 'cheer_03')
WORRY = ('idle_touch_face_01', 'idle_scratch_head_01', 'idle_waiting_01', 'idle_neutral_02', 'gestic_thoughtful_01')
RP, BP = (6.35, -33.2), (6.0, -34.5)                        # the referee and Beckham when the card comes out
M_CARD = lambda: mat('redcard', (0.72, 0.012, 0.012), rough=0.45)


def card_scene(pre, f0, f1, rise=None, nrm=(0.0, -1.0)):
    """the referee holds the red card up in his right hand; Beckham stands in front of him"""
    rf = stand(pre + 'r', 'ref', STA, f0, f1, RP[0], RP[1], 0.0, 'idle_neutral_01')
    bk = stand(pre + 'b', 'b98', STA, f0, f1, BP[0], BP[1], PI, 'idle_breathe_01')
    t0 = f0 if rise is None else rise
    rmp = 2 if rise is None else 8
    rf._ev(int(t0 + rmp + 2))
    sh_ = rf.arm.matrix_world @ rf.bone('R UpperArm').head
    d = Vector((0.04, -0.10, 1.0)).normalized()
    rf.reach('R', t0, f1 + 2, tuple(sh_ + d * 0.56 * rf.height), pole=(0, 0, -1), hand_dir=tuple(d), hand_up=(0, -1, 0), ramp=rmp, curl=1.25)
    fm = int(t0 + rmp + 2)
    rf._ev(fm)
    hw = rf.arm.matrix_world @ rf.bone('R Hand').head
    cd = box(pre + 'r_card', (0.078, 0.004, 0.110), (0, 0, 0), M_CARD(), None, bevel=0.002)
    M = Matrix.Rotation(math.atan2(nrm[0], -nrm[1]), 4, 'Z')
    M.translation = hw + d * 0.135
    rf.grip(cd, 'R Hand', M, frame=fm)
    rf.look(target(STA, BP[0], BP[1], 1.7, 'tg_' + pre + 'r'), [(f0, 0.5), (f1, 0.5)])
    face(rf, int(f0), 'stern')
    return rf, bk, tuple(hw + d * 0.135)


def home_sit(pre, f0, f1, actor='b98c'):
    a = A(pre, actor, HOME, f0, f1)
    a.at(f0, SOFA[0], SOFA[1], 0.0, z=-0.04)
    a.play('sit_chair_idle_neutral_01', f0 - 40, f1 + 10)
    return a


def cap(name, actor, S_, f0, f1, x, y, hd, clip='idle_neutral_01', **kw):
    """Beckham as captain: the armband goes on with him"""
    a = stand(name, actor, S_, f0, f1, x, y, hd, clip, **kw)
    armband(a, f0 + 2, (0.80, 0.04, 0.05) if actor == 'b01' else (0.94, 0.94, 0.94))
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


# =================================================================== ACT 1: THE CARD (shots 1-2)
# 1  One kick made a whole... (over Beckham's shoulder: the referee's arm goes up with the red card)
sh = S(1, 40, STA, 'sunA')
f0, f1 = C[1]
card_scene('k1', f0, f1, rise=f0 - 3)
cam(sh, (6.62, -36.7, 1.40), (6.50, -35.95, 1.48), (6.0, -33.2, 1.92), hh=1.4, fstop=6.5, ease=0.0)
# 2  ...country hate me (the stand: men shouting)
sh = S(2, 34, STA, 'sunA')
f0, f1 = C[2]
fans3('k2f', STA, QA, f0, f1, BOO, ('angry', 'stern', 'angry'), ('angry', 'angry_talk'))
cam(sh, (FXC + 0.9, 1.5, 1.75), (FXC + 0.5, 2.3, 1.85), (FXC - 0.1, 6.1, 2.78), hh=1.8, fstop=5.6, ease=0.0)
glatko.punch(sh, F(1.56), amount=1.06)

# =================================================================== ACT 2: SAINT-ETIENNE (shots 3-14)
# 3  I was twenty-three, and I was playing
sh = S(3, 30, STA, 'sunA')
f0, f1 = C[3]
P3 = (-8.0, -30.0)
k3 = stand('k3b', 'b98', STA, f0, f1, P3[0], P3[1], 0.0, 'idle_neutral_01')
c3 = frn(P3, 0.0, 1.55, 0.40, 1.70)
k3.look(target(STA, c3[0], c3[1], 1.66, 'tg_k3'), [(f0, 0.6), (f1, 0.6)])
face(k3, f0, 'smile', 0.6)
fill('k3_fill', STA, (P3[0] - 1.6, P3[1] - 2.4, 1.9), (P3[0], P3[1], 1.6), 200, 2.0)
cam(sh, c3, frn(P3, 0.0, 1.30, 0.12, 1.72), hp(k3, f0 + 10), hh=0.8, fstop=2.8)
# 4  for England at the World Cup (from behind: the 7, the team, the stand)
sh = S(4, 44, STA, 'sunA')
f0, f1 = C[4]
k4 = stand('k4b', 'b98', STA, f0, f1, P3[0], P3[1], PI, 'idle_breathe_01')
lineup('k4m', STA, f0, f1, [(P3[0] - 1.9, P3[1] + 0.1, PI), (P3[0] - 0.95, P3[1], PI), (P3[0] + 0.95, P3[1], PI), (P3[0] + 1.9, P3[1] + 0.1, PI)], 'eng')
cam(sh, (P3[0] - 0.35, P3[1] - 3.5, 1.05), (P3[0] - 0.25, P3[1] - 3.1, 1.70), (P3[0], P3[1], 1.40), (P3[0], P3[1], 1.62), hh=1.1, fstop=6.5)
# 5  It was Argentina, two-two
sh = S(5, 40, STA, 'sunA')
f0, f1 = C[5]
s5 = A('k5s', 'sim98', STA, f0, f1)
p5 = go(s5, f0 - 8, f1 + 12, (0.0, -24.0), (0, -1), 'run_slow_01')
face(s5, f0, 'stern')
for k_, dx_ in enumerate((-1.5, 1.6)):
    a_ = A('k5m%d' % k_, EX[k_ * 3 + 1], STA, f0, f1, 'arg98')
    go(a_, f0 - 8, f1 + 12, (dx_, -22.6 + k_ * 0.5), (0, -1), 'run_slow_01', offset=7 + k_ * 9)
    lice.expr(a_, f0, 'stern')
track(sh, p5, (0.45, -4.9, 1.05), (0.35, -4.2, 1.18), 1.30, hh=1.4, fstop=6.5)
# 6  just after half-time (Beckham on the ball, Simeone arriving behind him)
sh = S(6, 40, STA, 'sunA')
f0, f1 = C[6]
PC = (6.0, -34.0)
k6 = stand('k6b', 'b98', STA, f0, f1, PC[0], PC[1], 0.0, 'idle_look_around_01')
face(k6, f0, 'stern', 0.5)
ball(STA, f0, f1, PC[0] + 0.12, PC[1] - 0.42)
s6 = A('k6s', 'sim98', STA, f0, f1)
_sp = rb.CLIPS['m_run_fast_01']['speed']
go(s6, f0 - 8, f1 + 12, (PC[0] + 0.35, PC[1] + 1.5 + _sp * (f1 - f0 + 8) / FPS), (0, -1), 'run_fast_01')
face(s6, f0, 'stern')
cam(sh, (PC[0] + 0.5, PC[1] - 4.3, 1.00), (PC[0] + 0.35, PC[1] - 3.6, 1.10), (PC[0] + 0.1, PC[1], 0.98), hh=1.2, fstop=6.5, ease=0.0)
# 7  Diego Simeone crashed into my
sh = S(7, 34, STA, 'sunA')
f0, f1 = C[7]
s7 = A('k7s', 'sim98', STA, f0, f1)
p7 = go(s7, f0 - 8, f1 + 12, (6.3, -18.0), (0, -1), 'run_fast_01')
face(s7, f0, 'stern')
track(sh, p7, (0.5, -3.9, 1.30), (0.4, -3.0, 1.40), 1.48, hh=1.7, fstop=5.6)
# 8-11  ...back and knocked me to the ground. I was lying there, face down, and I flicked my leg at him. It was barely a touch.
FEET = (7.0, -34.0)                                         # Beckham lies along -X, his head near x = 5.3
SIMP = (7.12, -33.50)
f3d.collection('act_down')
a0, a1 = C[8][0], C[11][1]
bd = A('dnb', 'b98', STA, a0, a1)
bd.play('idle_breathe_01', a0 - 30, a1 + 10)
lie(bd, a0, FEET[0], FEET[1], -PI / 2)
bd.look(target(STA, 5.0, -37.0, 0.5, 'tg_dnb'), [(a0, 0.75), (C[11][0], 0.75), (C[11][0] + 8, 0.4), (a1, 0.4)])
face(bd, a0, 'angry', 0.7); face(bd, C[9][0], 'sad'); face(bd, C[10][0], 'stern')
sd = stand('dns', 'sim98', STA, a0, a1, SIMP[0], SIMP[1], hdto(SIMP, (5.6, -34.1)), 'idle_neutral_02')
sd.look(target(STA, 5.6, -34.0, 0.3, 'tg_dns'), [(a0, 0.55), (a1, 0.55)])
face(sd, a0, 'stern'); face(sd, C[11][0] + 14, 'stern'); face(sd, C[11][0] + 20, 'surprised', 0.8)
FLK = F(11.60)
bend(bd, 'R Calf', [(FLK - 5, 0.0), (FLK + 1, float(os.environ.get('B_FLICK', '-1.1'))), (FLK + 6, 0.35), (FLK + 12, 0.0)])
sh = S(8, 30, STA, 'act_down', 'sunA')
hb8 = hp(bd, C[8][0] + 12, 0.0)
cam(sh, (hb8[0] - 0.55, hb8[1] - 1.45, 0.20), (hb8[0] - 0.40, hb8[1] - 1.15, 0.24), (hb8[0], hb8[1], hb8[2]), hh=0.9, fstop=4.0, ease=0.0)
sh = S(9, 46, STA, 'act_down', 'sunA')
cam(sh, (6.0, -38.4, 0.55), (6.25, -37.8, 0.70), (6.25, -33.9, 0.62), hh=1.0, fstop=8.0)
sh = S(10, 30, STA, 'act_down', 'sunA')
cam(sh, (8.15, -35.9, 0.34), (7.95, -35.6, 0.40), (6.95, -33.9, 0.30), hh=0.8, fstop=5.6, ease=0.1)
sh = S(11, 28, STA, 'act_down', 'sunA')
hs11 = hp(sd, C[11][0] + 10)
cam(sh, (hs11[0] - 0.95, hs11[1] - 0.95, 1.38), (hs11[0] - 0.82, hs11[1] - 0.84, 1.42), hs11, hh=0.7, fstop=2.8)
# 12  He went down like I had broken him
sh = S(12, 42, STA, 'sunA')
f0, f1 = C[12]
b12 = A('k12b', 'b98', STA, f0, f1)
b12.play('idle_breathe_01', f0 - 30, f1 + 10)
lie(b12, f0, FEET[0], FEET[1], -PI / 2)
s12 = A('k12s', 'sim98', STA, f0, f1)
hd12 = hdto(SIMP, (5.6, -34.1))
s12.play('idle_neutral_02', f0 - 30, f0 + 6)
s12.play('cheer_03', f0 + 4, f1 + 12, blend=5)
s12.at(f0, SIMP[0], SIMP[1], hd12)
s12.at(f0 + 5, SIMP[0], SIMP[1], hd12)
for dt_, rx_, z_ in ((5, 0.0, 0.0), (9, -0.35, 0.02), (13, -1.05, 0.08), (16, -PI / 2, 0.13), (19, -PI / 2 + 0.05, 0.14), (22, -PI / 2, 0.13)):
    s12.at(f0 + dt_, SIMP[0], SIMP[1], hd12, z=z_)
    key(s12.root, 'rotation_euler', f0 + dt_, (rx_, 0, hd12))
face(s12, f0, 'surprised', 0.8); face(s12, f0 + 8, 'shout', 0.7)
cam(sh, (8.4, -38.0, 1.00), (8.1, -37.3, 0.80), (7.2, -33.6, 1.05), (7.7, -32.9, 0.45), hh=1.5, fstop=8.0, ease=0.0)
# 13  The referee was standing right there
sh = S(13, 34, STA, 'sunA')
f0, f1 = C[13]
R13 = (6.2, -32.4)
r13 = stand('k13r', 'ref', STA, f0, f1, R13[0], R13[1], 0.12, 'idle_neutral_01')
r13.look(target(STA, 6.3, -34.2, 0.4, 'tg_k13'), [(f0, 0.5), (f1, 0.5)])
face(r13, f0, 'stern')
fill('k13_fill', STA, (R13[0] - 1.6, R13[1] - 2.6, 1.5), (R13[0], R13[1], 1.7), 180, 2.0)
cam(sh, (R13[0] + 0.55, R13[1] - 2.7, 1.05), (R13[0] + 0.40, R13[1] - 2.0, 1.20), hp(r13, f0 + 12, 0.0), hh=1.0, fstop=4.0, ease=0.0)
# 14  Red card
sh = S(14, 32, STA, 'sunA')
f0, f1 = C[14]
_, _, cp14 = card_scene('k14', f0, f1, nrm=(-0.75, -0.66))
cam(sh, (4.75, -34.6, 1.15), (4.95, -34.35, 1.22), (cp14[0] - STA.o[0] + 0.05, cp14[1] - STA.o[1], cp14[2] - 0.30), hh=0.8, fstop=5.6, ease=0.0)
glatko.punch(sh, F(17.04), amount=1.08)

# =================================================================== ACT 3: THE TUNNEL (shots 15-18)
f3d.collection('act_tun')
a0, a1 = C[15][0], C[16][1]
bt = A('tnb', 'b98', TUN, a0, a1)
pT = go(bt, a0 - 8, a1 + 12, (0.1, 1.3), (0, 1), 'walk_slow_01')
bt.look(target(TUN, 0.1, 9.0, 0.2, 'tg_tn'), [(a0, 0.35), (a1, 0.35)])
face(bt, a0, 'sad')
fill('tn_fill', TUN, (-0.6, 8.0, 1.9), (0.1, 3.5, 1.6), 70, 1.0)
sh = S(15, 40, TUN, 'act_tun', 'sunA')
cam(sh, (0.50, 9.9, 1.45), (0.45, 9.3, 1.45), (0.1, 2.2, 1.35), (0.1, 3.2, 1.38), hh=1.0, fstop=5.6, ease=0.0)
sh = S(16, 30, TUN, 'act_tun', 'sunA')
track(sh, pT, (-0.72, 1.75, 1.62), (-0.62, 1.45, 1.64), 1.66, hh=0.7, fstop=2.8)
# 17  England played with ten men
sh = S(17, 44, STA, 'sunA')
f0, f1 = C[17]
lineup('k17m', STA, f0, f1, [(-4.6, -30.5, 0.2), (-3.2, -32.0, -0.1), (-1.6, -30.2, 0.1), (-0.2, -31.6, -0.2), (1.3, -30.6, 0.15)], 'eng',
       ('idle_neutral_02', 'idle_waiting_01', 'idle_breathe_01', 'idle_touch_face_01', 'idle_neutral_01'), 'sad')
cam(sh, (-4.2, -38.2, 1.25), (-2.6, -38.0, 1.32), (-3.0, -31.0, 1.40), (-1.4, -31.0, 1.40), hh=1.2, fstop=8.0, ease=0.0)
# 18  and lost on penalties (Argentina celebrate)
sh = S(18, 42, STA, 'sunA')
f0, f1 = C[18]
for k_, (x_, y_, cl_) in enumerate(((10.0, -30.0, 'cheer_02'), (11.2, -30.9, 'cheer_04'), (12.4, -30.1, 'cheer_01'))):
    a_ = stand('k18a%d' % k_, 'sim98' if k_ == 1 else EX[k_ * 3 + 2], STA, f0, f1, x_, y_, 0.0, cl_, pre=30 + k_ * 23, kit=None if k_ == 1 else 'arg98')
    lice.expr(a_, f0, 'joy')
cam(sh, (11.6, -35.6, 1.10), (11.4, -34.9, 1.25), (11.2, -30.4, 1.50), hh=1.5, fstop=6.5, ease=0.0)

# =================================================================== ACT 4: THE MORNING AFTER (shots 19-28)
# 19  The next morning, the front page said
sh = S(19, 36, HOME, 'home_news')
cam(sh, (0.50, -0.95, 1.10), (0.28, -0.62, 0.92), (0.06, -0.03, 0.46), hh=0.7, fstop=5.6, ease=0.1)
# 20-21  Ten heroic lions, one stupid boy. That boy was me.
f3d.collection('act_news')
a0, a1 = C[20][0], C[21][1]
hn = home_sit('nw', a0, a1)
hn.look(target(HOME, 0.06, -0.05, 0.45, 'tg_news'), [(a0, 0.55), (C[21][0] + 20, 0.55), (C[21][0] + 34, 0.25), (a1, 0.25)])
face(hn, a0, 'sad'); face(hn, C[21][0] + 22, 'sad'); face(hn, C[21][0] + 30, 'cry'); face(hn, C[21][0] + 40, 'sad')
sh = S(20, 40, HOME, 'act_news', 'home_news')
cam(sh, (1.45, -1.55, 1.28), (1.15, -1.35, 1.22), (0.0, 0.55, 0.88), hh=1.0, fstop=6.5)
sh = S(21, 28, HOME, 'act_news', 'home_news')
hh21 = hp(hn, C[21][0] + 20)
cam(sh, (-0.48, -0.32, hh21[2] - 0.06), (-0.38, -0.14, hh21[2] - 0.04), hh21, hh=0.6, fstop=2.8, ease=0.3)
glatko.punch(sh, F(27.46), amount=1.07)
# 22  That night, I could not stop the tears (alone in the dressing room)
sh = S(22, 36, SVL)
f0, f1 = C[22]
d22 = A('k22b', 'b98', SVL, f0, f1)
d22.at(f0, SEATX, -0.30, 0.0)
d22.play('sit_chair_idle_neutral_01', f0 - 40, f1 + 10)
d22.look(target(SVL, SEATX, -1.3, 0.1, 'tg_k22'), [(f0, 0.6), (f1, 0.6)])
face(d22, f0, 'sad'); face(d22, f0 + 14, 'cry'); face(d22, f0 + 26, 'sad'); face(d22, f0 + 34, 'cry')
fill('k22_fill', SVL, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
hd22 = hp(d22, f0 + 20)
cam(sh, (SEATX + 0.75, -3.5, 1.40), (SEATX + 0.42, -1.75, hd22[2] + 0.02), (SEATX, -0.3, 1.00), hd22, hh=0.9, fstop=4.0, ease=0.3)
# 23  Early the next day, my (the phone buzzing on the side table)
sh = S(23, 30, HOME, 'home_phone')
f0, f1 = C[23]
with interp('LINEAR'):
    for k_, fr in enumerate(range(f0 - 2, f1 + 3, 2)):
        key(PH, 'location', fr, HOME.p(STAB[0] - 0.08 + (0.004 if k_ % 2 else -0.004), STAB[1] - 0.08, 0.585))
        key(PH, 'rotation_euler', fr, (0, 0, 0.3 + (0.035 if k_ % 2 else -0.035)))
f3d.area('phonelight', HOME.p(STAB[0] - 0.08, STAB[1] - 0.08, 0.75), 3, 0.12, target=HOME.p(STAB[0] - 0.08, STAB[1] - 0.08, 0.5), color=(0.70, 1.0, 0.70))
cam(sh, (STAB[0] + 0.40, STAB[1] - 0.86, 1.00), (STAB[0] + 0.20, STAB[1] - 0.56, 0.86), (STAB[0] - 0.08, STAB[1] - 0.08, 0.60), hh=0.6, fstop=4.0, ease=0.1)
# 24, 27  phone rang ... and to come back to Manchester (by the window)
f3d.collection('act_call')
a0, a1 = C[24][0], C[27][1]
WP = (-1.15, 2.25)
bw = A('clb', 'b98c', HOME, a0, a1)
bw.at(a0, WP[0], WP[1], 0.30)
on_phone(bw, 'mobile', a0, a1)
face(bw, a0, 'sad'); face(bw, C[27][0], 'sad'); face(bw, C[27][0] + 14, 'neutral'); face(bw, C[27][0] + 24, 'smile', 0.3)
fill('cl_fill', HOME, (-0.2, 0.6, 1.8), (WP[0], WP[1], 1.6), 120, 1.2)
sh = S(24, 38, HOME, 'act_call')
cam(sh, (-0.15, -0.55, 1.45), (-0.35, 0.05, 1.50), (WP[0], WP[1], 1.45), hh=1.0, fstop=5.6)
sh = S(27, 28, HOME, 'act_call')
hw27 = hp(bw, C[27][0] + 14)
cam(sh, (hw27[0] + 0.62, hw27[1] - 1.05, hw27[2] + 0.02), (hw27[0] + 0.50, hw27[1] - 0.92, hw27[2] + 0.02), hw27, hh=0.6, fstop=2.8, ease=0.3)
# 25, 26, 28  It was Sir Alex Ferguson. He told me not to worry... He said the club would look after me.
f3d.collection('act_fer')
a0, a1 = C[25][0], C[28][1]
FG = (-1.72, 1.15)                                         # beside his desk, by the window (the office is mirrored: local x = -plan x)
fg = A('fgm', 'fergie', KAN, a0, a1)
fg.at(a0, FG[0], FG[1], PI - 0.35)
on_phone(fg, 'mobile', a0, a1)
chat(fg, a0 + 3, C[26][1] - 3, 'neutral', 'talk', step=5)
chat(fg, C[28][0] + 2, C[28][1] - 10, 'smile', 'smile_talk', step=5)
face(fg, C[28][1] - 8, 'smile', 0.6)
fill('fg_fill', KAN, (-0.6, 3.2, 1.9), (FG[0], FG[1], 1.6), 110, 1.2)
sh = S(25, 40, KAN, 'act_fer')
cam(sh, (-0.55, 4.6, 1.50), (-0.75, 4.1, 1.50), (FG[0] + 0.15, FG[1], 1.35), hh=1.0, fstop=5.6)
sh = S(26, 28, KAN, 'act_fer')
hf26 = hp(fg, C[26][0] + 12)
cam(sh, (hf26[0] + 0.55, hf26[1] + 1.15, hf26[2] + 0.02), (hf26[0] + 0.45, hf26[1] + 1.00, hf26[2] + 0.02), hf26, hh=0.6, fstop=2.8, ease=0.3)
sh = S(28, 30, KAN, 'act_fer')
hf28 = hp(fg, C[28][0] + 12)
cam(sh, (hf28[0] + 1.05, hf28[1] + 0.75, hf28[2] - 0.05), (hf28[0] + 0.88, hf28[1] + 0.66, hf28[2] - 0.03), hf28, hh=0.6, fstop=2.8, ease=0.3)

# =================================================================== ACT 5: BOOED (shots 29-36)
# 29-30  But every away ground booed me. Every single week.
f3d.collection('act_boo')
a0, a1 = C[29][0], C[30][1]
fans3('bof', STA, QA, a0, a1, BOO, ('angry', 'angry', 'stern'), ('angry', 'angry_talk'))
b29 = A('bob', 'bmu', STA, a0, a1)
p29 = go(b29, a0 - 8, a1 + 12, (FXC - 1.9, 1.35), (1, 0), 'walk_neutral_01')
b29.look(target(STA, FXC + 3.0, 1.0, 0.3, 'tg_bob'), [(a0, 0.35), (a1, 0.35)])
face(b29, a0, 'sad')
sh = S(29, 42, STA, 'act_boo', 'sunA')
track(sh, p29, (0.9, -4.3, 1.50), (0.6, -3.9, 1.55), 1.70, hh=1.3, fstop=9.0)
sh = S(30, 32, STA, 'act_boo', 'sunA')
cam(sh, (FXC - 1.1, 2.4, 1.80), (FXC - 0.7, 2.7, 1.90), (FXC + 0.4, 6.1, 2.80), hh=2.0, fstop=5.6, ease=0.0)
glatko.punch(sh, F(37.52), amount=1.06)
# 31-32  People sent threats to my family. I didn't answer any of them.
f3d.collection('act_mail')
a0, a1 = C[31][0], C[32][1]
hm = home_sit('ml', a0, a1)
hm.look(target(HOME, 0.0, -0.05, 0.45, 'tg_mail'), [(a0, 0.5), (C[32][0] - 4, 0.5), (C[32][0] + 8, 0.0)])
hm.look(target(HOME, WIN[0], 0.5, 1.5, 'tg_away'), [(a0, 0.0), (C[32][0] - 4, 0.0), (C[32][0] + 10, 0.5), (a1, 0.5)])
face(hm, a0, 'sad'); face(hm, C[32][0], 'sad'); face(hm, C[32][0] + 10, 'stern')
sh = S(31, 36, HOME, 'act_mail', 'home_mail')
cam(sh, (0.62, -1.05, 0.78), (0.40, -0.88, 0.74), (0.0, -0.02, 0.50), (0.0, 0.10, 0.60), hh=0.8, fstop=9.0)
sh = S(32, 28, HOME, 'act_mail', 'home_mail')
hm32 = hp(hm, C[32][0] + 16)
cam(sh, (0.50, -0.40, hm32[2] - 0.04), (0.40, -0.24, hm32[2] - 0.03), hm32, hh=0.6, fstop=2.8, ease=0.3)
# 33-34  I just kept my head down and trained (an empty stadium)
f3d.collection('act_train')
a0, a1 = C[33][0], C[34][1]
t33 = A('trb', 'btr', STC, a0, a1)
p33 = go(t33, a0 - 8, a1 + 12, (-9.0, -22.0), (1, 0.04), 'run_neutral_01')
face(t33, a0, 'stern')
bl33 = sets.ball(STC, (0, 0, 0.11)); show_between(bl33, a0, a1)
with interp('LINEAR'):
    for fr in range(a0 - 2, a1 + 4, 3):
        key(bl33, 'location', fr, STC.p(p33(fr)[0] + 0.95 + 0.25 * math.sin(fr * 0.5), p33(fr)[1] - 0.22, 0.11))
        key(bl33, 'rotation_euler', fr, (0, (fr - a0) * 0.5, 0))
for k in range(8):
    cyl('cone33_%d' % k, 0.11, 0.26, STC.p(-6.0 + k * 2.4, -20.6 + (k % 2) * 0.5, 0.13), mat('cone', (0.95, 0.42, 0.06), rough=0.5), None, r2=0.025, seg=16)
sh = S(33, 46, STC, 'act_train', 'sunA')
track(sh, p33, (2.9, -5.6, 0.95), (2.5, -5.2, 1.05), 0.98, hh=1.5, fstop=6.5)
sh = S(34, 30, STC, 'act_train', 'sunA')
track(sh, p33, (1.9, -2.5, 1.55), (1.7, -2.2, 1.60), 1.68, hh=1.4, fstop=4.0)
# 35-36  That season, we won the treble with United
f3d.collection('act_treb')
a0, a1 = C[35][0], C[36][1]
TR = (0.0, -30.0)
box('plinth', (0.55, 0.55, 1.0), STB.p(TR[0], TR[1], 0.5), mat('plinthred', (0.60, 0.03, 0.04), rough=0.5), None, bevel=0.02)
box('plinthtop', (0.62, 0.62, 0.05), STB.p(TR[0], TR[1], 1.02), mat('plinthw', (0.92, 0.92, 0.90), rough=0.4), None, bevel=0.01)
cu35 = fa_cup('k35cup')
cu35.location = STB.p(TR[0], TR[1], 1.045)
b35 = stand('trbk', 'bmu', STB, a0, a1, TR[0] + 0.95, TR[1] + 0.15, 0.15, 'claphands_01', pre=24)
face(b35, a0, 'smile'); face(b35, C[36][0], 'joy')
for k_, (x_, y_, cl_) in enumerate(((-1.0, 0.2, 'cheer_02'), (-1.9, 0.9, 'claphands_01'), (1.9, 1.0, 'cheer_04'), (0.0, 1.3, 'cheer_01'))):
    a_ = stand('trm%d' % k_, EX[(k_ * 2 + 1) % len(EX)], STB, a0, a1, TR[0] + x_, TR[1] + y_, 0.0, cl_, pre=30 + k_ * 19, kit='mu')
    lice.expr(a_, a0, 'joy')
sh = S(35, 42, STB, 'act_treb', 'sunA')
cam(sh, (TR[0] + 0.55, TR[1] - 4.4, 0.95), (TR[0] + 0.40, TR[1] - 3.6, 1.20), (TR[0] + 0.2, TR[1], 1.40), hh=1.3, fstop=8.0, ease=0.0)
sh = S(36, 28, STB, 'act_treb', 'sunA')
hb36 = hp(b35, C[36][0] + 8)
cam(sh, (hb36[0] + 0.35, hb36[1] - 1.30, hb36[2]), (hb36[0] + 0.28, hb36[1] - 1.12, hb36[2] + 0.01), hb36, hh=0.8, fstop=2.8)

# =================================================================== ACT 6: CAPTAIN, OLD TRAFFORD (shots 37-50)
# 37-38  Two years later, England made me captain. Then came
f3d.collection('act_cap')
a0, a1 = C[37][0], C[38][1]
c37 = cap('cpb', 'b01', STA, a0, a1, P3[0], P3[1], 0.0, 'idle_neutral_01')
c38 = frn(P3, 0.0, 1.40, -0.30, 1.30)
c37.look(target(STA, P3[0] - 2.0, P3[1] - 8.0, 2.2, 'tg_cp'), [(a0, 0.4), (a1, 0.4)])
face(c37, a0, 'stern', 0.5)
fill('cp_fill', STA, (P3[0] + 1.6, P3[1] - 2.4, 1.6), (P3[0], P3[1], 1.5), 200, 2.0)
c37._ev(a0 + 10)
_ab = c37.arm.matrix_world @ c37.bone('L UpperArm').head.lerp(c37.bone('L Forearm').head, 0.5)
AB = (_ab.x - STA.o[0], _ab.y - STA.o[1], _ab.z)
sh = S(37, 26, STA, 'act_cap', 'sunA')
cam(sh, (AB[0] + 0.62, AB[1] - 0.95, AB[2] + 0.10), (AB[0] + 0.48, AB[1] - 0.82, AB[2] + 0.08), AB, hh=0.6, fstop=4.0, ease=0.1)
sh = S(38, 30, STA, 'act_cap', 'sunA')
cam(sh, c38, frn(P3, 0.0, 1.20, -0.18, 1.42), hp(c37, C[38][0] + 10), hh=0.8, fstop=2.8)
# 39  October two thousand and one (the stadium from above, both teams)
sh = S(39, 46, STA, 'sunA')
f0, f1 = C[39]
squad('k39e', STA, f0, f1, [((-14, -30), (1, 0.2)), ((-6, -22), (1, -0.1)), ((2, -38), (1, 0.3)), ((-20, -42), (1, 0.1)), ((8, -26), (-1, 0.2))], 'eng')
squad('k39g', STA, f0, f1, [((4, -32), (-1, 0.1)), ((12, -40), (-1, -0.2)), ((-2, -44), (-1, 0.3)), ((16, -24), (-1, 0.2))], 'gre', k0=4)
cam(sh, (30.0, -64.0, 21.0), (26.0, -59.0, 19.0), (0.0, -22.0, 2.0), hh=1.0, dof=False, ease=0.0)
# 40  Greece, at Old Trafford. We needed (the captain leads them out)
sh = S(40, 40, STA, 'sunA')
f0, f1 = C[40]
b40 = A('k40b', 'b01', STA, f0, f1)
p40 = go(b40, f0 - 8, f1 + 12, (-2.0, -24.0), (0, -1), 'walk_neutral_01')
armband(b40, f0 + 2)
face(b40, f0, 'stern')
for k_, (dx_, dy_) in enumerate(((-1.2, 1.5), (1.25, 1.9), (0.1, 3.4))):
    a_ = A('k40m%d' % k_, 'teddy' if k_ == 1 else EX[k_ * 2], STA, f0, f1, None if k_ == 1 else 'eng')
    go(a_, f0 - 8, f1 + 12, (-2.0 + dx_, -24.0 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
track(sh, p40, (0.5, -4.4, 1.20), (0.4, -3.8, 1.30), 1.40, hh=1.3, fstop=6.5)
# 41  a draw to reach the World Cup (the captain shouts and points)
sh = S(41, 32, STA, 'sunA')
f0, f1 = C[41]
P41 = (-2.0, -30.0)
b41 = cap('k41b', 'b01', STA, f0, f1, P41[0], P41[1], 0.25, 'idle_neutral_02')
point(b41, 'L', f0 - 2, f1 + 2, STA.p(P41[0] + 9.0, P41[1] - 3.0, 1.9), ramp=8, ext=0.52)
b41.look(target(STA, P41[0] + 6.0, P41[1] - 3.0, 1.7, 'tg_k41'), [(f0, 0.5), (f1, 0.5)])
chat(b41, f0 + 2, f1 - 4, 'stern', 'shout', step=6)
fill('k41_fill', STA, (P41[0] - 1.6, P41[1] - 2.4, 1.9), (P41[0], P41[1], 1.6), 200, 2.0)
cam(sh, frn(P41, 0.25, 2.1, -0.65, 1.50), frn(P41, 0.25, 1.8, -0.50, 1.56), hp(b41, f0 + 10, 0.0), hh=1.0, fstop=4.0)
# 42  We were losing two-one (Greece celebrate)
sh = S(42, 42, STA, 'sunA')
f0, f1 = C[42]
for k_, (x_, y_, cl_) in enumerate(((10.0, -30.0, 'cheer_04'), (11.2, -30.9, 'cheer_02'), (12.4, -30.1, 'cheer_01'))):
    a_ = stand('k42g%d' % k_, EX[(k_ * 3 + 1) % len(EX)], STA, f0, f1, x_, y_, 0.0, cl_, pre=30 + k_ * 23, kit='gre')
    lice.expr(a_, f0, 'joy')
e42 = stand('k42e', EX[5], STA, f0, f1, 9.6, -33.2, PI * 0.9, 'idle_neutral_02', kit='eng')
cam(sh, (11.9, -35.8, 1.15), (11.6, -35.1, 1.28), (11.0, -30.5, 1.50), hh=1.5, fstop=6.5, ease=0.0)
# 43  and the clock said ninety-three minutes (worried faces in the stand)
sh = S(43, 32, STA, 'sunA')
f0, f1 = C[43]
fans3('k43f', STA, QA, f0, f1, WORRY, ('sad', 'stern', 'sad'))
cam(sh, (FXC - 0.9, 1.9, 1.80), (FXC - 0.3, 2.5, 1.88), (FXC + 0.2, 6.1, 2.80), hh=1.2, fstop=5.6)
glatko.punch(sh, F(52.16), amount=1.06)
# 44  I had already missed free kick
sh = S(44, 30, STA, 'sunA')
f0, f1 = C[44]
P44 = (14.0, -30.0)
b44 = cap('k44b', 'b01', STA, f0, f1, P44[0], P44[1], 0.0, 'idle_neutral_02')
b44.look(target(STA, P44[0] + 0.6, P44[1] - 3.0, 6.0, 'tg_k44'), [(f0, 0.0), (f0 + 10, 0.45), (f1, 0.45)])
face(b44, f0, 'angry', 0.8); face(b44, f0 + 22, 'sad')
fill('k44_fill', STA, (P44[0] - 1.6, P44[1] - 2.4, 1.9), (P44[0], P44[1], 1.6), 200, 2.0)
cam(sh, frn(P44, 0.0, 1.50, 0.35, 1.62), frn(P44, 0.0, 1.28, 0.18, 1.66), hp(b44, f0 + 12), hh=0.9, fstop=2.8)
# 45  after free kick that afternoon (walking back, from behind)
sh = S(45, 40, STA, 'sunA')
f0, f1 = C[45]
b45 = A('k45b', 'b01', STA, f0, f1)
p45 = go(b45, f0 - 8, f1 + 12, (14.0, -31.0), (0, 1), 'walk_slow_01')
armband(b45, f0 + 2)
track(sh, p45, (0.55, -3.6, 1.25), (0.45, -3.1, 1.32), 1.38, hh=1.2, fstop=6.5)
# 46  Then Teddy got fouled
sh = S(46, 44, STA, 'sunA')
f0, f1 = C[46]
TF = (19.0, -31.0)
t46 = A('k46t', 'teddy', STA, f0, f1)
t46.play('idle_breathe_01', f0 - 30, f1 + 10)
lie(t46, f0, TF[0] + 0.85, TF[1], -PI / 2)
t46.look(target(STA, TF[0] - 1.0, TF[1] - 4.0, 0.6, 'tg_k46'), [(f0, 0.7), (f1, 0.7)])
face(t46, f0, 'angry', 0.6)
g46 = stand('k46g', EX[3], STA, f0, f1, TF[0] + 0.75, TF[1] + 0.95, hdto((TF[0] + 0.75, TF[1] + 0.95), (TF[0] - 0.5, TF[1] - 0.5)), 'gestic_shrug_02', kit='gre')
r46 = stand('k46r', 'ref', STA, f0, f1, TF[0] - 1.05, TF[1] + 0.75, 0.0, 'idle_neutral_01')
point(r46, 'R', f0 - 2, f1 + 2, STA.p(TF[0] - 6.0, TF[1] - 2.5, 1.45), ramp=8, ext=0.52)
face(r46, f0, 'stern')
cam(sh, (TF[0] + 0.2, TF[1] - 7.2, 0.60), (TF[0] + 0.0, TF[1] - 6.4, 0.75), (TF[0] - 0.1, TF[1] + 0.2, 0.95), hh=1.3, fstop=8.0, ease=0.0)
# 47  thirty yards out (the ball, the wall far away)
BALL = (20.0, -36.0)
FKB = (20.95, -33.45)                                       # where he stands before the run-up
WALLY = -45.0


def wall(pre, f0, f1):
    return lineup(pre, STA, f0, f1, [(BALL[0] - 0.95 + k * 0.62, WALLY, PI) for k in range(4)], 'gre',
                  ('idle_neutral_01', 'idle_breathe_01', 'idle_neutral_02', 'idle_waiting_01'), 'stern', k0=2)


sh = S(47, 34, STA, 'sunC')
f0, f1 = C[47]
ball(STA, f0, f1, BALL[0], BALL[1])
wall('k47w', f0, f1)
cam(sh, (BALL[0] + 0.25, BALL[1] + 1.55, 0.16), (BALL[0] + 0.18, BALL[1] + 1.15, 0.20), (BALL[0], BALL[1], 0.16), (BALL[0], BALL[1] - 1.0, 0.30), hh=0.6, fstop=8.0, ease=0.0)
# 48  I had run all day
sh = S(48, 28, STA, 'sunA')
f0, f1 = C[48]
b48 = cap('k48b', 'b01', STA, f0, f1, FKB[0], FKB[1], 0.2, 'idle_breathe_01', speed=1.5)
b48.look(target(STA, BALL[0], BALL[1], 0.1, 'tg_k48'), [(f0, 0.35), (f1, 0.35)])
chat(b48, f0, f1, 'sad', 'talk', step=9)
fill('k48_fill', STA, (FKB[0] - 1.6, FKB[1] - 2.4, 1.9), (FKB[0], FKB[1], 1.6), 200, 2.0)
cam(sh, frn(FKB, 0.2, 1.35, 0.40, 1.60), frn(FKB, 0.2, 1.15, 0.25, 1.62), hp(b48, f0 + 12), hh=0.8, fstop=2.8)
# 49  and I had nothing left (over his shoulder: the ball, the wall, the far stand)
sh = S(49, 50, STA, 'sunC')
f0, f1 = C[49]
b49 = cap('k49b', 'b01', STA, f0, f1, FKB[0], FKB[1], 0.2, 'idle_breathe_01', speed=1.4)
ball(STA, f0, f1, BALL[0], BALL[1])
wall('k49w', f0, f1)
cam(sh, (FKB[0] - 0.20, FKB[1] + 2.45, 1.66), (FKB[0] - 0.32, FKB[1] + 2.05, 1.68), (BALL[0], BALL[1] - 1.0, 0.80), hh=1.0, fstop=9.0)
# 50  This was the last kick of the game (behind Teddy: Beckham alone over the ball, the wall, the far stand)
sh = S(50, 40, STA, 'sunC')
f0, f1 = C[50]
P50 = (20.45, -30.4)
t50 = stand('k50t', 'teddy', STA, f0, f1, P50[0], P50[1], 0.05, 'idle_waiting_01')
b50 = cap('k50b', 'b01', STA, f0, f1, FKB[0], FKB[1], 0.32, 'idle_breathe_01', speed=1.3)
ball(STA, f0, f1, BALL[0], BALL[1])
wall('k50w', f0, f1)
cam(sh, (P50[0] + 0.62, P50[1] + 2.5, 1.66), (P50[0] + 0.50, P50[1] + 2.0, 1.68), (20.55, -35.0, 0.95), hh=1.0, fstop=9.0)

# =================================================================== ACT 7: THE FREE KICK (shots 51-55)
# 51  I put the ball down
sh = S(51, 34, STA, 'sunA')
f0, f1 = C[51]
b51 = A('k51b', 'b01', STA, f0, f1)
b51.at(f0, BALL[0], BALL[1] + 0.62, 0.0)
b51.play('crouch_idle', f0 - 30, f1 + 10)
armband(b51, f0 + 2)
b51.look(target(STA, BALL[0], BALL[1], 0.1, 'tg_k51'), [(f0, 0.4), (f1, 0.4)])
face(b51, f0, 'stern')
bl51 = sets.ball(STA, (0, 0, 0.11)); show_between(bl51, f0, f1)
key(bl51, 'location', f0, STA.p(BALL[0], BALL[1] + 0.06, 0.20)); key(bl51, 'location', f0 + 12, STA.p(BALL[0], BALL[1], 0.11)); key(bl51, 'location', f1, STA.p(BALL[0], BALL[1], 0.11))
cam(sh, (BALL[0] + 0.95, BALL[1] - 1.55, 0.30), (BALL[0] + 0.75, BALL[1] - 1.25, 0.36), (BALL[0], BALL[1] + 0.25, 0.45), hh=0.8, fstop=5.6, ease=0.0)
# 52-54  took three steps back and breathed out. Then the whole stadium...
f3d.collection('act_fk')
a0, a1 = C[52][0], C[54][1]
bf = cap('fkb', 'b01', STA, a0, a1, FKB[0], FKB[1], 0.32, 'idle_breathe_01', speed=1.2)
tgB = target(STA, BALL[0], BALL[1], 0.15, 'tg_fkball')
with interp('BEZIER'):
    key(tgB, 'location', C[54][0] + 2, STA.p(BALL[0], BALL[1], 0.15))
    key(tgB, 'location', C[54][0] + 16, STA.p(BALL[0] - 0.5, BALL[1] - 14.0, 7.0))
    key(tgB, 'location', a1, STA.p(BALL[0] - 0.8, BALL[1] - 28.0, 5.0))
bf.look(tgB, [(a0, 0.45), (a1, 0.45)])
face(bf, a0, 'stern'); lice.expr(bf, C[53][0] + 6, 'stern'); lice.expr(bf, C[53][0] + 12, 'talk', 0.7); lice.expr(bf, C[53][0] + 24, 'stern')
lice.expr(bf, C[54][0] + 12, 'stern'); lice.expr(bf, C[54][0] + 20, 'surprised', 0.8); lice.expr(bf, C[54][1] - 5, 'joy')
ball(STA, a0, C[54][0] + 1, BALL[0], BALL[1])
fill('fk_fill', STA, (FKB[0] - 1.8, FKB[1] - 2.6, 1.9), (FKB[0], FKB[1], 1.6), 200, 2.0)
sh = S(52, 42, STA, 'act_fk', 'sunA')
cam(sh, (BALL[0] - 0.35, BALL[1] - 1.5, 0.45), (BALL[0] - 0.55, BALL[1] - 2.3, 0.55), (FKB[0] - 0.3, FKB[1], 1.00), hh=1.0, fstop=9.0, ease=0.0)
sh = S(53, 24, STA, 'act_fk', 'sunA')
hb53 = hp(bf, C[53][0] + 12)
cam(sh, (hb53[0] - 0.12, hb53[1] - 1.20, hb53[2] - 0.02), (hb53[0] - 0.08, hb53[1] - 1.05, hb53[2] - 0.01), hb53, hh=0.5, fstop=2.8, ease=0.3)
sh = S(54, 30, STA, 'act_fk', 'sunA')
hb54 = hp(bf, C[54][0] + 16)
cam(sh, (hb54[0] + 0.55, hb54[1] - 1.30, hb54[2] - 0.12), (hb54[0] + 0.42, hb54[1] - 1.10, hb54[2] - 0.10), hb54, hh=0.9, fstop=2.8)
# 55, 60  ...exploded.  The same country that (the stand goes up)
f3d.collection('act_joy')
a0, a1 = C[55][0], C[60][1]
fans3('joy', STB, QB, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
sh = S(55, 38, STB, 'act_joy', 'sunA')
cam(sh, (FXC + 1.0, 1.4, 1.70), (FXC + 0.5, 2.4, 1.90), (FXC, 6.1, 2.80), hh=2.6, fstop=5.6, ease=0.0)
glatko.punch(sh, F(65.92) + 3, amount=1.09)
sh = S(60, 32, STB, 'act_joy', 'sunA')
cam(sh, (FXC - 1.0, 2.2, 1.85), (FXC - 0.5, 2.6, 1.92), (FXC + 0.3, 6.1, 2.82), hh=1.6, fstop=5.6, ease=0.0)

# =================================================================== ACT 8: OLD TRAFFORD (shots 56-61)
# 56-57  I ran to the corner with my arms out wide
f3d.collection('act_run')
a0, a1 = C[56][0], C[57][1]
br = A('rnb', 'b01', STB, a0, a1)
pR = go(br, a0 - 8, a1 + 12, (12.0, -2.4), (1, 0.03), 'run_neutral_01')
armband(br, a0 + 2)
wide(br, a0 - 6, a1 + 2, up=0.20, ramp=5)
face(br, a0, 'joy'); chat(br, a0 + 2, a1, 'joy', 'shout', step=8)
sh = S(56, 40, STB, 'act_run', 'sunA')
track(sh, pR, (3.3, -3.4, 1.20), (2.9, -2.9, 1.30), 1.45, hh=1.7, fstop=6.5)
sh = S(57, 42, STB, 'act_run', 'sunA')
track(sh, pR, (-2.6, -3.3, 1.30), (-2.3, -2.9, 1.40), 1.42, hh=1.7, fstop=6.5)
# 58  The whole of Old Trafford was (team-mates sprinting in)
sh = S(58, 40, STB, 'sunA')
f0, f1 = C[58]
rs = squad('k58m', STB, f0, f1, [((-6.0, -3.0), (1, 0.05)), ((-7.4, -1.6), (1, 0.03)), ((-8.6, -3.8), (1, 0.08))], 'eng', clip='run_fast_01')
for e_ in rs:
    lice.expr(e_, f0, 'joy')
_sp = rb.CLIPS['m_run_fast_01']['speed']
cam(sh, (2.6, -5.4, 1.05), (2.6 + _sp * 0.55, -5.0, 1.15), (-4.5, -2.6, 1.40), (-4.5 + _sp * (f1 - f0) / FPS, -2.4, 1.40), hh=1.6, fstop=6.5, ease=0.0)
# 59, 61  screaming my name ... hated me (his team-mates round him, the fans behind)
f3d.collection('act_mob')
a0, a1 = C[59][0], C[61][1]
MB = (FXC, 0.75)
bm_ = cap('mbb', 'b01', STB, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01', speed=1.3)
tg_l = target(STB, MB[0] - 4.0, MB[1] - 2.0, 2.6, 'tg_mbl')
tg_r = target(STB, MB[0] + 4.0, MB[1] - 2.0, 2.8, 'tg_mbr')
bm_.look(tg_l, [(a0, 0.0), (C[61][0] - 2, 0.0), (C[61][0] + 8, 0.45), (C[61][0] + 16, 0.0)])
bm_.look(tg_r, [(a0, 0.0), (C[61][0] + 10, 0.0), (C[61][0] + 20, 0.45), (a1, 0.45)])
face(bm_, a0, 'joy'); face(bm_, C[61][0], 'smile'); face(bm_, C[61][0] + 20, 'smile', 0.7)
for k_, (dx_, dy_, cl_) in enumerate(((-0.95, 0.35, 'cheer_02'), (0.98, 0.30, 'claphands_01'), (-1.7, 0.95, 'cheer_04'), (1.75, 0.90, 'cheer_01'), (0.05, 1.05, 'cheer_02'))):
    p_ = (MB[0] + dx_, MB[1] + dy_)
    m_ = stand('mbm%d' % k_, 'teddy' if k_ == 1 else EX[(k_ * 2 + 1) % len(EX)], STB, a0, a1, p_[0], p_[1], hdto(p_, (MB[0], MB[1] - 1.5)), cl_, pre=25 + k_ * 17,
               kit=None if k_ == 1 else 'eng')
    lice.expr(m_, a0, 'joy')
fill('mb_fill', STB, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
sh = S(59, 42, STB, 'act_mob', 'act_joy', 'sunA')
cam(sh, (MB[0] + 0.5, MB[1] - 4.3, 1.20), (MB[0] + 0.3, MB[1] - 3.7, 1.32), (MB[0], MB[1] + 0.3, 1.55), hh=1.5, fstop=9.0, ease=0.0)
sh = S(61, 28, STB, 'act_mob', 'act_joy', 'sunA')
hb61 = hp(bm_, C[61][0] + 12)
cam(sh, (hb61[0] - 0.30, hb61[1] - 1.30, hb61[2] - 0.04), (hb61[0] - 0.22, hb61[1] - 1.12, hb61[2] - 0.03), hb61, hh=0.7, fstop=4.0)

# =================================================================== ACT 9: SAPPORO (shots 62-67)
P62 = (-10.0, -34.0)
# 62  Eight months later, I faced
sh = S(62, 28, STA, 'sunA')
f0, f1 = C[62]
b62 = cap('k62b', 'b02', STA, f0, f1, P62[0], P62[1], 0.0, 'idle_neutral_01')
face(b62, f0, 'stern')
fill('k62_fill', STA, (P62[0] - 1.6, P62[1] - 2.4, 1.9), (P62[0], P62[1], 1.6), 200, 2.0)
cam(sh, frn(P62, 0.0, 1.55, -0.35, 1.64), frn(P62, 0.0, 1.30, -0.18, 1.66), hp(b62, f0 + 10), hh=0.8, fstop=2.8)
# 63  Argentina again at the World Cup (over his shoulder: the stripes, Simeone in the middle)
sh = S(63, 40, STA, 'sunC')
f0, f1 = C[63]
b63 = cap('k63b', 'b02', STA, f0, f1, P62[0], P62[1], 0.0, 'idle_breathe_01')
s63 = stand('k63s', 'sim02', STA, f0, f1, P62[0] - 0.1, P62[1] - 6.0, PI, 'idle_neutral_02')
face(s63, f0, 'stern')
lineup('k63a', STA, f0, f1, [(P62[0] - 1.5, P62[1] - 6.4, PI), (P62[0] + 1.3, P62[1] - 6.3, PI)], 'arg02', ex='stern', k0=3)
cam(sh, (P62[0] + 0.70, P62[1] + 2.3, 1.62), (P62[0] + 0.55, P62[1] + 1.8, 1.64), (P62[0] - 0.1, P62[1] - 6.0, 1.50), hh=1.0, fstop=9.0)
# 64  Penalty
sh = S(64, 34, STA, 'sunA')
f0, f1 = C[64]
PB = (P62[0], P62[1] - 4.0)
ball(STA, f0, f1, PB[0], PB[1])
cyl('penspot', 0.11, 0.004, STA.p(PB[0], PB[1], 0.003), LINE(), None, seg=24)
b64 = cap('k64b', 'b02', STA, f0, f1, PB[0] + 0.35, PB[1] + 2.6, 0.12, 'idle_breathe_01')
cam(sh, (PB[0] + 0.30, PB[1] - 1.9, 0.16), (PB[0] + 0.22, PB[1] - 1.5, 0.20), (PB[0], PB[1], 0.16), (PB[0] + 0.1, PB[1] + 0.8, 0.50), hh=0.5, fstop=5.6, ease=0.0)
glatko.punch(sh, F(76.30) + 3, amount=1.08)
# 65  I scored, and we won one-nil
sh = S(65, 38, STB, 'sunA')
f0, f1 = C[65]
b65 = A('k65b', 'b02', STB, f0, f1)
p65 = go(b65, f0 - 8, f1 + 12, (-12.0, -26.0), (0.15, -1), 'run_neutral_01')
armband(b65, f0 + 2, (0.94, 0.94, 0.94))
wide(b65, f0 - 6, f1 + 2, up=-0.10, ramp=5, out=0.50)
face(b65, f0, 'joy'); chat(b65, f0 + 2, f1, 'joy', 'shout', step=7)
for k_, (dx_, dy_) in enumerate(((-1.6, 3.2), (1.5, 4.0))):
    a_ = A('k65m%d' % k_, EX[k_ * 4 + 1], STB, f0, f1, 'engr')
    go(a_, f0 - 8, f1 + 12, (-12.0 + dx_, -26.0 + dy_), (0.15, -1), 'run_fast_01', offset=5 + k_ * 9)
    lice.expr(a_, f0, 'joy')
track(sh, p65, (0.5, -4.2, 1.20), (0.4, -3.5, 1.30), 1.48, hh=1.7, fstop=5.6)
# 66  They called me a stupid boy (1998 again: the boy under the card)
sh = S(66, 28, STA, 'sunC')
f0, f1 = C[66]
_, b66, cp66 = card_scene('k66', f0, f1)
b66.look(target(STA, RP[0], RP[1], 2.3, 'tg_k66'), [(f0, 0.5), (f1 - 12, 0.5), (f1, 0.15)])
face(b66, f0, 'surprised_shut', 0.6); face(b66, f0 + 14, 'sad')
fill('k66_fill', STA, (BP[0] + 1.4, BP[1] + 1.8, 1.9), (BP[0], BP[1], 1.65), 200, 1.5)
hb66 = hp(b66, f0 + 12)
cam(sh, (hb66[0] + 0.42, hb66[1] + 0.98, hb66[2]), (hb66[0] + 0.34, hb66[1] + 0.84, hb66[2] + 0.01), hb66, hh=0.6, fstop=2.8, ease=0.3)
# 67  I came back as their captain
sh = S(67, 36, STB, 'sunA')
f0, f1 = C[67]
P67 = (-10.0, -30.0)
b67 = cap('k67b', 'b02', STB, f0, f1, P67[0], P67[1], -0.25, 'idle_breathe_01')
c67 = frn(P67, -0.25, 2.3, 0.55, 0.95)
b67.look(target(STB, P67[0] + 3.0, P67[1] - 9.0, 3.0, 'tg_k67'), [(f0, 0.4), (f1, 0.4)])
face(b67, f0, 'stern', 0.4); face(b67, f0 + 20, 'smile', 0.6)
fill('k67_fill', STB, (P67[0] - 1.8, P67[1] - 2.6, 1.6), (P67[0], P67[1], 1.6), 200, 2.0)
cam(sh, c67, frn(P67, -0.25, 1.9, 0.35, 1.40), (P67[0], P67[1], 1.30), hp(b67, f1 - 6, 0.0), hh=0.8, fstop=4.0, ease=0.2)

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

_tail = _tail.replace("'progress_v_%s.txt'", "'progress_b_%s.txt'").replace("'VARDY_BUILT frames'", "'BECKHAM_BUILT frames'")
if not os.environ.get('B_NODORADA'):
    assert _tail.count("rb.hide_sources()\nf3d.finalize()\n") == 1
    _tail = _tail.replace("rb.hide_sources()\nf3d.finalize()\n", "rb.hide_sources()\nf3d.finalize()\nsvijet.dorada()\n")
exec(compile(_tail, 'vardy_sc_tail', 'exec'))
