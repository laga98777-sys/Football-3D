# S_TEST=sv_test.py (preko al_run.py): ChatGPT ploce + teksture + dorada likova -> prev\svijet\*.jpg
import svijet
importlib.reload(svijet)
OUT = os.path.join(BASE, 'prev', 'svijet')
os.makedirs(OUT, exist_ok=True)
s = scene
s.frame_set(1)

# ---------------- A: stadion danju (tribina iz ChatGPT-a iza, prava trava, dva lika)
f3d.collection('svA')
SA = Set('svA', (3000, 0))
gr = f3d.box('svA_grass', (80, 80, 0.1), SA.p(0, 10, -0.05), svijet.ai_mat('tex_trava_s', tile=2.0, rough=0.9, bump=0.4, tint=(1.1, 1.05, 0.8)), None, bevel=0)
svijet.plate('tribina_dan', SA.p(0, 16, -2.9), visina=15.0, jacina=1.0)      # 19 % slike je trava -> ispod zemlje
a1 = A('sa_ali', 'ali', SA, 1, 100); a1.at(1, -0.45, 0, 0.3); a1.play('idle_breathe_01', 1, 110)
a2 = A('sa_tr', 'trent', SA, 1, 100); a2.at(1, 0.55, 0.6, -0.35); a2.play('idle_neutral_02', 1, 110)
f3d.area('svA_fill', SA.p(1.5, -3.0, 2.2), 120, 3.0, color=(1.0, 0.9, 0.8), target=SA.p(0, 0, 1.4))

# ---------------- B: svlacionica (ploca je zadnji zid, 85 mm)
f3d.collection('svB')
SB = Set('svB', (3200, 0))
f3d.box('svB_floor', (12, 12, 0.1), SB.p(0, 2, -0.05), pbr('concrete_floor', tile=2.0, tint=(0.95, 0.82, 0.66)), None, bevel=0)
svijet.plate('svlacionica', SB.p(0, 4.6, -1.0), visina=4.2, jacina=1.0)
b1 = A('sb_ali', 'alic', SB, 1, 100); b1.at(1, 0.0, 0, 0.0); b1.play('idle_neutral_01', 1, 110)
f3d.area('svB_key', SB.p(-1.4, -1.6, 2.6), 160, 2.0, color=(1.0, 0.88, 0.74), target=SB.p(0, 0, 1.5))
f3d.area('svB_top', SB.p(0.3, 0.8, 3.0), 90, 2.0, color=(1.0, 0.95, 0.88), target=SB.p(0, 0, 1.2))

# ---------------- C: trening teren (oblacno jutro)
f3d.collection('svC')
SC = Set('svC', (3400, 0))
f3d.box('svC_grass', (80, 80, 0.1), SC.p(0, 10, -0.05), svijet.ai_mat('tex_trava_s', tile=2.0, rough=0.9, bump=0.4, tint=(0.95, 1.0, 0.85)), None, bevel=0)
svijet.plate('trening', SC.p(-1.5, 18, -4.6), visina=22.0, jacina=1.0)
c1 = A('sc_ali', 'alic', SC, 1, 100); c1.at(1, 0.0, 0, 0.15); c1.play('idle_breathe_01', 1, 110)
f3d.area('svC_sky', SC.p(0, -2.0, 6.0), 400, 8.0, color=(0.92, 0.96, 1.0), target=SC.p(0, 0, 1.2))

rb.hide_sources()
f3d.finalize()
for a in (a1, a2, b1, c1):
    lice.expr(a, 50, 'neutral')
f3d.finalize()
s.frame_set(50)
SUN.rotation_euler = (math.radians(68), 0, math.radians(-125))     # nisko zlatno sunce slijeva, kao na slici
SUN.data.color = (1.0, 0.78, 0.55)
SUN.data.energy = 3.2


def cam(name, loc, tgt, lens, fdist, fstop):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.focus_distance = fdist; cd.dof.aperture_fstop = fstop
    c = bpy.data.objects.new(name, cd); s.collection.objects.link(c)
    c.location = loc
    d = Vector(tgt) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return c


s.render.engine = 'BLENDER_EEVEE'
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.eevee.taa_render_samples = 32
glatko.izgled()
s.render.image_settings.media_type = 'IMAGE'
s.render.image_settings.file_format = 'JPEG'
s.render.use_sequencer = False


def shoot(coll, camobj, fn, pct=50, sun=True):
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = lc.name not in ('world', coll)
    SUN.hide_render = not sun
    s.camera = camobj
    s.render.resolution_percentage = pct
    s.render.filepath = os.path.join(OUT, fn)
    bpy.ops.render.render(write_still=True)


hA = a1.arm.matrix_world @ a1.bone('Head').head
hB = b1.arm.matrix_world @ b1.bone('Head').head
cA = cam('cA', SA.p(0.1, -3.4, 1.5), SA.p(0.05, 0.3, 1.45), 50, 3.6, 1.6)
cB = cam('cB', SB.p(0.05, -3.0, 1.62), SB.p(0, 0, 1.45), 85, 3.0, 2.0)
cC = cam('cC', SC.p(0.4, -2.6, 1.55), SC.p(0, 0, 1.35), 50, 2.65, 1.8)
cF = cam('cF', (hA.x + 0.25, hA.y - 1.15, hA.z + 0.08), (hA.x, hA.y, hA.z + 0.05), 85, 1.18, 4.0)       # lice izbliza
cK = cam('cK', (hB.x + 0.3, hB.y - 1.3, hB.z - 0.3), (hB.x, hB.y, hB.z - 0.4), 85, 1.33, 5.6)          # dres izbliza

shoot('svA', cF, 'lice_prije.jpg')
shoot('svB', cK, 'dres_prije.jpg', sun=False)
svijet.dorada()
for im in bpy.data.images:
    if im.name.startswith('MASK_'):
        im.filepath_raw = os.path.join(OUT, im.name + '.png'); im.file_format = 'PNG'; im.save()
shoot('svA', cF, 'lice_poslije.jpg')
shoot('svB', cK, 'dres_poslije.jpg', sun=False)
shoot('svA', cA, 'stadion.jpg')
shoot('svB', cB, 'svlacionica.jpg', sun=False)
shoot('svC', cC, 'trening.jpg', sun=False)
open(os.path.join(BASE, 'run', 'result_al.txt'), 'w').write('DONE svijet\n')
raise SystemExit
