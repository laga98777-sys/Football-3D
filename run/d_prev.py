import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
open(_res, 'w').write('RUNNING\n')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'diaz_var', 'diaz_var.py'), encoding='utf-8').read(), 'diaz_var.py', 'exec'))
    import f3d
    _t1 = time.time()
    bpy.context.scene.eevee.taa_render_samples = 16
    _FR = [(_s.f0 + _s.f1) // 2 for _i, _s in sorted(f3d.SHOTS.items())]
    _fl = os.path.join(_BB, 'run', 'frames_d.txt')
    if os.path.exists(_fl):
        _FR = [int(x) for x in open(_fl).read().replace('\n', ',').split(',') if x.strip()] or _FR
    _pct = int(os.environ.get('F3D_PCT', '30'))
    for _fr in _FR:
        f3d.still(os.path.join(_BB, 'prev', 'd%04d.jpg' % _fr), _fr, pct=_pct)
    _msg = 'DONE objs %d build %.0fs stills %.0fs (%d) %s' % (len(bpy.data.objects), _t1 - _t, time.time() - _t1, len(_FR), _FR)
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-2500:]
open(_res, 'w').write(_msg + '\n')
print(_msg)
