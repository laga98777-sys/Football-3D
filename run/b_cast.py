# S_TEST=b_cast.py : glavni likovi -> prev\bcast\c_*.jpg
os.makedirs(os.path.join(BASE, 'prev', 'bcast'), exist_ok=True)
f3d.collection('shot99')
TS = Set('test', (3000, 0))
names = [('b98', None), ('b01', None), ('b02', None), ('b98c', None), ('bmu', None), ('sim98', None), ('sim02', None), ('ref', None), ('fergie', None), ('teddy', None)]
only = os.environ.get('S_ONLY')
if only:
    names = [(n, None) for n in only.split(',')]
box('tbg', (len(names) * 1.6 + 6, 0.2, 6), TS.p(0, 3, 3), mat('tbg', (0.45, 0.5, 0.55)), None, bevel=0)
acts = []
for k, (n, kit) in enumerate(names):
    x = (k - (len(names) - 1) / 2) * 1.6
    f3d.area('tl%d' % k, TS.p(x - 1.2, -3.0, 2.5), 200, 2.5, color=(1.0, 0.92, 0.82), target=TS.p(x, 0, 1.6))
    f3d.area('tk%d' % k, TS.p(x + 1.0, 2.2, 2.6), 120, 2.0, target=TS.p(x, 0, 1.6))
    a = A('t_' + n, n, TS, 1, 100, kit)
    a.at(1, x, 0, 0.0)
    a.play('idle_neutral_01', 1, 110)
    if n in ('b01', 'b02'):
        armband(a, 50, (0.80, 0.04, 0.05) if n == 'b01' else (0.93, 0.93, 0.93))
    acts.append((n, a))
rb.hide_sources()
f3d.finalize()
for n, a in acts:
    lice.expr(a, 50, {'b98': 'smile', 'b01': 'stern', 'b98c': 'sad', 'sim98': 'stern'}.get(n, 'neutral'))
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
s.eevee.taa_render_samples = 16
glatko.izgled()
for n, a in acts:
    hpz = a.arm.matrix_world @ a.bone('Head').head
    for tag, ang, sc_, zz, rx, ry in (('f', 0.0, 0.42, hpz.z + 0.09, 380, 430), ('s', 0.9, 0.42, hpz.z + 0.09, 380, 430),
                                     ('b', 0.0, 2.1, 1.0, 220, 430), ('k', PI, 2.1, 1.0, 220, 430)):
        cd.ortho_scale = sc_
        cc.location = (hpz.x + 4 * math.sin(ang), hpz.y - 4 * math.cos(ang), zz)
        cc.rotation_euler = (PI / 2, 0, ang)
        s.render.resolution_x, s.render.resolution_y = rx, ry
        s.render.filepath = os.path.join(BASE, 'prev', 'bcast', 'c_%s_%s.jpg' % (n, tag))
        bpy.ops.render.render(write_still=True)
open(os.path.join(BASE, 'run', 'result_b.txt'), 'w').write('DONE cast\n')
raise SystemExit
