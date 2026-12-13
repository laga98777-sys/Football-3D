# Robertson video - scene i kadrovi (izvrsava se iz robertson.py, u istom prostoru imena)
# Pravila: bez natpisa, niko ne prolazi kroz nista, likovi ostri, udarac i gol se ne prikazuju.
# Kamera (uzor od 9. 12.): sirok objektiv blizu lika, dugi kadrovi, kamera preleti s lica na predmet i nazad (fly).
import sets2, svijet
importlib.reload(sets2); importlib.reload(svijet)
_vs = open(os.path.join(BASE, 'videi', 'vardy', 'vardy_sc.py'), encoding='utf-8').read()
exec(compile(_vs[:_vs.index('CUTS = [')], 'vardy_sc_head', 'exec'))                      # sun, fill, plight
_ks = open(os.path.join(BASE, 'videi', 'kanu', 'kanu_sc.py'), encoding='utf-8').read()
exec(compile(_ks[_ks.index('def fa_cup(name):'):_ks.index('def clipboard(')], 'kanu_cup', 'exec'))

CUTS = [0.00, 3.32, 5.42, 8.40, 11.52, 13.00, 14.72, 17.00, 18.04, 20.64, 24.50, 30.50, 31.64, 34.30, 36.72, 39.58, 40.84, 43.52,
        45.48, 47.72, 50.56, 52.94, 54.50, 57.00, 59.24]
CF = [F(t) for t in CUTS] + [END + 1]
C = {i + 1: (CF[i], CF[i + 1]) for i in range(len(CUTS))}
BGS = {}                                                    # world strength per shot (default 0.22 = outdoors)
for _i in (1, 4, 6, 11, 15, 16):
    BGS[_i] = 0.03                                          # interiors without a view
for _i in (5, 20):
    BGS[_i] = 0.30                                          # tunnel
for _i in (9, 10, 13, 24):
    BGS[_i] = float(os.environ.get('B_KANBG', '0.9'))       # office: the pitches through the window
NIGHT, EVENING = set(), set()
exec(compile(_vs[_vs.index('def use(name):'):_vs.index('# =================================================================== SETS')], 'vardy_sc_fn', 'exec'))
EX = EXL * 3
sets2.sky(strength=0.22, sun_obj=SUN)
SUN.data.energy = 0.0


def fly(sh, segs, hh=1.0, fstop=5.6):
    """one long take: inside each segment (ta, tb, cam0, cam1, tgt0, tgt1; seconds) the camera drifts,
    between two segments it whips across in a few frames"""
    ox, oy = sh.o
    w = lambda p: (p[0] + ox, p[1] + oy, p[2])
    with interp('LINEAR'):
        for k, (ta, tb, c0, c1, g0, g1) in enumerate(segs):
            fa = sh.f0 if k == 0 else F(ta)
            fb = sh.f1 if k == len(segs) - 1 else F(tb)
            key(sh.cam, 'location', fa, w(c0)); key(sh.cam, 'location', fb, w(c1))
            key(sh.tgt, 'location', fa, w(g0)); key(sh.tgt, 'location', fb, w(g1))
    sh.c0, sh.c1, sh.t0, sh.t1 = w(segs[0][2]), w(segs[-1][3]), w(segs[0][4]), w(segs[-1][5])
    glatko.dof(sh, fstop)
    glatko.handheld(sh, hh, sh.idx)
    return sh


def loc(a, f, bone, dz=0.0):
    a._ev(int(f))
    p = a.arm.matrix_world @ a.bone(bone).head
    return (p.x - a.S.o[0], p.y - a.S.o[1], p.z + dz)


def hold(a, f0, f1, obj, width, dist=0.30, up=0.24, tilt=0.45, sheet=None):
    """both hands hold a flat thing (phone, sheet of paper) over the lap; returns its centre in set coordinates"""
    fw, lf = dirs(a.state['heading'])
    a._ev(int(f0 + 2))
    pel = a.arm.matrix_world @ a.bone('Pelvis').head
    c = pel + fw * dist + Vector((0, 0, up))
    Y = (fw * tilt + Vector((0, 0, 1 - tilt * 0.5))).normalized()
    Z = (-fw * (1 - tilt * 0.5) + Vector((0, 0, tilt))).normalized()
    X = Y.cross(Z).normalized()
    Z = X.cross(Y)
    for side, sg in (('R', -1), ('L', 1)):
        if sheet:
            # a sheet of paper: each hand takes a lower side edge, fingers under the sheet, thumb on the edge
            a.reach(side, f0 - 2, f1 + 2, tuple(c + lf * (sg * (width / 2 + sheet[1])) - Y * sheet[0] - Z * sheet[2]),
                    pole=tuple(lf * (sg * 0.7) + Vector((0, 0, -1))), hand_dir=tuple(Y * 0.45 - lf * (sg * 0.9)), hand_up=tuple(Y), curl=sheet[3])
        else:
            a.reach(side, f0 - 2, f1 + 2, tuple(c + lf * (sg * (width / 2 + 0.025)) - fw * 0.02 - Vector((0, 0, 0.02))),
                    pole=tuple(lf * (sg * 0.7) + Vector((0, 0, -1))), hand_dir=tuple(fw * 0.85 - lf * (sg * 0.5)), hand_up=(0, 0, 1), curl=0.75)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    M.translation = c
    a.grip(obj, 'R Hand', M, frame=int(f0 + 2))
    show_between(obj, a.f0, a.f1)
    return (c.x - a.S.o[0], c.y - a.S.o[1], c.z)


def smartphone(name, glow=3.0):
    e = empty(name)
    box(name + '_b', (0.072, 0.150, 0.008), (0, 0, 0), mat('sphone', (0.03, 0.03, 0.035), rough=0.35), e, bevel=0.003)
    box(name + '_s', (0.064, 0.138, 0.001), (0, 0, 0.0045), mat('sphonescr', (0.62, 0.74, 0.95), emit=glow), e, bevel=0)
    many(name + '_l', [(-0.008, 0.040 - k * 0.016, 0.0052, 0.040, 0.006, 0.0006) for k in range(3)], mat('sphonebar', (0.30, 0.36, 0.48), emit=glow * 0.5), e)
    return e


