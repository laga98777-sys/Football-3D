import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
open(_res, 'w').write('RUNNING\n')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'blackout', 'blackout.py'), encoding='utf-8').read(), 'blackout.py', 'exec'))
    _only = [int(x) for x in open(os.path.join(_BB, 'run', 'only.txt')).read().replace('\n', ',').split(',') if x.strip()]
    render_final(_only)
    _c = reassemble()
    _msg = 'DONE fix %s %.0fs clips %d' % (_only, time.time() - _t, len([c for c in _c.values() if c]))
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-1500:]
open(_res, 'w').write(_msg + '\n')
