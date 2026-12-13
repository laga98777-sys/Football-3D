"""Scenografije za fudbalske 3D videe (koristi f3d)."""
import bpy, bmesh, math, random
import f3d
from f3d import box, sphere, cyl, ring, empty, text, mat, stripes, limb

GRASS1, GRASS2 = (0.10, 0.42, 0.10), (0.13, 0.50, 0.12)
WHITE = (0.95, 0.95, 0.95)


class Set:
    def __init__(self, name, origin):
        self.o = origin
        self.root = empty('set_' + name, (origin[0], origin[1], 0))
        self.name = name

    def p(self, x, y, z=0.0):
        return (self.o[0] + x, self.o[1] + y, z)


def ground():
    return box('ground', (4000, 4000, 0.2), (0, 0, -0.12), mat('ground', (0.11, 0.40, 0.11), rough=0.95), None, bevel=0)


def _many_boxes(name, items, m, parent):
    """items: [(cx,cy,cz,sx,sy,sz)] -> one mesh."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for cx, cy, cz, sx, sy, sz in items:
        g = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=g['verts'])
        bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=g['verts'])
    bm.to_mesh(me); bm.free()
    return f3d._obj(name, me, (0, 0, 0), m, parent)


def stand(S, name, loc, rot, length, tiers=12, crowd=((0.82, 0.06, 0.08), (0.95, 0.95, 0.95), (0.15, 0.15, 0.2)),
          density=0.9, roof=True, seed=1, wall=(0.55, 0.12, 0.12)):
    """Tiered stand. Local: length along X, tiers rise toward +Y, crowd faces -Y."""
    e = empty(name, loc, S.root)
    e.rotation_euler = (0, 0, rot)
    mc = mat('concrete', (0.55, 0.55, 0.57), rough=0.9)
    d, h = 0.85, 0.42
    box(name + '_front', (length, 0.15, 1.0), (0, -0.1, 0.5), mat('wall_%.2f' % wall[0], wall, rough=0.7), e, bevel=0)
    steps = [(0, d * (i + 0.5), 0.5 + h * (i + 0.5) / 1.0 * 1.0 - h / 2 + 0.25, length, d, h * (i + 1) * 0 + h) for i in range(tiers)]
    steps = [(0, d * (i + 0.5), 0.8 + h * i, length, d, h) for i in range(tiers)]
    _many_boxes(name + '_steps', steps, mc, e)
    box(name + '_base', (length, d * tiers, 0.8), (0, d * tiers / 2, 0.38), mc, e, bevel=0)
    top = 0.8 + h * tiers
    box(name + '_back', (length, 0.3, top + 4.5), (0, d * tiers + 0.15, (top + 4.5) / 2), mat('standback', (0.30, 0.30, 0.34), rough=0.8), e, bevel=0)
    if roof:
        box(name + '_roof', (length + 1, d * tiers + 1.5, 0.25), (0, d * tiers / 2 - 0.2, top + 4.4), mat('roof', (0.75, 0.76, 0.8), rough=0.5), e, bevel=0)
    rnd = random.Random(seed)
    bodies = {i: [] for i in range(len(crowd))}
    heads = []
    n = int(length / 0.58)
    for i in range(tiers):
        for k in range(n):
            if rnd.random() > density:
                continue
            x = -length / 2 + 0.3 + k * 0.58 + rnd.uniform(-0.05, 0.05)
            y = d * (i + 0.55)
            z = 0.8 + h * i + h / 2
            hgt = rnd.uniform(0.50, 0.62)
            bodies[rnd.randrange(len(crowd))].append((x, y, z + hgt / 2, 0.40, 0.26, hgt))
            heads.append((x, y - 0.02, z + hgt + 0.11, 0.19, 0.19, 0.21))
    for i, c in enumerate(crowd):
        _many_boxes(f'{name}_crowd{i}', bodies[i], mat('crowd_%.2f_%.2f' % (c[0], c[2]), c, rough=0.9), e)
    hs = [heads[i::3] for i in range(3)]
    for i, c in enumerate(((0.87, 0.62, 0.48), (0.70, 0.47, 0.33), (0.36, 0.21, 0.13))):
        _many_boxes(f'{name}_heads{i}', hs[i], mat('crowdskin%d' % i, c, rough=0.8), e)
    return e


def goal(S, loc, rot=0.0):
    e = empty('goal', loc, S.root)
    e.rotation_euler = (0, 0, rot)
    mw = mat('post', WHITE, rough=0.4)
    for sx in (-1, 1):
        cyl('post', 0.06, 2.44, (sx * 3.66, 0, 1.22), mw, e)
        cyl('postb', 0.04, 2.44, (sx * 3.66, 1.8, 1.22), mw, e)
    cyl('bar', 0.06, 7.44, (0, 0, 2.44), mw, e, rot=(0, math.pi / 2, 0))
    mn = mat('net', (1, 1, 1), alpha=0.28, rough=0.9)
    box('netb', (7.3, 0.02, 2.44), (0, 1.8, 1.22), mn, e, bevel=0)
    box('nett', (7.3, 1.8, 0.02), (0, 0.9, 2.44), mn, e, bevel=0)
    for sx in (-1, 1):
        box('nets', (0.02, 1.8, 2.44), (sx * 3.66, 0.9, 1.22), mn, e, bevel=0)


def pitch(S, w=68.0, l=105.0, lines=True):
    r = S.root
    g = box(S.name + '_grass', (w + 12, l + 12, 0.04), (0, 0, 0.0), stripes(S.name + '_mow', GRASS1, GRASS2, freq=math.pi / 5.5, axis=1, rough=0.95), r, bevel=0)
    if not lines:
        return
    ml = mat('line', (0.96, 0.96, 0.96), rough=0.8)
    z, t = 0.024, 0.12
    for sx in (-1, 1):
        box('touch', (t, l, 0.004), (sx * w / 2, 0, z), ml, r, bevel=0)
        box('goalline', (w, t, 0.004), (0, sx * l / 2, z), ml, r, bevel=0)
        box('pen1', (40.3, t, 0.004), (0, sx * (l / 2 - 16.5), z), ml, r, bevel=0)
        for s2 in (-1, 1):
            box('pen2', (t, 16.5, 0.004), (s2 * 20.15, sx * (l / 2 - 8.25), z), ml, r, bevel=0)
    box('half', (w, t, 0.004), (0, 0, z), ml, r, bevel=0)
    ring('circle', 9.15, t, (0, 0, 0.022), ml, r)


def ball(S, loc):
    b = sphere('ball', 0.11, S.p(*loc), stripes('ballm', (0.97, 0.97, 0.97), (0.10, 0.10, 0.10), freq=62, axis=0, rough=0.4), None, seg=18)
    b.rotation_mode = 'XYZ'
    return b


def hoardings(S, x, y0, y1, facing=1, cols=((0.1, 0.2, 0.6), (0.9, 0.8, 0.1), (0.85, 0.1, 0.1), (0.95, 0.95, 0.95), (0.1, 0.5, 0.2))):
    n = int(abs(y1 - y0) / 6)
    for i in range(n):
        c = cols[i % len(cols)]
        box('hoard', (0.12, 5.9, 0.9), (x, y0 + (i + 0.5) * (y1 - y0) / n, 0.47), mat('hoard%d' % (i % len(cols)), c, rough=0.5), S.root, bevel=0)


def bench(S, loc, rot=0.0, length=3.0, roofed=True, col=(0.75, 0.1, 0.1)):
    e = empty('bench', loc, S.root)
    e.rotation_euler = (0, 0, rot)
    mw = mat('benchwood', (0.50, 0.33, 0.18), rough=0.7)
    box('seat', (length, 0.42, 0.06), (0, 0, 0.45), mw, e, bevel=0.01)
    for sx in (-1, 1):
        box('leg', (0.06, 0.38, 0.45), (sx * (length / 2 - 0.15), 0, 0.225), mat('metal', (0.3, 0.3, 0.32), rough=0.4, metal=0.6), e, bevel=0.005)
    if roofed:
        mp = mat('dug_%.2f' % col[0], col, rough=0.5)
        box('dback', (length + 0.4, 0.06, 1.9), (0, 0.42, 0.95), mp, e, bevel=0)
        box('droof', (length + 0.4, 1.1, 0.06), (0, -0.1, 1.92), mp, e, bevel=0)
        for sx in (-1, 1):
            box('dside', (0.06, 0.9, 1.9), (sx * (length / 2 + 0.2), 0, 0.95), mat('dugglass', (0.8, 0.9, 1.0), alpha=0.3), e, bevel=0)
    return e


def mobile_phone(parent, loc, rot=(0, 0, 0)):
    """1990s brick mobile."""
    e = empty('mobile', loc, parent)
    e.rotation_euler = rot
    e.rotation_mode = 'XYZ'
    mk = mat('phoneblk', (0.05, 0.05, 0.06), rough=0.4)
    box('mbody', (0.055, 0.03, 0.15), (0, 0, 0), mk, e, bevel=0.008)
    box('mscreen', (0.04, 0.004, 0.03), (0, -0.016, 0.04), mat('phonescr', (0.55, 0.85, 0.45), emit=1.5), e, bevel=0)
    cyl('mant', 0.005, 0.07, (0.018, 0, 0.11), mk, e, seg=8)
    return e


def desk_phone(parent, loc, rot=0.0):
    e = empty('deskphone', loc, parent)
    e.rotation_euler = (0, 0, rot)
    mk = mat('phonecream', (0.55, 0.52, 0.44), rough=0.45)
    box('pbase', (0.22, 0.20, 0.06), (0, 0, 0.03), mk, e, bevel=0.015)
    box('pkeys', (0.09, 0.09, 0.008), (0.045, -0.02, 0.063), mat('phonekeys', (0.25, 0.25, 0.27), rough=0.5), e, bevel=0.002)
    hs = handset(e, (-0.06, 0, 0.085), mk)
    return e, hs


def handset(parent, loc, m=None, rot=(0, 0, 0)):
    m = m or mat('phonecream', (0.55, 0.52, 0.44), rough=0.45)
    h = empty('handset', loc, parent)
    h.rotation_mode = 'XYZ'
    h.rotation_euler = rot
    box('hbar', (0.04, 0.20, 0.026), (0, 0, 0), m, h, bevel=0.012)
    for sy in (-1, 1):
        box('hend', (0.05, 0.052, 0.04), (0, sy * 0.085, -0.011), m, h, bevel=0.015)
    return h


def office(S, wall=(0.50, 0.44, 0.34), accent=(0.75, 0.10, 0.10), board=True, window=True):
    r = S.root
    box('floor', (9, 8, 0.06), (0, 0, 0.0), mat('woodfloor', (0.42, 0.27, 0.15), rough=0.5), r, bevel=0)
    mw = mat('wall_%.2f%.2f' % (wall[0], wall[2]), wall, rough=0.9)
    box('wallb', (9, 0.15, 3.4), (0, 3.2, 1.7), mw, r, bevel=0)
    box('walll', (0.15, 8, 3.4), (-4.4, 0, 1.7), mw, r, bevel=0)
    box('wallr', (0.15, 8, 3.4), (4.4, 0, 1.7), mw, r, bevel=0)
    box('skirt', (9, 0.04, 0.9), (0, 3.11, 0.45), mat('acc_%.2f%.2f' % (accent[0], accent[2]), accent, rough=0.6), r, bevel=0)
    if window:
        box('winframe', (2.4, 0.08, 1.5), (2.4, 3.12, 1.95), mat('winfr', (0.95, 0.95, 0.95), rough=0.4), r, bevel=0)
        box('win', (2.2, 0.06, 1.3), (2.4, 3.08, 1.95), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
        box('winbar', (0.05, 0.07, 1.3), (2.4, 3.06, 1.95), mat('winfr', (0.95, 0.95, 0.95)), r, bevel=0)
    md = mat('deskwood', (0.36, 0.20, 0.10), rough=0.4)
    box('desktop', (2.0, 0.9, 0.06), (0, 1.0, 0.75), md, r, bevel=0.01)
    box('deskl', (0.5, 0.8, 0.72), (-0.7, 1.0, 0.36), md, r, bevel=0.01)
    box('deskr', (0.5, 0.8, 0.72), (0.7, 1.0, 0.36), md, r, bevel=0.01)
    mc = mat('chair', (0.12, 0.12, 0.14), rough=0.5)
    box('chseat', (0.55, 0.55, 0.10), (0, 1.80, 0.47), mc, r, bevel=0.03)
    box('chback', (0.55, 0.10, 0.75), (0, 2.12, 0.90), mc, r, bevel=0.03)
    cyl('chleg', 0.04, 0.42, (0, 1.80, 0.21), mat('metal', (0.3, 0.3, 0.32), metal=0.6, rough=0.4), r)
    box('paper', (0.21, 0.30, 0.004), (0.45, 0.85, 0.783), mat('paper', (0.97, 0.97, 0.95), rough=0.8), r, bevel=0)
    # shelf with trophies / plant
    box('shelf', (1.6, 0.3, 0.05), (-2.6, 3.0, 1.5), md, r, bevel=0.005)
    mg = mat('gold', (0.9, 0.7, 0.1), rough=0.25, metal=0.8)
    for i in range(3):
        cyl('cup', 0.07, 0.22, (-3.1 + i * 0.5, 3.0, 1.66), mg, r, r2=0.11, seg=16)
    cyl('pot', 0.16, 0.3, (3.6, 2.6, 0.15), mat('pot', (0.6, 0.3, 0.2)), r, seg=16)
    sphere('plant', 0.38, (3.6, 2.6, 0.75), mat('plant', (0.1, 0.45, 0.15), rough=0.8), r, scale=(1, 1, 1.3), seg=12)
    f3d.area('offlight', S.p(0, -1.5, 3.3), 90, 4.0, target=S.p(0, 1, 1))
    f3d.area('offlight2', S.p(-2.5, -3.5, 2.2), 50, 3.0, target=S.p(0, 1.5, 1.2))
    return r


def injury_board(S, loc, rot, font=None, n_out=4, shirt=(0.82, 0.06, 0.08)):
    """Whiteboard with player magnets, most crossed out."""
    e = empty('iboard', loc, S.root)
    e.rotation_euler = (0, 0, rot)
    box('ibframe', (1.9, 0.05, 1.25), (0, 0, 0), mat('ibfr', (0.25, 0.25, 0.27)), e, bevel=0.01)
    box('ibwhite', (1.8, 0.04, 1.15), (0, -0.012, 0), mat('ibwh', (0.97, 0.97, 0.97), rough=0.3), e, bevel=0)
    mr = mat('magnet', shirt, rough=0.4)
    mx = mat('cross', (0.05, 0.05, 0.05), rough=0.5)
    k = 0
    for row in range(2):
        for col in range(3):
            x, z = -0.55 + col * 0.55, 0.26 - row * 0.52
            cyl('mag', 0.16, 0.02, (x, -0.045, z), mr, e, rot=(math.pi / 2, 0, 0), seg=24)
            sphere('magh', 0.06, (x, -0.06, z + 0.03), mat('maghead', (0.9, 0.75, 0.6)), e, scale=(1, 0.3, 1), seg=10)
            if k < n_out:
                for a in (0.785, -0.785):
                    box('x', (0.46, 0.012, 0.05), (x, -0.062, z), mx, e, bevel=0, rot=(0, a, 0))
            k += 1
    return e


def phone_box(S, loc=(0, 0, 0)):
    e = empty('phonebox', (S.o[0] + loc[0], S.o[1] + loc[1], 0))
    r = S.root
    box('pave', (14, 10, 0.12), (0, 0, 0.0), mat('pave', (0.62, 0.62, 0.64), rough=0.9), r, bevel=0)
    box('road', (30, 6, 0.06), (0, -8, 0.0), mat('road', (0.2, 0.2, 0.22), rough=0.9), r, bevel=0)
    # brick wall + shop behind
    box('brick', (16, 0.4, 5.5), (0, 3.4, 2.75), stripes('brick', (0.55, 0.25, 0.18), (0.48, 0.21, 0.15), freq=22, axis=2), r, bevel=0)
    for i in (-1, 1):
        box('shopwin', (2.6, 0.1, 1.8), (i * 4.2, 3.18, 1.6), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
        box('awning', (3.0, 1.0, 0.08), (i * 4.2, 2.8, 2.75), mat('awn%d' % i, (0.1, 0.4, 0.3) if i < 0 else (0.85, 0.75, 0.3)), r, bevel=0, rot=(0.25, 0, 0))
    cyl('lamp', 0.07, 5.0, (-3.2, 1.2, 2.5), mat('lampm', (0.1, 0.1, 0.1)), r, seg=10)
    sphere('lamph', 0.25, (-3.2, 1.2, 5.1), mat('lampg', (1, 0.95, 0.8), emit=2), r, seg=12)
    red = mat('boxred', (0.78, 0.03, 0.03), rough=0.35)
    gl = mat('boxglass', (0.85, 0.93, 1.0), alpha=0.22, rough=0.1)
    w, h = 0.95, 2.45
    box('pbfloor', (w, w, 0.1), (0, 0, 0.11), red, e, bevel=0)
    box('pbroof', (w + 0.08, w + 0.08, 0.22), (0, 0, h + 0.05), red, e, bevel=0.06)
    box('pbsign', (0.6, 0.02, 0.12), (0, -w / 2 - 0.045, h - 0.02), mat('pbsign', (1, 1, 0.92), emit=1.2), e, bevel=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('pbpost', (0.08, 0.08, h), (sx * (w / 2 - 0.04), sy * (w / 2 - 0.04), h / 2 + 0.1), red, e, bevel=0.01)
    box('pbback', (w, 0.05, h), (0, w / 2 - 0.03, h / 2 + 0.1), red, e, bevel=0)
    for sx in (-1, 1):
        box('pbside', (0.02, w - 0.16, h - 0.5), (sx * (w / 2 - 0.02), 0, h / 2 + 0.3), gl, e, bevel=0)
        for k in range(1, 5):
            box('pbbar', (0.03, w - 0.16, 0.03), (sx * (w / 2 - 0.02), 0, 0.5 + k * 0.42), red, e, bevel=0)
        box('pbkick', (0.03, w - 0.16, 0.45), (sx * (w / 2 - 0.02), 0, 0.33), red, e, bevel=0)
    # phone unit on back wall
    box('pbunit', (0.32, 0.12, 0.45), (0.12, w / 2 - 0.12, 1.35), mat('phonesteel', (0.5, 0.5, 0.55), metal=0.7, rough=0.35), e, bevel=0.01)
    return e


def small_ground(S, kit=(0.1, 0.5, 0.2)):
    """Non-league ground seen from the pitch: touchline at y=5, rail at y=9, houses behind."""
    pitch(S, 120, 44, lines=False)
    r = S.root
    box('tline', (120, 0.12, 0.004), (0, 5.0, 0.024), mat('line', (0.96, 0.96, 0.96), rough=0.8), r, bevel=0)
    mr = mat('rail', (0.92, 0.92, 0.92), rough=0.5)
    box('railN', (64, 0.06, 0.06), (0, 9.0, 1.05), mr, r, bevel=0)
    for i in range(-10, 11):
        cyl('railp', 0.03, 1.05, (i * 3.0, 9.0, 0.52), mr, r, seg=8)
    rnd = random.Random(4)
    for i in range(-6, 7):
        c = rnd.choice(((0.62, 0.32, 0.22), (0.70, 0.38, 0.26), (0.55, 0.28, 0.2)))
        box('house', (5.8, 6, 6), (i * 6.0, 20, 3), mat('house%.2f' % c[0], c, rough=0.9), r, bevel=0)
        box('hroof', (6.0, 7, 0.4), (i * 6.0, 20, 6.2), mat('slate', (0.22, 0.22, 0.26)), r, bevel=0)
        for sx in (-1.3, 1.3):
            box('hwin', (1.2, 0.1, 1.2), (i * 6.0 + sx, 16.96, 4.2), mat('winsky', (0.65, 0.85, 1.0), emit=1.3), r, bevel=0)
        cyl('chim', 0.3, 1.2, (i * 6.0 + 2, 21, 7.0), mat('house0.55', (0.55, 0.28, 0.2)), r, seg=8)
    box('shed', (9, 3, 0.15), (-14, 11.5, 3.0), mat('shedroof', kit, rough=0.6), r, bevel=0)
    box('shedback', (9, 0.15, 3.0), (-14, 12.9, 1.5), mat('shedback', (0.8, 0.8, 0.8)), r, bevel=0)


def trees(S, pts, seed=3):
    rnd = random.Random(seed)
    for x, y in pts:
        h = rnd.uniform(2.2, 3.2)
        cyl('trunk', 0.18, h, (x, y, h / 2), mat('trunk', (0.3, 0.2, 0.1)), S.root, seg=8)
        sphere('crown', rnd.uniform(1.6, 2.2), (x, y, h + 1.2), mat('crown%d' % rnd.randrange(2), (0.10, 0.38 + 0.08 * rnd.random(), 0.12), rough=0.9), S.root, seg=10)


def cones(S, pts):
    m = mat('cone', (1.0, 0.45, 0.05), rough=0.5)
    for x, y in pts:
        cyl('cone', 0.14, 0.32, (x, y, 0.16), m, S.root, r2=0.03, seg=12)


def dressing_room(S, font=None, n=7, empty_idx=3, shirt=((0.82, 0.06, 0.08), (0.95, 0.95, 0.95))):
    r = S.root
    box('drfloor', (12, 7, 0.06), (0, 0, 0), mat('drfloor', (0.55, 0.57, 0.6), rough=0.4), r, bevel=0)
    box('drwall', (12, 0.15, 3.2), (0, 2.6, 1.6), mat('drwall', (0.93, 0.93, 0.90), rough=0.9), r, bevel=0)
    box('drstripe', (12, 0.03, 0.35), (0, 2.51, 2.75), mat('acc_0.750.10', (0.75, 0.10, 0.10)), r, bevel=0)
    mw = mat('lockwood', (0.62, 0.45, 0.26), rough=0.6)
    box('drbench', (n * 1.0 + 0.2, 0.5, 0.08), (0, 1.9, 0.46), mw, r, bevel=0.01)
    box('drbenchb', (n * 1.0 + 0.2, 0.42, 0.44), (0, 1.94, 0.22), mat('lockdark', (0.3, 0.2, 0.12)), r, bevel=0)
    ms = stripes('drshirt', shirt[0], shirt[1], freq=38)
    pegs = []
    for i in range(n):
        x = (i - (n - 1) / 2) * 1.0
        for sx in (-1, 1):
            box('lockdiv', (0.05, 0.5, 2.0), (x + sx * 0.5, 2.25, 1.5), mw, r, bevel=0)
        box('locktop', (1.0, 0.5, 0.05), (x, 2.25, 2.3), mw, r, bevel=0)
        cyl('peg', 0.015, 0.12, (x, 2.42, 2.05), mat('metal', (0.3, 0.3, 0.32), metal=0.6), r, rot=(math.pi / 2, 0, 0), seg=8)
        if i != empty_idx:
            sh = empty('hshirt', (x, 2.30, 1.55), r)
            box('hsbody', (0.46, 0.06, 0.62), (0, 0, 0), ms, sh, bevel=0.02)
            for sx in (-1, 1):
                box('hssl', (0.2, 0.06, 0.22), (sx * 0.30, 0, 0.19), mat('cloth_r', shirt[0], rough=0.8), sh, bevel=0.02, rot=(0, sx * 0.5, 0))
            box('boots', (0.3, 0.25, 0.1), (x, 1.85, 0.56), mat('shoe_b', (0.04, 0.04, 0.04), rough=0.35), r, bevel=0.03)
            box('bag', (0.5, 0.3, 0.28), (x + 0.1, 1.2, 0.17), mat('bag%d' % (i % 2), (0.1, 0.1, 0.35) if i % 2 else (0.5, 0.05, 0.05)), r, bevel=0.06)
        pegs.append(x)
    f3d.area('drl', S.p(0, -2, 3.2), 110, 5, target=S.p(0, 2, 1.2))
    return pegs


def terrace(S):
    r = S.root
    box('terfloor', (14, 10, 0.1), (0, 0, 0), mat('terra', (0.80, 0.62, 0.45), rough=0.8), r, bevel=0)
    mb = mat('balu', (0.93, 0.90, 0.84), rough=0.6)
    box('balrail', (14, 0.22, 0.12), (0, 3.0, 1.0), mb, r, bevel=0.02)
    for i in range(-11, 12):
        cyl('bal', 0.07, 0.95, (i * 0.6, 3.0, 0.5), mb, r, seg=10)
    # villa wall and cypress trees, hills
    box('villa', (5, 4, 6), (-6.5, 6.5, 3), mat('villa', (0.95, 0.85, 0.62), rough=0.9), r, bevel=0)
    box('villaroof', (5.6, 4.6, 0.3), (-6.5, 6.5, 6.1), mat('tile', (0.70, 0.30, 0.18)), r, bevel=0)
    mt = mat('cypress', (0.06, 0.30, 0.12), rough=0.9)
    for i, x in enumerate((-2.5, 1.0, 4.0, 6.5)):
        cyl('cyp', 0.7, 5.5 + (i % 2), (x, 7.5 + (i % 2) * 2, 2.9), mt, r, r2=0.05, seg=10)
        cyl('trunk', 0.12, 0.6, (x, 7.5 + (i % 2) * 2, 0.3), mat('trunk', (0.3, 0.2, 0.1)), r, seg=8)
    sphere('hill', 30, (10, 70, -12), mat('hill', (0.25, 0.50, 0.22), rough=1), r, scale=(2, 1, 0.7), seg=24)
    # table + parasol
    cyl('ttop', 0.5, 0.04, (2.2, 1.0, 0.74), mb, r)
    cyl('tleg', 0.04, 0.74, (2.2, 1.0, 0.37), mb, r, seg=8)
    cyl('para', 1.4, 0.5, (2.2, 1.0, 2.5), mat('parasol', (0.85, 0.12, 0.10), rough=0.8), r, r2=0.03, seg=12)
    cyl('parap', 0.025, 2.5, (2.2, 1.0, 1.25), mat('metal', (0.3, 0.3, 0.32), metal=0.6), r, seg=8)


def hall(S, font=None):
    """Graduation hall stage."""
    r = S.root
    box('hfloor', (16, 10, 0.5), (0, 0, -0.22), mat('stagewood', (0.50, 0.32, 0.17), rough=0.45), r, bevel=0)
    box('hwall', (16, 0.2, 7), (0, 3.6, 3.5), mat('hallwall', (0.90, 0.86, 0.78), rough=0.9), r, bevel=0)
    mcur = stripes('curtain', (0.10, 0.16, 0.45), (0.07, 0.12, 0.36), freq=9, axis=0)
    box('curt', (9, 0.12, 5.5), (0, 3.45, 3.0), mcur, r, bevel=0)
    mcol = mat('column', (0.95, 0.93, 0.88), rough=0.5)
    for x in (-5.6, 5.6):
        cyl('col', 0.35, 6.5, (x, 3.2, 3.25), mcol, r, seg=16)
    mg = mat('gold', (0.9, 0.7, 0.1), rough=0.25, metal=0.8)
    ring('crest', 0.7, 0.10, (0, 3.36, 4.3), mg, r).rotation_euler = (math.pi / 2, 0, 0)
    box('lectern', (0.7, 0.5, 1.1), (2.6, 1.6, 0.55), mat('deskwood', (0.36, 0.20, 0.10), rough=0.4), r, bevel=0.02)
    f3d.area('halll', S.p(0, -4, 5), 220, 6, target=S.p(0, 1, 1.2))


def league_table(S, font=None, highlight=6, rows=10, name='SOUTHAMPTON', wins=3, games=13):
    """Abstract league table: coloured bars, only the highlighted row has a name + result dots."""
    r = S.root
    e = empty('table', (0, 0, 0), r)
    box('tbback', (3.3, 0.1, 6.4), (0, 0.08, 3.2), mat('tbback', (0.06, 0.07, 0.12), rough=0.5), e, bevel=0.03)
    rnd = random.Random(7)
    hl = None
    cols = [(0.1, 0.25, 0.7), (0.9, 0.9, 0.9), (0.8, 0.1, 0.1), (0.95, 0.8, 0.1), (0.1, 0.5, 0.25), (0.45, 0.1, 0.2), (0.2, 0.6, 0.9), (0.9, 0.5, 0.1), (0.15, 0.15, 0.15), (0.5, 0.1, 0.5)]
    for i in range(rows):
        z = 6.0 - i * 0.6
        is_h = i == highlight
        row = empty('row', (0, 0, z), e)
        m = mat('tbrow_h', (0.85, 0.08, 0.10), emit=0.6) if is_h else mat('tbrow%d' % (i % 2), (0.16, 0.18, 0.26) if i % 2 else (0.20, 0.22, 0.31), rough=0.6)
        box('rowbar', (3.0, 0.06, 0.5), (0, 0, 0), m, row, bevel=0.02)
        c = (0.95, 0.95, 0.95) if is_h else cols[i % len(cols)]
        box('rowsq', (0.3, 0.07, 0.3), (-1.25, -0.01, 0), mat('tbsq%d' % i, c, rough=0.5), row, bevel=0.03)
        if is_h:
            text('rowname', name, 0.24, (-0.98, -0.045, 0.07), mat('lbl_white', (1, 1, 1), emit=1.6), row, rot=(math.pi / 2, 0, 0), align='LEFT', font=font)
            for g in range(games):
                won = g in (2, 7, 10)
                sphere('dot', 0.055, (-0.92 + g * 0.17, -0.05, -0.14), mat('dotw', (0.2, 0.9, 0.3), emit=1.5) if won else mat('dotl', (0.25, 0.05, 0.06), rough=0.6), row, scale=(1, 0.4, 1), seg=10)
            hl = row
        else:
            box('rowname', (rnd.uniform(1.0, 1.7), 0.07, 0.12), (-0.2, -0.01, 0), mat('tbgrey', (0.42, 0.45, 0.55), rough=0.6), row, bevel=0.02).location.x = -1.0 + rnd.uniform(0.5, 0.85)
    f3d.area('tbl', S.p(0, -5, 4), 120, 5, target=S.p(0, 0, 3))
    return hl


def scoreboard(S, loc, font=None, home='SOUTHAMPTON', away='LEEDS', score=(0, 2), rot=0.0):
    e = empty('score', loc, S.root)
    e.rotation_euler = (0, 0, rot)
    box('sbback', (11, 0.4, 6.4), (0, 0, 0), mat('sbback', (0.04, 0.04, 0.05), rough=0.4), e, bevel=0.05)
    my = mat('sbamber', (1.0, 0.72, 0.1), emit=3.0)
    mw = mat('lbl_white', (1, 1, 1), emit=1.6)
    R = (math.pi / 2, 0, 0)
    text('sbh', home, 1.25, (0, -0.22, 2.0), mw, e, rot=R, font=font)
    text('sbs', f'{score[0]}  -  {score[1]}', 2.5, (0, -0.22, -0.1), my, e, rot=R, font=font)
    text('sba', away, 1.25, (0, -0.22, -2.3), mw, e, rot=R, font=font)
    for sx in (-1, 1):
        cyl('sbpole', 0.18, 8, (sx * 4.5, 0.1, -7.1), mat('metal', (0.3, 0.3, 0.32), metal=0.6), e, seg=10)
    return e


def sub_board(parent, loc, num, col=(0.95, 0.1, 0.1), font=None, rot=0.0, handle=True):
    e = empty('subboard', loc, parent)
    e.rotation_euler = (0, 0, rot)
    box('sbb', (0.62, 0.04, 0.46), (0, 0, 0), mat('sbblack', (0.03, 0.03, 0.03), rough=0.4), e, bevel=0.01)
    m = mat('subnum%.1f%.1f' % (col[0], col[1]), col, emit=3.0)
    text('sbn1', str(num), 0.36, (0, -0.024, 0), m, e, rot=(math.pi / 2, 0, 0), font=font)
    text('sbn2', str(num), 0.36, (0, 0.024, 0), m, e, rot=(math.pi / 2, 0, math.pi), font=font)
    if handle:
        box('sbhandle', (0.04, 0.03, 0.44), (0, 0, -0.43), mat('sbblack', (0.03, 0.03, 0.03)), e, bevel=0.005)
    return e
