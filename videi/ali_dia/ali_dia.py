"""Ali Dia - 'rodjak' Georgea Weaha (Southampton 1996). 24 kadra, 1080x1920, 30 fps.
Pokretanje u Blenderu:  exec(open(r'...\\videi\\ali_dia\\ali_dia.py').read())
"""
import bpy, sys, os, json, math, importlib

BASE = os.environ.get('F3D_BASE') or os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(BASE, 'lib'))
import f3d, sets, rb
importlib.reload(f3d); importlib.reload(sets); importlib.reload(rb)
from f3d import Shot, key, interp, show_between, box, sphere, cyl, empty, text, mat, stripes
from sets import Set

FONT = os.path.join(BASE, 'lib', 'Anton.ttf')
T = json.load(open(os.path.join(BASE, 'glas', 'ali_dia_timing.json')))
FPS = 30
PI = math.pi
F = lambda t: int(round(t * FPS)) + 1
SH = {s['i']: (F(s['start']), F(s['end'])) for s in T['sentences']}
END = F(T['duration']) + 2
SH[24] = (SH[24][0], END + 1)

f3d.reset(FPS)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
f3d.collection('world')
f3d.world()
sets.ground()
rb.load(os.path.join(BASE, 'lib'))

RED, WHT, BLK = (0.82, 0.06, 0.08), (0.95, 0.95, 0.95), (0.03, 0.03, 0.03)
NAVY = (0.07, 0.08, 0.14)
HAIR_D, HAIR_B, HAIR_G, HAIR_L = (0.05, 0.04, 0.03), (0.16, 0.10, 0.06), (0.55, 0.55, 0.57), (0.42, 0.33, 0.24)


def near(a, ref):
    while a - ref > PI: a -= 2 * PI
    while a - ref < -PI: a += 2 * PI
    return a


def wiggle(o, f0, f1, axis=2, amp=0.06, period=4, on=18, off=12):
    """Phone ringing: small smooth shake in bursts."""
    o.rotation_mode = 'XYZ'
    base = list(o.rotation_euler)
    f = f0
    while f <= f1:
        k = (f - f0) % (on + off)
        v = amp * math.sin(2 * PI * (f - f0) / period) if k < on else 0.0
        r = list(base); r[axis] += v
        key(o, 'rotation_euler', f, r)
        f += 1


# =================================================================== SETS
f3d.collection('set_dell')
DELL = Set('dell', (0, 0))
sets.pitch(DELL)
for sy in (-1, 1):
    sets.stand(DELL, 'standW%d' % sy, (-41, sy * 27.5, 0), PI / 2, 49, seed=3 + sy)
    sets.goal(DELL, (0, sy * 52.5, 0), 0 if sy > 0 else PI)
sets.stand(DELL, 'standE', (41, 0, 0), -PI / 2, 104, seed=7)
sets.stand(DELL, 'standN', (0, 59, 0), 0, 70, seed=9)
sets.stand(DELL, 'standS', (0, -59, 0), PI, 70, seed=11)
_td = mat('tunneldark', (0.03, 0.03, 0.04))            # hollow players' tunnel: back wall, side walls, ceiling
box('tunnelback', (0.3, 6.4, 3.4), (-53.0, 0, 1.7), _td, DELL.root, bevel=0)
for sy in (-1, 1):
    box('tunnelside%d' % sy, (12.2, 0.2, 3.4), (-47.0, sy * 3.1, 1.7), mat('tunnelwall', (0.16, 0.05, 0.05), rough=0.8), DELL.root, bevel=0)
box('tunnelceil', (12.2, 6.4, 0.2), (-47.0, 0, 3.3), _td, DELL.root, bevel=0)
box('tunnelfloor', (12.2, 6.0, 0.04), (-47.0, 0, 0.0), mat('tunnelfloor', (0.22, 0.22, 0.24), rough=0.8), DELL.root, bevel=0)
box('tunneltop', (10.5, 6.2, 6), (-46.2, 0, 6.2), mat('wall_0.55', (0.55, 0.12, 0.12), rough=0.7), DELL.root, bevel=0)
for sx in (-1, 1):
    sets.hoardings(DELL, sx * 37.6, -50, -4 if sx < 0 else 50)
sets.hoardings(DELL, -37.6, 4, 50)
sets.bench(DELL, (-36.3, -8, 0), PI / 2, 4.0, roofed=False)
sets.bench(DELL, (-36.3, 8, 0), PI / 2, 4.0, col=(0.9, 0.9, 0.9))
sets.scoreboard(DELL, (0, 58.5, 14.5), FONT)

