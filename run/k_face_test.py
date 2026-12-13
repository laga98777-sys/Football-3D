# runs inside kanu.py's namespace when K_FACE is set: close-ups old vs new + expressions -> prev\kface
import importlib, lice
importlib.reload(lice)
f3d.collection('shot99')
TS = Set('test', (3000, 0))
sets.pitch(TS, 80, 60, lines=False)
sets.stand(TS, 'tstand', (0, 16, 0), 0, 70, tiers=10, seed=3)
who = os.environ.get('K_FACE', 'harry')
VAR = [('old', None), ('new', 'neutral'), ('surprised', 'surprised'), ('smile', 'smile'), ('angry', 'angry'), ('shout', 'shout')]
SP = 4.0
WARM_ = (1.0, 0.90, 0.78)
acts = []
for k, (tag, ex) in enumerate(VAR):
    x = (k - (len(VAR) - 1) / 2) * SP
    f3d.area('tl%d' % k, TS.p(x - 1.9, -2.6, 2.5), 300, 2.5, color=WARM_, target=TS.p(x, 0, 1.65))
    f3d.area('tr%d' % k, TS.p(x + 2.0, 0.6, 2.4), 110, 2, color=(0.85, 0.92, 1.0), target=TS.p(x, 0, 1.7))
    f3d.area('tb%d' % k, TS.p(x + 0.8, 2.2, 2.6), 160, 1.2, color=WARM_, target=TS.p(x, 0, 1.75))
    a = A('t%d_%s' % (k, who), who, TS, 1, 100)
    a.at(1, x, 0, 0.0)
    a.play('idle_neutral_01', 1, 110)
    acts.append((tag, ex, a))
rb.hide_sources()
f3d.finalize()
look = CAST[who]
HAIRCUT = {'harry': dict(top=0.027, side=0.010, front=0.106), 'adams': dict(top=0.013, side=0.008, front=0.112)}
dbg = []
for tag, ex, a in acts:
    if ex:
        lice.upgrade(a)
        if look.get('hair') in HAIRCUT:
            lice.hair(a, look['src'], look.get('hair_col', (0.1, 0.08, 0.06)), **HAIRCUT[look['hair']])
        lice.expr(a, 50, ex)
    dbg.append('%s mods %s mats %s' % (tag, [m.type for m in a.mesh.modifiers], [m.name for m in a.mesh.data.materials if m]))
dbg += lice.MOUTH_DBG
f3d.finalize()
for lc in bpy.context.view_layer.layer_collection.children:
    lc.exclude = lc.name not in ('world', 'shot99')
s = scene
s.frame_set(50)
cd = bpy.data.cameras.new('closecam'); cd.lens = 85; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
cc = bpy.data.objects.new('closecam', cd); s.collection.objects.link(cc)
s.camera = cc
s.render.engine = 'BLENDER_EEVEE'
s.render.image_settings.media_type = 'IMAGE'
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 95
s.render.resolution_percentage = 100
glatko.izgled()
os.makedirs(os.path.join(BASE, 'prev', 'kface'), exist_ok=True)
DIST = 1.15
for tag, ex, a in acts:
    arm = a.arm
    hp = arm.matrix_world @ arm.pose.bones['Bip01 Head'].head
    for vt, ang in (('f', 0.18), ('s', 0.75)):
        tgt = Vector((hp.x, hp.y, hp.z + 0.075))
        cc.location = (tgt.x + DIST * math.sin(ang), tgt.y - DIST * math.cos(ang), tgt.z + 0.03)
        cc.rotation_euler = (tgt - cc.location).to_track_quat('-Z', 'Y').to_euler()
        cd.dof.focus_distance = DIST - 0.08
        s.render.resolution_x, s.render.resolution_y = 720, 900
        s.render.filepath = os.path.join(BASE, 'prev', 'kface', 'kf_%s_%s_%s.jpg' % (who, tag, vt))
        bpy.ops.render.render(write_still=True)
open(os.path.join(BASE, 'run', 'result_k.txt'), 'w').write('DONE face\n' + '\n'.join(dbg))
raise SystemExit
