import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
open(_res, 'w').write('RUNNING\n')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'blackout', 'blackout.py'), encoding='utf-8').read(), 'blackout.py', 'exec'))
    import f3d
    _t1 = time.time()
    bpy.context.scene.eevee.taa_render_samples = 16
    _FR = [91, 216, 300, 343, 396, 497, 594, 705, 823, 926, 1015, 1074, 1135, 1197, 1258, 1301, 1355, 1406, 1488, 1589, 1671, 1767, 1852, 1949]
    _fl = os.path.join(_BB, 'run', 'frames.txt')
    if os.path.exists(_fl):
        _FR = [int(x) for x in open(_fl).read().replace('\n', ',').split(',') if x.strip()]
    for _fr in _FR:
        f3d.still(os.path.join(_BB, 'prev', 'f%04d.jpg' % _fr), _fr, pct=50)
    bpy.context.scene.eevee.taa_render_samples = 32
    _msg = 'DONE objs %d build %.0fs stills %.0fs (%d)' % (len(bpy.data.objects), _t1 - _t, time.time() - _t1, len(_FR))
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-1500:]
open(_res, 'w').write(_msg + '\n')
