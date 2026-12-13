# Alisson video - scene i kadrovi (izvrsava se iz alisson.py, u istom prostoru imena)
# Pravila: bez natpisa preko slike, niko ne prolazi kroz nista, likovi ostri, kamera se stalno krece, gol i udarac se ne prikazuju.
_vs = open(os.path.join(BASE, 'videi', 'vardy', 'vardy_sc.py'), encoding='utf-8').read()
exec(compile(_vs[:_vs.index('CUTS = [')], 'vardy_sc_head', 'exec'))                      # sun, fill, plight

CUTS = [0.00, 1.36, 2.56, 3.64, 4.72, 6.34, 7.54, 8.78, 10.20, 11.16, 12.34, 13.20, 14.58, 15.54, 16.66, 17.50, 18.54, 19.68, 20.58,
        21.72, 23.16, 24.36, 25.54, 27.04, 28.32, 29.30, 30.68, 31.84, 33.42, 34.14, 35.20, 35.76, 37.12, 38.40, 39.68, 40.70,
        41.60, 42.20, 43.58, 44.70, 45.70, 46.28, 47.42, 48.54, 49.20, 50.00, 50.60, 51.34, 52.10, 53.36, 54.44, 55.80, 57.02,
        57.92, 58.96, 60.28, 61.04, 61.92, 62.60]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
NIGHT = set((20, 21, 22))
EVENING = set((6, 7, 8, 15))
exec(compile(_vs[_vs.index('def use(name):'):_vs.index('# =================================================================== SETS')], 'vardy_sc_fn', 'exec'))
EX = EXL
CHEERS = ('cheer_02', 'claphands_01', 'cheer_04', 'cheer_01', 'claphands_01')

