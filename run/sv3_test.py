# S_TEST=sv3_test.py (preko al_run.py): likovi u novim 3D setovima (sets2) -> prev\svijet\lik_*.jpg
import sets2, svijet
importlib.reload(sets2); importlib.reload(svijet)
OUT = os.path.join(BASE, 'prev', 'svijet')
s = scene
s.frame_set(1)

f3d.collection('svD')
SD = Set('svD', (3000, 0))
P = sets2.svlacionica(SD)
d1 = A('sd_a', 'alic', SD, 1, 100); d1.at(1, -0.67, -0.26, 0.0); d1.play('sit_chair_idle_neutral_01', 1, 110)
d2 = A('sd_b', 'trent', SD, 1, 100); d2.at(1, 0.9, -1.9, -0.6); d2.play('idle_neutral_02', 1, 110)

f3d.collection('svE')
SE = Set('svE', (3300, 0))
Q = sets2.stadion(SE, fans3d=(-2.4, 2.4, 2))
# pravi 3D navijači (samo muškarci, crveni dres kao publika) na mjestima koja stadion ostavi prazna
def _red_tee(A_):
    """plava majica -> crvena navijačka (kao kartice publike)"""
    A_ = A_.copy()
    r, g, b = A_[..., 0].copy(), A_[..., 1].copy(), A_[..., 2].copy()
    tee = (b > r + 0.05) & (b > 0.25) & (_yy < 560) & ~_hands(A_)
    lum = (r + g + b) / 3
    A_[..., 0] = np.where(tee, np.clip(0.30 + lum * 1.1, 0, 0.85), r)
    A_[..., 1] = np.where(tee, 0.025 + lum * 0.05, g)
    A_[..., 2] = np.where(tee, 0.03 + lum * 0.05, b)
    return A_


BODYFN['redtee'] = _red_tee
CAST.update({
    'fan_t':  dict(src='physio', body='redtee', hair='none', beard='none'),
    'fan_k':  dict(src='kitman', hair='none', beard='none'),            # crvena trenerka
    'fan_d':  dict(src='dia_casual', hair='none', beard='none'),
    'fan_e':  dict(src='dean', hair='none', beard='none'),
    'fan_s':  dict(src='souness', hair='none', beard='none'),
    'fan_w':  dict(src='weah', hair='none', beard='none'),
    'fan_o':  dict(src='official', hair='none', beard='none'),
})
_SRC = ('fan_t', 'fan_k', 'fan_d', 'fan_t', 'fan_e', 'fan_k', 'fan_s', 'fan_t', 'fan_w', 'fan_k', 'fan_o', 'fan_t', 'fan_d', 'fan_k')
_CL = ('cheer_02', 'claphands_01', 'cheer_04', 'claphands_01', 'cheer_01', 'idle_neutral_02')
FANS = []
for k, (fx, fy, fz) in enumerate(Q['fans3d']):
    fa = A('fn3_%d' % k, _SRC[k % len(_SRC)], SE, 1, 100)
    fa.at(1, fx, fy, random.Random(k).uniform(-0.15, 0.15), z=fz)
    fa.play(_CL[(k * 5) % len(_CL)], 1, 110, offset=k * 13)
    FANS.append(fa)
e1 = A('se_a', 'ali', SE, 1, 100); e1.at(1, -0.4, -4.0, 0.25); e1.play('idle_breathe_01', 1, 110)
e2 = A('se_b', 'trent', SE, 1, 100); e2.at(1, 0.6, -3.4, -0.3); e2.play('idle_neutral_02', 1, 110)

rb.hide_sources()
f3d.finalize()
for a in (d1, d2, e1, e2):
    lice.expr(a, 50, 'neutral')
f3d.finalize()
svijet.dorada()
s.frame_set(50)


def cam(name, loc, tgt, lens, fdist, fstop):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'
    cd.dof.use_dof = True; cd.dof.focus_distance = fdist; cd.dof.aperture_fstop = fstop
    c = bpy.data.objects.new(name, cd); s.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return c


s.render.engine = 'BLENDER_EEVEE'
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.eevee.taa_render_samples = 32
glatko.izgled()
s.render.image_settings.media_type = 'IMAGE'
s.render.image_settings.file_format = 'JPEG'
s.render.use_sequencer = False


def shoot(coll, camobj, fn, pct=50, sunon=True):
    xc = {'svD': 3000.0, 'svE': 3300.0}[coll]          # setovi su razmaknuti po X, sakrij sve što nije blizu
    for o in s.objects:
        if o.type == 'CAMERA' or o.name in ('SunS',):
            continue
        o.hide_render = abs(o.matrix_world.translation.x - xc) > 140
    SUN.hide_render = not sunon
    if bpy.data.objects.get('SunS'):
        bpy.data.objects['SunS'].hide_render = not sunon
    s.camera = camobj
    s.render.resolution_percentage = pct
    s.render.filepath = os.path.join(OUT, fn)
    bpy.ops.render.render(write_still=True)


_dbg = []
for lc in bpy.context.view_layer.layer_collection.children:
    lc.exclude = False
    _dbg.append('%s ex=%s hv=%s n=%d' % (lc.name, lc.exclude, lc.collection.hide_render, len(lc.collection.all_objects)))
_o = bpy.data.objects.get('std_front') or next((o for o in bpy.data.objects if o.name.startswith('std_')), None)
_dbg.append('std: %s %s colls=%s' % (_o and _o.name, _o and tuple(_o.matrix_world.translation), _o and [c.name for c in _o.users_collection]))
open(os.path.join(BASE, 'run', 'dbg_sv3.txt'), 'w').write('\n'.join(_dbg))
cD = cam('cD', SD.p(0.6, -4.2, 1.5), SD.p(-0.1, -0.8, 1.0), 35, 3.6, 2.8)
_bg = [n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND']
_old = [n.inputs['Strength'].default_value for n in _bg]
for n in _bg:
    n.inputs['Strength'].default_value = 0.03                 # unutra: bez neba
shoot('svD', cD, 'lik_svlacionica.jpg', sunon=False)
for n, v in zip(_bg, _old):
    n.inputs['Strength'].default_value = v
# stadion: nebo i sunce kao u sets2.sky (svijet je zajednički)
sets2.sky(sun_obj=SUN)
cE = cam('cE', SE.p(0.2, -7.4, 1.55), SE.p(0.0, 4.0, 3.2), 50, 3.6, 2.4)
shoot('svE', cE, 'lik_stadion.jpg')
cF = cam('cF', SE.p(0.6, 1.2, 1.75), SE.p(-0.2, 7.0, 2.4), 40, 5.0, 4.0)       # krupni kadar publike s terena
shoot('svE', cF, 'lik_navijaci.jpg')
open(os.path.join(BASE, 'run', 'result_al.txt'), 'w').write('DONE sv3\n')
raise SystemExit