def ear_phone(a, f0, f1):
    """right hand holds a desk-phone handset at the right ear (sitting)"""
    fw, lf = dirs(a.state['heading'])
    fm = int((f0 + f1) // 2)
    a._ev(fm)
    H = a.arm.matrix_world @ a.bone('Head').head
    p = H - lf * 0.105 + Vector((0, 0, 0.0)) + fw * 0.045
    a.reach('R', f0 - 2, f1 + 2, tuple(p), pole=tuple(-lf * 0.4 + Vector((0, 0, -1)) + fw * 0.2), hand_dir=tuple(Vector((0, 0, 1)) - fw * 0.25),
            hand_up=tuple(fw), curl=0.95)
    hs = sets.handset(None, (0, 0, 0), None)
    show_between(hs, a.f0, a.f1)
    a._ev(fm)
    a.grip(hs, 'R Hand', a.ear_matrix('R', 0.20, out=0.03))
    return hs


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

f3d.collection('set_svl')                                   # Hull's dressing room
SVL = Set('svl', (4700, 0))
sets2.svlacionica(SVL, shirt='E8900E', trim='151515', empty_bays=(6,))
f3d.collection('set_svg')                                   # the academy dressing room (green shirts)
SVG = Set('svg', (5000, 0))
sets2.svlacionica(SVG, shirt='1E7A3C', trim='F0F0EC', empty_bays=(6,))
SEATX = 0.335

f3d.collection('set_kan')
KAN = Set('kan', (5400, 0))
sets2.kancelarija(KAN, sky_on=False, cams=False)
DPH = (0.46, 1.70)                                          # the desk phone (set coordinates; his right hand side)
dphone, dhandset = sets.desk_phone(KAN.root, (DPH[0], DPH[1], 0.782), 2.9)
show_between(dhandset, C[11][0], END + 2)                   # while he works the handset is at his ear
GCH = (0.0, 2.95)                                           # a chair for the visitor
m_gch = sets2.wood('gchair', '5A3A22', 'XY', False, rough=0.5)
box('gch_seat', (0.46, 0.46, 0.05), (GCH[0], GCH[1], 0.455), sets2.cloth('gch_cloth', (0.16, 0.17, 0.20)), KAN.root, bevel=0.015)
box('gch_back', (0.44, 0.05, 0.50), (GCH[0], GCH[1] + 0.235, 0.78), m_gch, KAN.root, bevel=0.01)
many('gch_legs', [(GCH[0] + sx * 0.20, GCH[1] + sy * 0.20, 0.215, 0.04, 0.04, 0.43) for sx in (-1, 1) for sy in (-1, 1)], m_gch, KAN.root)

# ---------------------------------------------------------------- the family living room (evening)
f3d.collection('set_home')
HOME = Set('home', (6200, 0))
r = HOME.root
m_hw = mat('homewall', (0.78, 0.74, 0.68), rough=0.9)
box('hfloor', (7.4, 6.4, 0.06), (0, 0.4, -0.03), pbr('wood_floor', tile=2.0, fallback=(0.42, 0.30, 0.20)), r, bevel=0)
box('hback', (7.4, 0.15, 3.0), (0, 3.5, 1.5), m_hw, r, bevel=0)
box('hfront', (7.4, 0.15, 3.0), (0, -2.7, 1.5), m_hw, r, bevel=0)
box('hleft', (0.15, 6.4, 3.0), (-3.6, 0.4, 1.5), m_hw, r, bevel=0)
box('hright', (0.15, 6.4, 3.0), (3.6, 0.4, 1.5), m_hw, r, bevel=0)
box('hceil', (7.4, 6.4, 0.1), (0, 0.4, 3.05), mat('drceil', (0.86, 0.86, 0.84), rough=0.9), r, bevel=0)
box('hskirt', (7.4, 0.04, 0.12), (0, 3.41, 0.06), mat('skirtw', (0.92, 0.91, 0.88), rough=0.5), r, bevel=0)
m_sofa = sets2.cloth('sofagrey', (0.26, 0.30, 0.36))
SOFA = (0.0, 0.85)
box('sofaseat', (2.3, 0.85, 0.50), (0, 1.0, 0.25), m_sofa, r, bevel=0.05)
box('sofaback', (2.3, 0.25, 1.0), (0, 1.52, 0.50), m_sofa, r, bevel=0.06)
for sx in (-1, 1):
    box('sofaarm', (0.22, 0.95, 0.68), (sx * 1.26, 1.07, 0.34), m_sofa, r, bevel=0.06)
    box('sofacush', (0.40, 0.14, 0.40), (sx * 0.92, 1.36, 0.74), sets2.cloth('cush%d' % sx, (0.62, 0.36, 0.14) if sx < 0 else (0.80, 0.74, 0.62)), r, bevel=0.06, rot=(-0.25, 0, 0))
m_oak = sets2.wood('homeoak', '8A5E38', 'XY', False, rough=0.5)
box('tvunit', (1.9, 0.42, 0.45), (0, -2.35, 0.225), m_oak, r, bevel=0.01)
box('tvbody', (1.42, 0.05, 0.82), (0, -2.38, 1.02), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), r, bevel=0.01)
box('tvfoot', (0.5, 0.2, 0.06), (0, -2.38, 0.50), mat('tvblack', (0.015, 0.015, 0.018), rough=0.3), r, bevel=0)
STAB = (1.75, 1.0)
box('stab', (0.5, 0.5, 0.04), (STAB[0], STAB[1], 0.56), m_oak, r, bevel=0.01)
many('stablegs', [(STAB[0] + sx * 0.2, STAB[1] + sy * 0.2, 0.27, 0.04, 0.04, 0.54) for sx in (-1, 1) for sy in (-1, 1)], m_oak, r)
cyl('stlampb', 0.07, 0.03, (STAB[0] + 0.12, STAB[1] + 0.14, 0.595), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=16)
cyl('stlampp', 0.012, 0.30, (STAB[0] + 0.12, STAB[1] + 0.14, 0.74), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=8)
cyl('stlamps', 0.13, 0.20, (STAB[0] + 0.12, STAB[1] + 0.14, 0.97), mat('shadecream', (1.0, 0.84, 0.60), emit=1.6), r, r2=0.09, seg=20)
WIN = (-1.9, 3.42)
box('hwinf', (1.7, 0.06, 1.5), (WIN[0], WIN[1], 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('hwin', (1.5, 0.07, 1.3), (WIN[0], WIN[1] - 0.005, 1.65), mat('windusk', (0.20, 0.30, 0.55), emit=0.9), r, bevel=0)
box('hwinbar', (0.05, 0.08, 1.3), (WIN[0], WIN[1] - 0.01, 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
box('hwinbar2', (1.5, 0.08, 0.05), (WIN[0], WIN[1] - 0.01, 1.65), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
for sx in (-1, 1):
    box('hcurt', (0.34, 0.08, 1.9), (WIN[0] + sx * 0.98, WIN[1] - 0.06, 1.55), sets2.cloth('curtain', (0.60, 0.52, 0.40)), r, bevel=0.03)
box('hpicf', (0.9, 0.03, 0.65), (1.6, 3.41, 1.75), m_oak, r, bevel=0.01)
box('hpic', (0.8, 0.035, 0.55), (1.6, 3.405, 1.75), mat('hpic', (0.20, 0.42, 0.30), rough=0.7), r, bevel=0)
cyl('flamp', 0.025, 1.5, (-3.25, 1.5, 0.75), mat('brass', (0.75, 0.55, 0.18), metal=0.8, rough=0.3), r, seg=10)
cyl('flampsh', 0.22, 0.30, (-3.25, 1.5, 1.62), mat('shadeglow', (1.0, 0.80, 0.52), emit=2.0), r, r2=0.15, seg=20)
box('rug', (2.8, 2.0, 0.012), (0, -0.5, 0.006), pbr('carpet', tile=1.0, tint=(0.62, 0.52, 0.42), fallback=(0.55, 0.50, 0.42)), r, bevel=0)
box('bookcase', (1.2, 0.32, 1.9), (2.6, 3.26, 0.95), m_oak, r, bevel=0.01)
many('books', [(2.1 + k * 0.085, 3.08, 0.45 + (k % 4) * 0.42, 0.07, 0.03, 0.26 + (k % 3) * 0.03) for k in range(12)], mat('books', (0.45, 0.16, 0.12), rough=0.7), r)
LAP = (0.0, -0.35)
box('ctab', (1.1, 0.6, 0.05), (LAP[0], LAP[1], 0.42), m_oak, r, bevel=0.01)
many('ctablegs', [(LAP[0] + sx * 0.48, LAP[1] + sy * 0.24, 0.20, 0.05, 0.05, 0.40) for sx in (-1, 1) for sy in (-1, 1)], m_oak, r)
f3d.area('hd1', HOME.p(0.3, -1.6, 2.2), 260, 3.5, target=HOME.p(0.0, 0.8, 1.0), color=(1.0, 0.84, 0.66))
f3d.area('hd2', HOME.p(-2.2, -0.8, 1.8), 60, 3.0, target=HOME.p(0.0, 0.8, 1.1), color=(1.0, 0.80, 0.56)).data.use_shadow = False
f3d.area('hd3', HOME.p(2.2, -0.8, 1.6), 50, 3.0, target=HOME.p(0.0, 0.8, 1.1), color=(1.0, 0.86, 0.70)).data.use_shadow = False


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


JOY = ('cheer_02', 'cheer_04', 'cheer_01', 'claphands_01', 'cheer_02', 'cheer_03')
CLAP = ('claphands_01', 'cheer_02', 'claphands_01', 'idle_neutral_02', 'claphands_01')
YEL_ = (0.95, 0.80, 0.10)


def home_sit(pre, f0, f1, actor='rhome', x=0.0):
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


def cup_hold(pre, S_, actor, f0, f1, xy, cz, t, sun_fill=True):
    """he faces +Y with the cup in both hands (the camera stands on the +Y side); cz(frame) = height of the cup's foot"""
    a = A(pre, actor, S_, f0, f1)
    a.at(f0, xy[0], xy[1], PI); a.play('idle_neutral_02', f0 - 30, f1 + 10)
    cu = fa_cup(pre + 'cup'); cs = empty(pre + 'cup_s'); cu.parent = cs; show_between(cs, f0, f1)
    for fr in range(f0 - 2, f1 + 3, 3):
        key(cu, 'location', fr, S_.p(xy[0], xy[1] + 0.06, cz(fr)))
    for side, sg in (('R', 1), ('L', -1)):
        cup_grip(a, side, sg, f0 - 2, f1 + 1, lambda fr: S_.p(xy[0], xy[1] + 0.06, cz(fr)), t, (sg * 0.9, 0.3, -0.3))
    return a


def mates_joy(pre, S_, f0, f1, xy, kit, hd=PI):
    out = []
    for k_, (dx_, dy_, cl_) in enumerate(((-1.15, -0.45, 'cheer_02'), (1.2, -0.9, 'claphands_01'), (-2.1, -1.1, 'cheer_04'), (2.15, -1.0, 'cheer_01'), (0.1, -1.5, 'cheer_03'))):
        m_ = stand('%s%d' % (pre, k_), EX[(k_ * 2 + 1) % len(EX)], S_, f0, f1, xy[0] + dx_, xy[1] + dy_, hd, cl_, pre=25 + k_ * 17, kit=kit)
        lice.expr(m_, f0, 'joy')
        out.append(m_)
    return out


# =================================================================== 1  At eighteen, I tweeted that life was rubbish and I needed a job
f3d.collection('act_tw1')
a0, a1 = C[1]
t1 = home_sit('tw1', a0, a1)
ph1 = smartphone('tw1_ph')
pc1 = hold(t1, a0, a1, ph1, 0.072)
tg1 = target(HOME, pc1[0], pc1[1], pc1[2], 'tg_tw1')
t1.look(tg1, [(a0, 0.55), (a1, 0.55)])
face(t1, a0, 'sad')
f3d.area('tw1_glow', HOME.p(pc1[0], pc1[1] + 0.05, pc1[2] + 0.06), 6, 0.12, target=HOME.p(0.0, 0.95, 1.15), color=(0.70, 0.82, 1.0)).data.use_shadow = False
h1 = hp(t1, a0 + 10)
sh = S(1, 62, HOME, 'act_tw1')
fly(sh, [(0.00, 1.15, (0.42, -0.02, h1[2] - 0.08), (0.36, 0.04, h1[2] - 0.06), h1, h1),
         (1.35, 2.25, (-0.44, 1.18, h1[2] + 0.22), (-0.40, 1.14, h1[2] + 0.20), pc1, pc1),
         (2.45, 3.32, (-0.34, 0.02, h1[2] - 0.18), (-0.28, 0.08, h1[2] - 0.14), h1, h1)], hh=0.8, fstop=4.0)

# =================================================================== 2  Seven years later, I lifted the Champions League
f3d.collection('act_lift')
a0, a1 = C[2]
LX = (0.0, -30.0)
l2 = cup_hold('lf2', STB, 'rliv', a0, a1, LX, lambda fr: float(os.environ.get('R_LIFTZ', '1.78')) + 0.03 * math.sin((fr - C[2][0]) * 0.20), 2.6)
l2.look(target(STB, LX[0], LX[1] + 0.6, 2.5, 'tg_lf2'), [(a0, 0.4), (a1, 0.4)])
face(l2, a0, 'joy')
mates_joy('lf2m', STB, a0, a1, LX, 'liv')
fill('lf2_fill', STB, (LX[0] + 1.4, LX[1] + 2.6, 1.2), (LX[0], LX[1], 1.8), 260, 2.0)
sh = S(2, 62, STB, 'act_lift', 'sunC')
cam(sh, (LX[0] + 0.55, LX[1] + 1.65, 0.80), (LX[0] + 0.35, LX[1] + 1.35, 1.00), (LX[0], LX[1], 1.70), (LX[0], LX[1] + 0.03, 1.95), hh=1.3, fstop=6.5, ease=0.0)
glatko.punch(sh, F(4.20), amount=1.07)

# =================================================================== 3  I grew up in Glasgow, and all I wanted was to play for Celtic
sh = S(3, 58, STC, 'sunA')
f0, f1 = C[3]
P3 = (-8.0, -30.0)
b3 = stand('by3', 'r15', STC, f0, f1, P3[0], P3[1], 0.0, 'idle_look_around_01')
face(b3, f0, 'smile', 0.7)
ball(STC, f0, f1, P3[0] + 0.14, P3[1] - 0.40)
for k_, (dx_, dy_) in enumerate(((-2.6, 6.0), (2.2, 8.5))):
    a_ = A('by3m%d' % k_, EX[k_ * 2 + 1], STC, f0, f1, 'cel', 0.90)
    go(a_, f0 - 8, f1 + 12, (P3[0] + dx_ - 3.0, P3[1] + dy_), (1, 0.05), 'run_slow_01', offset=7 + k_ * 9)
fill('by3_fill', STC, (P3[0] - 1.6, P3[1] - 2.4, 1.6), (P3[0], P3[1], 1.3), 200, 2.0)
hb3 = hp(b3, f1 - 10)
cam(sh, (P3[0] + 0.40, P3[1] - 1.45, 0.22), (P3[0] + 0.30, P3[1] - 1.20, 1.00), (P3[0] + 0.12, P3[1] - 0.35, 0.16), hb3, hh=1.0, fstop=5.6, ease=0.2)

# =================================================================== 4  Then, at fifteen, they sat me down. They said I was too small
f3d.collection('act_small')
a0, a1 = C[4]
b4 = A('sm4b', 'r15', SVG, a0, a1)
b4.at(a0, SEATX, -0.30, 0.0)
b4.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
CO4 = (SEATX + 0.18, -1.70)
c4 = stand('sm4c', 'rcoach', SVG, a0, a1, CO4[0], CO4[1], PI, 'gestic_shrug_02')
hc4 = hp(c4, a0 + 20)
hb4 = hp(b4, a1 - 14)
c4.look(target(SVG, hb4[0], hb4[1], hb4[2], 'tg_sm4c'), [(a0, 0.5), (a1, 0.5)])
chat(c4, a0 + 2, a1 - 2, 'stern', 'talk', step=5)
b4.look(target(SVG, hc4[0], hc4[1], hc4[2], 'tg_sm4b'), [(a0, 0.5), (F(10.5), 0.5), (F(11.0), 0.0)])
b4.look(target(SVG, SEATX + 0.1, -1.2, 0.1, 'tg_sm4f'), [(a0, 0.0), (F(10.5), 0.0), (F(11.1), 0.6), (a1, 0.6)])
face(b4, a0, 'surprised_shut', 0.5); face(b4, F(10.4), 'sad'); face(b4, F(11.1), 'sad', 0.8)
fill('sm4_fill', SVG, (SEATX + 1.1, -2.3, 1.6), (SEATX, -0.3, 1.1), 110, 1.2)
fill('sm4_fill2', SVG, (SEATX - 1.2, -0.6, 1.7), (CO4[0], CO4[1], 1.6), 90, 1.2)
sh = S(4, 60, SVG, 'act_small')
fly(sh, [(8.40, 10.25, (SEATX - 0.46, -0.72, 1.20), (SEATX - 0.42, -0.82, 1.24), hc4, hc4),
         (10.45, 11.52, (SEATX + 0.66, -1.22, 0.98), (SEATX + 0.52, -1.05, 1.00), hb4, hb4)], hh=0.8, fstop=4.0)

# =================================================================== 5  And just like that, I was out
f3d.collection('act_out')
a0, a1 = C[5]
b5 = A('ou5', 'r15', TUN, a0, a1)
p5 = go(b5, a0 - 8, a1 + 12, (0.1, 1.3), (0, 1), 'walk_slow_01')
b5.look(target(TUN, 0.1, 9.0, 0.2, 'tg_ou5'), [(a0, 0.35), (a1, 0.35)])
face(b5, a0, 'sad')
fill('ou5_fill', TUN, (-0.6, 8.0, 1.9), (0.1, 3.5, 1.4), 70, 1.0)
sh = S(5, 46, TUN, 'act_out', 'sunA')
cam(sh, (0.50, 6.4, 1.05), (0.45, 5.9, 1.10), (0.1, 2.2, 1.10), (0.1, 3.0, 1.15), hh=1.0, fstop=5.6, ease=0.0)

# =================================================================== 6  I asked my parents for one more year
f3d.collection('act_dad')
a0, a1 = C[6]
s6 = home_sit('dd6s', a0, a1, 'rhome', -0.52)
d6 = home_sit('dd6d', a0, a1, 'rdad', 0.55)
hs6 = hp(s6, a0 + 10); hd6 = hp(d6, a1 - 8)
s6.look(target(HOME, hd6[0], hd6[1] - 0.3, hd6[2], 'tg_dd6s'), [(a0, 0.5), (a1, 0.5)])
d6.look(target(HOME, hs6[0], hs6[1] - 0.3, hs6[2], 'tg_dd6d'), [(a0, 0.5), (a1, 0.5)])
chat(s6, a0 + 1, F(14.0), 'sad', 'talk', step=5)
face(d6, a0, 'stern', 0.4); face(d6, F(14.0), 'neutral'); face(d6, F(14.3), 'smile', 0.8)
sh = S(6, 60, HOME, 'act_dad')
fly(sh, [(13.00, 13.85, (0.12, -0.02, 0.98), (0.08, 0.04, 1.00), hs6, hs6),
         (14.02, 14.72, (-0.10, 0.00, 1.00), (-0.06, 0.06, 1.02), hd6, hd6)], hh=0.8, fstop=4.0)

# =================================================================== 7-8  So I joined Queen's Park, an amateur club. Nobody got paid there
f3d.collection('act_qp')
a0, a1 = C[7]
q7 = A('qp7', 'rqp', STC, a0, a1)
p7 = go(q7, a0 - 8, a1 + 12, (-9.0, -22.0), (1, 0.04), 'run_neutral_01')
face(q7, a0, 'stern', 0.5)
bl7 = sets.ball(STC, (0, 0, 0.11)); show_between(bl7, a0, a1)
with interp('LINEAR'):
    for fr in range(a0 - 2, a1 + 4, 3):
        key(bl7, 'location', fr, STC.p(p7(fr)[0] + 0.95 + 0.25 * math.sin(fr * 0.5), p7(fr)[1] - 0.22, 0.11))
        key(bl7, 'rotation_euler', fr, (0, (fr - a0) * 0.5, 0))
for k in range(8):
    cyl('cone7_%d' % k, 0.11, 0.26, STC.p(-6.0 + k * 2.4, -20.6 + (k % 2) * 0.5, 0.13), mat('cone', (0.95, 0.42, 0.06), rough=0.5), None, r2=0.025, seg=16)
for k_, (dx_, dy_) in enumerate(((-3.2, 1.9), (-5.6, 3.3))):
    a_ = A('qp7m%d' % k_, EX[k_ * 3 + 2], STC, a0, a1, 'qp')
    go(a_, a0 - 8, a1 + 12, (-9.0 + dx_, -22.0 + dy_), (1, 0.04), 'run_slow_01', offset=5 + k_ * 9)
sh = S(7, 60, STC, 'act_qp', 'sunA')
track(sh, p7, (2.3, -2.6, 0.50), (1.9, -2.2, 0.62), 1.05, hh=1.6, fstop=6.5)
sh = S(8, 58, STC, 'sunA')
f0, f1 = C[8]
P8 = (4.0, -24.0)
q8 = stand('qp8', 'rqp', STC, f0, f1, P8[0], P8[1], 0.0, 'gestic_shrug_01', pre=14)
face(q8, f0, 'sad', 0.7)
lineup('qp8m', STC, f0, f1, [(P8[0] - 1.9, P8[1] + 2.4, 0.3), (P8[0] + 1.7, P8[1] + 3.2, -0.2)], 'qp')
fill('qp8_fill', STC, (P8[0] - 1.6, P8[1] - 2.4, 1.8), (P8[0], P8[1], 1.6), 200, 2.0)
cam(sh, frn(P8, 0.0, 1.05, 0.30, 1.30), frn(P8, 0.0, 0.85, 0.20, 1.40), hp(q8, f0 + 12), hh=0.9, fstop=4.0)

# =================================================================== 9-10  So I took a job at Hampden Park... I sat at a desk and answered the phones. People called to book tickets...
f3d.collection('act_job')
a0, a1 = C[9][0], C[10][1]
CHR = (0.0, 1.07)
j9 = A('jb9', 'rwork', KAN, a0, a1)
j9.at(a0, CHR[0], CHR[1], PI, z=float(os.environ.get('R_CHZ', '0.08')))
j9.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
ear_phone(j9, a0, a1)
chat(j9, a0 + 4, a1 - 3, 'neutral', 'talk', step=6)
hj = hp(j9, C[10][0] + 10)
PB = (DPH[0], DPH[1], 0.83)
sh = S(9, 60, KAN, 'act_job')
fly(sh, [(18.04, 19.00, (0.98, 3.55, 1.52), (0.92, 3.45, 1.50), (-1.6, -40.0, 1.0), (-1.6, -40.0, 1.0)),
         (19.22, 20.64, (0.80, 2.95, hj[2] + 0.04), (0.70, 2.80, hj[2] + 0.02), hj, hj)], hh=0.9, fstop=5.6)
sh = S(10, 58, KAN, 'act_job')
fly(sh, [(20.64, 22.30, (-0.52, 2.45, hj[2] - 0.02), (-0.44, 2.36, hj[2] - 0.02), hj, hj),
         (22.50, 23.50, (0.22, 2.32, 1.14), (0.28, 2.24, 1.10), PB, PB),
         (23.70, 24.50, (0.64, 2.52, hj[2]), (0.58, 2.44, hj[2]), hj, hj)], hh=0.8, fstop=4.0)

# =================================================================== 11  One evening I picked up my phone and typed it. Life at this age is rubbish with no money. Need a job. I thought I was finished
f3d.collection('act_tw2')
a0, a1 = C[11]
t2 = home_sit('tw2', a0, a1)
ph2 = smartphone('tw2_ph')
pc2 = hold(t2, a0, a1, ph2, 0.072)
t2.look(target(HOME, pc2[0], pc2[1], pc2[2], 'tg_tw2'), [(a0, 0.55), (F(29.45), 0.55), (F(29.8), 0.0)])
t2.look(target(HOME, 0.9, -1.8, 1.4, 'tg_tw2w'), [(a0, 0.0), (F(29.45), 0.0), (F(29.9), 0.3), (a1, 0.3)])
face(t2, a0, 'stern', 0.4); face(t2, F(26.5), 'sad'); face(t2, F(29.5), 'sad'); face(t2, F(29.9), 'sad', 0.8)
f3d.area('tw2_glow', HOME.p(pc2[0], pc2[1] + 0.05, pc2[2] + 0.06), 6, 0.12, target=HOME.p(0.0, 0.95, 1.15), color=(0.70, 0.82, 1.0)).data.use_shadow = False
h2 = hp(t2, a0 + 30)
sh = S(11, 62, HOME, 'act_tw2')
fly(sh, [(24.50, 26.30, (-0.46, 1.20, h2[2] + 0.24), (-0.40, 1.14, h2[2] + 0.20), pc2, pc2),
         (26.52, 28.62, (0.34, 0.00, h2[2] - 0.10), (0.24, 0.10, h2[2] - 0.06), h2, h2),
         (28.80, 29.45, (-0.10, 0.34, h2[2] - 0.03), (-0.08, 0.40, h2[2] - 0.02), h2, h2),
         (29.62, 30.50, (0.20, 0.22, h2[2] - 0.02), (0.14, 0.30, h2[2]), h2, h2)], hh=0.8, fstop=4.0)
glatko.punch(sh, F(28.80) + 2, amount=1.06)

# =================================================================== 12  But I kept playing
sh = S(12, 60, STC, 'sunA')
f0, f1 = C[12]
q12 = A('qp12', 'rqp', STC, f0, f1)
p12 = go(q12, f0 - 8, f1 + 12, (6.0, -14.0), (0, -1), 'run_fast_01')
face(q12, f0, 'stern')
track(sh, p12, (0.75, -3.6, 0.45), (0.55, -3.0, 0.55), 1.25, hh=1.8, fstop=6.5)

# =================================================================== 13  A year later, Dundee United gave me a real contract
f3d.collection('act_sign')
a0, a1 = C[13]
g13 = A('sg13', 'rdu', KAN, a0, a1)
g13.at(a0, GCH[0], GCH[1], 0.0, z=0.0)
g13.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
pp13 = empty('sg13_pp')
box('sg13_sheet', (0.21, 0.297, 0.002), (0, 0, 0), mat('contract', (0.95, 0.94, 0.90), rough=0.8), pp13, bevel=0)
many('sg13_lines', [(0.0, 0.11 - k * 0.018, 0.0016, 0.16, 0.005, 0.0006) for k in range(11)], mat('newsgrey', (0.36, 0.36, 0.36), rough=0.8), pp13)
box('sg13_head', (0.10, 0.012, 0.0006), (-0.03, 0.132, 0.0016), mat('newsink', (0.05, 0.05, 0.055), rough=0.8), pp13, bevel=0)
pc13 = hold(g13, a0, a1, pp13, 0.21, dist=0.34, up=0.26, sheet=tuple(float(v) for v in os.environ.get('R_SHEET', '0.07,0.02,0.06,0.0').split(',')))
g13.look(target(KAN, pc13[0], pc13[1], pc13[2], 'tg_sg13'), [(a0, 0.5), (F(33.0), 0.5), (F(33.4), 0.0)])
m13 = A('sg13m', 'rboss', KAN, a0, a1)
m13.at(a0, CHR[0], CHR[1], PI, z=float(os.environ.get('R_CHZ', '0.08')))
m13.play('sit_table_idle_neutral_01', a0 - 30, a1 + 10)
face(m13, a0, 'smile', 0.7)
hm13 = hp(m13, a0 + 20)
g13.look(target(KAN, hm13[0], hm13[1], hm13[2], 'tg_sg13m'), [(a0, 0.0), (F(33.0), 0.0), (F(33.5), 0.5), (a1, 0.5)])
face(g13, a0, 'surprised_shut', 0.4); face(g13, F(32.6), 'smile'); face(g13, F(33.4), 'joy')
hg13 = hp(g13, F(33.6))
fill('sg13_fill', KAN, (0.9, 2.0, 1.7), (GCH[0], GCH[1], 1.2), 90, 1.2)
bpy.data.lights['sg13_fill'].use_shadow = False
sh = S(13, 60, KAN, 'act_sign')
fly(sh, [(31.64, 32.90, (0.58, 3.36, hg13[2] + 0.22), (0.54, 3.30, hg13[2] + 0.18), pc13, pc13),
         (33.10, 34.30, (0.50, 2.34, hg13[2] - 0.06), (0.42, 2.40, hg13[2] - 0.04), hg13, hg13)], hh=0.8, fstop=4.0)

# =================================================================== 14  One season after that, Hull City took me to England
sh = S(14, 58, STA, 'sunA')
f0, f1 = C[14]
u14 = A('hl14', 'rhull', STA, f0, f1)
p14 = go(u14, f0 - 8, f1 + 12, (-2.0, -24.0), (0, -1), 'walk_neutral_01')
face(u14, f0, 'stern', 0.6)
for k_, (dx_, dy_) in enumerate(((-1.2, 1.5), (1.25, 1.9), (0.1, 3.4))):
    a_ = A('hl14m%d' % k_, EX[k_ * 2], STA, f0, f1, 'hull')
    go(a_, f0 - 8, f1 + 12, (-2.0 + dx_, -24.0 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
track(sh, p14, (0.55, -2.5, 0.80), (0.42, -2.1, 0.90), 1.40, hh=1.3, fstop=6.5)

# =================================================================== 15-16  We got relegated. Twice. I thought the top had passed me by. Then Liverpool called
f3d.collection('act_rel')
a0, a1 = C[15][0], C[16][1]
PHB = (SEATX + 0.46, -0.30, 0.468)                          # the phone on the bench beside him
u15 = A('rl15', 'rhull', SVL, a0, a1)
u15.at(a0, SEATX, -0.30, 0.0)
u15.play('sit_chair_idle_neutral_01', a0 - 40, a1 + 10)
u15.look(target(SVL, SEATX, -1.3, 0.1, 'tg_rl15'), [(a0, 0.6), (F(39.7), 0.6), (F(40.0), 0.0)])
u15.look(target(SVL, PHB[0] + 0.1, PHB[1] - 0.2, PHB[2], 'tg_rl15p'), [(a0, 0.0), (F(39.7), 0.0), (F(40.05), 0.55), (a1, 0.55)])
face(u15, a0, 'sad'); face(u15, F(39.6), 'sad'); face(u15, F(40.1), 'surprised_shut', 0.7)
m15 = A('rl15m', EX[4], SVL, a0, a1, 'hull')
m15.at(a0, SEATX - 1.9, -0.30, 0.0)
m15.play('sit_chair_idle_look_around', a0 - 60, a1 + 10)
lice.expr(m15, a0, 'sad')
ph15 = smartphone('rl15_ph', glow=0.0)
ph15.location = SVL.p(*PHB); ph15.rotation_euler = (0, 0, 0.4)
PHG = box('rl15_glow', (0.064, 0.138, 0.001), (0, 0, 0.0052), mat('sphoneon', (0.70, 0.86, 1.0), emit=5.0), ph15, bevel=0)
show_between(PHG, C[16][0], a1 + 2)
with interp('LINEAR'):
    for k_, fr in enumerate(range(C[16][0] - 2, a1 + 3, 2)):
        key(ph15, 'location', fr, SVL.p(PHB[0] + (0.004 if k_ % 2 else -0.004), PHB[1], PHB[2]))
        key(ph15, 'rotation_euler', fr, (0, 0, 0.4 + (0.035 if k_ % 2 else -0.035)))
fill('rl15_fill', SVL, (SEATX + 1.0, -2.2, 1.5), (SEATX, -0.3, 1.2), 110, 1.2)
hu15 = hp(u15, C[15][0] + 30)
sh = S(15, 60, SVL, 'act_rel')
fly(sh, [(36.72, 38.00, (SEATX + 0.52, -1.62, 0.24), (SEATX + 0.46, -1.36, hu15[2] - 0.08), (SEATX, -0.62, 0.10), hu15),
         (38.20, 39.58, (SEATX - 0.20, -1.25, hu15[2] - 0.10), (SEATX - 0.14, -1.02, hu15[2] - 0.08), hu15, hu15)], hh=0.8, fstop=4.0)
hu16 = hp(u15, C[16][1] - 6)
sh = S(16, 58, SVL, 'act_rel')
fly(sh, [(39.58, 40.20, (PHB[0] + 0.30, -0.92, 0.78), (PHB[0] + 0.26, -0.86, 0.76), PHB, PHB),
         (40.36, 40.84, (SEATX + 0.16, -1.22, hu16[2] - 0.08), (SEATX + 0.14, -1.14, hu16[2] - 0.07), hu16, hu16)], hh=0.7, fstop=4.0)

# =================================================================== 17  Eight million pounds, for the boy who was too small
f3d.collection('act_liv')
a0, a1 = C[17]
MB = (FXC, 0.75)
fans3('lv17f', STB, QB, a0, a1, JOY, ('joy', 'joy', 'smile'), ('joy', 'shout'))
v17 = stand('lv17', 'rliv', STB, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
face(v17, a0, 'stern', 0.4); face(v17, F(42.4), 'smile', 0.8)
fill('lv17_fill', STB, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
hv17 = hp(v17, a1 - 10)
sh = S(17, 60, STB, 'act_liv', 'sunA')
cam(sh, (MB[0] + 0.45, MB[1] - 1.55, 0.50), (MB[0] + 0.30, MB[1] - 1.05, hv17[2] - 0.12), (MB[0], MB[1], 0.95), hv17, hh=1.0, fstop=5.6, ease=0.2)
glatko.punch(sh, F(42.60), amount=1.06)

# =================================================================== 18  For months, I could not even get in the team
f3d.collection('act_wait')
a0, a1 = C[18]
W18 = (-6.0, -1.2)
w18 = stand('wt18', 'rltr', STA, a0, a1, W18[0], W18[1], 0.0, 'idle_waiting_01')
face(w18, a0, 'sad', 0.7)
squad('wt18m', STA, a0, a1, [((-9.5, -8.0), (1, 0.1)), ((-7.5, -11.0), (1, -0.05)), ((-11.0, -13.0), (1, 0.08))], 'liv')
hw18 = hp(w18, a1 - 10)
fill('wt18_fill', STA, (W18[0] - 1.8, W18[1] - 2.6, 1.8), (W18[0], W18[1], 1.6), 200, 2.0)
sh = S(18, 58, STA, 'act_wait', 'sunA')
fly(sh, [(43.52, 44.40, (-6.62, 0.35, 1.74), (-6.58, 0.25, 1.72), (-5.2, -10.0, 1.1), (-4.8, -10.0, 1.1)),
         (44.60, 45.48, (-6.80, -2.75, hw18[2] - 0.10), (-6.70, -2.60, hw18[2] - 0.08), hw18, hw18)], hh=1.0, fstop=5.6)

# =================================================================== 19  When my chance came, I never gave the shirt back
f3d.collection('act_chance')
a0, a1 = C[19]
fans3('ch19f', STB, QB, a0, a1, CLAP, ('smile', 'joy', 'neutral'))
v19 = A('ch19', 'rliv', STB, a0, a1)
p19 = go(v19, a0 - 8, a1 + 12, (-6.0, -2.4), (1, 0.03), 'run_fast_01')
face(v19, a0, 'stern')
sh = S(19, 60, STB, 'act_chance', 'sunA')
track(sh, p19, (2.6, -2.2, 0.50), (2.2, -1.9, 0.60), 1.20, hh=1.8, fstop=6.5)

# =================================================================== 20  In twenty nineteen, we reached the Champions League final in Madrid
f3d.collection('act_final')
a0, a1 = C[20]
v20 = A('fn20', 'rliv', TUN, a0, a1)
p20 = go(v20, a0 - 8, a1 + 12, (0.1, 9.4), (0, -1), 'walk_neutral_01')
face(v20, a0, 'stern')
for k_, (dx_, dy_) in enumerate(((-0.95, 1.6), (0.95, 3.0))):
    a_ = A('fn20m%d' % k_, EX[k_ * 2 + 1], TUN, a0, a1, 'liv')
    go(a_, a0 - 8, a1 + 12, (0.1 + dx_, 9.4 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
    lice.expr(a_, a0, 'stern')
fill('fn20_fill', TUN, (0.7, 3.0, 1.9), (0.1, 6.0, 1.5), 90, 1.2)
sh = S(20, 58, TUN, 'act_final', 'sunA')
track(sh, p20, (0.42, -2.30, 0.85), (0.34, -1.95, 0.95), 1.42, hh=1.2, fstop=5.6)

# =================================================================== 21  Ninety minutes later, I had the trophy in my hands
f3d.collection('act_cup')
a0, a1 = C[21]
TX = (10.0, -30.0)
v21 = cup_hold('cp21', STB, 'rliv', a0, a1, TX, lambda fr: 1.78 + 0.03 * math.sin((fr - C[21][0]) * 0.20), 2.6)
tg21 = target(STB, TX[0], TX[1] + 0.6, 2.5, 'tg_cp21')
v21.look(tg21, [(a0, 0.4), (a1, 0.4)])
face(v21, a0, 'smile'); face(v21, F(52.0), 'joy')
mates_joy('cp21m', STB, a0, a1, TX, 'liv')
fill('cp21_fill', STB, (TX[0] + 1.4, TX[1] + 2.6, 1.2), (TX[0], TX[1], 1.5), 260, 2.0)
hv21 = hp(v21, a1 - 8)
sh = S(21, 60, STB, 'act_cup', 'sunC')
cam(sh, (TX[0] - 0.70, TX[1] + 1.25, 1.30), (TX[0] - 0.45, TX[1] + 0.95, 1.38), (TX[0], TX[1] + 0.05, 2.08), hv21, hh=0.9, fstop=5.6, ease=0.2)

# =================================================================== 22  But the best part came back home
f3d.collection('act_band')
a0, a1 = C[22]
P22 = (-8.0, -30.0)
c22 = stand('bd22', 'rsco', STA, a0, a1, P22[0], P22[1], 0.0, 'idle_neutral_01')
armband(c22, a0 + 2, YEL_)
c22.look(target(STA, P22[0] - 2.0, P22[1] - 8.0, 2.2, 'tg_bd22'), [(a0, 0.4), (a1, 0.4)])
face(c22, a0, 'stern', 0.4)
fill('bd22_fill', STA, (P22[0] + 1.6, P22[1] - 2.4, 1.6), (P22[0], P22[1], 1.5), 200, 2.0)
c22._ev(a0 + 10)
_ab = c22.arm.matrix_world @ c22.bone('L UpperArm').head.lerp(c22.bone('L Forearm').head, 0.5)
AB = (_ab.x - STA.o[0], _ab.y - STA.o[1], _ab.z)
hc22 = hp(c22, a1 - 6)
sh = S(22, 56, STA, 'act_band', 'sunA')
cam(sh, (AB[0] + 0.55, AB[1] - 0.80, AB[2] + 0.02), (AB[0] + 0.40, AB[1] - 0.85, AB[2] + 0.16), AB, hc22, hh=0.7, fstop=4.0, ease=0.2)

# =================================================================== 23  I walked out at Hampden Park as captain of Scotland
sh = S(23, 58, STA, 'sunA')
f0, f1 = C[23]
c23 = A('wk23', 'rsco', STA, f0, f1)
p23 = go(c23, f0 - 8, f1 + 12, (-2.0, -24.0), (0, -1), 'walk_neutral_01')
armband(c23, f0 + 2, YEL_)
face(c23, f0, 'stern', 0.5)
for k_, (dx_, dy_) in enumerate(((-1.2, 1.5), (1.25, 1.9), (0.1, 3.4), (-1.1, 4.9))):
    a_ = A('wk23m%d' % k_, EX[k_ * 2 + 1], STA, f0, f1, 'sco')
    go(a_, f0 - 8, f1 + 12, (-2.0 + dx_, -24.0 + dy_), (0, -1), 'walk_neutral_01', offset=9 + k_ * 11)
track(sh, p23, (0.60, -2.6, 0.70), (0.45, -2.1, 0.82), 1.42, hh=1.3, fstop=6.5)

# =================================================================== 24  The same stadium where I used to answer the phones (the empty desk)
sh = S(24, 58, KAN)
fly(sh, [(57.00, 58.20, (-0.25, 2.55, 1.16), (0.05, 2.38, 1.10), PB, PB),
         (58.42, 59.24, (0.30, 2.70, 1.42), (0.26, 2.60, 1.42), (-0.6, -40.0, 1.2), (-0.6, -40.0, 1.2))], hh=0.9, fstop=5.6)

# =================================================================== 25  So if life feels rubbish right now, keep going
f3d.collection('act_end')
a0, a1 = C[25]
fans3('en25f', STA, QA, a0, a1, CLAP, ('smile', 'neutral', 'smile'))
c25 = stand('en25', 'rsco', STA, a0, a1, MB[0], MB[1], 0.0, 'idle_breathe_01')
armband(c25, a0 + 2, YEL_)
e25 = frn(MB, 0.0, 1.25, 0.18, 1.60)
c25.look(target(STA, e25[0], e25[1], 1.62, 'tg_en25'), [(a0, 0.6), (a1, 0.6)])
face(c25, a0, 'stern', 0.3); face(c25, F(60.4), 'smile', 0.8)
fill('en25_fill', STA, (MB[0] - 1.6, MB[1] - 2.6, 1.9), (MB[0], MB[1], 1.6), 220, 2.0)
sh = S(25, 50, STA, 'act_end', 'sunA')
cam(sh, e25, frn(MB, 0.0, 0.85, 0.08, 1.64), hp(c25, a0 + 20), hh=0.7, fstop=3.5, ease=0.3)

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

_tail = _tail.replace("'progress_v_%s.txt'", "'progress_r_%s.txt'").replace("'VARDY_BUILT frames'", "'ROBERTSON_BUILT frames'")
if not os.environ.get('B_NODORADA'):
    assert _tail.count("rb.hide_sources()\nf3d.finalize()\n") == 1
    _tail = _tail.replace("rb.hide_sources()\nf3d.finalize()\n", "rb.hide_sources()\nf3d.finalize()\nsvijet.dorada()\n")
exec(compile(_tail, 'vardy_sc_tail', 'exec'))
