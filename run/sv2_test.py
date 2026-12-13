# blender -b -P run\sv2_test.py   (SV2=svlacionica|stadion|...)  -> prev\svijet\3d_<ime>.jpg + uporedba sa skicom
import bpy, sys, os, math, importlib, traceback
from mathutils import Vector
BASE = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(BASE, 'lib'))
OUT = os.path.join(BASE, 'prev', 'svijet')
os.makedirs(OUT, exist_ok=True)
res = os.path.join(BASE, 'run', 'result_sv2.txt')
try:
    import f3d, sets, glatko, sets2
    for m in (f3d, sets, glatko, sets2):
        importlib.reload(m)
    from sets import Set
    ime = os.environ.get('SV2', 'svlacionica')
    s = f3d.reset(30)
    f3d.collection('world')
    sun = f3d.world()
    f3d.collection('set')
    S = Set('t', (0, 0))
    cams = []

    def cam(name, loc, tgt, lens, fdist=None, fstop=2.8):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
        if fdist:
            cd.dof.use_dof = True; cd.dof.focus_distance = fdist; cd.dof.aperture_fstop = fstop
        c = bpy.data.objects.new(name, cd); s.collection.objects.link(c)
        c.location = loc
        c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cams.append(c)
        return c

    if ime == 'svlacionica':
        sun.hide_render = True
        s.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.03
        P = sets2.svlacionica(S)
        cam('c_skica', S.p(0, -3.4, 1.6), S.p(0, 0, 1.25), 35)
        cam('c_klupa', S.p(-1.2, -2.2, 1.35), S.p(0.4, -0.3, 0.9), 50, 2.3, 2.8)
        cam('c_kontra', S.p(1.0, -0.8, 1.55), S.p(1.6, -5.8, 1.2), 24)
    else:
        sun.hide_render = True                     # set ima svoje sunce i nebo
        f3d_fn = getattr(sets2, ime)
        P = f3d_fn(S)
        for k, c in enumerate(P.get('cams', [])):
            cam('c_%d' % k, *c)

    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.resolution_percentage = int(os.environ.get('PCT', '50'))
    s.eevee.taa_render_samples = 32
    try:
        s.eevee.use_raytracing = True
    except Exception:
        pass
    glatko.izgled()
    s.render.image_settings.media_type = 'IMAGE'
    s.render.image_settings.file_format = 'JPEG'
    for c in cams:
        s.camera = c
        s.render.filepath = os.path.join(OUT, '3d_%s_%s.jpg' % (ime, c.name))
        bpy.ops.render.render(write_still=True)
    open(res, 'w').write('DONE %s %d\n' % (ime, len(cams)))
except Exception:
    open(res, 'w').write('ERR ' + traceback.format_exc()[-3000:])
