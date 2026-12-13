"""Proba stila (kao @hisytstory): Highbury, recenice 15-18 Wright videa, ~12,5 s, 9 kratkih kadrova.
Kamera iz ruke (noise), krupni kadrovi, plitak fokus s prebacivanjem, toplo nisko sunce, zrno i vinjeta (ffmpeg).
Gradi cijeli wright.py, pa doda kadrove 101-109 i izbaci ostale."""
import os, math
import bpy
BASE = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
exec(compile(open(os.path.join(BASE, 'videi', 'wright', 'wright.py'), encoding='utf-8').read(), 'wright.py', 'exec'))

# ------------------------------------------------------------------ samo novi kadrovi
_old = set(f3d.SHOTS)
for _i in _old:
    del f3d.SHOTS[_i]
for _mk in list(scene.timeline_markers):
    scene.timeline_markers.remove(_mk)

FA, FE = 1420, 1795                      # recenice 15-18 (47,3 s - 59,8 s)
PYS, PZS = 0.64, 0.25                    # Pigden na stepenici (kao popravljeni kadrovi 18/22)
fw = lambda w, s, d: wf(w, s, d)


def handheld(sh, amt=1.0, seed=0):
    """kamera iz ruke: blagi sum na polozaju kamere i mete (nikad mirno)"""
    for o, st, sc in ((sh.cam, 0.010 * amt, 22.0), (sh.tgt, 0.014 * amt, 16.0)):
        for fc in f3d._fcurves(o):
            if fc.data_path == 'location':
                m = fc.modifiers.new('NOISE')
                m.strength, m.scale = st, sc
                m.phase = seed * 7.31 + fc.array_index * 3.7 + (0 if o is sh.cam else 11.0)
                m.depth = 1


def focus_keys(sh, pts):
    """fokus koji se prebacuje: pts = [(frame, (x,y,z)), ...] u HB koordinatama"""
    e = empty('foc%d' % sh.idx)
    for fr, p in pts:
        key(e, 'location', fr, HB.p(*p))
    sh.cam.data.dof.use_dof = True
    sh.cam.data.dof.focus_object = e
    return e


# ------------------------------------------------------------------ svjetlo: toplo nisko sunce + hladnije popunjavanje
sun = bpy.data.objects['Sun']
sun.data.color = (1.0, 0.72, 0.46)
sun.data.energy = 4.0
sun.data.angle = math.radians(3)
sun.rotation_euler = (1.18, 0.0, 0.62)
bpy.data.objects['hbfill'].data.energy = 260
bpy.data.objects['hbfill'].data.color = (0.82, 0.90, 1.0)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45

f3d.collection('stil_act')
f3d.area('stil_fill', HB.p(-1.3, 1.1, 2.0), 70, 1.5, color=(1.0, 0.86, 0.70), target=HB.p(0, WY, 1.65))
f3d.area('stil_fill2', HB.p(1.3, 1.1, 2.0), 50, 1.5, color=(1.0, 0.86, 0.70), target=HB.p(0, WY, 1.65))

# ------------------------------------------------------------------ gluma: jedna neprekinuta izvedba za sve kadrove
w = A('wrS', 'wright', HB, FA, FE)
w.play('idle_neutral_02', FA - 100, FE + 10)
f_turn = fw('turns', 16, 1547)
w.at(FA, 0, WY, 0.0); w.at(f_turn + 2, 0, WY, 0.0); w.at(f_turn + 24, 0, WY, PI)

p = A('pgS', 'pigold', HB, FA, FE)
f_arr = 1530
ys = PYS + 0.82 * (f_arr - (FA - 6)) / 30.0
move(p, FA - 6, f_arr, (0, ys), (0, PYS), 'walk_slow_01', z0=0.625 * (ys - 0.15), z1=PZS)
p.play('idle_neutral_01', f_arr - 4, FE + 10, blend=12)
p.at(f_arr + 1, 0, PYS, 0.0, z=PZS)