# =================================================================== SETS
# ---------------------------------------------------------------- the stadium: empty navy seats (The Hawthorns, behind closed doors)
f3d.collection('set_gr')
GR = Set('gr', (0, 0))
sets.pitch(GR)
for sy in (-1, 1):
    sets.goal(GR, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
GREYW = (0.86, 0.86, 0.84)
STEW = ((0.92, 0.78, 0.05), (0.10, 0.10, 0.12), (0.20, 0.20, 0.25))
m_seat = mat('seatnavy', (0.035, 0.06, 0.22), rough=0.45)
STANDS = {}
for nm_, loc_, rot_, len_, seed_ in (('standW', (-43.2, 0, 0), PI / 2, 100, 3), ('standE', (43.2, 0, 0), -PI / 2, 100, 7),
                                    ('standN', (0, 60.0, 0), 0.0, 70, 11), ('standS', (0, -60.0, 0), PI, 70, 13)):
    e_ = sets.stand(GR, nm_, loc_, rot_, len_, tiers=14, crowd=STEW, density=0.008, seed=seed_, wall=GREYW)
    STANDS[nm_] = e_
    for o_ in list(e_.children):
        if '_crowd' in o_.name or '_heads' in o_.name:
            bpy.data.objects.remove(o_)
    n_ = int(len_ / 0.58)
    it_ = []
    for i in range(14):
        zt = 0.8 + 0.42 * i + 0.21
        for k in range(n_):
            x_ = -len_ / 2 + 0.3 + k * 0.58
            it_.append((x_, 0.85 * (i + 0.5) + 0.02, zt + 0.07, 0.46, 0.40, 0.10))
            it_.append((x_, 0.85 * (i + 0.5) + 0.25, zt + 0.30, 0.46, 0.07, 0.46))
    many(nm_ + '_seats', it_, m_seat, e_)
for sx in (-1, 1):
    sets.hoardings(GR, sx * 37.0, -48, 48, cols=((0.03, 0.05, 0.16), (0.90, 0.90, 0.92), (0.03, 0.05, 0.16), (0.55, 0.57, 0.62)))
sun('sunA', 65, 26, 4.0, col='sunA')            # from the east (+X)
sun('sunB', -65, 26, 4.0, col='sunB')           # from the west (-X)
sun('sunS', 8, 28, 4.0, col='sunS')             # from the south (-Y)
sun('sunN', 172, 28, 4.0, col='sunN')           # from the north (+Y)
# the scoreboard behind the north-east corner
SBX, SBY = 24.0, 57.0
r = GR.root
m_sbk = mat('sbblack', (0.02, 0.02, 0.025), rough=0.5)
box('sbboard', (4.8, 0.30, 6.4), (SBX, SBY, 6.4), m_sbk, r, bevel=0.03)
for sx in (-1.9, 1.9):
    box('sbpole', (0.22, 0.22, 3.3), (SBX + sx, SBY + 0.05, 1.65), mat('sbpole', (0.25, 0.26, 0.28), rough=0.5), r, bevel=0)
m_sbw = mat('sbwhite', (1, 1, 1), emit=1.4)
m_sba = mat('sbamber', (1.0, 0.70, 0.08), emit=2.4)
text('sbhome', 'WEST BROM', 0.62, GR.p(SBX, SBY - 0.16, 8.75), m_sbw, None, rot=R90, font=FONT)
text('sbaway', 'LIVERPOOL', 0.62, GR.p(SBX, SBY - 0.16, 5.95), m_sbw, None, rot=R90, font=FONT)
SB11 = text('sbs11', '1 - 1', 1.45, GR.p(SBX, SBY - 0.16, 7.35), m_sba, None, rot=R90, font=FONT)
SB12 = text('sbs12', '1 - 2', 1.45, GR.p(SBX, SBY - 0.16, 7.35), m_sba, None, rot=R90, font=FONT)
SBT1 = text('sbt94', '94:00', 0.95, GR.p(SBX, SBY - 0.16, 4.45), m_sbw, None, rot=R90, font=FONT)
SBT2 = text('sbt95', '95:00', 0.95, GR.p(SBX, SBY - 0.16, 4.45), m_sbw, None, rot=R90, font=FONT)
FLIP = F(49.20) + 7
show_between(SB11, 1, FLIP - 1); show_between(SBT1, 1, FLIP - 1)
show_between(SB12, FLIP, END + 3); show_between(SBT2, FLIP, END + 3)
# the corner flag (north-west)
CORN = (-34.0, 52.5)
cyl('cflagpole', 0.02, 1.5, (CORN[0], CORN[1], 0.75), mat('flagpole', (0.95, 0.95, 0.95), rough=0.5), r, seg=10)
box('cflag', (0.34, 0.012, 0.26), (CORN[0] + 0.19, CORN[1], 1.36), mat('flagyel', (0.95, 0.80, 0.05), rough=0.7), r, bevel=0)
f3d.ring('cquad', 1.0, 0.12, (CORN[0], CORN[1], 0.024), mat('line', (0.96, 0.96, 0.96), rough=0.8), r, seg=48)
CB = (-33.35, 51.85)                                        # the ball in the quadrant
# the fans come back (last two games): a red crowd on the west stand, its own collection
f3d.collection('crowdW')
_rnd = random.Random(21)
_cb = {0: [], 1: [], 2: []}
_ch = []
for i in range(14):
    for k in range(int(100 / 0.58)):
        if _rnd.random() > 0.94:
            continue
        x_ = -50 + 0.3 + k * 0.58 + _rnd.uniform(-0.05, 0.05)
        z_ = 0.8 + 0.42 * i + 0.21
        hg = _rnd.uniform(0.62, 0.78)
        _cb[_rnd.choice((0, 0, 0, 1, 2))].append((x_, 0.85 * (i + 0.55), z_ + hg / 2 + 0.1, 0.42, 0.28, hg))
        _ch.append((x_, 0.85 * (i + 0.55) - 0.02, z_ + hg + 0.22, 0.19, 0.19, 0.21))
for i, c_ in enumerate(((0.70, 0.03, 0.05), (0.90, 0.90, 0.90), (0.50, 0.02, 0.04))):
    many('cw_body%d' % i, _cb[i], mat('cwred%d' % i, c_, rough=0.9), STANDS['standW'])
for i, c_ in enumerate(((0.87, 0.62, 0.48), (0.70, 0.47, 0.33), (0.36, 0.21, 0.13))):
    many('cw_head%d' % i, _ch[i::3], mat('crowdskin%d' % i, c_, rough=0.8), STANDS['standW'])

# ---------------------------------------------------------------- the street (lockdown): taken from the Aston video
_as = open(os.path.join(BASE, 'videi', 'aston', 'aston_sc.py'), encoding='utf-8').read()
exec(compile(_as[_as.index('# ---------------------------------------------------------------- Kensington High Street at dusk'):
                 _as.index("# ---------------------------------------------------------------- the Astons' living room")], 'aston_street', 'exec'))

# ---------------------------------------------------------------- dressing room
f3d.collection('set_dr')
DR = Set('dr', (600, 0))
sets.dressing_room(DR, FONT, n=7, empty_idx=3, shirt=(LIVR, LIVR))
r = DR.root
m_dw = mat('drwall', (0.93, 0.93, 0.90), rough=0.9)
box('drwl', (0.15, 7.4, 3.2), (-6.0, -0.9, 1.6), m_dw, r, bevel=0)
box('drwr', (0.15, 7.4, 3.2), (6.0, -0.9, 1.6), m_dw, r, bevel=0)
box('drwf', (12, 0.15, 3.2), (0, -4.5, 1.6), m_dw, r, bevel=0)
box('drceil', (12, 7.4, 0.1), (0, -0.9, 3.25), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('drstripe2', (12, 0.03, 0.35), (0, -4.41, 2.75), mat('livred', LIVR, rough=0.85), r, bevel=0)
box('drdoor', (1.0, 0.06, 2.1), (-3.6, -4.40, 1.05), mat('drdoor', (0.25, 0.28, 0.33), rough=0.5), r, bevel=0.01)
for k, x_ in enumerate((-3.5, 0.0, 3.5)):
    f3d.area('drl%d' % k, DR.p(x_, -1.2, 3.1), 85, 2.5, target=DR.p(x_, -0.6, 0), color=(1.0, 0.96, 0.90))
    box('drlamp%d' % k, (1.6, 0.4, 0.04), DR.p(x_, -1.2, 3.18), mat('lampw', (1, 1, 0.96), emit=2.5), None, bevel=0)

# ---------------------------------------------------------------- his home in Liverpool
f3d.collection('set_home')
HOME = Set('home', (800, 0))
r = HOME.root
m_hw = mat('homewall', (0.80, 0.78, 0.73), rough=0.9)
box('hfloor', (7.4, 6.4, 0.06), (0, 0.4, -0.03), pbr('wood_floor', tile=2.0, fallback=(0.42, 0.30, 0.20)), r, bevel=0)
box('hback', (7.4, 0.15, 3.0), (0, 3.5, 1.5), m_hw, r, bevel=0)
box('hfront', (7.4, 0.15, 3.0), (0, -2.7, 1.5), m_hw, r, bevel=0)
box('hleft', (0.15, 6.4, 3.0), (-3.6, 0.4, 1.5), m_hw, r, bevel=0)
box('hright', (0.15, 6.4, 3.0), (3.6, 0.4, 1.5), m_hw, r, bevel=0)
box('hceil', (7.4, 6.4, 0.1), (0, 0.4, 3.05), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('hskirt', (7.4, 0.04, 0.12), (0, 3.41, 0.06), mat('skirtw', (0.92, 0.91, 0.88), rough=0.5), r, bevel=0)
m_sofa = mat('sofagrey', (0.30, 0.32, 0.36), rough=0.9)
SOFA = (0.0, 0.85)                                          # where he sits (faces -Y, the TV)
box('sofaseat', (2.3, 0.85, 0.50), (0, 1.0, 0.25), m_sofa, r, bevel=0.05)
box('sofaback', (2.3, 0.25, 1.0), (0, 1.52, 0.50), m_sofa, r, bevel=0.06)
for sx in (-1, 1):
    box('sofaarm', (0.22, 0.95, 0.68), (sx * 1.26, 1.07, 0.34), m_sofa, r, bevel=0.06)
m_oak = mat('oak', (0.45, 0.32, 0.20), rough=0.5)
box('tvunit', (1.9, 0.42, 0.45), (0, -2.35, 0.225), m_oak, r, bevel=0.01)
box('tvbody', (1.42, 0.05, 0.82), (0, -2.38, 1.02), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), r, bevel=0.01)
box('tvfoot', (0.5, 0.2, 0.06), (0, -2.38, 0.50), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), r, bevel=0)
STAB = (1.75, 1.0)                                          # side table next to the sofa
box('stab', (0.5, 0.5, 0.04), (STAB[0], STAB[1], 0.56), m_oak, r, bevel=0.01)
many('stablegs', [(STAB[0] + sx * 0.2, STAB[1] + sy * 0.2, 0.27, 0.04, 0.04, 0.54) for sx in (-1, 1) for sy in (-1, 1)], m_oak, r)
WIN = (-1.9, 3.42)                                          # the window on the back wall
box('hwinf', (1.7, 0.06, 1.5), (WIN[0], WIN[1], 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('hwin', (1.5, 0.07, 1.3), (WIN[0], WIN[1] - 0.005, 1.65), mat('windusk', (0.30, 0.42, 0.70), emit=0.5), r, bevel=0)
box('hwinbar', (0.05, 0.08, 1.3), (WIN[0], WIN[1] - 0.01, 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('hpicf', (0.9, 0.03, 0.65), (1.6, 3.41, 1.75), m_oak, r, bevel=0.01)
box('hpic', (0.8, 0.035, 0.55), (1.6, 3.405, 1.75), mat('hpic', (0.20, 0.42, 0.30), rough=0.7), r, bevel=0)
cyl('flamp', 0.025, 1.5, (-3.25, 1.5, 0.75), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=10)
cyl('flampsh', 0.22, 0.30, (-3.25, 1.5, 1.62), mat('shadeglow', (1.0, 0.82, 0.55), emit=1.6), r, r2=0.15, seg=20)
box('rug', (2.6, 1.8, 0.012), (0, -0.6, 0.006), mat('rug', (0.55, 0.50, 0.42), rough=0.95), r, bevel=0)
f3d.collection('home_eve')                                  # an ordinary evening: warm lamps, the TV on
f3d.area('hev1', HOME.p(0.5, -1.0, 2.9), 120, 2.5, target=HOME.p(0.0, 0.9, 1.0), color=(1.0, 0.86, 0.66))
f3d.area('hev2', HOME.p(-2.6, 2.6, 1.7), 20, 0.6, target=HOME.p(0.0, 1.0, 1.3), color=(1.0, 0.78, 0.50))
f3d.area('hev3', HOME.p(2.6, -1.4, 2.0), 70, 2.0, target=HOME.p(0.0, 0.9, 1.3), color=(1.0, 0.90, 0.78))
f3d.collection('home_day')                                  # match day at the fan's house
f3d.area('hd1', HOME.p(0.5, -1.0, 2.9), 220, 2.5, target=HOME.p(0.0, 0.5, 1.0), color=(1.0, 0.94, 0.86))
f3d.area('hd2', HOME.p(-2.4, 2.4, 2.2), 120, 1.5, target=HOME.p(0.0, 0.4, 1.3), color=(0.90, 0.95, 1.0))
f3d.area('hd3', HOME.p(2.6, -1.6, 2.0), 110, 2.0, target=HOME.p(0.0, 0.4, 1.4), color=(1.0, 0.92, 0.82))
f3d.collection('home_night')                                # only the laptop
f3d.area('hn1', HOME.p(-2.6, 2.6, 2.2), 45, 1.5, target=HOME.p(0.0, 0.9, 1.2), color=(0.55, 0.66, 1.0))
LAP = (0.0, -0.05)
box('ctab', (1.1, 0.6, 0.05), HOME.p(LAP[0], LAP[1], 0.42), m_oak, None, bevel=0.01)
many('ctablegs', [(HOME.o[0] + LAP[0] + sx * 0.48, HOME.o[1] + LAP[1] + sy * 0.24, 0.20, 0.05, 0.05, 0.40) for sx in (-1, 1) for sy in (-1, 1)], m_oak, None)
m_alu = mat('alu', (0.60, 0.61, 0.63), metal=0.7, rough=0.35)
box('lapbase', (0.34, 0.24, 0.016), HOME.p(LAP[0], LAP[1] + 0.02, 0.455), m_alu, None, bevel=0.004)
box('laplid', (0.34, 0.014, 0.23), HOME.p(LAP[0], LAP[1] - 0.135, 0.565), m_alu, None, bevel=0.004, rot=(0.28, 0, 0))
box('lapscr', (0.31, 0.004, 0.20), HOME.p(LAP[0], LAP[1] - 0.126, 0.567), mat('lapglow', (0.78, 0.86, 1.0), emit=3.2), None, bevel=0, rot=(0.28, 0, 0))
f3d.area('laplight', HOME.p(LAP[0], LAP[1] - 0.08, 0.60), 34, 0.30, target=HOME.p(SOFA[0], SOFA[1], 1.25), color=(0.72, 0.82, 1.0))
f3d.collection('home_tv')                                   # the match on the telly
box('tvscr', (1.34, 0.01, 0.75), HOME.p(0, -2.35, 1.02), mat('tvgrass', (0.10, 0.55, 0.16), emit=1.6), None, bevel=0)
many('tvdots', [(HOME.o[0] - 0.5 + (k * 37 % 100) / 100.0, HOME.o[1] - 2.342, 0.78 + (k * 53 % 48) / 100.0, 0.03, 0.006, 0.06) for k in range(9)],
     mat('tvred', (0.9, 0.05, 0.05), emit=2.0), None)
f3d.area('tvlight', HOME.p(0, -2.2, 1.05), 26, 0.9, target=HOME.p(0, 0.8, 1.2), color=(0.70, 1.0, 0.75))
f3d.collection('home_phone')                                # the phone on the side table
PH = empty('phone_e', HOME.p(STAB[0] - 0.05, STAB[1] - 0.05, 0.585))
box('phonebody', (0.075, 0.155, 0.009), (0, 0, 0), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), PH, bevel=0.003)
PHS = box('phonescr', (0.066, 0.142, 0.002), (0, 0, 0.0055), mat('phoneglow', (0.80, 0.90, 1.0), emit=4.0), PH, bevel=0)
box('phonegreen', (0.022, 0.022, 0.0025), (0.016, -0.045, 0.006), mat('phonegreen', (0.1, 0.9, 0.2), emit=5.0), PH, bevel=0)
box('phonered', (0.022, 0.022, 0.0025), (-0.016, -0.045, 0.006), mat('phonered', (1.0, 0.1, 0.08), emit=5.0), PH, bevel=0)
f3d.area('phonelight', HOME.p(STAB[0] - 0.05, STAB[1] - 0.05, 0.75), 3, 0.12, target=HOME.p(STAB[0] - 0.05, STAB[1] - 0.05, 0.5), color=(0.75, 0.88, 1.0))

# ---------------------------------------------------------------- non-league ground in Brazil (his father in goal)
f3d.collection('set_nl')
NL = Set('nl', (1000, 0))
sets.small_ground(NL, kit=(0.05, 0.36, 0.16))
sets.trees(NL, [(-30 + i * 6.5, 12.5 + (i % 2) * 1.5) for i in range(11)], seed=4)
JG = (20.0, -2.0)
sets.goal(NL, (JG[0], JG[1], 0), 0.0)
JP = (20.0, -3.1)

# ---------------------------------------------------------------- the lake in Brazil
f3d.collection('set_lake')
LAKE = Set('lake', (1400, 0))
r = LAKE.root
box('lgrass', (160, 60, 0.06), (0, -22, 0.0), mat('lakegrass', (0.20, 0.44, 0.16), rough=0.95), r, bevel=0)
box('lwater', (220, 120, 0.04), (0, 68, 0.07), mat('lakewater', (0.06, 0.26, 0.46), rough=0.30, metal=0.0), r, bevel=0)
box('lfar', (240, 6, 3.0), (0, 130, 1.2), mat('lakefar', (0.07, 0.20, 0.10), rough=0.95), r, bevel=0)
many('lhills', [(-70 + k * 34, 136 + (k % 2) * 5, 3.5, 44, 10, 9 + (k * 3) % 5) for k in range(6)], mat('lakehill', (0.06, 0.17, 0.10), rough=0.95), r)
m_pier = mat('pierwood', (0.42, 0.30, 0.19), rough=0.75)
box('pier', (1.7, 10.0, 0.10), (0, 12.0, 0.42), m_pier, r, bevel=0.01)
many('pierposts', [(sx * 0.80, 8.2 + k * 2.2, 0.10, 0.12, 0.12, 0.9) for sx in (-1, 1) for k in range(5)], m_pier, r)
many('pierplank', [(0, 7.15 + k * 0.5, 0.474, 1.7, 0.02, 0.006) for k in range(20)], mat('pierdark', (0.25, 0.17, 0.10), rough=0.8), r)
CHR = (0.15, 15.6)                                          # an empty chair at the end of the pier, facing the water
m_chr = mat('chairwhite', (0.88, 0.86, 0.80), rough=0.6)
box('chseat', (0.46, 0.44, 0.04), (CHR[0], CHR[1], 0.92), m_chr, r, bevel=0.01)
many('chback', [(CHR[0], CHR[1] - 0.22, 1.10 + k * 0.13, 0.46, 0.03, 0.07) for k in range(3)] + [(CHR[0] + sx * 0.21, CHR[1] - 0.22, 1.16, 0.035, 0.035, 0.46) for sx in (-1, 1)], m_chr, r)
many('chlegs', [(CHR[0] + sx * 0.20, CHR[1] + sy * 0.19, 0.69, 0.035, 0.035, 0.44) for sx in (-1, 1) for sy in (-1, 1)], m_chr, r)
m_hs = mat('lakehouse', (0.86, 0.80, 0.68), rough=0.9)
box('lhouse', (9, 6, 3.2), (-9.5, -5, 1.6), m_hs, r, bevel=0)
box('lhroof', (10, 7.4, 0.35), (-9.5, -5, 3.4), mat('lakeroof', (0.50, 0.22, 0.14), rough=0.8), r, bevel=0)
many('lhwin', [(-12.0 + k * 2.5, -1.97, 1.7, 1.1, 0.08, 1.1) for k in range(3)], mat('winlit', (1.0, 0.72, 0.40), emit=0.9), r)
box('lhporch', (9, 1.6, 0.12), (-9.5, -1.2, 0.10), m_pier, r, bevel=0)
sets.trees(LAKE, [(-26 + k * 5.5, -10 - (k % 3) * 3) for k in range(4)] + [(9 + k * 6.0, -4 - (k % 2) * 5) for k in range(5)] + [(-18, 3), (14, 4.5)], seed=9)
sun('sunL', 62, 16, 4.2, color=(1.0, 0.70, 0.44), col='sunL')

# ---------------------------------------------------------------- the airport: every flight home is cancelled
f3d.collection('set_air')
AIR = Set('air', (1700, 0))
r = AIR.root
box('afloor', (16, 12, 0.06), (0, -3, -0.03), mat('airfloor', (0.62, 0.63, 0.65), rough=0.25), r, bevel=0)
box('awall', (16, 0.2, 6.0), (0, 2.6, 3.0), mat('airwall', (0.34, 0.36, 0.40), rough=0.8), r, bevel=0)
box('aceil', (16, 12, 0.1), (0, -3, 6.05), mat('airceil', (0.25, 0.26, 0.28), rough=0.8), r, bevel=0)
box('aboard', (2.5, 0.12, 3.5), (0, 2.42, 2.55), mat('sbblack', (0.02, 0.02, 0.025), rough=0.5), r, bevel=0.02)
m_bw = mat('brdwhite', (1, 1, 1), emit=1.3)
m_br = mat('brdred', (1.0, 0.10, 0.06), emit=2.6)
text('brdhead', 'DEPARTURES', 0.24, AIR.p(0, 2.35, 4.02), mat('sbamber', (1.0, 0.70, 0.08), emit=2.4), None, rot=R90, font=FONT)
box('brdline', (2.2, 0.02, 0.012), (0, 2.355, 3.80), m_bw, r, bevel=0)
for k, city in enumerate(('SAO PAULO', 'PORTO ALEGRE', 'RIO DE JANEIRO', 'BRASILIA', 'SALVADOR', 'CURITIBA')):
    z_ = 3.52 - k * 0.47
    text('brdc%d' % k, city, 0.155, AIR.p(-0.95, 2.35, z_), m_bw, None, rot=R90, font=FONT, align='LEFT')
    text('brds%d' % k, 'CANCELLED', 0.155, AIR.p(0.95, 2.35, z_), m_br, None, rot=R90, font=FONT, align='RIGHT')
many('aseats', [(-3.4 + k * 0.62, -0.2, 0.45, 0.5, 0.5, 0.08) for k in range(5)] + [(3.4 - k * 0.62, -0.2, 0.45, 0.5, 0.5, 0.08) for k in range(5)]
     + [(-3.4 + k * 0.62, 0.05, 0.72, 0.5, 0.06, 0.5) for k in range(5)] + [(3.4 - k * 0.62, 0.05, 0.72, 0.5, 0.06, 0.5) for k in range(5)],
     mat('airseat', (0.10, 0.16, 0.32), rough=0.5), r)
many('aseatleg', [(sx * (3.4 - k * 1.24), -0.2, 0.21, 0.06, 0.4, 0.42) for sx in (-1, 1) for k in range(3)], M_MET(), r)
f3d.area('airl1', AIR.p(0, -1.0, 5.6), 420, 4.0, target=AIR.p(0, 1.0, 1.5), color=(0.92, 0.96, 1.0))
f3d.area('airl2', AIR.p(0, -1.5, 2.6), 60, 2.0, target=AIR.p(0, 2.4, 2.6), color=(1.0, 0.95, 0.9))


# =================================================================== helpers
def mob(pre, f0, f1, ctr, hd=0.0, n=4, rad=1.0, step=0.75, kit='liv', aclip='idle_breathe_01'):
    """Alisson with his team-mates round him: they stand behind and beside him (never between him and a camera in front)"""
    a = stand(pre, 'ali', GR, f0, f1, ctr[0], ctr[1], hd, aclip)
    ms = []
    for k in range(n):
        ang = hd + PI + (k - (n - 1) / 2) * step
        p = (ctr[0] + math.sin(ang) * rad, ctr[1] - math.cos(ang) * rad)
        m = stand('%sm%d' % (pre, k), EX[(k * 3 + 1) % len(EX)], GR, f0, f1, p[0], p[1], hdto(p, ctr), CHEERS[k % len(CHEERS)], pre=25 + k * 17, kit=kit)
        lice.expr(m, f0, 'joy')
        ms.append(m)
    return a, ms


def sky(pre, f0, f1, ctr, hd=0.0, up_at=None, ramp=10, mates=2):
    """Alisson points both index fingers at the sky and looks up. up_at: frame at which the arms start to rise (None = already up)"""
    a = stand(pre, 'ali', GR, f0, f1, ctr[0], ctr[1], hd, 'idle_breathe_01')
    fw, lf = dirs(hd)
    t0 = f0 if up_at is None else up_at
    if up_at is None:
        ramp = 2
    for side, sg in (('R', -1), ('L', 1)):
        tg = GR.p(ctr[0] + lf.x * sg * 0.24 + fw.x * 0.30, ctr[1] + lf.y * sg * 0.24 + fw.y * 0.30, 6.0)
        point(a, side, t0, f1 + 2, tuple(tg), ramp=ramp, ext=0.55)
    tg_ = target(GR, ctr[0] + fw.x * 1.4, ctr[1] + fw.y * 1.4, 4.6, 'tg_' + pre)
    if up_at is None:
        a.look(tg_, [(f0, 0.55), (f1, 0.55)])
    else:
        a.look(tg_, [(f0, 0.0), (up_at, 0.0), (up_at + ramp + 4, 0.55), (f1, 0.55)])
    for k in range(mates):
        ang = hd + PI + (k - (mates - 1) / 2) * 1.1
        p = (ctr[0] + math.sin(ang) * 2.1, ctr[1] - math.cos(ang) * 2.1)
        m = stand('%sm%d' % (pre, k), EX[(k * 3 + 2) % len(EX)], GR, f0, f1, p[0], p[1], hdto(p, ctr), 'claphands_01', pre=25 + k * 31, kit='liv')
        lice.expr(m, f0, 'smile')
    return a


def keeper(pre, f0, f1, clip='idle_breathe_01', x=0.0, y=-51.2):
    return stand(pre, 'ali', GR, f0, f1, x, y, PI, clip)


def home_sit(pre, f0, f1, actor='alic'):
    a = A(pre, actor, HOME, f0, f1)
    a.at(f0, SOFA[0], SOFA[1], 0.0, z=-0.04)
    a.play('sit_chair_idle_neutral_01', f0 - 40, f1 + 10)
    return a


# =================================================================== ACT 1: THE HOOK (shots 1-5)
CE = (-6.0, 38.0)
CE2 = (8.0, 34.0)
# 1-2  Liverpool's goalkeeper scored in the ninety-fifth minute (team-mates all over him)
f3d.collection('act_hk')
a0, a1 = C[1][0], C[2][1]
h1, hm = mob('hk', a0, a1, CE)
face(h1, a0, 'sad', 0.6)
h1.look(target(GR, CE[0], CE[1] - 1.5, 0.9, 'tg_hk'), [(a0, 0.4), (a1, 0.4)])
fill('hk_fill', GR, (CE[0] + 1.6, CE[1] - 3.0, 1.9), (CE[0], CE[1], 1.6), 240, 2.0)
sh = S(1, 40, GR, 'act_hk', 'sunS')
cam(sh, (CE[0] + 0.7, CE[1] - 5.6, 0.95), (CE[0] + 0.4, CE[1] - 4.3, 1.12), (CE[0], CE[1], 1.45), hh=1.5, fstop=5.6, ease=0.0)
sh = S(2, 30, GR, 'act_hk', 'sunS')
cam(sh, (CE[0] - 0.55, CE[1] - 1.95, 1.60), (CE[0] - 0.40, CE[1] - 1.60, 1.66), hp(h1, C[2][0] + 10), hh=1.1, fstop=3.5)
# 3-4  pointed at the sky, and cried
f3d.collection('act_sky1')
a0, a1 = C[3][0], C[4][1]
k3 = sky('sk', a0, a1, CE2)
lice.expr(k3, a0, 'sad'); lice.expr(k3, C[4][0] + 4, 'sad'); lice.expr(k3, C[4][0] + 10, 'cry')
fill('sk_fill', GR, (CE2[0] + 1.4, CE2[1] - 2.6, 2.4), (CE2[0], CE2[1], 1.8), 260, 2.0)
sh = S(3, 36, GR, 'act_sky1', 'sunS')
cam(sh, (CE2[0] + 0.45, CE2[1] - 2.9, 0.70), (CE2[0] + 0.30, CE2[1] - 2.5, 0.82), (CE2[0], CE2[1], 1.85), hh=1.2, fstop=5.6)
sh = S(4, 28, GR, 'act_sky1', 'sunS')
hk4 = hp(k3, C[4][0] + 10)
cam(sh, (CE2[0] - 0.30, CE2[1] - 1.05, hk4[2] + 0.30), (CE2[0] - 0.22, CE2[1] - 0.90, hk4[2] + 0.32), hk4, hh=0.7, fstop=2.8)
# 5  but Alisson Becker wasn't crying about the goal
sh = S(5, 28, GR, 'sunS')
f0, f1 = C[5]
k5 = stand('k5', 'ali', GR, f0, f1, CE2[0], CE2[1], 0.0, 'idle_breathe_01')
k5.look(target(GR, CE2[0] + 0.5, CE2[1] - 1.6, 0.6, 'tg_k5'), [(f0, 0.15), (f0 + 20, 0.5), (f1, 0.5)])
lice.expr(k5, f0, 'cry'); lice.expr(k5, f0 + 10, 'sad'); lice.expr(k5, f1, 'sad')
fill('k5_fill', GR, (CE2[0] + 2.0, CE2[1] - 2.0, 1.9), (CE2[0], CE2[1], 1.7), 240, 2.0)
cam(sh, (CE2[0] + 0.95, CE2[1] - 0.95, 1.74), (CE2[0] + 0.62, CE2[1] - 1.05, 1.76), hp(k5, f0 + 20), hh=0.7, fstop=2.8, ease=0.3)
glatko.punch(sh, F(5.88), amount=1.06)

# =================================================================== ACT 2: THE CALL (shots 6-12)
# 6-8  less than three months earlier, his phone rang in Liverpool. His father José had drowned...
f3d.collection('act_call')
a0, a1 = C[6][0], C[8][1]
hc = home_sit('hc', a0, a1)
RING = C[7][0] - 6
hc.look(target(HOME, 0.0, -2.3, 1.0, 'tg_tv'), [(a0, 0.4), (RING, 0.4), (RING + 10, 0.0)])
hc.look(target(HOME, STAB[0], STAB[1], 0.6, 'tg_ph'), [(a0, 0.0), (RING, 0.0), (RING + 10, 0.6), (C[8][0] - 2, 0.6), (C[8][0] + 6, 0.0)])
hc.look(target(HOME, 0.3, -0.6, 0.3, 'tg_fl'), [(a0, 0.0), (C[8][0], 0.0), (C[8][0] + 22, 0.5), (a1, 0.5)])
face(hc, a0, 'neutral'); face(hc, C[8][0] - 2, 'neutral'); face(hc, C[8][0] + 8, 'surprised_shut', 0.8); face(hc, C[8][0] + 26, 'sad')
show_between(PHS, RING, a1 + 2)
with interp('LINEAR'):
    for k_, fr in enumerate(range(RING, C[8][0], 2)):
        key(PH, 'location', fr, HOME.p(STAB[0] - 0.05 + (0.004 if k_ % 2 else -0.004), STAB[1] - 0.05, 0.585))
        key(PH, 'rotation_euler', fr, (0, 0, 0.3 + (0.03 if k_ % 2 else -0.03)))
sh = S(6, 42, HOME, 'act_call', 'home_eve', 'home_tv', 'home_phone')
cam(sh, (2.3, -1.9, 1.45), (1.9, -1.6, 1.38), (0.0, 0.85, 0.95), hh=1.0, fstop=5.6)
sh = S(7, 30, HOME, 'act_call', 'home_eve', 'home_tv', 'home_phone')
cam(sh, (STAB[0] + 0.42, STAB[1] - 0.80, 0.98), (STAB[0] + 0.24, STAB[1] - 0.52, 0.86), (STAB[0] - 0.05, STAB[1] - 0.05, 0.59), hh=0.6, fstop=4.0, ease=0.1)
sh = S(8, 28, HOME, 'act_call', 'home_eve', 'home_tv', 'home_phone')
hh8 = hp(hc, C[8][0] + 20)
cam(sh, (-0.45, -0.28, hh8[2] - 0.05), (-0.36, -0.12, hh8[2] - 0.04), hh8, hh=0.6, fstop=2.8, ease=0.3)
# 9-10  ...in a lake near the family's holiday home in Brazil
sh = S(9, 44, LAKE, 'sunL')
cam(sh, (5.5, -10.0, 2.6), (4.2, -7.6, 2.3), (0.0, 14.0, 0.6), hh=0.8, dof=False)
sh = S(10, 36, LAKE, 'sunL')
cam(sh, (0.55, 7.6, 1.55), (0.40, 10.2, 1.40), (CHR[0], CHR[1], 1.0), hh=0.7, fstop=5.6)
# 11-12  he was fifty-seven. José had been a goalkeeper too
f3d.collection('act_jose')
a0, a1 = C[11][0], C[12][1]
jo = stand('jo', 'jose', NL, a0, a1, JP[0], JP[1], 0.0, 'claphands_01', pre=20)
c11 = frn(JP, 0.0, 1.20, 0.14, 1.66)
jo.look(target(NL, c11[0], c11[1], 1.62, 'tg_c11'), [(a0, 0.6), (a1, 0.6)])
face(jo, a0, 'smile')
sets.ball(NL, (JP[0] + 0.45, JP[1] - 0.55, 0.11))
fill('jo_fill', NL, (JP[0] + 1.6, JP[1] - 2.4, 1.9), (JP[0], JP[1], 1.6), 240, 2.0)
sh = S(11, 28, NL, 'act_jose', 'sunS')
cam(sh, c11, frn(JP, 0.0, 1.02, 0.10, 1.67), hp(jo, a0 + 12), hh=0.8, fstop=2.8)
sh = S(12, 40, NL, 'act_jose', 'sunS')
cam(sh, (JP[0] + 1.7, JP[1] - 5.2, 0.80), (JP[0] + 1.1, JP[1] - 4.4, 0.95), (JP[0], JP[1], 1.30), hh=1.2, fstop=5.6)

# =================================================================== ACT 3: HE COULDN'T GO (shots 13-19)
# 13-14  and Alisson couldn't even go to say goodbye (at the window)
f3d.collection('act_win')
a0, a1 = C[13][0], C[14][1]
WP = (WIN[0], 2.55)
hw = stand('hw', 'alic', HOME, a0, a1, WP[0], WP[1], PI, 'idle_neutral_02')
hw.look(target(HOME, WIN[0] + 0.2, 3.4, 1.35, 'tg_win'), [(a0, 0.4), (a1, 0.4)])
face(hw, a0, 'sad')
f3d.area('win_fill', HOME.p(WIN[0], 3.25, 1.75), 7, 1.0, target=HOME.p(WP[0], WP[1], 1.65), color=(0.62, 0.74, 1.0))
sh = S(13, 38, HOME, 'act_win', 'home_eve')
cam(sh, (-0.2, 0.3, 1.55), (-0.6, 0.7, 1.58), (WP[0], WP[1], 1.55), hh=0.9, fstop=4.0)
sh = S(14, 28, HOME, 'act_win', 'home_eve')
hw14 = hp(hw, C[14][0] + 10)
cam(sh, (WP[0] - 0.95, 3.22, hw14[2] + 0.02), (WP[0] - 0.78, 3.22, hw14[2] + 0.02), hw14, hh=0.6, fstop=2.8, ease=0.3)
# 15  it was lockdown (an empty street)
sh = S(15, 44, CARS)
cam(sh, (-44.0, 0.6, 1.5), (-40.5, 0.3, 1.7), (-12.0, 0.0, 2.6), hh=0.9, dof=False)
# 16  and the borders were closed
sh = S(16, 36, AIR)
cam(sh, (0.45, -5.3, 1.45), (0.25, -4.3, 1.65), (0.0, 2.4, 2.60), (0.0, 2.4, 2.75), hh=0.6, dof=False)
glatko.punch(sh, F(17.96), amount=1.06)
# 17-19  his teammates offered to pay for a private plane. It still wasn't possible.
SEAT = (0.0, 1.80)
f3d.collection('act_dr')
a0, a1 = C[17][0], C[19][1]
fill('dr_fill', DR, (-1.4, -2.6, 2.2), (0.3, 0.6, 1.4), 60, 2.0)
fill('dr_fill2', DR, (2.6, -1.8, 2.0), (1.0, 0.6, 1.6), 50, 1.5)
fill('dr_fill3', DR, (0.9, 0.2, 1.5), (SEAT[0], SEAT[1], 1.15), 45, 1.0)
da = A('da', 'alic', DR, a0, a1)
da.at(a0, SEAT[0], SEAT[1], 0.0, z=-0.04); da.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
da.look(target(DR, 0.0, 0.9, 0.2, 'tg_floor'), [(a0, 0.5), (C[18][0], 0.3), (C[19][0], 0.3), (C[19][0] + 12, 0.55), (a1, 0.55)])
face(da, a0, 'sad')
TM = ((0.95, 0.70), (-1.05, 0.85), (-1.75, -0.15))
tms = []
for k_, p_ in enumerate(TM):
    t_ = stand('dt%d' % k_, EX[k_ * 2], DR, a0, a1, p_[0], p_[1], hdto(p_, SEAT), IDLES[k_], kit='liv')
    t_.look(target(DR, SEAT[0], SEAT[1], 1.22, 'tg_da%d' % k_), [(a0, 0.6), (a1, 0.6)])
    tms.append(t_)
chat(tms[0], a0, C[18][1]); face(tms[0], C[19][0], 'sad', 0.6)
face(tms[1], a0, 'sad', 0.5); face(tms[2], a0, 'sad', 0.5)
sh = S(17, 44, DR, 'act_dr')
cam(sh, (-0.65, -3.3, 1.52), (-0.45, -2.7, 1.46), (0.0, 1.4, 1.05), hh=1.0, fstop=6.5)
sh = S(18, 30, DR, 'act_dr')
cam(sh, (0.34, 1.28, 1.30), (0.40, 1.20, 1.36), hp(tms[0], C[18][0] + 10), hh=0.8, fstop=2.8)
sh = S(19, 30, DR, 'act_dr')
cam(sh, (0.55, 0.78, 1.08), (0.42, 0.98, 1.12), hp(da, C[19][0] + 14), hh=0.6, fstop=2.8, ease=0.3)

# =================================================================== ACT 4: THE SCREEN (shots 20-22)
f3d.collection('act_scr')
a0, a1 = C[20][0], C[22][1]
hs_ = home_sit('hs', a0, a1)
hs_.look(target(HOME, LAP[0], LAP[1] - 0.1, 0.55, 'tg_lap'), [(a0, 0.6), (a1, 0.6)])
face(hs_, a0, 'sad'); lice.expr(hs_, C[21][0] + 18, 'sad'); lice.expr(hs_, C[21][0] + 24, 'cry'); lice.expr(hs_, C[21][0] + 32, 'sad')
sh = S(20, 36, HOME, 'act_scr', 'home_night')
cam(sh, (0.62, 2.55, 1.52), (0.48, 2.30, 1.48), (0.05, -0.1, 0.80), hh=0.7, fstop=5.6)
sh = S(21, 28, HOME, 'act_scr', 'home_night')
hs21 = hp(hs_, C[21][0] + 12)
cam(sh, (-0.20, -0.30, 0.86), (-0.14, -0.18, 0.92), hs21, hh=0.5, fstop=2.8, ease=0.3)
sh = S(22, 46, HOME, 'act_scr', 'home_night')
cam(sh, (2.6, -0.9, 1.25), (3.2, -1.5, 1.40), (0.0, 0.5, 0.85), hh=0.6, fstop=5.6)

# =================================================================== ACT 5: FALLING APART (shots 23-26)
# 23  days later, he was back in goal
sh = S(23, 38, GR, 'sunN')
f0, f1 = C[23]
g23 = keeper('g23', f0, f1, 'claphands_01')
face(g23, f0, 'stern')
fill('g23_fill', GR, (1.8, -48.6, 1.9), (0, -51.2, 1.6), 220, 2.0)
cam(sh, (2.2, -46.2, 0.85), (1.0, -46.9, 1.05), (0.0, -51.2, 1.50), hh=1.2, fstop=5.6)
# 24  but Liverpool were falling apart
sh = S(24, 40, GR, 'sunS')
f0, f1 = C[24]
for k_, x_ in enumerate((9.0, 10.3, 11.7)):
    w_ = A('w24_%d' % k_, EX[k_ * 2 + 1], GR, f0, f1, 'liv')
    go(w_, f0 - 8, f1 + 12, (x_, -8.0 - (k_ % 2) * 0.9), (0, -1), 'walk_slow_01', offset=k_ * 9)
    w_.look(target(GR, x_, -13.0, 0.0, 'tg_w24%d' % k_), [(f0, 0.5), (f1, 0.5)])
    lice.expr(w_, f0, 'sad')
for k_, (x_, y_, cl_) in enumerate(((7.2, -3.0, 'cheer_02'), (12.8, -2.2, 'cheer_04'))):
    o_ = stand('o24_%d' % k_, EX[k_ + 6], GR, f0, f1, x_, y_, 0.0, cl_, pre=30 + k_ * 20, kit='lei0')
cam(sh, (10.5, -13.2, 1.25), (10.5, -14.1, 1.30), (10.3, -9.0, 1.40), (10.3, -9.9, 1.40), hh=1.2, fstop=5.6, ease=0.0)
# 25  the champions had dropped
sh = S(25, 28, GR, 'sunA')
f0, f1 = C[25]
PL = (-12.0, 5.0)
p25 = stand('p25', EX[0], GR, f0, f1, PL[0], PL[1], PI / 2, 'idle_neutral_02', kit='liv')
p25.look(target(GR, PL[0] + 1.2, PL[1] - 0.3, 0.3, 'tg_p25'), [(f0, 0.5), (f1, 0.5)])
lice.expr(p25, f0, 'sad')
fill('p25_fill', GR, (PL[0] + 2.2, PL[1] - 1.4, 1.9), (PL[0], PL[1], 1.6), 220, 2.0)
cam(sh, frn(PL, PI / 2, 1.25, 0.30, 1.62), frn(PL, PI / 2, 1.08, 0.12, 1.63), hp(p25, f0 + 10), hh=0.8, fstop=2.8)
# 26  out of the top four
sh = S(26, 28, GR, 'sunN')
f0, f1 = C[26]
g26 = keeper('g26', f0, f1, 'idle_neutral_02')
g26.look(target(GR, 0.4, -49.5, 0.3, 'tg_g26'), [(f0, 0.2), (f0 + 16, 0.55), (f1, 0.55)])
face(g26, f0, 'stern'); face(g26, f0 + 14, 'sad')
fill('g26_fill', GR, (-1.8, -49.0, 1.9), (0, -51.2, 1.7), 220, 2.0)
cam(sh, (-0.75, -49.75, 1.72), (-0.55, -49.95, 1.74), hp(g26, f0 + 16), hh=0.7, fstop=2.8, ease=0.3)
glatko.punch(sh, F(30.14), amount=1.06)

# =================================================================== ACT 6: WEST BROM (shots 27-34)
# 27  then came the sixteenth of May
sh = S(27, 46, GR, 'sunA')
f0, f1 = C[27]
squad('r27', GR, f0, f1, [((2, -16), (-1, 0.5)), ((8, -6), (-1, 0.3)), ((-22, -12), (1, 0.6)), ((-12, 2), (0.4, -1)), ((14, 8), (-0.6, 1))], 'liv')
squad('q27', GR, f0, f1, [((-4, -4), (-1, 0.2)), ((-16, -2), (1, 0.4)), ((4, 10), (0.5, 1)), ((-8, -20), (1, 0.2))], 'wba', k0=5)
keeper('g27', f0, f1)
cam(sh, (25, -40, 14.5), (21.5, -35.5, 13.0), (-10, 4, 1.5), hh=1.2, dof=False)
# 28  twenty twenty-one (the game: Liverpool going forward)
sh = S(28, 40, GR, 'sunA')
f0, f1 = C[28]
l28 = A('l28', EX[1], GR, f0, f1, 'liv')
p28 = go(l28, f0 - 8, f1 + 12, (-6.0, -4.0), (0.1, 1), 'run_neutral_01')
lice.expr(l28, f0, 'stern')
bl28 = sets.ball(GR, (0, 0, 0.11)); show_between(bl28, f0, f1)
with interp('LINEAR'):
    for fr in range(f0 - 2, f1 + 4, 3):
        key(bl28, 'location', fr, GR.p(p28(fr)[0] + 0.25, p28(fr)[1] + 0.95 + 0.25 * math.sin(fr * 0.5), 0.11))
        key(bl28, 'rotation_euler', fr, (-(fr - f0) * 0.5, 0, 0))
squad('m28', GR, f0, f1, [((-9.5, -6.5), (0.1, 1))], 'liv', clip='run_neutral_01', k0=3)
squad('o28', GR, f0, f1, [((-7.8, -6.0), (0.1, 1)), ((-3.6, -7.5), (0.05, 1))], 'wba', clip='run_neutral_01', k0=5)
track(sh, p28, (4.0, 3.4, 1.10), (3.7, 3.0, 1.18), 1.15, hh=1.4, fstop=5.6)
# 29  West Brom away
sh = S(29, 40, GR, 'sunS')
f0, f1 = C[29]
w29 = A('w29', EX[5], GR, f0, f1, 'wba')
p29 = go(w29, f0 - 8, f1 + 12, (12.0, 14.0), (0.05, -1), 'run_neutral_01')
lice.expr(w29, f0, 'stern')
squad('o29', GR, f0, f1, [((14.2, 16.0), (0.05, -1))], 'wba', clip='run_neutral_01', k0=7)
squad('m29', GR, f0, f1, [((10.0, 17.0), (0.05, -1))], 'liv', clip='run_neutral_01', k0=2)
cam(sh, (12.7, p29(f0)[1] - 4.6, 1.10), (12.7, p29(f1)[1] - 3.6, 1.20), (12.2, p29(f0)[1], 1.30), (12.2, p29(f1)[1], 1.35), hh=1.4, fstop=5.6, ease=0.0)
# 30  in an empty stadium (rows of empty seats)
sh = S(30, 40, GR, 'sunA')
cam(sh, (-41.2, -9.0, 2.3), (-41.2, -3.5, 2.7), (-47.5, 1.0, 4.6), (-47.5, 7.0, 4.9), hh=0.8, fstop=5.6, ease=0.0)
# 31-32  one-one, ninety-four minutes gone
sh = S(31, 24, GR, 'sunS')
cam(sh, (22.6, 43.0, 1.7), (22.8, 44.0, 1.75), (SBX, SBY, 7.2), hh=0.8, dof=False)
sh = S(32, 24, GR, 'sunS')
cam(sh, (22.9, 45.5, 1.8), (23.2, 48.0, 1.9), (SBX, SBY, 5.9), (SBX, SBY, 4.9), hh=0.8, dof=False)
glatko.punch(sh, F(36.54), amount=1.06)
# 33  a draw, and the Champions League
sh = S(33, 28, GR, 'sunB')
f0, f1 = C[33]
PW = (5.0, 30.0)
p33 = stand('p33', EX[2], GR, f0, f1, PW[0], PW[1], -PI / 2, 'idle_look_around_01', kit='liv')
c33 = frn(PW, -PI / 2, 1.25, -0.25, 1.62)
p33.look(target(GR, c33[0] - 3.0, c33[1] + 1.0, 1.7, 'tg_p33'), [(f0, 0.6), (f1, 0.6)])
lice.expr(p33, f0, 'sad')
squad('b33', GR, f0, f1, [(8.5, 31.5, -1.2), (9.5, 27.5, -1.8)], 'wba', k0=6)
fill('p33_fill', GR, (PW[0] - 2.2, PW[1] - 1.4, 1.9), (PW[0], PW[1], 1.6), 220, 2.0)
cam(sh, c33, frn(PW, -PI / 2, 1.08, -0.10, 1.63), hp(p33, f0 + 10), hh=0.8, fstop=2.8)
# 34  was all but gone (Alisson in his goal, looking up the pitch)
sh = S(34, 28, GR, 'sunN')
f0, f1 = C[34]
g34 = keeper('g34', f0, f1, 'idle_neutral_02')
g34.look(target(GR, 0.5, -20.0, 1.9, 'tg_g34'), [(f0, 0.7), (f1, 0.7)])
face(g34, f0, 'stern')
fill('g34_fill', GR, (1.8, -49.0, 1.9), (0, -51.2, 1.7), 220, 2.0)
cam(sh, (0.50, -49.40, 1.74), (0.34, -49.95, 1.76), hp(g34, f0 + 12), hh=0.7, fstop=2.8, ease=0.3)

# =================================================================== ACT 7: THE CORNER (shots 35-44)
BX = (1.2, 46.2)                                            # where Alisson ends up in the box
HB = hdto(BX, CORN)                                         # everybody in the box watches the corner
# 35  Liverpool won a corner
sh = S(35, 34, GR, 'sunA')
f0, f1 = C[35]
sets_b35 = sets.ball(GR, (CB[0], CB[1], 0.11)); show_between(sets_b35, f0, f1)
t35 = A('t35', 'trent', GR, f0, f1)
go(t35, f0 - 8, f1 + 12, (-29.6, 47.4), (-1, 1.0), 'walk_neutral_01')
cam(sh, (-32.2, 54.6, 0.30), (-32.6, 54.1, 0.36), (CB[0], CB[1], 0.42), hh=0.8, fstop=5.6)
# 36  and Alisson started running (straight at the camera)
sh = S(36, 36, GR, 'sunN')
f0, f1 = C[36]
r36 = A('r36', 'ali', GR, f0, f1)
p36 = go(r36, f0 - 8, f1 + 12, (0.0, -48.0), (0, 1), 'run_fast_01')
face(r36, f0, 'stern')
cam(sh, (0.6, p36(f0)[1] + 4.6, 1.15), (0.6, p36(f1)[1] + 3.5, 1.25), (0, p36(f0)[1], 1.38), (0, p36(f1)[1], 1.44), hh=1.5, fstop=5.6, ease=0.0)
# 37  ...running (from the side)
sh = S(37, 40, GR, 'sunA')
f0, f1 = C[37]
r37 = A('r37', 'ali', GR, f0, f1)
p37 = go(r37, f0 - 8, f1 + 12, (0.0, -30.0), (0, 1), 'run_fast_01')
face(r37, f0, 'stern')
track(sh, p37, (4.6, 2.0, 1.15), (4.6, 1.6, 1.22), 1.28, hh=1.5, fstop=5.6)
# 38  the whole length of the pitch (from high up)
sh = S(38, 30, GR, 'sunA')
f0, f1 = C[38]
r38 = A('r38', 'ali', GR, f0, f1)
p38 = go(r38, f0 - 8, f1 + 12, (0.0, -12.0), (0, 1), 'run_fast_01')
squad('b38', GR, f0, f1, [(-3.0, 45.0, HB), (3.5, 47.5, HB), (-0.5, 48.5, HB), (5.0, 44.0, HB)], 'liv')
squad('c38', GR, f0, f1, [(-1.8, 46.5, HB), (2.2, 45.0, HB), (0.8, 49.6, HB)], 'wba', k0=5)
cam(sh, (36.0, p38(f0)[1] - 8.0, 15.0), (36.0, p38(f1)[1] - 6.0, 14.0), (0, p38(f0)[1] + 2, 1.0), (0, p38(f1)[1] + 2, 1.0), hh=1.0, dof=False, ease=0.0)
# 39  no Liverpool goalkeeper (from behind: the number 1, the crowded box ahead)
sh = S(39, 38, GR, 'sunS')
f0, f1 = C[39]
r39 = A('r39', 'ali', GR, f0, f1)
p39 = go(r39, f0 - 8, f1 + 12, (0.6, 27.0), (0.02, 1), 'run_neutral_01')
squad('b39', GR, f0, f1, [(-3.0, 45.0, HB), (3.5, 47.5, HB), (-0.5, 48.5, HB), (5.0, 44.0, HB)], 'liv')
squad('c39', GR, f0, f1, [(-1.8, 46.5, HB), (2.6, 45.0, HB), (0.8, 49.6, HB)], 'wba', k0=5)
track(sh, p39, (0.7, -3.0, 1.30), (0.6, -3.5, 1.36), 1.30, hh=1.5, fstop=6.5)


# 40-41  ...had ever scored. In a hundred and twenty-nine years. (in the box, waiting)
def box_crowd(pre, f0, f1, with_ali=True, aclip='idle_neutral_02'):
    a = stand(pre, 'ali', GR, f0, f1, BX[0], BX[1], HB, aclip) if with_ali else None
    for k_, (dx, dy, kt) in enumerate(((1.15, 0.55, 'wba'), (-0.35, 1.35, 'liv'), (1.9, -0.9, 'liv'), (0.9, 2.3, 'wba'), (-1.9, 1.9, 'wba'), (2.9, 1.4, 'liv'))):
        e_ = stand('%sb%d' % (pre, k_), EX[(k_ * 3 + (0 if kt == 'liv' else 5)) % len(EX)], GR, f0, f1, BX[0] + dx, BX[1] + dy, HB + (k_ % 3 - 1) * 0.12,
                   IDLES[k_ % len(IDLES)], pre=20 + k_ * 13, kit=kt)
        lice.expr(e_, f0, 'stern')
    return a


f3d.collection('act_box')
a0, a1 = C[40][0], C[41][1]
bx = box_crowd('bx', a0, a1)
tgc = target(GR, CORN[0], CORN[1], 2.2, 'tg_corn')
bx.look(tgc, [(a0, 0.6), (a1, 0.6)])
face(bx, a0, 'stern')
fwB, lfB = dirs(HB)
fill('bx_fill', GR, (BX[0] + fwB.x * 2.4 + lfB.x * 0.8, BX[1] + fwB.y * 2.4 + lfB.y * 0.8, 2.0), (BX[0], BX[1], 1.75), 240, 2.0)
sh = S(40, 30, GR, 'act_box', 'sunB')
cam(sh, frn(BX, HB, 1.55, 0.35, 1.78), frn(BX, HB, 1.30, 0.22, 1.80), hp(bx, a0 + 10), hh=0.9, fstop=2.8)
sh = S(41, 24, GR, 'act_box', 'sunB')
cam(sh, frn(BX, HB, 0.98, -0.16, 1.82), frn(BX, HB, 0.86, -0.12, 1.83), hp(bx, C[41][0] + 8, 0.10), hh=0.5, fstop=2.8, ease=0.3)
glatko.punch(sh, F(45.72) + 3, amount=1.07)
# 42  ...years (Trent over the ball, arm up)
sh = S(42, 36, GR, 'sunA')
f0, f1 = C[42]
TP = (CB[0] + 0.75, CB[1] - 0.75)
t42 = stand('t42', 'trent', GR, f0, f1, TP[0], TP[1], hdto(TP, CB), 'idle_breathe_01')
t42._ev(int(f0 + 4))
_sh42 = t42.arm.matrix_world @ t42.bone('R UpperArm').head
point(t42, 'R', f0, f1 + 2, (_sh42.x - 0.05, _sh42.y, _sh42.z + 3.0), ramp=2, ext=0.55)
b42 = sets.ball(GR, (CB[0], CB[1], 0.11)); show_between(b42, f0, f1)
t42.look(target(GR, BX[0], BX[1], 1.8, 'tg_t42'), [(f0, 0.5), (f1, 0.5)])
fill('t42_fill', GR, (TP[0] + 2.4, TP[1] - 1.6, 1.9), (TP[0], TP[1], 1.6), 240, 2.0)
cam(sh, (TP[0] + 3.1, TP[1] - 2.3, 1.05), (TP[0] + 2.7, TP[1] - 1.9, 1.18), (TP[0] - 0.1, TP[1], 1.45), hh=1.0, fstop=5.6)
# 43  Trent swung it in (the ball comes over the heads; the header is never shown)
sh = S(43, 52, GR, 'sunA')
f0, f1 = C[43]
box_crowd('bw', f0, f1, with_ali=True)
b43 = sets.ball(GR, (0, 0, 0.11)); show_between(b43, f0, f1)
B0, B1 = (CB[0], CB[1], 0.3), (BX[0] - 1.2, BX[1] + 0.9, 3.3)
with interp('LINEAR'):
    for k_ in range(0, 13):
        u_ = k_ / 12.0
        fr = f0 - 2 + int(round(u_ * (f1 - f0 + 2)))
        key(b43, 'location', fr, GR.p(B0[0] + (B1[0] - B0[0]) * u_, B0[1] + (B1[1] - B0[1]) * u_, B0[2] + (B1[2] - B0[2]) * u_ + 5.5 * u_ * (1 - u_) * 2))
        key(b43, 'rotation_euler', fr, (u_ * 9.0, 0, u_ * 4.0))
cam(sh, (BX[0] + 4.4, BX[1] - 3.5, 1.80), (BX[0] + 4.0, BX[1] - 3.2, 1.90), (-9.0, 49.0, 3.4), (BX[0] - 1.2, BX[1] + 0.8, 2.8), hh=1.2, fstop=8.0, ease=0.0)
# 44  Alisson jumped (he rises; cut before the ball arrives)
sh = S(44, 34, GR, 'sunB')
f0, f1 = C[44]
j44 = A('j44', 'ali', GR, f0, f1)
j44.play('cheer_03', f0 - 30, f1 + 10)
with interp('LINEAR'):
    for dt_, z_ in ((-6, 0.0), (0, 0.0), (3, 0.16), (7, 0.40), (12, 0.56), (17, 0.60), (24, 0.52)):
        j44.at(f0 + dt_, BX[0], BX[1], HB, z=z_, kind='LINEAR')
j44.look(target(GR, BX[0] + fwB.x * 2.0, BX[1] + fwB.y * 2.0, 3.6, 'tg_j44'), [(f0, 0.6), (f1, 0.6)])
face(j44, f0, 'stern')
fill('j44_fill', GR, (BX[0] + fwB.x * 2.4, BX[1] + fwB.y * 2.4, 1.6), (BX[0], BX[1], 2.0), 260, 2.0)
c44 = frn(BX, HB, 1.9, 0.5, 1.05)
cam(sh, c44, (c44[0], c44[1], 1.20), (BX[0], BX[1], 1.75), (BX[0], BX[1], 2.35), hh=1.4, fstop=4.0, ease=0.0)

# =================================================================== ACT 8: TWO-ONE (shots 45-49)
# 45  two-one (the scoreboard changes)
sh = S(45, 24, GR, 'sunS')
cam(sh, (23.4, 44.2, 1.8), (23.5, 45.4, 1.85), (SBX, SBY, 6.7), hh=0.4, dof=False)
glatko.punch(sh, FLIP + 1, amount=1.08)
# 46  his teammates (sprinting in)
sh = S(46, 40, GR, 'sunS')
f0, f1 = C[46]
rs = squad('r46', GR, f0, f1, [((-3.0, 22.0), (-0.1, 1)), ((-0.6, 20.5), (-0.12, 1)), ((1.8, 22.6), (-0.2, 1))], 'liv', clip='run_fast_01')
for e_ in rs:
    lice.expr(e_, f0, 'joy')
cam(sh, (-1.6, 30.5, 1.05), (-1.9, 33.5, 1.15), (-0.8, 24.0, 1.40), (-1.3, 28.5, 1.40), hh=1.6, fstop=5.6, ease=0.0)
# 47  buried him (from above)
sh = S(47, 44, GR, 'sunS')
f0, f1 = C[47]
m47, _ = mob('mb', f0, f1, CE, n=6, rad=0.92, step=0.95)
face(m47, f0, 'sad', 0.6)
cam(sh, (CE[0] + 0.9, CE[1] - 2.6, 4.6), (CE[0] + 0.5, CE[1] - 1.9, 4.0), (CE[0], CE[1], 1.2), hh=1.3, fstop=8.0)
# 48-49  when he got up, he looked straight at the sky
f3d.collection('act_sky2')
a0, a1 = C[48][0], C[49][1]
k48 = sky('sy', a0, a1, CE2, up_at=C[48][0] + 6, ramp=12)
lice.expr(k48, a0, 'sad'); lice.expr(k48, C[49][0] + 12, 'sad'); lice.expr(k48, C[49][0] + 22, 'cry')
fill('sy_fill', GR, (CE2[0] + 1.4, CE2[1] - 2.6, 2.4), (CE2[0], CE2[1], 1.8), 260, 2.0)
sh = S(48, 38, GR, 'act_sky2', 'sunS')
cam(sh, (CE2[0] - 0.9, CE2[1] - 3.6, 1.05), (CE2[0] - 0.6, CE2[1] - 3.1, 1.15), (CE2[0], CE2[1], 1.70), hh=1.2, fstop=5.6)
sh = S(49, 30, GR, 'act_sky2', 'sunS')
cam(sh, (CE2[0] + 0.32, CE2[1] - 1.25, 1.30), (CE2[0] + 0.25, CE2[1] - 1.08, 1.36), hp(k48, C[49][0] + 16, 0.12), hh=0.7, fstop=2.8)
glatko.punch(sh, F(52.84), amount=1.07)

# =================================================================== ACT 9: THE FAN (shots 50-51)
f3d.collection('act_fan')
a0, a1 = C[50][0], C[51][1]
FP = (0.0, 0.10)
fn = stand('fn', 'fan', HOME, a0, a1, FP[0], FP[1], 0.0, 'cheer_01', pre=44)
lice.expr(fn, a0, 'joy')
sh = S(50, 38, HOME, 'act_fan', 'home_day', 'home_tv')
cam(sh, (0.75, -1.75, 1.05), (0.50, -1.50, 1.18), (FP[0], FP[1], 1.45), hh=1.4, fstop=4.0)
sh = S(51, 44, HOME, 'act_fan', 'home_day', 'home_tv')
cam(sh, (0.95, 2.75, 1.70), (0.70, 2.45, 1.62), (0.0, -1.2, 1.10), hh=1.2, fstop=8.0)

# =================================================================== ACT 10: THIRD (shots 52-53)
# 52  Liverpool won their last two games (the fans are back)
sh = S(52, 40, GR, 'crowdW', 'sunA')
f0, f1 = C[52]
for k_, (y_, cl_) in enumerate(((-11.2, 'cheer_02'), (-10.0, 'cheer_01'), (-8.8, 'cheer_04'))):
    e_ = stand('e52_%d' % k_, EX[k_ * 2 + 1], GR, f0, f1, -30.0 - (k_ % 2) * 0.5, y_, PI / 2, cl_, pre=30 + k_ * 23, kit='liv')
    lice.expr(e_, f0, 'joy')
cam(sh, (-25.2, -8.6, 1.00), (-26.0, -9.2, 1.15), (-30.2, -10.0, 1.50), hh=1.3, fstop=6.5)
# 53  and finished third
sh = S(53, 30, GR, 'crowdW', 'sunA')
f0, f1 = C[53]
AP = (-30.0, 6.0)
a53 = stand('a53', 'ali', GR, f0, f1, AP[0], AP[1], PI / 2, 'claphands_01', pre=22)
c53 = frn(AP, PI / 2, 1.9, 0.3, 1.60)
a53.look(target(GR, c53[0], c53[1], 1.7, 'tg_c53'), [(f0, 0.5), (f1, 0.5)])
face(a53, f0, 'smile')
fill('a53_fill', GR, (AP[0] + 2.4, AP[1] - 1.4, 1.9), (AP[0], AP[1], 1.6), 240, 2.0)
cam(sh, c53, frn(AP, PI / 2, 1.65, 0.2, 1.62), (AP[0], AP[1], 1.55), hh=1.0, fstop=4.0)

# =================================================================== ACT 11: FOR HIS DAD (shots 54-59)
# 54-57  after the match, Alisson could barely speak. He only wanted to say one thing.
IP = (-31.0, 30.0)
f3d.collection('act_int')
a0, a1 = C[54][0], C[57][1]
iv = stand('iv', 'ali', GR, a0, a1, IP[0], IP[1], PI / 2, 'idle_neutral_02')
tg_mic = target(GR, IP[0] + 0.5, IP[1] - 0.1, 1.25, 'tg_mic')
tg_rep = target(GR, IP[0] + 2.2, IP[1] - 0.5, 1.65, 'tg_rep')
tg_up = target(GR, IP[0] + 2.0, IP[1] + 0.3, 4.2, 'tg_up')
iv.look(tg_rep, [(a0, 0.5), (C[55][0], 0.5), (C[55][0] + 12, 0.0)])
iv.look(tg_mic, [(a0, 0.0), (C[55][0], 0.0), (C[55][0] + 12, 0.5), (C[57][0] - 2, 0.5), (C[57][0] + 10, 0.0)])
iv.look(tg_up, [(a0, 0.0), (C[57][0] - 2, 0.0), (C[57][0] + 12, 0.5), (a1, 0.5)])
face(iv, a0, 'sad', 0.7)
chat(iv, C[54][0] + 4, C[54][1] - 6, 'sad', 'talk', step=8)
face(iv, C[55][0], 'sad'); lice.expr(iv, C[55][0] + 14, 'sad'); lice.expr(iv, C[55][0] + 20, 'cry'); lice.expr(iv, C[55][0] + 30, 'sad')
chat(iv, C[56][0] + 2, C[56][1] - 2, 'sad', 'talk', step=7)
face(iv, C[57][0], 'sad'); face(iv, C[57][0] + 16, 'smile', 0.35)
mic = empty('mic_e', GR.p(IP[0] + 0.36, IP[1] - 0.12, 1.56)); show_between(mic, a0, a1)
mic.rotation_euler = (-0.75, -0.35, 0.0)
cyl('michandle', 0.017, 0.62, (0, 0, -0.33), mat('micblack', (0.03, 0.03, 0.035), rough=0.4), mic, seg=12)
sphere('michead', 0.042, (0, 0, 0.02), mat('micfoam', (0.06, 0.06, 0.07), rough=0.95), mic, seg=14)
box('miccube', (0.07, 0.07, 0.07), (0, 0, -0.07), mat('miccube', (0.75, 0.05, 0.06), rough=0.5), mic, bevel=0.008)
with interp('LINEAR'):
    for k_, fr in enumerate(range(a0 - 2, a1 + 4, 9)):
        key(mic, 'location', fr, GR.p(IP[0] + 0.36 + 0.006 * math.sin(k_ * 1.7), IP[1] - 0.12 + 0.005 * math.cos(k_ * 1.3), 1.56 + 0.006 * math.sin(k_ * 2.3)))
fill('iv_fill', GR, (IP[0] + 2.6, IP[1] - 1.6, 1.9), (IP[0], IP[1], 1.7), 240, 2.0)
sh = S(54, 34, GR, 'act_int', 'sunA')
cam(sh, (IP[0] + 2.7, IP[1] - 0.9, 1.52), (IP[0] + 2.3, IP[1] - 0.7, 1.58), (IP[0], IP[1], 1.62), hh=1.0, fstop=4.0)
sh = S(55, 28, GR, 'act_int', 'sunA')
cam(sh, (IP[0] + 1.20, IP[1] + 0.34, 1.76), (IP[0] + 1.05, IP[1] + 0.28, 1.78), hp(iv, C[55][0] + 14), hh=0.6, fstop=2.8, ease=0.3)
sh = S(56, 26, GR, 'act_int', 'sunA')
cam(sh, (IP[0] + 1.02, IP[1] - 0.52, 1.70), (IP[0] + 0.92, IP[1] - 0.46, 1.72), hp(iv, C[56][0] + 8), hh=0.5, fstop=2.8, ease=0.3)
sh = S(57, 28, GR, 'act_int', 'sunA')
cam(sh, (IP[0] + 1.10, IP[1] + 0.20, 1.66), (IP[0] + 0.95, IP[1] + 0.16, 1.62), hp(iv, C[57][0] + 16), hh=0.5, fstop=2.8, ease=0.3)
# 58  that goal (his father, smiling in his own goal)
sh = S(58, 26, NL, 'sunS')
f0, f1 = C[58]
j58 = A('j58', 'jose', NL, f0, f1)
j58.at(f0, JP[0], JP[1], 0.0); j58.play('idle_breathe_01', f0 - 20, f1 + 10, speed=0.5)
c58 = frn(JP, 0.0, 1.05, -0.16, 1.67)
j58.look(target(NL, c58[0], c58[1], 1.64, 'tg_c58'), [(f0, 0.7), (f1, 0.7)])
face(j58, f0, 'smile')
fill('j58_fill', NL, (JP[0] - 1.6, JP[1] - 2.4, 1.9), (JP[0], JP[1], 1.6), 260, 2.0)
cam(sh, c58, frn(JP, 0.0, 0.95, -0.12, 1.68), hp(j58, f0 + 8), hh=0.5, fstop=2.8, ease=0.3)
# 59  ...was for his dad (from behind: the number 1, both hands to the sky; the camera rises)
sh = S(59, 34, GR, 'sunN')
f0, f1 = C[59]
k59 = sky('sz', f0, f1, CE2, mates=0)
cam(sh, (CE2[0] - 0.35, CE2[1] + 2.5, 1.25), (CE2[0] - 0.28, CE2[1] + 2.9, 1.05), (CE2[0], CE2[1], 1.75), (CE2[0], CE2[1], 2.25), hh=0.6, fstop=5.6, ease=0.2)

# =================================================================== blinks, output (same tail as the Vardy video)
_tail = _vs[_vs.index('# =================================================================== blinks (after every expression key), output'):]
_tail = _tail.replace("'progress_v_%s.txt'", "'progress_al_%s.txt'").replace("'VARDY_BUILT frames'", "'ALISSON_BUILT frames'")
exec(compile(_tail, 'vardy_sc_tail', 'exec'))