f3d.collection('set_office')
OFF = Set('office', (200, 0))
sets.office(OFF)
sets.injury_board(OFF, (-0.2, 3.1, 2.02), 0)
dphone, dhandset = sets.desk_phone(OFF.root, (-0.55, 0.85, 0.78), 0.2)

f3d.collection('set_table')
TAB = Set('table', (300, 0))
hl_row = sets.league_table(TAB, FONT)

f3d.collection('set_booth')
BOOTH = Set('booth', (400, 0))
booth = sets.phone_box(BOOTH)

f3d.collection('set_blyth')
BLY = Set('blyth', (500, 0))
sets.small_ground(BLY)
sets.bench(BLY, (0.2, 7.0, 0), 0, 3.2, col=(0.1, 0.45, 0.2))

f3d.collection('set_train')
TRN = Set('train', (650, 0))
sets.pitch(TRN, 70, 60, lines=False)
sets.cones(TRN, [(-3 + i * 1.2, 1.6) for i in range(6)])
sets.trees(TRN, [(-16 + i * 4.5, 13 + (i % 2) * 2) for i in range(9)])
box('fence', (60, 0.1, 1.4), (0, 10.5, 0.7), mat('fence', (0.20, 0.35, 0.22), rough=0.7), TRN.root, bevel=0)
sets.goal(TRN, (9, 7.5, 0), 0)

f3d.collection('set_dress')
DRS = Set('dress', (800, 0))
sets.dressing_room(DRS, FONT)

f3d.collection('set_terrace')
TER = Set('terrace', (900, 0))
sets.terrace(TER)

f3d.collection('set_redknapp')
RED_OFF = Set('redknapp', (1000, 0))
sets.office(RED_OFF, wall=(0.52, 0.56, 0.62), accent=(0.45, 0.08, 0.16))
rphone, rhandset_base = sets.desk_phone(RED_OFF.root, (-0.55, 0.85, 0.78), 0.2)

f3d.collection('set_hall')
HALL = Set('hall', (1100, 0))
sets.hall(HALL, FONT)

# =================================================================== SHOTS
def A(name, actor, S, f0, f1, **kw):
    a = rb.Actor(name, actor, **kw)
    a.origin = S.o
    a.show(f0, f1)
    return a


def target(S, x, y, z, name='tg'):
    return empty(name, S.p(x, y, z))


