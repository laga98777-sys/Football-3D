"""Portreti glumaca (izgled.py) - test: prev/cast_*.jpg"""
import bpy, os, sys, math, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
try:
    exec(compile(open(os.path.join(_BB, 'videi', 'diaz_var', 'diaz_var.py'), encoding='utf-8').read(), 'diaz_var.py', 'exec'))
    import f3d
    f3d.collection('shot99')
    TS = Set('test', (3000, 0))
    box('tbg', (20, 0.2, 6), TS.p(0, 3, 3), mat('tbg', (0.45, 0.5, 0.55)), None, bevel=0)
    box('tfl', (20, 10, 0.05), TS.p(0, 0, 0), mat('tfl', (0.2, 0.45, 0.2)), None, bevel=0)
    f3d.area('tl', TS.p(0, -4, 3), 600, 6, target=TS.p(0, 0, 1.6))
    names = list(CAST)
    for k, n in enumerate(names):
        a = A('t_' + n, n, TS, 5000, 5100)
        a.at(5000, (k - (len(names) - 1) / 2) * 0.9, 0, 0.0)
        a.play('idle_neutral_01', 4990, 5110)
    f3d.finalize()
    sh = Shot(99, 5000, 5100, 30, TS.o)
    sh.cols.append('set_test') if False else None
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = lc.name not in ('world', 'shot99')
    cam = sh.cam
    cam.constraints.clear()
    cam.data.type = 'ORTHO'
    s = bpy.context.scene
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y = 4800, 1120
    s.render.resolution_percentage = 100
    s.render.image_settings.media_type = 'IMAGE'
    s.render.image_settings.file_format = 'JPEG'
    s.render.use_sequencer = False
    s.frame_set(5050)
    cd = bpy.data.cameras.new('closecam'); cd.type = 'ORTHO'; cd.ortho_scale = 0.42
    cc = bpy.data.objects.new('closecam', cd); bpy.context.scene.collection.objects.link(cc)
    for m in s.timeline_markers:
        m.camera = None
    s.camera = cc
    s.render.resolution_x, s.render.resolution_y = 420, 480
    from mathutils import Vector
    outs = []
    for n in names:
        arm = bpy.data.objects['t_' + n + '_arm']
        hp = arm.matrix_world @ arm.pose.bones['Bip01 Head'].head
        for tag, ang in (('f', 0.0), ('s', 0.9)):
            cc.location = (hp.x + 3 * math.sin(ang), hp.y - 3 * math.cos(ang), hp.z + 0.1)
            cc.rotation_euler = (math.pi / 2, 0, ang)
            fp = os.path.join(_BB, 'prev', 'cc_%s_%s.jpg' % (n, tag))
            s.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            outs.append(fp)
    dbg = outs
    open(_res, 'w').write('DONE cast %s\n%s\n' % (names, '\n'.join(dbg)))
except Exception:
    open(_res, 'w').write('ERR ' + traceback.format_exc()[-2500:])