def pig_pos(fr):
    t = max(0.0, min(1.0, (fr - (FA - 6)) / float(f_arr - (FA - 6))))
    z0 = 0.625 * (ys - 0.15)
    return (0.0, ys + (PYS - ys) * t, z0 + (PZS - z0) * t)


p.look(target(HB, 0, WY, 1.68, 'tg_pS'), [(FA, 0.5), (f_arr, 0.65), (FE, 0.65)])

# kapa: desna ruka do glave, kapa u saku, pa na grudi
f_pull = fw('pulls', 17, 1631) - 1
fA, fB = f_pull + 20, f_pull + 42
HEADP, CHEST = (0.10, WY + 0.10, 1.83), (0.10, WY + 0.24, 1.22)


def capS(fr):
    if fr <= fA:
        return HB.p(*HEADP)
    return HB.p(*lerp(HEADP, CHEST, (fr - fA) / float(fB - fA)))


w.reach('R', f_pull, FE + 1, capS, pole=(1, 0.3, -0.5), hand_dir=(-0.9, 0.1, 0.3), hand_up=(0, 0.3, 1), ramp=16, curl=0.4)
cap_on(w, until=fA)
cap_in_hand(w, fB, fA)
ft = fw('bursts', 17, 1709)
w.reach('L', ft - 4, FE + 1, HB.p(-0.045, WY + 0.13, 1.63), pole=(-1, 0.2, -0.6), hand_dir=(0.6, -0.2, 0.75), hand_up=(0.3, 0.9, 0), ramp=14, curl=0.1)

# pogled: Pigdenovo lice -> pognuta glava (suze) -> opet gore na "thought"
f_th = fw('thought', 18, 1748)
tw = target(HB, 0, PYS, PZS + 1.7, 'tg_wS')
key(tw, 'location', FA, HB.p(0, PYS, PZS + 1.7))
key(tw, 'location', ft - 6, HB.p(0, PYS, PZS + 1.7))
key(tw, 'location', ft + 10, HB.p(0, WY + 0.9, 0.9))
key(tw, 'location', f_th - 4, HB.p(0, WY + 0.9, 0.9))
key(tw, 'location', f_th + 10, HB.p(0, PYS, PZS + 1.7))
w.look(tw, [(FA, 0.0), (f_turn + 14, 0.0), (f_turn + 28, 0.45), (FE, 0.45)])

# ruka na rame na "thought"
p.reach('L', f_th - 12, FE + 1, HB.p(0.20, WY + 0.06, 1.50), pole=(1, 0, -0.2), hand_dir=(0, -0.8, -0.6), hand_up=(-1, 0, 0), ramp=12, curl=0.2)


# ------------------------------------------------------------------ kadrovi
def S(idx, f0, f1, fov):
    f3d.collection('stil%d' % idx)
    sh = Shot(idx, f0, f1, fov, HB.o)
    sh.cols += ['stil_act', 'set_hb']
    return sh


cuts = [FA, fw('voice', 15, 1496) - 22, fw('says', 15, 1515), f_turn, fw('there', 16, 1571), fw('alive', 16, 1611) - 2,
        fw('cap', 17, 1646) - 6, fw('Arsenal', 17, 1688), f_th - 9, FE]
C = dict(zip(range(101, 110), zip(cuts[:-1], cuts[1:])))

# 101  "Then one day he's stood at Highbury..." - krupno lice, nisko, sprijeda-lijevo
f0, f1 = C[101]
sh = S(101, f0, f1, 34)
glatko.path(sh, (-0.62, -0.98, 1.44), (-0.50, -0.80, 1.49), (0, WY, 1.62), (0, WY, 1.64), ease=0.2)
glatko.dof(sh, 1.8)
sh.tag('HIGHBURY · LONDON', FONT)
handheld(sh, 1.0, 1)

