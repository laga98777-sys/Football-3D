import bpy, os, sys, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
try:
    sys.path.insert(0, os.path.join(_BB, 'lib'))
    import rb, izgled
    import f3d
    rb.load(os.path.join(_BB, 'lib'))
    out = []
    for src in ['letiss', 'leeds6', 'saint4', 'dia_kit', 'dia_blyth', 'redknapp']:
        arm = bpy.data.objects['ACT_' + src]; me = bpy.data.objects['ACTM_' + src]
        d = izgled.head_data(src)
        out.append('%s arm=%s me=%s mepar=%s bone=%s P min=%s max=%s size=%s' % (src, tuple(round(x,3) for x in arm.matrix_world.to_scale()), tuple(round(x,3) for x in me.matrix_world.to_scale()), me.parent.name if me.parent else None, tuple(round(x,2) for x in arm.data.bones['Bip01 Head'].head_local), d['P'].min(0).round(2), d['P'].max(0).round(2), [round(x,3) for x in d['size']]))
    open(_res, 'w').write('\n'.join(out))
except Exception:
    open(_res, 'w').write('ERR ' + traceback.format_exc()[-2500:])