def on_phone(actor, kind, f0, f1, phase=75):
    """Actor holds a handset / mobile to the right ear for the whole shot. The listening clip keeps the hand
    still at the ear from clip frame 73 to 229, so the shot is placed inside that window and the prop is
    put exactly along the cheek (ear -> mouth) once, then follows the hand."""
    n = f1 - f0
    phase = max(75, min(phase, 226 - n))
    actor.play('cell_phone_listen_01', f0 - phase, f1 + 2, blend=0)
    if kind == 'mobile':
        p = empty(actor.name + '_mob')
        sets.mobile_phone(p, (0, 0, 0), (PI / 2, 0, 0))
        length = 0.15
    else:
        m = mat('phoneblk', (0.05, 0.05, 0.06), rough=0.4) if kind == 'handset_black' else None
        p = sets.handset(None, (0, 0, 0), m)
        length = 0.20
    actor._ev((f0 + f1) // 2)
    actor.grip(p, 'R Hand', actor.ear_matrix('R', length, out=0.03 if kind != 'mobile' else 0.022))
    return p


f3d.collection('shot01')
# ---- 1  hook: The Dell, a phone rings on the bench
f0, f1 = SH[1]
sh = Shot(1, f0, f1, 40, DELL.o)
sh.path((-23, -19, 7.0), (-35.35, -8.75, 0.82), (-34.5, -8, 1.2), (-36.25, -8, 0.66))
sh.tag('SOUTHAMPTON · 1996', FONT)
mob = sets.mobile_phone(DELL.root, (-36.25, -8.0, 0.64), (0, 0.0, 1.2))
mob.scale = (2.0, 2.0, 2.0)
show_between(mob, f0, f1)
wiggle(mob, f0, f1, axis=1, amp=0.10, period=4)

f3d.collection('shot02')
# ---- 2  Souness studies the injury board
f0, f1 = SH[2]
sh = Shot(2, f0, f1, 40, OFF.o)
sh.path((0.9, -3.3, 1.62), (0.1, -2.7, 1.56), (0.25, 2.7, 1.55))
so = A('sou2', 'souness', OFF, f0, f1)
so.at(f0, 1.05, 2.55, 0.30)
so.play('idle_scratch_head_01', f0 - 12, f1 + 30)
so.look(target(OFF, -0.3, 3.0, 1.95, 'tg2'), [(f0, 0.75), (f0 + 62, 0.75), (f0 + 84, 0.0)])

f3d.collection('shot03')
# ---- 3  league table: three wins from thirteen
f0, f1 = SH[3]
sh = Shot(3, f0, f1, 38, TAB.o)
sh.path((0.5, -7.2, 5.4), (0.0, -4.9, 2.9), (0, 0, 5.0), (0, 0, 2.55))
key(hl_row, 'scale', f0 + 28, (1, 1, 1))
key(hl_row, 'scale', f0 + 40, (1.07, 1, 1.07))
key(hl_row, 'scale', f0 + 54, (1.03, 1, 1.03))

f3d.collection('shot04')
# ---- 4  the desk phone rings
f0, f1 = SH[4]
sh = Shot(4, f0, f1, 36, OFF.o)
sh.path((-0.15, -0.75, 1.30), (-0.35, -0.35, 1.18), (-0.55, 0.85, 0.86))
show_between(dhandset, 0, SH[4][1])
wiggle(dhandset, f0, f1, axis=1, amp=0.16, period=4, on=30, off=0)
ss = A('sou4', 'souness', OFF, f0, f1)
ss.at(f0, 0.0, 1.76, 0.0, z=0.02)
ss.play('sit_table_idle_look_around', f0 - 40, f1 + 10)
ss.look(dphone, [(f0, 0.0), (f0 + 10, 0.6), (f1, 0.6)])

f3d.collection('shot05')
# ---- 5  "Hello, this is George Weah"
f0, f1 = SH[5]
sh = Shot(5, f0, f1, 38, BOOTH.o)
sh.path((2.6, -6.4, 1.75), (1.3, -4.6, 1.6), (0, 0, 1.40))
sh.big('GEORGE WEAH?', f0 + 34, FONT, y=0.40, size=0.17)
sil = A('sil5', 'shadow', BOOTH, f0, f1, black=True)
sil.at(f0, -0.02, 0.05, 0.30)
on_phone(sil, 'handset_black', f0, f1, 80)

f3d.collection('shot06')
# ---- 6  Souness listens: PSG, thirteen caps for Senegal
f0, f1 = SH[6]
sh = Shot(6, f0, f1, 38, OFF.o)
sh.path((0.9, -3.4, 1.58), (-0.2, -3.0, 1.50), (-1.25, 0.3, 1.32))
s6 = A('sou6', 'souness', OFF, f0, f1)
s6.at(f0, -1.3, 0.3, 0.25)
on_phone(s6, 'handset', f0, f1, 78)

f3d.collection('shot07')
# ---- 7  contract signed: the handshake
f0, f1 = SH[7]
sh = Shot(7, f0, f1, 38, OFF.o)
sh.path((1.3, -5.2, 1.5), (-0.5, -4.8, 1.42), (0, -1.0, 1.15))
s7 = A('sou7', 'souness', OFF, f0, f1)
d7 = A('dia7', 'dia_casual', OFF, f0, f1)
s7.at(f0, -0.40, -1.0, PI / 2)
d7.at(f0, 0.40, -1.0, -PI / 2)
s7.play('idle_neutral_01', f0 - 20, f1 + 10)
d7.play('idle_neutral_02', f0 - 40, f1 + 10)


def _hs(sx, f0=f0):                      # the two right hands meet in the middle and shake gently (same phase)
    def f(fr):
        i = fr - f0
        return OFF.p(sx * 0.07, -1.0 - sx * 0.014, 1.07 + (0.03 * math.sin((i - 24) * 0.5) if 24 < i < 68 else 0.0))
    return f


s7.reach('R', f0, f1, _hs(-1), pole=(0, -0.5, -1), hand_dir=(1, 0, -0.1), hand_up=(0, 0, 1), ramp=18, curl=0.45)
d7.reach('R', f0, f1, _hs(1), pole=(0, 0.5, -1), hand_dir=(-1, 0, -0.1), hand_up=(0, 0, 1), ramp=18, curl=0.45)
box('contract', (0.21, 0.30, 0.004), OFF.p(-0.3, 0.75, 0.785), mat('paper', (0.97, 0.97, 0.95), rough=0.8), None, bevel=0)

f3d.collection('shot08')
# ---- 8  the truth: a sub at non-league Blyth Spartans
f0, f1 = SH[8]
sh = Shot(8, f0, f1, 40, BLY.o)
sh.path((-4.6, -2.2, 1.55), (-1.8, 0.2, 1.40), (0.2, 6.6, 1.10), (0.3, 6.2, 1.18))
d8 = A('dia8', 'dia_blyth', BLY, f0, f1)
d8.at(f0, 0.2, 6.15, 0.0)                               # he stands in front of the bench the whole shot
d8.play('idle_waiting_01', f0 - 35, f1 + 10)
for k, (x, act, off) in enumerate(((-0.85, 'blyth12', 60), (1.25, 'blyth15', 130))):
    c = A('sub8_%d' % k, act, BLY, f0, f1)
    c.at(f0, x, 6.98, 0.0, z=-0.03)
    c.play('sit_chair_idle_neutral_01', f0 - off, f1 + 10)
p1 = A('bly8a', 'blyth8', BLY, f0, f1)
p1.move(f0, f1, (-4.8, 3.9), (9.6, 3.3), 'run_neutral_01')
p2 = A('opp8', 'blue4', BLY, f0, f1)
p2.move(f0, f1, (-3.2, 2.9), (11.2, 2.3), 'run_neutral_01', offset=9)

f3d.collection('shot09')
# ---- 9  training: the ball goes one way, Dia the other; Souness can't believe it
f0, f1 = SH[9]
sh = Shot(9, f0, f1, 40, TRN.o)
sh.path((-4.0, -5.9, 1.5), (1.1, -5.1, 1.4), (-5.3, 0.4, 1.05), (0.9, 0.6, 1.1))
with interp('LINEAR'):      # the camera follows Dia's run, then settles on him and Souness
    key(sh.cam, 'location', f0 + 66, TRN.p(0.5, -5.3, 1.42))
    key(sh.tgt, 'location', f0 + 66, TRN.p(0.55, 0.4, 1.05))
ball9 = sets.ball(TRN, (0, 0, 0.11))
show_between(ball9, f0, f1)
with interp('LINEAR'):
    key(ball9, 'location', f0, TRN.p(2.6, -2.4, 0.11)); key(ball9, 'location', f0 + 46, TRN.p(-2.4, 0.9, 0.11))
    key(ball9, 'rotation_euler', f0, (0, 0, 0)); key(ball9, 'rotation_euler', f0 + 46, (10, -14, 0))
key(ball9, 'location', f0 + 80, TRN.p(-3.6, 1.6, 0.11))
key(ball9, 'rotation_euler', f0 + 80, (13, -18, 0))
d9 = A('dia9', 'dia_train', TRN, f0, f1)
d9.move(f0, f0 + 66, (-5.4, 0.3), (0.5, -0.2), 'run_funny_02')
d9.play('idle_look_around_01', f0 + 62, f1 + 10, blend=10, offset=20)
s9 = A('sou9', 'souness', TRN, f0, f1)
s9.at(f0, 1.5, 2.6, -0.3)
s9.play('idle_neutral_01', f0 - 30, f0 + 42)
s9.play('gestic_shrug_02', f0 + 34, f1 + 10, blend=8, loop=False)
s9.look(d9.holder('Head', 'd9look'), [(f0, 0.6), (f1, 0.6)])

f3d.collection('shot10')
# ---- 10  matchday: the teams walk out at The Dell
f0, f1 = SH[10]
sh = Shot(10, f0, f1, 42, DELL.o)
sh.path((-27, -8, 5.0), (-31.0, -5.2, 2.0), (-38.5, 0, 1.3), (-36.5, 0, 1.2))
sh.tag('THE DELL · 23 NOV 1996', FONT)
SA = ('letiss', 'saint5', 'saint4', 'saint8')
LE = ('leeds9', 'leeds6', 'leeds2', 'leeds11')
for k in range(4):
    a = A('s10_%d' % k, SA[k], DELL, f0, f1)
    a.move(f0, f1, (-40.6 - k * 1.7, 0.8), (-37.1 - k * 1.7, 0.8), 'walk_neutral_01', offset=(k * 9) % 30)
    b = A('l10_%d' % k, LE[k], DELL, f0, f1)
    b.move(f0, f1, (-40.6 - k * 1.7, -0.8), (-37.1 - k * 1.7, -0.8), 'walk_neutral_01', offset=(k * 13 + 5) % 30)

f3d.collection('shot11')
# ---- 11  Le Tissier goes down injured
f0, f1 = SH[11]
bx, by = 6.0, 12.0
sh = Shot(11, f0, f1, 40, DELL.o)
sh.path((bx + 3.2, by - 5.6, 1.45), (bx + 1.5, by - 5.3, 1.25), (bx + 0.3, by + 0.2, 0.75))
lt = A('lt11', 'letiss', DELL, f0, f1)
lt.at(f0, bx, by, 0.35)
lt.play('crouch_idle', f0 - 30, f1 + 10)
ph = A('physio11', 'physio', DELL, f0, f1)
ph.move(f0, f0 + 34, (bx + 5.0, by + 0.9), (bx + 1.35, by + 0.25), 'run_neutral_01')
ph.play('crouch_in', f0 + 28, f1 + 10, blend=8, loop=False, speed=1.7, offset=18)
bag = box('medbag', (0.36, 0.2, 0.24), DELL.p(bx + 1.2, by - 0.55, 0.14), mat('medbag', (0.9, 0.1, 0.1)), None, bevel=0.04)
for k, (act, x, y, hd, clip) in enumerate((('saint4', -1.6, 1.3, -0.9, 'idle_look_around_01'), ('leeds6', 2.9, 2.2, 0.9, 'idle_neutral_02'))):
    c = A('m11_%d' % k, act, DELL, f0, f1)
    c.at(f0, bx + x, by + y, hd)
    c.play(clip, f0 - 20 * (k + 1), f1 + 10)
    c.look(lt.holder('Head', 'ltlook%d' % k), [(f0, 0.6), (f1, 0.6)])

f3d.collection('shot12')
# ---- 12  the substitution: on comes Ali Dia
def official(n, S, f0, f1, x, y, num, col, heading=PI / 2):
    """Fourth official standing upright, holding the board above his head by its two sides."""
    o = A(n, 'official', S, f0, f1)
    o.at(f0, x, y, heading)
    o.play('idle_neutral_01', f0 - 25, f1 + 10)
    fx, fy = math.sin(heading), -math.cos(heading)          # facing direction
    lx, ly = -fy, fx                                        # his left
    bz = 2.03 * o.height
    bw = S.p(x + fx * 0.24, y + fy * 0.24, bz)
    b = sets.sub_board(None, bw, num, col, FONT, rot=heading, handle=False)
    for side, sg in (('L', 1), ('R', -1)):
        p = (bw[0] + lx * sg * 0.315, bw[1] + ly * sg * 0.315, bz - 0.12)
        o.reach(side, f0 - 1, f1 + 1, p, pole=(lx * sg + fx * 0.3, ly * sg + fy * 0.3, -0.6),
                hand_dir=(-sg * 0.15 * lx, -sg * 0.15 * ly, 1), hand_up=(-fx, -fy, 0))
    return o


f0, f1 = SH[12]
sh = Shot(12, f0, f1, 40, DELL.o)
sh.path((-26.6, -2.6, 1.2), (-27.8, -1.8, 1.35), (-34.3, 2.2, 1.5), (-33.6, 2.4, 1.45))
sh.big('ALI DIA', f0 + 12, FONT, y=-0.42, size=0.22)
official('off12', DELL, f0, f1, -34.8, 1.4, 33, (0.2, 0.95, 0.3))
d12 = A('dia12', 'dia_kit', DELL, f0, f1)
d12.move(f0, f1, (-35.4, 2.9), (-31.9, 3.3), 'run_slow_01')

f3d.collection('shot13')
# ---- 13  "like Bambi on ice"
f0, f1 = SH[13]
sh = Shot(13, f0, f1, 40, DELL.o)
sh.path((-6.8, -2.6, 1.3), (-0.4, -4.2, 1.3), (-12, 6, 1.0), (-5.6, 3.9, 1.0))
d13 = A('dia13', 'dia_kit', DELL, f0, f1)
d13.move(f0, f1, (-12, 6), (-5.6, 3.9), 'run_funny_02', speed_lim=(0.75, 1.1))
hd0 = d13.state['heading']
n = f1 - f0
for i in range(0, n + 1, 3):                                 # weaving: he never runs in a straight line
    u = i / n
    w = math.sin(u * 2 * PI * 2.2)
    with interp('BEZIER'):
        key(d13.root, 'rotation_euler', f0 + i, (0, 0.10 * w, hd0 + 0.30 * math.cos(u * 2 * PI * 2.2)))
        key(d13.root, 'location', f0 + i, DELL.p(-12 + 6.4 * u + 0.35 * w * 0.3, 6 - 2.1 * u + 0.35 * w, 0))
l13 = A('l13', 'leeds9', DELL, f0, f1)
l13.move(f0, f1, (-10.5, 2.9), (3.0, 1.2), 'run_fast_01')
ball13 = sets.ball(DELL, (0, 0, 0.11))
show_between(ball13, f0, f1)
with interp('LINEAR'):
    key(ball13, 'location', f0, DELL.p(-9.2, 2.4, 0.11)); key(ball13, 'location', f1, DELL.p(4.4, 0.7, 0.11))
    key(ball13, 'rotation_euler', f0, (0, 0, 0)); key(ball13, 'rotation_euler', f1, (0, 62, 0))

f3d.collection('shot14')
# ---- 14  always where the ball had just been
f0, f1 = SH[14]
bx, by = 8.0, -14.0
sh = Shot(14, f0, f1, 46, DELL.o)
sh.path((bx - 2.7, by - 8.0, 3.0), (bx - 0.3, by - 7.4, 2.7), (bx - 2.5, by, 0.9), (bx - 0.2, by, 0.9))
n = f1 - f0
A1 = A('l14a', 'leeds4', DELL, f0, f1)
B1 = A('l14b', 'leeds8', DELL, f0, f1)
x0, x1 = bx - 3.6, bx + 1.4
A1.move(f0, f1, (x0, by + 2.0), (x1, by + 2.0), 'run_slow_01')
B1.move(f0, f1, (x0 + 0.4, by - 2.0), (x1 + 0.4, by - 2.0), 'run_slow_01', offset=11)
ball14 = sets.ball(DELL, (0, 0, 0.11))
show_between(ball14, f0, f1)
xb = lambda u: x0 + 0.75 + (x1 - x0) * u
pts = [(0, 1.75), (0.30, -1.75), (0.38, -1.75), (0.72, 1.75), (0.80, 1.75), (1.0, -0.6)]
with interp('LINEAR'):
    for u, yy in pts:
        key(ball14, 'location', f0 + round(u * n), DELL.p(xb(u), by + yy, 0.11))
        key(ball14, 'rotation_euler', f0 + round(u * n), (yy * 6, u * 30, 0))
d14 = A('dia14', 'dia_kit', DELL, f0, f1)
q = [(x0 - 1.3, by - 1.0), (xb(0.30) - 1.3, by + 1.2), (xb(0.72) - 1.2, by - 1.3), (xb(1.0) - 1.3, by + 0.9)]
fr = [f0, f0 + round(0.36 * n), f0 + round(0.74 * n), f1]
hprev = None
for k in range(3):
    hh = math.atan2(q[k + 1][0] - q[k][0], -(q[k + 1][1] - q[k][1]))
    hh = hh if hprev is None else near(hh, hprev)
    d14.play('run_funny_02', fr[k], fr[k + 1] + (10 if k == 2 else 0), blend=0 if k == 0 else 6, speed=0.95)
    with interp('BEZIER'):
        key(d14.root, 'location', fr[k], DELL.p(q[k][0], q[k][1], 0))
        key(d14.root, 'rotation_euler', fr[k] + (4 if k else 0), (0, 0, hh))
        key(d14.root, 'rotation_euler', fr[k + 1] - 4, (0, 0, hh))
    hprev = hh
key(d14.root, 'location', f1, DELL.p(q[3][0], q[3][1], 0))

f3d.collection('shot15')
# ---- 15  the substitute is substituted
f0, f1 = SH[15]
sh = Shot(15, f0, f1, 40, DELL.o)
sh.path((-36.9, -2.6, 1.5), (-36.3, -3.3, 1.42), (-33.0, 2.0, 1.2))
official('off15', DELL, f0, f1, -34.2, 1.2, 33, (0.95, 0.1, 0.1))
d15 = A('dia15', 'dia_kit', DELL, f0, f1)
d15.move(f0, f1, (-31.0, 2.5), (-32.7, 2.8), 'walk_bruised')
m15 = A('monkou15', 'saint5', DELL, f0, f1, height=1.04)
m15.at(f0, -34.7, 3.9, PI / 2)
m15.play('idle_waiting_01', f0 - 40, f1 + 10)

f3d.collection('shot16')
# ---- 16  Leeds won two-nil
f0, f1 = SH[16]
sh = Shot(16, f0, f1, 34, DELL.o)
sh.path((1.2, 23, 8.5), (0.4, 27.5, 10.0), (0, 58, 14.6))

f3d.collection('shot17')
# ---- 17  someone finally rings the real Weah
f0, f1 = SH[17]
sh = Shot(17, f0, f1, 38, OFF.o)
sh.path((0.6, -2.6, 1.50), (1.6, -2.3, 1.56), (2.4, 1.3, 1.36))
s17 = A('sou17', 'souness', OFF, f0, f1)
s17.at(f0, 2.4, 1.3, -0.35)
on_phone(s17, 'handset', f0, f1, 120)

f3d.collection('shot18')
# ---- 18  Weah: never heard of him  -> FAKE
f0, f1 = SH[18]
sh = Shot(18, f0, f1, 38, TER.o)
sh.path((1.0, -4.9, 1.5), (0.4, -4.3, 1.5), (0, 0.5, 1.25))
sh.big('FAKE', f0 + 14, FONT, color=(0.95, 0.10, 0.10), y=-0.40, size=0.30)
we = A('weah18', 'weah', TER, f0, f1)
we.at(f0, 0, 0.5, 0.0)
on_phone(we, 'mobile', f0, f1, 100)

f3d.collection('shot19')
# ---- 19  Redknapp got the same call and laughed it off
f0, f1 = SH[19]
sh = Shot(19, f0, f1, 38, RED_OFF.o)
sh.path((-1.7, -3.9, 1.58), (-0.4, -3.6, 1.50), (0.9, -0.2, 1.25))
show_between(rhandset_base, 0, 0)
rk = A('redk19', 'redknapp', RED_OFF, f0, f1)
rk.at(f0, 0.9, -0.2, -0.25)
on_phone(rk, 'handset', f0, f1, 140)

f3d.collection('shot20')
# ---- 20  fourteen days later: the empty locker
f0, f1 = SH[20]
sh = Shot(20, f0, f1, 40, DRS.o)
sh.path((-3.2, -3.6, 1.55), (-0.5, -3.3, 1.42), (-1.0, 2.2, 1.3), (0.25, 2.0, 1.25))
fold = empty('fold20', DRS.p(0, 1.9, 0.53))
box('foldshirt', (0.40, 0.30, 0.05), (0, 0, 0), stripes('drshirt', RED, WHT, freq=38), fold, bevel=0.015)
text('fold33', '33', 0.17, (0, 0, 0.028), mat('num_b', BLK), fold, font=FONT)
km = A('kit20', 'kitman', DRS, f0, f1)
km.move(f0, f0 + 62, (2.45, 0.55), (0.2, 0.85), 'walk_neutral_01')
km.play('idle_look_around_01', f0 + 56, f1 + 10, blend=10, offset=30)
km.look(fold, [(f0 + 40, 0.0), (f0 + 66, 0.7), (f1, 0.7)])

f3d.collection('shot21')
# ---- 21  Southampton survive on the final day
f0, f1 = SH[21]
sh = Shot(21, f0, f1, 42, DELL.o)
sh.path((-18.4, 10.2, 1.05), (-20.4, 11.8, 1.4), (-26.6, 12.2, 1.25), (-26.4, 12.2, 1.2))
for k, (act, x, y, clip, off) in enumerate((('letiss', -26.0, 12.0, 'cheer_02', 22), ('saint5', -27.2, 10.6, 'cheer_04', 26),
                                           ('saint4', -27.0, 13.5, 'cheer_02', 170), ('saint8', -28.6, 12.2, 'cheer_04', 30),
                                           ('saint6', -28.4, 14.6, 'cheer_02', 30))):
    c = A('s21_%d' % k, act, DELL, f0, f1)
    c.at(f0, x, y, PI / 2 + (12.0 - y) * 0.10)
    c.play(clip, f0 - 6, f1 + 10, offset=off)

f3d.collection('shot22')
# ---- 22  Gateshead debut goal, then a business degree and an MBA
f0, f1 = SH[22]
sh = Shot(22, f0, f1, 40, HALL.o)
sh.path((0.9, -5.6, 1.6), (0.2, -4.6, 1.5), (-1.2, 1.6, 1.2), (-0.1, 0.8, 1.25))
d22 = A('dia22', 'dia_grad', HALL, f0, f1)
d22.move(f0, f0 + 62, (-2.5, 2.4), (-0.5, 0.45), 'walk_cool_01')
d22.play('cheer_04', f0 + 56, f1 + 10, blend=10, loop=False, offset=16)
hh = d22.holder('Head', 'cap22')
mc = mat('gradcap', (0.03, 0.03, 0.05), rough=0.6)
box('capb', (0.085, 0.215, 0.215), (0.185, 0.005, 0), mc, hh, bevel=0.02)
box('capt', (0.014, 0.36, 0.36), (0.232, 0.005, 0), mc, hh, bevel=0.004)
box('tassel', (0.13, 0.012, 0.012), (0.17, 0.14, 0.16), mat('gold', (0.9, 0.7, 0.1), rough=0.4), hh, bevel=0.003)
show_between(hh, f0, f1)
hs = d22.holder('L Hand', 'scroll22')
cyl('scroll', 0.022, 0.27, (0.0, 0.07, -0.03), mat('paper', (0.97, 0.97, 0.95), rough=0.8), hs, rot=(0, PI / 2, 0), seg=10)
show_between(hs, f0, f1)
dean = A('dean22', 'dean', HALL, f0, f1)
dean.at(f0, 0.55, 1.9, -0.8)
dean.play('claphands_01', f0 - 22, f1 + 10)
dean.look(d22.holder('Head', 'd22look'), [(f0, 0.6), (f1, 0.6)])

f3d.collection('shot23')
# ---- 23  nobody knows who made the call
f0, f1 = SH[23]
sh = Shot(23, f0, f1, 38, BOOTH.o)
sh.path((-2.2, -5.0, 1.55), (-0.9, -3.1, 1.4), (0.05, 0.2, 1.05))
piv = empty('cordpivot', BOOTH.p(0.12, 0.30, 1.22))
piv.rotation_mode = 'XYZ'
cyl('cord', 0.008, 0.62, (0, 0, -0.31), mat('phoneblk', (0.05, 0.05, 0.06)), piv, seg=6)
sets.handset(piv, (0, 0, -0.70), mat('phoneblk', (0.05, 0.05, 0.06), rough=0.4), rot=(PI / 2, 0, 0))
show_between(piv, f0, f1)
for f in range(f0, f1 + 1, 2):
    t = (f - f0) / FPS
    key(piv, 'rotation_euler', f, (0.10 * math.sin(t * 3.1), 0.42 * math.exp(-t * 0.35) * math.cos(t * 3.9), 0))

f3d.collection('shot24')
# ---- 24  worst player ever... or the greatest con man?
f0, f1 = SH[24]
sh = Shot(24, f0, f1, 38, DELL.o)
sh.path((-25.2, -19.9, 1.5), (-27.3, -18.7, 1.5), (-31, -18, 1.15), (-31, -18, 1.25))
sh.big('CON MAN?', f0 + 62, FONT, y=-0.44, size=0.24)
d24 = A('dia24', 'dia_kit', DELL, f0, f1)
d24.at(f0, -31, -18, PI / 2 + 0.45)
d24.play('idle_neutral_02', f0 - 30, f0 + 60)
d24.play('gestic_shrug_02', f0 + 44, f1 + 10, blend=10, loop=False)
d24.look(sh.cam, [(f0, 0.0), (f0 + 18, 0.0), (f0 + 40, 0.55), (f1, 0.55)])
ball24 = sets.ball(DELL, (-30.3, -18.7, 0.11))
show_between(ball24, f0, f1)

# =================================================================== OUTPUT
SETOF = {1: 'dell', 2: 'office', 3: 'table', 4: 'office', 5: 'booth', 6: 'office', 7: 'office', 8: 'blyth', 9: 'train', 10: 'dell',
         11: 'dell', 12: 'dell', 13: 'dell', 14: 'dell', 15: 'dell', 16: 'dell', 17: 'office', 18: 'terrace', 19: 'redknapp',
         20: 'dress', 21: 'dell', 22: 'hall', 23: 'booth', 24: 'dell'}
for _i, _sh in f3d.SHOTS.items():
    _sh.cols.append('set_' + SETOF[_i])
RENDER = os.path.join(BASE, 'render')
AUDIO = os.path.join(BASE, 'glas', 'ali_dia_mix.wav')


MULT = 2          # 60 fps output (every in-between frame really rendered) + motion blur


def reassemble(preview=False):
    """Join the already rendered shot clips + sound again (after re-rendering single shots)."""
    import glob
    tag = 'prev' if preview else 'final60'
    d = os.path.join(RENDER, 'ali_dia_shots_' + tag)
    clips = {i: (glob.glob(os.path.join(d, 's%02d_*' % i)) or [None])[0] for i in f3d.SHOTS}
    scene.render.resolution_percentage = 30 if preview else 100
    f3d.assemble(clips, AUDIO, os.path.join(RENDER, 'ali_dia_%s_' % tag), 1 if preview else MULT)
    return clips


def render_final(only=None, preview=False):
    tag = 'prev' if preview else 'final60'
    prog = os.path.join(RENDER, 'progress_%s.txt' % tag)
    open(prog, 'w').write('start\n')
    if preview:
        scene.render.resolution_percentage = 30
        scene.eevee.taa_render_samples = 8
    else:
        scene.render.resolution_percentage = 100
        scene.eevee.taa_render_samples = 32
    m = 1 if preview else MULT
    clips = f3d.render_shots(os.path.join(RENDER, 'ali_dia_shots_' + tag), only, prog, mult=m, blur=not preview)
    if not only:
        f3d.assemble(clips, AUDIO, os.path.join(RENDER, 'ali_dia_%s_' % tag), m)
        open(prog, 'a').write('FINAL DONE\n')
    return clips


rb.hide_sources()
print('interp keys fixed:', f3d.finalize())
f3d.render_setup(os.path.join(BASE, 'render', 'ali_dia_'), preview=bool(os.environ.get('F3D_PREVIEW')))
f3d.activate(1)
scene.frame_set(1)
try:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'videi', 'ali_dia', 'ali_dia.blend'))
except Exception as e:
    print('save', e)
print('ALI_DIA_BUILT frames', END, 'objects', len(bpy.data.objects))