# 102  "...when a voice behind him" - Wright ostro, pa fokus prelazi na Pigdena koji silazi iza njega
f0, f1 = C[102]
sh = S(102, f0, f1, 40)
glatko.path(sh, (0.38, -0.80, 1.55), (0.32, -0.70, 1.57), (0.02, 0.67, 1.89), (0.02, 0.67, 1.92), ease=0.2)
f_v = fw('voice', 15, 1496)
pf = lambda fr: (0.0, pig_pos(fr)[1], pig_pos(fr)[2] + 1.62)
focus_keys(sh, [(f0, (0, WY, 1.66)), (f_v - 4, (0, WY, 1.66)), (f_v + 8, pf(f_v + 8)), (f1, pf(f1))])
sh.cam.data.dof.aperture_fstop = 1.6
handheld(sh, 0.9, 2)

# 103  "says, 'Hello, Ian.'" - Pigden odozdo, Wrightova glava mutna u prvom planu
f0, f1 = C[103]
sh = S(103, f0, f1, 30)
sh.path((0.75, -0.05, 1.45), (0.68, 0.0, 1.50), (0, 0.9, 2.05))
for fr in (f0, f_arr, f1):
    pp = pig_pos(fr)
    key(sh.tgt, 'location', fr, HB.p(0, pp[1], pp[2] + 1.66))
glatko.dof(sh, 1.8)
handheld(sh, 0.8, 3)

# 104  "He turns round" - Wright se okrene prema kameri
f0, f1 = C[104]
sh = S(104, f0, f1, 34)
glatko.path(sh, (1.0, 0.30, 1.70), (0.90, 0.36, 1.68), (0, WY, 1.66), (0, WY, 1.65), ease=0.2)
glatko.dof(sh, 2.0)
handheld(sh, 1.0, 4)

# 105  "and there he is" - preko Wrightovog ramena na Pigdena
f0, f1 = C[105]
sh = S(105, f0, f1, 40)
glatko.path(sh, (-0.58, -0.22, 1.60), (-0.50, -0.14, 1.63), (0, PYS, PZS + 1.66), (0, PYS, PZS + 1.68), ease=0.2)
glatko.dof(sh, 1.8)
handheld(sh, 0.8, 5)

# 106  "very much alive" - obojica, sa strane
f0, f1 = C[106]
sh = S(106, f0, f1, 38)
glatko.path(sh, (-1.75, 0.15, 1.62), (-1.50, 0.32, 1.68), (0, 0.48, 1.70), (0, 0.48, 1.72), ease=0.2)
glatko.dof(sh, 2.8)
handheld(sh, 1.2, 6)

# 107  "cap off like a schoolboy" - krupno na kapu: s glave do grudi
f0, f1 = C[107]
sh = S(107, f0, f1, 30)
sh.cam.data.angle_y = math.radians(40)
glatko.path(sh, (1.25, 0.02, 1.68), (1.12, 0.10, 1.60), (0.05, WY + 0.04, 1.66), (0.05, WY + 0.06, 1.56), ease=0.2)
glatko.dof(sh, 1.6)
handheld(sh, 0.7, 7)

# 108  "an Arsenal legend bursts into tears" - lice, ruka na lice
f0, f1 = C[108]
sh = S(108, f0, f1, 30)
glatko.path(sh, (0.88, 0.50, 1.58), (0.76, 0.47, 1.55), (0, WY + 0.04, 1.62), (0, WY + 0.10, 1.55), ease=0.2)
glatko.dof(sh, 1.8)
handheld(sh, 0.8, 8)

# 109  "'I thought you were dead,' he says." - ruka na rame, kamera se odmice
f0, f1 = C[109]
sh = S(109, f0, f1, 36)
glatko.path(sh, (0.90, 0.40, 1.52), (1.55, 0.46, 1.68), (0.20, 0.40, 1.50), (0.05, 0.47, 1.68), ease=0.3)
glatko.dof(sh, 2.2)
handheld(sh, 1.0, 9)

rb.hide_sources()
f3d.finalize()
scene.frame_set(FA)
STIL_SHOTS = sorted(f3d.SHOTS)
print('STIL_BUILT', C)
