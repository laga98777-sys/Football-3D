"""f3d - biblioteka za fudbalske 3D videe u Blenderu (5.x).
Lik gleda prema -Y, desna ruka mu je na -X, Z je gore. Mjere u metrima.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

FPS = 30
_mats = {}
COL = None          # active collection


# ----------------------------------------------------------------- basics
def reset(fps=30):
    global FPS, _mats
    FPS = fps
    _mats = {}
    _IK.clear(); _fonts.clear(); SHOTS.clear()
    if bpy.app.background:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    else:                       # inside the Blender UI: wipe data, keep the interface
        s = bpy.context.scene
        for m in list(s.timeline_markers):
            s.timeline_markers.remove(m)
        if s.sequence_editor:
            s.sequence_editor_clear()
        for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras,
                     bpy.data.lights, bpy.data.actions, bpy.data.worlds, bpy.data.collections, bpy.data.fonts, bpy.data.sounds,
                     bpy.data.armatures, bpy.data.images):
            try:
                bpy.data.batch_remove(ids=[i for i in coll if not (coll is bpy.data.fonts and i.name == 'Bfont Regular')
                                           and not (coll is bpy.data.images and i.type != 'IMAGE')])
            except Exception as e:
                print('purge', e)
    s = bpy.context.scene
    s.render.fps = fps
    return s


def collection(name):
    global COL
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    COL = c
    return c


def mat(name, color, rough=0.6, metal=0.0, emit=0.0, alpha=1.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    c = tuple(color) + ((1.0,) if len(color) == 3 else ())
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    m.diffuse_color = c
    _mats[name] = m
    return m


def stripes(name, c1, c2, freq=30.0, axis=0, rough=0.7):
    """Two-colour stripes along an object axis (procedural)."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = freq
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = tuple(c1) + (1,)
    mix.inputs['B'].default_value = tuple(c2) + (1,)
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], sn.inputs[0])
    nt.links.new(sn.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    m.diffuse_color = tuple(c1) + (1,)
    _mats[name] = m
    return m


def _obj(name, mesh, loc, m, parent, rot=None, scale=None):
    o = bpy.data.objects.new(name, mesh)
    COL.objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if scale:
        o.scale = scale
    if parent is not None:
        o.parent = parent
    if m is not None and mesh is not None:
        mesh.materials.append(m)
    return o


def _smooth(me):
    for p in me.polygons:
        p.use_smooth = True


def box(name, size, loc=(0, 0, 0), m=None, parent=None, bevel=0.015, rot=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel and bevel > 0:
        bv = min(bevel, min(size) * 0.45)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bv, segments=3, profile=0.5, affect='EDGES')
    bm.to_mesh(me); bm.free()
    if bevel:
        _smooth(me)
    return _obj(name, me, loc, m, parent, rot)


def sphere(name, r, loc=(0, 0, 0), m=None, parent=None, scale=None, seg=20):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=r)
    bm.to_mesh(me); bm.free()
    _smooth(me)
    return _obj(name, me, loc, m, parent, None, scale)


