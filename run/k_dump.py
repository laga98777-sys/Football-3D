import bpy, os, sys, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sys.path.insert(0, os.path.join(_BB, 'lib'))
out = os.path.join(_BB, 'prev', 'tex'); os.makedirs(out, exist_ok=True)
log = []
try:
    import f3d, rb
    f3d.reset(30); f3d.collection('world'); f3d.world()
    rb.load(os.path.join(_BB, 'lib'))
    for n in ('redknapp', 'dean', 'official', 'dia_kit', 'dia_casual', 'souness', 'physio', 'kitman', 'blue4', 'weah', 'shadow'):
        me = bpy.data.objects['ACTM_' + n]; arm = bpy.data.objects['ACT_' + n]
        hb = arm.data.bones['Bip01 Head'];
        log.append('%s verts %d mats %s headZ %.3f dims %s bones %d' % (n, len(me.data.vertices), [(m.name, [(x.image.name, tuple(x.image.size)) for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image]) for m in me.data.materials if m], (arm.matrix_world @ hb.head_local).z, tuple(round(v, 2) for v in me.dimensions), len(arm.data.bones)))
        for p in ('IB_', 'IH_'):
            im = bpy.data.images.get(p + n)
            if im:
                im2 = im.copy(); im2.scale(768, 768)
                im2.filepath_raw = os.path.join(out, p + n + '.jpg'); im2.file_format = 'JPEG'; im2.save()
    open(os.path.join(_BB, 'run', 'result_k.txt'), 'w').write('DONE\n' + '\n'.join(log))
except Exception:
    open(os.path.join(_BB, 'run', 'result_k.txt'), 'w').write('ERR ' + traceback.format_exc()[-2500:] + '\n'.join(log))
