# S_TEST=s_cast.py : svi izvorni likovi (glava + cijelo tijelo) -> prev\scast, i tekstura dresa kao PNG
os.makedirs(os.path.join(BASE, 'prev', 'scast'), exist_ok=True)
for nm in ('IB_blue4', 'IB_kitman', 'IB_official'):
    if nm in bpy.data.images:
        np.save(os.path.join(BASE, 'prev', 'scast', nm + '.npy'), _px(bpy.data.images[nm])[::-1, :, :3])
f3d.collection('shot99')
TS = Set('test', (3000, 0))
names = sorted(o.name[4:] for o in bpy.data.objects if o.name.startswith('ACT_'))
box('tbg', (len(names) * 1.4 + 6, 0.2, 6), TS.p(0, 3, 3), mat('tbg', (0.45, 0.5, 0.55)), None, bevel=0)
f3d.area('tl', TS.p(0, -5, 3.5), 2500, 14, target=TS.p(0, 0, 1.4))
info = []
for k, n in enumerate(names):
    a = rb.Actor('t_' + n, n)
    a.origin = TS.o
    a.show(1, 100)
    a.at(1, (k - (len(names) - 1) / 2) * 1.3, 0, 0.0)
    a.play('idle_neutral_01', 1, 110)
    info.append('%s mats %s' % (n, [m.name for m in a.mesh.data.materials if m]))
rb.hide_sources()
f3d.finalize()
for lc in bpy.context.view_layer.layer_collection.children:
    lc.exclude = lc.name not in ('world', 'shot99')
s = scene
s.frame_set(50)
cd = bpy.data.cameras.new('closecam'); cd.type = 'ORTHO'
cc = bpy.data.objects.new('closecam', cd); s.collection.objects.link(cc)
s.camera = cc
s.render.engine = 'BLENDER_EEVEE'
s.render.image_settings.media_type = 'IMAGE'
s.render.image_settings.file_format = 'JPEG'
s.render.resolution_percentage = 100
s.eevee.taa_render_samples = 8
glatko.izgled()
for n in names:
    arm = bpy.data.objects['t_' + n + '_arm']
    hp = arm.matrix_world @ arm.pose.bones['Bip01 Head'].head
    for tag, ang, sc_, zz, rx, ry in (('f', 0.0, 0.42, hp.z + 0.09, 300, 340), ('b', 0.0, 2.1, 1.0, 180, 340), ('k', PI, 2.1, 1.0, 180, 340)):
        cd.ortho_scale = sc_
        cc.location = (hp.x + 4 * math.sin(ang), hp.y - 4 * math.cos(ang), zz)
        cc.rotation_euler = (PI / 2, 0, ang)
        s.render.resolution_x, s.render.resolution_y = rx, ry
        s.render.filepath = os.path.join(BASE, 'prev', 'scast', 'sc_%s_%s.jpg' % (n, tag))
        bpy.ops.render.render(write_still=True)
open(os.path.join(BASE, 'run', 'result_s.txt'), 'w').write('DONE cast\n' + '\n'.join(info))
raise SystemExit