def limb(name, r_top, r_bot, length, m=None, parent=None, loc=(0, 0, 0), seg=14):
    """Tapered cylinder hanging down (-Z) from its origin, with round ends."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r_bot, radius2=r_top, depth=length)
    bmesh.ops.translate(bm, vec=(0, 0, -length / 2), verts=bm.verts)
    for rr, zz in ((r_top, 0.0), (r_bot, -length)):
        g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=8, radius=rr)
        bmesh.ops.translate(bm, vec=(0, 0, zz), verts=g['verts'])
    bm.to_mesh(me); bm.free()
    _smooth(me)
    return _obj(name, me, loc, m, parent)


def loft(name, rings, m=None, parent=None, loc=(0, 0, 0), seg=16, subsurf=1, scale=None):
    """Smooth body part from elliptical cross-sections. rings: [(z, rx, ry[, cx, cy])], bottom to top or top to bottom."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    loops = []
    sg = 1 if rings[-1][0] > rings[0][0] else -1
    cap0 = (rings[0][0] - sg * 0.012, rings[0][1] * 0.72, rings[0][2] * 0.72) + tuple(rings[0][3:])
    cap1 = (rings[-1][0] + sg * 0.012, rings[-1][1] * 0.72, rings[-1][2] * 0.72) + tuple(rings[-1][3:])
    hold0 = (rings[0][0] + sg * 0.004,) + tuple(rings[0][1:])
    hold1 = (rings[-1][0] - sg * 0.004,) + tuple(rings[-1][1:])
    rings = [cap0, rings[0], hold0] + list(rings[1:-1]) + [hold1, rings[-1], cap1]
    for r in rings:
        z, rx, ry = r[0], r[1], r[2]
        cx, cy = (r[3], r[4]) if len(r) > 3 else (0.0, 0.0)
        loops.append([bm.verts.new((cx + rx * math.cos(2 * math.pi * i / seg), cy + ry * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    up = rings[-1][0] > rings[0][0]
    for a, b in zip(loops[:-1], loops[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            f = (a[i], a[j], b[j], b[i]) if up else (a[i], b[i], b[j], a[j])
            bm.faces.new(f)
    bm.faces.new(loops[0][::-1] if up else loops[0])
    bm.faces.new(loops[-1] if up else loops[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    _smooth(me)
    o = _obj(name, me, loc, m, parent, None, scale)
    if subsurf:
        md = o.modifiers.new('sub', 'SUBSURF'); md.levels = subsurf; md.render_levels = subsurf
    return o


def cyl(name, r, depth, loc=(0, 0, 0), m=None, parent=None, rot=None, seg=24, r2=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    bm.to_mesh(me); bm.free()
    _smooth(me)
    return _obj(name, me, loc, m, parent, rot)


def ring(name, r, w, loc, m, parent=None, seg=48, h=0.004):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        vs.append((bm.verts.new(((r - w / 2) * math.cos(a), (r - w / 2) * math.sin(a), h)),
                   bm.verts.new(((r + w / 2) * math.cos(a), (r + w / 2) * math.sin(a), h))))
    for i in range(seg):
        a, b = vs[i], vs[(i + 1) % seg]
        bm.faces.new((a[0], a[1], b[1], b[0]))
    bm.to_mesh(me); bm.free()
    return _obj(name, me, loc, m, parent)


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.05
    COL.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


_fonts = {}


def text(name, body, size, loc, m, parent=None, rot=None, align='CENTER', font=None, extrude=0.0, valign='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = valign
    cu.extrude = extrude
    if font and os.path.exists(font):
        if font not in _fonts:
            _fonts[font] = bpy.data.fonts.load(font)
        cu.font = _fonts[font]
    o = bpy.data.objects.new(name, cu)
    COL.objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    cu.materials.append(m)
    return o


_CUR = ['BEZIER']
_IK = {}


class interp:
    """with interp('LINEAR'): keys inserted inside get that interpolation (applied by finalize())."""
    def __init__(self, kind):
        self.kind = kind

    def __enter__(self):
        _CUR.append(self.kind)

    def __exit__(self, *a):
        _CUR.pop()


def _ki(o, path, f):
    o.keyframe_insert(path, frame=f)
    if _CUR[-1] != 'BEZIER':
        _IK.setdefault((o.name, path), {})[int(f)] = _CUR[-1]
    else:
        d = _IK.get((o.name, path))
        if d and int(f) in d:
            del d[int(f)]


def key(o, path, f, value=None, index=-1):
    if value is not None:
        setattr(o, path, value)
    _ki(o, path, f)


def _fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                cb = strip.channelbag(ad.action_slot)
                if cb:
                    out += list(cb.fcurves)
    except Exception:
        out = list(getattr(act, 'fcurves', []))
    return out


def finalize():
    """Apply LINEAR / CONSTANT interpolation recorded while keying."""
    n = 0
    for (name, path), frames in _IK.items():
        o = bpy.data.objects.get(name)
        if not o or not frames:
            continue
        for fc in _fcurves(o):
            if fc.data_path != path:
                continue
            for kp in fc.keyframe_points:
                k = frames.get(int(round(kp.co.x)))
                if k:
                    kp.interpolation = k
                    n += 1
            fc.update()
    return n


def show_between(o, f0, f1):
    """Object exists only between f0 and f1 (scale trick, constant keys)."""
    with interp('CONSTANT'):
        key(o, 'scale', max(0, f0 - 1), (0.0001,) * 3)
        key(o, 'scale', f0, (1, 1, 1))
        key(o, 'scale', f1, (0.0001,) * 3)


# ----------------------------------------------------------------- character
SKIN = {'light': (0.87, 0.62, 0.48), 'fair': (0.92, 0.70, 0.58), 'tan': (0.72, 0.48, 0.33),
        'olive': (0.66, 0.44, 0.30), 'brown': (0.36, 0.21, 0.13), 'dark': (0.22, 0.13, 0.08)}

JOINTS = ('spine', 'neck', 'shL', 'shR', 'elL', 'elR', 'hipL', 'hipR', 'knL', 'knR')


class Char:
    """Stylised human. Pose values in radians, positive = forward / outward / bent."""

    def __init__(self, name, skin='light', hair='short', hair_col=(0.08, 0.06, 0.05), outfit='kit',
                 top=(0.8, 0.1, 0.1), top2=None, bottom=(0.05, 0.05, 0.05), socks=None, shoes=(0.04, 0.04, 0.04),
                 number=None, height=1.0, build=1.0, moustache=False, glasses=False, tie=None,
                 silhouette=False, font=None, cap=False):
        self.name = name
        n = name
        sk = SKIN.get(skin, skin) if not silhouette else (0.02, 0.02, 0.025)
        M = lambda k, c, **kw: mat(f'{k}_{"%.2f_%.2f_%.2f" % tuple(c[:3])}', c, **kw)
        if silhouette:
            top = bottom = shoes = hair_col = (0.02, 0.02, 0.025); top2 = None; socks = None
        mskin = M('skin', sk, rough=0.55)
        mtop = stripes(f'str_{n}', top, top2, freq=38.0) if top2 else M('cloth', top, rough=0.8)
        msleeve = M('cloth', top, rough=0.8)
        mbot = M('cloth', bottom, rough=0.8)
        msock = M('cloth', socks if socks else bottom, rough=0.8)
        mshoe = M('shoe', shoes, rough=0.35)
        mhair = M('hair', hair_col, rough=0.75)
        long = outfit in ('suit', 'track', 'gown')
        b = build
        self.j = {}
        self.root = empty(n + '_root')
        self.root.rotation_mode = 'XYZ'
        hips = empty(n + '_hips', (0, 0, 0.92), self.root)
        self.hips = hips
        self.hip_z = 0.92
        J = self.j
        J['spine'] = empty(n + '_spine', (0, 0, 0.06), hips)
        J['neck'] = empty(n + '_neck', (0, 0, 0.545), J['spine'])
        for s, sx in (('L', 1), ('R', -1)):
            J['sh' + s] = empty(n + '_sh' + s, (sx * 0.238 * b, 0, 0.445), J['spine'])
            J['el' + s] = empty(n + '_el' + s, (0, 0, -0.29), J['sh' + s])
            J['hip' + s] = empty(n + '_hip' + s, (sx * 0.092 * b, 0, 0.0), hips)
            J['kn' + s] = empty(n + '_kn' + s, (0, 0, -0.42), J['hip' + s])
        for e in J.values():
            e.rotation_mode = 'XYZ'
        mcollar = M('cloth', top2 if top2 else tuple(min(1, c * 0.6 + 0.02) for c in top), rough=0.8)
        # pelvis + torso (shaped: waist, chest, shoulders)
        loft(n + '_pelvis', [(-0.125, 0.085 * b, 0.085 * b), (-0.06, 0.160 * b, 0.112 * b), (0.03, 0.172 * b, 0.115 * b), (0.11, 0.160 * b, 0.105 * b)], mbot, hips)
        low = [(-0.16, 0.185 * b, 0.125 * b)] if outfit == 'suit' else []
        tor = loft(n + '_torso', low + [(-0.05, 0.168 * b, 0.110 * b), (0.08, 0.158 * b, 0.104 * b), (0.22, 0.186 * b, 0.118 * b),
                                  (0.36, 0.206 * b, 0.128 * b, 0, -0.006), (0.445, 0.200 * b, 0.112 * b), (0.505, 0.130 * b, 0.088 * b),
                                  (0.535, 0.066, 0.062)], mtop, J['spine'])
        self.torso = tor
        if outfit == 'gown':
            loft(n + '_gown', [(-0.66, 0.30, 0.26), (-0.2, 0.23, 0.17), (0.1, 0.19, 0.125)], mtop, J['spine'])
        if outfit == 'suit':
            mshirt = M('cloth', (0.93, 0.93, 0.93), rough=0.7)
            box(n + '_shirt', (0.085, 0.02, 0.24), (0, -0.118 * b, 0.375), mshirt, J['spine'], bevel=0.008)
            box(n + '_scol', (0.135, 0.12, 0.022), (0, -0.012, 0.532), mshirt, J['spine'], bevel=0.012)
            for sx in (1, -1):
                box(n + '_lapel', (0.05, 0.016, 0.26), (sx * 0.062, -0.121 * b, 0.37), msleeve, J['spine'], bevel=0.005, rot=(0, sx * 0.22, 0))
            if tie:
                box(n + '_tie', (0.036, 0.014, 0.22), (0, -0.128 * b, 0.375), M('cloth', tie, rough=0.5), J['spine'], bevel=0.005)
                box(n + '_knot', (0.045, 0.02, 0.04), (0, -0.126 * b, 0.495), M('cloth', tie, rough=0.5), J['spine'], bevel=0.008)
        elif not silhouette:
            cyl(n + '_collar', 0.076, 0.035, (0, 0, 0.53), mcollar, J['spine'], seg=18, r2=0.066)
            if outfit == 'track':
                box(n + '_zip', (0.012, 0.01, 0.30), (0, -0.123 * b, 0.36), M('cloth', (0.85, 0.85, 0.85), rough=0.4), J['spine'], bevel=0)
        if number is not None:
            mnum = M('num', (0.03, 0.03, 0.03) if sum(top) > 1.5 or top2 else (0.95, 0.95, 0.95), rough=0.6)
            text(n + '_num', str(number), 0.23, (0, 0.128 * b + 0.004, 0.27), mnum, J['spine'],
                 rot=(math.pi / 2, 0, math.pi), font=font, extrude=0.002)
            text(n + '_numf', str(number), 0.075, (0.085, -0.127 * b - 0.004, 0.385), mnum, J['spine'],
                 rot=(math.pi / 2, 0, 0), font=font, extrude=0.002)
        # neck + head
        loft(n + '_neckm', [(-0.03, 0.056, 0.056), (0.05, 0.050, 0.052), (0.11, 0.052, 0.054)], mskin, J['neck'], subsurf=0)
        hd = empty(n + '_head', (0, 0, 0.20), J['neck'])
        hd.scale = (1.06, 1.06, 1.06)
        self.head = hd
        sphere(n + '_skull', 0.112, (0, 0, 0.004), mskin, hd, scale=(0.97, 1.07, 1.16), seg=32)
        sphere(n + '_jaw', 0.088, (0, -0.016, -0.062), mskin, hd, scale=(0.98, 1.04, 0.90), seg=24)
        sphere(n + '_chin', 0.040, (0, -0.072, -0.108), mskin, hd, scale=(1.15, 0.8, 0.75), seg=14)
        for sx in (1, -1):
            sphere(n + '_ear', 0.027, (sx * 0.107, 0.012, -0.012), mskin, hd, scale=(0.42, 0.75, 1.15), seg=12)
            if not silhouette:
                dark = sk[0] < 0.5
                sphere(n + '_eye', 0.0235, (sx * 0.043, -0.094, 0.016), mat('eyew', (0.96, 0.96, 0.96), rough=0.2), hd,
                       scale=(1.12, 0.50, 0.92), seg=16)
                sphere(n + '_iris', 0.0125, (sx * 0.043, -0.1045, 0.015), mat('iris', (0.20, 0.11, 0.05), rough=0.2), hd,
                       scale=(1, 0.42, 1), seg=14)
                sphere(n + '_pup', 0.0065, (sx * 0.043, -0.1085, 0.015), mat('pupil', (0.01, 0.01, 0.01), rough=0.1), hd,
                       scale=(1, 0.4, 1), seg=10)
                box(n + '_lid', (0.050, 0.014, 0.008), (sx * 0.043, -0.1035, 0.036), M('skin', tuple(c * 0.72 for c in sk), rough=0.6), hd, bevel=0.003)
                box(n + '_brow', (0.050, 0.014, 0.012), (sx * 0.045, -0.107, 0.054), mhair, hd, bevel=0.005, rot=(0, -sx * 0.10, 0))
        if not silhouette:
            loft(n + '_nose', [(-0.022, 0.017, 0.016, 0, -0.006), (-0.008, 0.014, 0.014, 0, -0.003), (0.032, 0.008, 0.008, 0, 0.008)],
                 mskin, hd, (0, -0.112, -0.012), seg=10, subsurf=1)
            lipc = (0.30, 0.13, 0.11) if sk[0] < 0.5 else (0.62, 0.30, 0.27)
            box(n + '_mouth', (0.056, 0.010, 0.011), (0, -0.104, -0.064), mat('lip%.2f' % lipc[0], lipc, rough=0.45), hd, bevel=0.004)
            box(n + '_mline', (0.050, 0.008, 0.003), (0, -0.1075, -0.062), mat('mline', (0.12, 0.05, 0.05), rough=0.6), hd, bevel=0)
            if moustache:
                box(n + '_mous', (0.078, 0.020, 0.022), (0, -0.110, -0.044), mhair, hd, bevel=0.008)
            if glasses:
                mg = mat('glass_frame', (0.03, 0.03, 0.03), rough=0.3)
                for sx in (1, -1):
                    ring(n + '_gl', 0.027, 0.006, (sx * 0.044, -0.119, 0.017), mg, hd, seg=16).rotation_euler = (math.pi / 2, 0, 0)
                box(n + '_glb', (0.03, 0.005, 0.005), (0, -0.119, 0.022), mg, hd, bevel=0)
        self._hair(hair, mhair, hd)
        if cap:   # graduation cap
            mc = mat('gradcap', (0.03, 0.03, 0.05), rough=0.6)
            box(n + '_capb', (0.21, 0.21, 0.07), (0, 0.01, 0.118), mc, hd, bevel=0.02)
            box(n + '_capt', (0.34, 0.34, 0.014), (0, 0.01, 0.160), mc, hd, bevel=0.004)
            box(n + '_tassel', (0.012, 0.012, 0.12), (0.15, -0.13, 0.10), mat('gold', (0.9, 0.7, 0.1), rough=0.4), hd, bevel=0.003)
        # arms
        short_sl = (not long) and not silhouette
        for s, sx in (('L', 1), ('R', -1)):
            sphere(n + '_delt' + s, 0.057 * b, (0, 0, 0.0), msleeve, J['sh' + s], scale=(1.0, 1.0, 0.95), seg=16)
            loft(n + '_uarm' + s, [(0.0, 0.054 * b, 0.056 * b), (-0.13, 0.050 * b, 0.053 * b), (-0.29, 0.041 * b, 0.043 * b)],
                 mskin if short_sl else msleeve, J['sh' + s], seg=12)
            if short_sl:
                loft(n + '_sleeve' + s, [(0.03, 0.060 * b, 0.062 * b), (-0.15, 0.060 * b, 0.063 * b), (-0.17, 0.058 * b, 0.060 * b)], msleeve, J['sh' + s], seg=12)
            sphere(n + '_elb' + s, 0.0415 * b, (0, 0, 0), msleeve if long else mskin, J['el' + s], seg=12)
            loft(n + '_farm' + s, [(0.0, 0.042 * b, 0.044 * b), (-0.09, 0.044 * b, 0.046 * b), (-0.265, 0.030 * b, 0.034 * b)],
                 msleeve if long else mskin, J['el' + s], seg=12)
            hnd = empty(n + '_hand' + s, (0, 0, -0.238), J['el' + s])
            box(n + '_palm' + s, (0.034, 0.078, 0.085), (0, 0, -0.045), mskin, hnd, bevel=0.014)
            box(n + '_fing' + s, (0.028, 0.074, 0.070), (-sx * 0.008, -0.002, -0.112), mskin, hnd, bevel=0.012, rot=(0, -sx * 0.25, 0))
            box(n + '_thumb' + s, (0.026, 0.026, 0.060), (-sx * 0.012, -0.045, -0.060), mskin, hnd, bevel=0.010, rot=(0.45, 0, 0))
        # legs
        for s in ('L', 'R'):
            loft(n + '_thigh' + s, [(0.03, 0.084 * b, 0.090 * b), (-0.14, 0.082 * b, 0.088 * b), (-0.33, 0.060 * b, 0.064 * b), (-0.42, 0.052 * b, 0.054 * b)],
                 mbot if long else mskin, J['hip' + s], seg=12)
            if not long:
                loft(n + '_short' + s, [(0.04, 0.094 * b, 0.100 * b), (-0.20, 0.098 * b, 0.104 * b), (-0.215, 0.094 * b, 0.100 * b)], mbot, J['hip' + s], seg=12)
            sphere(n + '_knee' + s, 0.0525 * b, (0, 0, 0), mbot if long else mskin, J['kn' + s], seg=12)
            loft(n + '_shin' + s, [(0.0, 0.052 * b, 0.054 * b), (-0.11, 0.056 * b, 0.062 * b, 0, 0.008), (-0.30, 0.040 * b, 0.042 * b), (-0.425, 0.038 * b, 0.040 * b)],
                 mbot if long else msock, J['kn' + s], seg=12)
            if not long and not silhouette:
                loft(n + '_socktop' + s, [(-0.045, 0.060 * b, 0.064 * b), (-0.085, 0.061 * b, 0.066 * b)], mcollar, J['kn' + s], seg=12, subsurf=0)
            box(n + '_foot' + s, (0.098, 0.255, 0.075), (0, -0.058, -0.452), mshoe, J['kn' + s], bevel=0.034)
            box(n + '_sole' + s, (0.102, 0.262, 0.022), (0, -0.058, -0.486), mat('sole', (0.10, 0.10, 0.10), rough=0.6), J['kn' + s], bevel=0.008)
            box(n + '_toe' + s, (0.094, 0.07, 0.055), (0, -0.165, -0.462), mshoe, J['kn' + s], bevel=0.026)
        self.origin = (0.0, 0.0)
        self.height = height
        self.root.scale = (height,) * 3
        self.state = dict(x=0.0, y=0.0, z=0.0, heading=0.0, bob=0.0, lean=0.0, twist=0.0, side=0.0,
                          head_pitch=0.0, head_yaw=0.0, head_tilt=0.0,
                          armL=(0.0, 0.10, 0.0), armR=(0.0, 0.10, 0.0), elL=0.12, elR=0.12,
                          legL=(0.0, 0.0), legR=(0.0, 0.0), knL=0.0, knR=0.0, hips_pitch=0.0)

    def _hair(self, style, m, hd):
        if style in (None, 'bald'):
            return
        r = {'short': 0.1175, 'curly': 0.128, 'afro': 0.14, 'side': 0.121, 'thin': 0.1165}.get(style, 0.1175)
        front = {'thin': 0.112, 'side': 0.070, 'short': 0.082}.get(style, 0.085)
        me = bpy.data.meshes.new('hair')
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=r)
        bmesh.ops.scale(bm, vec=(0.99, 1.08, 1.17), verts=bm.verts)

        def line(v):
            t = max(-1.0, min(1.0, -v.co.y / 0.125))            # 1 at the front, -1 at the back
            side = abs(v.co.x) / 0.115
            if t > 0:
                return 0.015 + (front - 0.015) * t - 0.030 * side * t
            return 0.015 + 0.075 * t                              # back of the head: hair goes lower
        dead = [v for v in bm.verts if v.co.z < line(v)]
        bmesh.ops.delete(bm, geom=dead, context='VERTS')
        bm.to_mesh(me); bm.free()
        _smooth(me)
        o = _obj(self.name + '_hair', me, (0, 0.004, 0.008), m, hd)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.014; sol.offset = 1
        sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
        if style == 'side':
            sphere(self.name + '_quiff', 0.05, (0.025, -0.085, 0.118), m, hd, scale=(1.6, 0.8, 0.5), seg=14)
        if style in ('short', 'curly'):
            for sx in (1, -1):
                box(self.name + '_sideb', (0.012, 0.026, 0.045), (sx * 0.106, -0.020, 0.005), m, hd, bevel=0.005)

    # ---- posing
    def pose(self, f, **kw):
        """Key the whole pose at frame f. Unspecified parts keep their last value."""
        st = self.state
        st.update(kw)
        r, J = self.root, self.j
        r.location = (self.origin[0] + st['x'], self.origin[1] + st['y'], st['z'])
        r.rotation_euler = (0, 0, st['heading'])
        self.hips.location = (0, 0, self.hip_z + st['bob'])
        self.hips.rotation_euler = (st['hips_pitch'], 0, 0)
        J['spine'].rotation_euler = (st['lean'], st['side'], st['twist'])
        J['neck'].rotation_euler = (st['head_pitch'], st['head_tilt'], st['head_yaw'])
        for s, sx in (('L', 1), ('R', -1)):
            fwd, out, tw = st['arm' + s]
            J['sh' + s].rotation_euler = (-fwd, -sx * out, sx * tw)
            J['el' + s].rotation_euler = (-st['el' + s], 0, 0)
            lf, lo = st['leg' + s]
            J['hip' + s].rotation_euler = (-lf, -sx * lo, 0)
            J['kn' + s].rotation_euler = (st['kn' + s], 0, 0)
        _ki(r, 'location', f)
        _ki(r, 'rotation_euler', f)
        _ki(self.hips, 'location', f)
        _ki(self.hips, 'rotation_euler', f)
        for e in J.values():
            _ki(e, 'rotation_euler', f)

    def show(self, f0, f1):
        with interp('CONSTANT'):
            key(self.root, 'scale', max(0, f0 - 1), (0.0001,) * 3)
            key(self.root, 'scale', f0, (self.height,) * 3)
            key(self.root, 'scale', f1, (0.0001,) * 3)

    def place(self, f, x, y, heading=0.0, **kw):
        self.pose(f, x=x, y=y, heading=heading, **kw)

    def idle(self, f0, f1, amp=1.0, seed=0):
        """Calm breathing / weight shift - slow, no jitter."""
        base = dict(self.state)
        rnd = random.Random(seed)
        ph = rnd.random() * 6.28
        step = 10
        f = f0
        while f <= f1:
            t = (f - f0) / FPS
            a = math.sin(t * 1.6 + ph)
            b = math.sin(t * 0.9 + ph * 2)
            self.pose(f, lean=base['lean'] + 0.012 * amp * a, side=base['side'] + 0.010 * amp * b,
                      head_yaw=base['head_yaw'] + 0.03 * amp * b, head_pitch=base['head_pitch'] + 0.015 * amp * a,
                      bob=base['bob'] - 0.004 * amp * (0.5 + 0.5 * a))
            f += step
        self.state.update(base)

    def move(self, f0, f1, p0, p1, style='walk', face=None, wobble=0.0, arms=True):
        """Walk / run from p0 to p1 with a foot cycle matched to the distance (no sliding)."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        dist = math.hypot(dx, dy)
        hd = math.atan2(dx, -dy) if face is None else face
        A, K, cyc, lean, el, armA = {'walk': (0.42, 0.75, 1.45, 0.03, 0.25, 0.45),
                                     'jog': (0.62, 1.15, 2.1, 0.10, 1.2, 0.7),
                                     'run': (0.80, 1.45, 2.8, 0.16, 1.4, 0.9)}[style]
        ncyc = max(1, round(dist / cyc)) if dist > 0.3 else 0
        step = 2
        n = max(1, (f1 - f0) // step)
        with interp('LINEAR'):
            for i in range(n + 1):
                f = f0 + round((f1 - f0) * i / n)
                u = i / n
                ph = 2 * math.pi * ncyc * u
                s, c = math.sin(ph), math.cos(ph)
                env = min(1.0, u * 6, (1 - u) * 6) if ncyc else 0.0   # ease stride in/out
                w = wobble * math.sin(ph * 0.5 + 1.0)
                kw = dict(x=p0[0] + dx * u, y=p0[1] + dy * u, heading=hd + 0.25 * w,
                          legL=(A * s * env, 0.02), legR=(-A * s * env, 0.02),
                          knL=K * max(0.0, c) * env + 0.05, knR=K * max(0.0, -c) * env + 0.05,
                          bob=-0.035 * env * (1 - abs(s)) * (A / 0.42) - 0.01, lean=lean * env, side=0.5 * w,
                          twist=0.10 * s * env)
                if arms:
                    kw.update(armL=(-armA * s * env, 0.12 + abs(w) * 1.6, 0), armR=(armA * s * env, 0.12 + abs(w) * 1.6, 0),
                              elL=el * (env if style != 'walk' else 1) + 0.1, elR=el * (env if style != 'walk' else 1) + 0.1)
                self.pose(f, **kw)

    # ---- helpers
    def arm_to(self, s, target, prefer_out=0.25):
        """Solve shoulder+elbow so the hand reaches `target` (spine-local coords: x side, -y front, z up from waist).
        Returns {'armX': (fwd, out, twist), 'elX': bend}."""
        from mathutils import Euler
        sx = 1 if s == 'L' else -1
        sh = Vector(self.j['sh' + s].location)
        tg = Vector(target)
        L = 0.29   # hand centre sits ~0.31 below the elbow

        def fk(p):
            R = Euler((-p[0], -sx * p[1], sx * p[2]), 'XYZ').to_matrix()
            elb = sh + R @ Vector((0, 0, -L))
            hand = elb + (R @ Euler((-p[3], 0, 0), 'XYZ').to_matrix()) @ Vector((0, 0, -L))
            return elb, hand

        lim = ((-1.0, 3.0), (-0.5, 2.6), (-1.3, 1.3), (0.05, 2.6))

        def cost(p):
            elb, hand = fk(p)
            c = (hand - tg).length
            c += 0.6 * max(0.0, 0.23 - sx * elb.x) if elb.z < 0.44 else 0.0   # elbow not inside torso
            c += 0.02 * abs(p[2]) + 0.01 * abs(p[1] - prefer_out)
            return c

        best, bc = None, 1e9
        for start in ((0.6, 0.3, 0.0, 1.2), (1.4, 0.6, 0.5, 1.8), (0.3, 1.0, -0.4, 0.8), (2.0, 0.3, 0.8, 0.6)):
            p = list(start)
            step = 0.4
            c = cost(p)
            while step > 0.004:
                moved = False
                for i in range(4):
                    for d in (step, -step):
                        q = list(p)
                        q[i] = min(lim[i][1], max(lim[i][0], q[i] + d))
                        cq = cost(q)
                        if cq < c - 1e-6:
                            p, c, moved = q, cq, True
                if not moved:
                    step *= 0.5
            if c < bc:
                best, bc = p, c
        return {'arm' + s: (best[0], best[1], best[2]), 'el' + s: best[3]}

    SIT = dict(bob=-0.36, legL=(1.5, 0.03), legR=(1.5, 0.03), knL=1.5, knR=1.5)
    KNEEL = dict(bob=-0.44, legL=(1.5, 0.05), knL=1.5, legR=(0.0, 0.03), knR=1.55)


def ease_keys(ch, frames_poses):
    """[(frame, dict), ...] -> smooth bezier pose keys."""
    for f, kw in frames_poses:
        ch.pose(f, **kw)


# ----------------------------------------------------------------- world / camera
def world(sun_rot=(0.85, 0.0, 0.7), sun=2.3, sky=0.75):
    s = bpy.context.scene
    w = bpy.data.worlds.new('World')
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.78, 0.88, 1.0, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.22, 0.50, 0.95, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = sky
    sd = bpy.data.lights.new('Sun', 'SUN')
    sd.energy = sun
    sd.angle = math.radians(6)
    so = bpy.data.objects.new('Sun', sd)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = sun_rot
    return so


def area(name, loc, power, size=3.0, color=(1, 1, 1), target=(0, 0, 0)):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = power
    d.size = size
    d.color = color
    o = bpy.data.objects.new(name, d)
    COL.objects.link(o)
    o.location = loc
    v = Vector(target) - Vector(loc)
    o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    return o


SHOTS = {}


def activate(idx):
    """Show only what shot `idx` needs (its own collection, its set, shared extras) and use its camera."""
    sh = SHOTS[idx]
    keep = set(sh.cols) | {'world'}
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = lc.name not in keep
    bpy.context.scene.camera = sh.cam
    return sh


def shot_at(frame):
    best = None
    for i, sh in SHOTS.items():
        if sh.f0 <= frame and (best is None or sh.f0 > SHOTS[best].f0):
            best = i
    return best


class Shot:
    """One camera cut: camera path + look-at target, bound to the timeline by a marker."""

    def __init__(self, idx, f0, f1, fov=38.0, origin=(0.0, 0.0)):
        self.idx, self.f0, self.f1 = idx, f0, f1
        self.o = origin
        self.cols = [COL.name]
        SHOTS[idx] = self
        cd = bpy.data.cameras.new(f'cam{idx:02d}')
        cd.sensor_fit = 'VERTICAL'
        cd.angle_y = math.radians(fov)
        cd.clip_start = 0.05
        cd.clip_end = 600
        self.fov = fov
        self.cam = bpy.data.objects.new(f'cam{idx:02d}', cd)
        COL.objects.link(self.cam)
        self.tgt = empty(f'tgt{idx:02d}')
        c = self.cam.constraints.new('TRACK_TO')
        c.target = self.tgt
        c.track_axis = 'TRACK_NEGATIVE_Z'
        c.up_axis = 'UP_Y'
        mk = bpy.context.scene.timeline_markers.new(f's{idx:02d}', frame=f0)
        mk.camera = self.cam

    def path(self, c0, c1, t0, t1=None):
        """Camera glides c0->c1 looking at t0->t1 for the whole shot (always moving, constant speed)."""
        t1 = t1 or t0
        ox, oy = self.o
        c0, c1, t0, t1 = [(p[0] + ox, p[1] + oy, p[2]) for p in (c0, c1, t0, t1)]
        with interp('LINEAR'):
            key(self.cam, 'location', self.f0, c0)
            key(self.cam, 'location', self.f1, c1)
            key(self.tgt, 'location', self.f0, t0)
            key(self.tgt, 'location', self.f1, t1)
        self.c0, self.c1, self.t0, self.t1 = c0, c1, t0, t1

    # ---- labels (parented to the camera, unlit)
    def _plane(self, d=1.0):
        hh = d * math.tan(math.radians(self.fov) / 2)
        return hh, hh * 9 / 16

    def tag(self, body, font=None):
        """Small place/date tag in the top-left corner."""
        hh, hw = self._plane()
        mw = mat('lbl_white', (1, 1, 1), emit=1.6)
        mr = mat('lbl_red', (0.9, 0.05, 0.08), emit=1.6)
        mk = mat('lbl_dark', (0.02, 0.02, 0.03), emit=0.0)
        x, y = -hw * 0.86, hh * 0.74
        t = text(f'tag{self.idx}', body, hh * 0.058, (x + hh * 0.03, y, -1.0), mw, self.cam, align='LEFT', font=font)
        w = len(body) * hh * 0.058 * 0.47 + hh * 0.06
        bg = box(f'tagbg{self.idx}', (w, hh * 0.105, 0.0005), (x + w / 2, y + hh * 0.003, -1.002), mk, self.cam, bevel=0)
        bar = box(f'tagbar{self.idx}', (hh * 0.016, hh * 0.105, 0.0006), (x, y + hh * 0.003, -0.999), mr, self.cam, bevel=0)
        for o in (t, bg, bar):
            show_between(o, self.f0, self.f1)
        return t

    def big(self, body, at, font=None, color=(1.0, 0.85, 0.05), size=0.20, y=0.28, until=None):
        """One big word in the middle, pops in smoothly at frame `at`."""
        hh, hw = self._plane()
        mc = mat('lbl_%s' % ('%.2f%.2f%.2f' % color), color, emit=1.8)
        mk = mat('lbl_black', (0.0, 0.0, 0.0), emit=0.0)
        sz = hh * size
        maxw = hw * 1.75
        est = len(body) * sz * 0.50
        if est > maxw:
            sz *= maxw / est
        holder = empty(f'big{self.idx}', (0, hh * y, -1.0), self.cam)
        text(f'bigt{self.idx}', body, sz, (0, 0, 0), mc, holder, font=font)
        for k, (ox, oy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))):
            text(f'bigo{self.idx}_{k}', body, sz, (ox * sz * 0.045, oy * sz * 0.045, -0.002), mk, holder, font=font)
        end = until or self.f1
        with interp('CONSTANT'):
            key(holder, 'scale', max(0, at - 1), (0.0001,) * 3)
        key(holder, 'scale', at, (0.55,) * 3)
        key(holder, 'scale', at + 4, (1.08,) * 3)
        key(holder, 'scale', at + 8, (1.0,) * 3)
        with interp('CONSTANT'):
            key(holder, 'scale', end - 1, (1.0,) * 3)
            key(holder, 'scale', end, (0.0001,) * 3)
        return holder


# ----------------------------------------------------------------- render
def render_setup(path, w=1080, h=1920, samples=32, preview=False):
    s = bpy.context.scene
    r = s.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y = w, h
    r.resolution_percentage = 50 if preview else 100
    r.fps = FPS
    for k, v in (('taa_render_samples', 12 if preview else samples), ('use_shadows', True),
                 ('use_raytracing', False)):
        try:
            setattr(s.eevee, k, v)
        except Exception:
            pass
    try:
        s.view_settings.view_transform = 'Standard'
        s.view_settings.look = 'Medium High Contrast'
    except Exception:
        try:
            s.view_settings.look = 'Punchy'
        except Exception:
            pass
    try:
        s.view_settings.exposure = 0.0
    except Exception:
        pass
    r.filepath = path
    try:
        r.image_settings.media_type = 'VIDEO'
    except Exception:
        pass
    try:
        r.image_settings.file_format = 'FFMPEG'
        r.ffmpeg.format = 'MPEG4'
        r.ffmpeg.codec = 'H264'
        r.ffmpeg.constant_rate_factor = 'HIGH'
        r.ffmpeg.audio_codec = 'AAC'
        r.ffmpeg.audio_bitrate = 192
    except Exception as e:
        print('video settings', e)


def add_audio(path):
    s = bpy.context.scene
    se = s.sequence_editor or s.sequence_editor_create()
    try:
        return se.strips.new_sound('voice', path, 1, 1)
    except AttributeError:
        return se.sequences.new_sound('voice', path, 1, 1)


def still(path, frame, pct=50):
    """Render one preview frame as JPG."""
    s = bpy.context.scene
    if SHOTS:
        activate(shot_at(frame))
    s.frame_set(frame)
    r = s.render
    old = (r.filepath, r.resolution_percentage, r.use_sequencer)
    try:
        mt = r.image_settings.media_type
        r.image_settings.media_type = 'IMAGE'
    except Exception:
        mt = None
    ff = r.image_settings.file_format
    r.image_settings.file_format = 'JPEG'
    r.filepath = path
    r.resolution_percentage = pct
    r.use_sequencer = False
    bpy.ops.render.render(write_still=True)
    r.filepath, r.resolution_percentage, r.use_sequencer = old
    if mt:
        r.image_settings.media_type = mt
    try:
        r.image_settings.file_format = ff
    except Exception:
        pass


def render_shots(outdir, only=None, progress=None, mult=1, blur=False):
    """Render each shot to its own silent MP4 (only that shot's objects are loaded -> fast).
    mult=2 renders 60 fps from the 30 fps timeline (time remapping: every in-between frame is really rendered);
    blur=True adds motion blur (shutter opens at the frame, so nothing leaks in from before a cut)."""
    import time, glob
    s = bpy.context.scene
    r = s.render
    os.makedirs(outdir, exist_ok=True)
    r.use_sequencer = False
    ac = r.ffmpeg.audio_codec
    r.ffmpeg.audio_codec = 'NONE'
    fs, fe = s.frame_start, s.frame_end
    mcams = [(mk, mk.camera) for mk in s.timeline_markers]
    for mk, _ in mcams:                      # markers would switch cameras at the wrong (remapped) frames
        mk.camera = None
    r.frame_map_old, r.frame_map_new = 1, mult
    r.fps = FPS * mult
    r.use_motion_blur = bool(blur)
    r.motion_blur_shutter = 0.5
    try:
        r.motion_blur_position = 'START'
        s.eevee.motion_blur_steps = 1
    except Exception as e:
        print('motion blur', e)
    out = {}
    try:
        for i in sorted(SHOTS):
            if only and i not in only:
                continue
            sh = activate(i)
            t = time.time()
            s.frame_start, s.frame_end = sh.f0 * mult, sh.f1 * mult - 1
            r.filepath = os.path.join(outdir, 's%02d_' % i)
            for old in glob.glob(r.filepath + '*'):
                os.remove(old)
            bpy.ops.render.render(animation=True)
            got = glob.glob(r.filepath + '*')
            out[i] = got[0] if got else None
            if progress:
                with open(progress, 'a') as f:
                    f.write('shot %d frames %d  %.0fs\n' % (i, (sh.f1 - sh.f0) * mult, time.time() - t))
    finally:
        r.frame_map_old, r.frame_map_new = 1, 1
        r.fps = FPS
        r.use_motion_blur = False
        for mk, c in mcams:
            mk.camera = c
        s.frame_start, s.frame_end = fs, fe
        r.ffmpeg.audio_codec = ac
    return out


def assemble(clips, audio, final, mult=1):
    """Join the shot clips + sound into the final MP4 with Blender's sequencer."""
    s = bpy.context.scene
    r = s.render
    if s.sequence_editor:
        s.sequence_editor_clear()
    se = s.sequence_editor_create()
    strips = se.strips if hasattr(se, 'strips') else se.sequences
    fs, fe = s.frame_start, s.frame_end
    r.frame_map_old, r.frame_map_new = 1, 1
    r.fps = FPS * mult
    for i in sorted(clips):
        if clips[i]:
            strips.new_movie('s%02d' % i, clips[i], 2, (SHOTS[i].f0 - 1) * mult + 1)
    if audio and os.path.exists(audio):
        strips.new_sound('voice', audio, 1, 1)
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = True
    r.use_sequencer = True
    r.use_motion_blur = False
    r.ffmpeg.audio_codec = 'AAC'
    r.filepath = final
    s.frame_start, s.frame_end = 1, (fe - 1) * mult + (mult - 1) + 1 if mult > 1 else fe
    try:
        bpy.ops.render.render(animation=True)
    finally:
        s.frame_start, s.frame_end = fs, fe
        r.fps = FPS


# ---------------------------------------------------------------- 4K PBR textures + HDRI (Poly Haven / ambientCG, CC0)
_LIBDIR = os.path.dirname(os.path.abspath(__file__))
_TEXIDX = {}
_HDRIDX = {}


def _index(kind):
    cache = _TEXIDX if kind == 'tex' else _HDRIDX
    if not cache:
        p = os.path.join(_LIBDIR, kind if kind == 'tex' else 'hdri', 'index.json')
        if os.path.exists(p):
            import json
            cache.update(json.load(open(p)))
    return cache


def tex_slots():
    return sorted(_index('tex'))


def _img(path, colorspace, max_res):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = colorspace
    if max_res and max(im.size) > max_res:
        f = max_res / float(max(im.size))
        im.scale(max(1, int(im.size[0] * f)), max(1, int(im.size[1] * f)))
    return im


def pbr(slot, tile=None, tint=None, rough_mul=1.0, bump=1.0, max_res=2048, fallback=(0.6, 0.6, 0.6), name=None):
    """Realistic material from the downloaded texture library.
    slot: e.g. 'grass_pitch', 'concrete_floor', 'plaster_wall', 'brick_wall', 'wood_floor', 'carpet', 'fabric',
          'leather', 'wood_planks', 'painted_metal', 'tiles_white', 'asphalt', 'stone_paving', 'gravel', 'plastic'
    tile: metres per texture repeat (default from index). Object-space box projection: works on any mesh whose
          size is in the mesh (f3d.box etc.) and stays glued to moving objects.
    tint: multiply colour (e.g. paint a plaster wall club red). max_res: 2048 for normal shots (GTX 1650 has 4 GB),
          4096 only for close-ups. Falls back to a plain colour if the library is missing."""
    e = _index('tex').get(slot)
    key = name or 'pbr_%s_%s_%s_%s' % (slot, tile, tint, max_res)
    if key in _mats:
        return _mats[key]
    if not e:
        print('pbr: no texture slot', slot, '-> plain colour')
        m = mat(key, tint or fallback)
        return m
    tile = tile or e.get('tile', 2.0)
    base = os.path.join(_LIBDIR, 'tex')
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N.get('Principled BSDF')
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / tile,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])

    def tex(role, cs):
        p = e['maps'].get(role)
        if not p:
            return None
        n = N.new('ShaderNodeTexImage')
        n.image = _img(os.path.join(base, p), cs, max_res)
        n.projection = 'BOX'
        n.projection_blend = 0.2
        L.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    col = tex('color', 'sRGB')
    out = col.outputs['Color']
    ao = tex('ao', 'Non-Color')
    if ao:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 0.6
        L.new(out, mx.inputs['A']); L.new(ao.outputs['Color'], mx.inputs['B']); out = mx.outputs['Result']
    if tint:
        mt = N.new('ShaderNodeMix'); mt.data_type = 'RGBA'; mt.blend_type = 'MULTIPLY'
        mt.inputs['Factor'].default_value = 1.0
        mt.inputs['B'].default_value = tuple(tint) + (1.0,)
        L.new(out, mt.inputs['A']); out = mt.outputs['Result']
    L.new(out, b.inputs['Base Color'])
    r = tex('rough', 'Non-Color')
    if r:
        if rough_mul != 1.0:
            mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
            L.new(r.outputs['Color'], mm.inputs[0]); L.new(mm.outputs[0], b.inputs['Roughness'])
        else:
            L.new(r.outputs['Color'], b.inputs['Roughness'])
    mt_ = tex('metal', 'Non-Color')
    if mt_:
        L.new(mt_.outputs['Color'], b.inputs['Metallic'])
    nm = tex('normal', 'Non-Color')
    if nm:
        nn = N.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump
        L.new(nm.outputs['Color'], nn.inputs['Color']); L.new(nn.outputs['Normal'], b.inputs['Normal'])
    m.diffuse_color = tuple(tint or (0.6, 0.6, 0.6)) + (1.0,)
    _mats[key] = m
    return m


def hdri_world(slot='sky_sunny', strength=1.0, rot=0.0, sun=None, sun_rot=(0.85, 0.0, 0.7), max_res=None):
    """World lit by a downloaded HDRI (real sky / room reflections). Optional extra sun for crisp shadows.
    Falls back to the painted sky of world() if the HDRI library is missing."""
    e = _index('hdri').get(slot)
    if not e:
        print('hdri_world: no HDRI', slot, '-> painted sky')
        return world()
    s = bpy.context.scene
    w = bpy.data.worlds.new('World_' + slot)
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, rot)
    en = nt.nodes.new('ShaderNodeTexEnvironment')
    en.image = _img(os.path.join(_LIBDIR, 'hdri', e['file']), 'Linear Rec.709', max_res)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], en.inputs['Vector'])
    nt.links.new(en.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    so = None
    if sun:
        sd = bpy.data.lights.new('Sun', 'SUN')
        sd.energy = sun
        sd.angle = math.radians(4)
        so = bpy.data.objects.new('Sun', sd)
        s.collection.objects.link(so)
        so.rotation_euler = sun_rot
    return so
