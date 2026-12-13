import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
open(_res, 'w').write('RUNNING\n')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'diaz_var', 'diaz_var.py'), encoding='utf-8').read(), 'diaz_var.py', 'exec'))
    _only = None
    _fl = os.path.join(_BB, 'run', 'only_d.txt')
    if os.path.exists(_fl):
        _only = [int(x) for x in open(_fl).read().replace('\n', ',').split(',') if x.strip()] or None
    _clips = render_final(_only)
    if _only:
        reassemble(False)
    _msg = 'DONE render %.0fs clips %d' % (time.time() - _t, len(_clips))
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-2500:]
open(_res, 'w').write(_msg + '\n')
print(_msg)
