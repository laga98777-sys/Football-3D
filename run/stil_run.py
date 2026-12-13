"""Proba stila - pokretac.  S_MODE = stills (default) | final     S_ONLY = "101,105"   S_PCT = 30"""
import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result_stil.txt')
open(_res, 'w').write('RUNNING\n')
_mode = os.environ.get('S_MODE', 'stills')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'wright', 'stil.py'), encoding='utf-8').read(), 'stil.py', 'exec'))
    import f3d
    _only = [int(x) for x in os.environ.get('S_ONLY', '').split(',') if x.strip()]
    if _mode == 'stills':
        bpy.context.scene.eevee.taa_render_samples = 16
        _pct = int(os.environ.get('S_PCT', '30'))
        _FR = [(_i, _f) for _i, _s in sorted(f3d.SHOTS.items()) if not _only or _i in _only
               for _f in (_s.f0 + 1, (_s.f0 + _s.f1) // 2, _s.f1 - 2)]
        for _i, _fr in _FR:
            f3d.still(os.path.join(_BB, 'prev', 'stil%03d_%04d.jpg' % (_i, _fr)), _fr, pct=_pct)
        _msg = 'DONE stills %.0fs %s' % (time.time() - _t, _FR)
    else:
        bpy.context.scene.render.resolution_percentage = 100
        bpy.context.scene.eevee.taa_render_samples = 32
        _clips = f3d.render_shots(os.path.join(_BB, 'render', 'stil_shots'), _only or None,
                                  os.path.join(_BB, 'render', 'progress_stil.txt'), mult=2, blur=True)
        _msg = 'DONE render %.0fs %s' % (time.time() - _t, sorted(_clips))
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-3000:]
open(_res, 'w').write(_msg + '\n')
print(_msg)
