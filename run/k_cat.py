"""Katalog svih gotovih likova: prev/cat_<ime>_f.jpg (glava) i cat_<ime>_b.jpg (cijeli)"""
import bpy, os, sys, math, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(_BB, 'lib'))
_res = os.path.join(_BB, 'run', 'result_k.txt')
try:
    import f3d, sets, rb
    from f3d import box, mat
    f3d.reset(30)
    f3d.collection('world')
    f3d.world()
    rb.load(os.path.join(_BB, 'lib'))
    f3d.collection('cat')
    names = sorted(o.name[4:] for o in bpy.data.objects if o.name.startswith('ACT_'))
    box('tbg', (80, 0.2, 6), (0, 3, 3), mat('tbg', (0.45, 0.5, 0.55)), None, bevel=0)
    f3d.area('tl', (0, -5, 3), 4000, 30, target=(0, 0, 1.6))
    acts = {}
    for k, n in enumerate(names):
        a = rb.Actor('t_' + n, n)
        a.show(1, 100)
        a.at(1, (k - (len(names) - 1) / 2) * 1.0, 0, 0.0)
        a.play('idle_neutral_01', 1, 110)
        acts[n] = a
    rb.hide_sources()
    f3d.finalize()
    s = bpy.context.scene
    s.frame_set(50)
    cd = bpy.data.cameras.new('cc'); cd.type = 'ORTHO'
    cc = bpy.data.objects.new('cc', cd); s.collection.objects.link(cc)
    s.camera = cc
    s.render.engine = 'BLENDER_EEVEE'
    s.render.image_settings.media_type = 'IMAGE'
    s.render.image_settings.file_format = 'JPEG'
    s.render.resolution_percentage = 100
    for n in names:
        arm = acts[n].arm
        hp = arm.matrix_world @ arm.pose.bones['Bip01 Head'].head
        for tag, sc_, z, rx, ry in (('f', 0.42, hp.z + 0.1, 300, 340), ('b', 2.0, 0.95, 200, 400)):
            cd.ortho_scale = sc_
            cc.location = (hp.x, hp.y - 4, z)
            cc.rotation_euler = (math.pi / 2, 0, 0)
            s.render.resolution_x, s.render.resolution_y = rx, ry
            s.render.filepath = os.path.join(_BB, 'prev', 'cat', 'cat_%s_%s.jpg' % (n, tag))
            bpy.ops.render.render(write_still=True)
    open(_res, 'w').write('DONE ' + ' '.join(names))
except Exception:
    open(_res, 'w').write('ERR ' + traceback.format_exc()[-2500:])
