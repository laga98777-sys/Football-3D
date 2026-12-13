"""Kanu video - pokretac (bez prozora:  blender -b -P run\\k_run.py)
K_MODE = stills (default) | prev | final      K_FRAMES = "120,300" | mid | three     K_ONLY = "3,17"     K_PCT = 30
K_CAST=1 -> samo portreti likova (prev\\kcast)"""
import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result_r.txt')
open(_res, 'w').write('RUNNING\n')
_mode = os.environ.get('K_MODE', 'stills')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'robertson', 'robertson.py'), encoding='utf-8').read(), 'robertson.py', 'exec'))
    import f3d
    _t1 = time.time()
    _only = [int(x) for x in os.environ.get('K_ONLY', '').split(',') if x.strip()]
    if _mode == 'stills':
        bpy.context.scene.eevee.taa_render_samples = 16
        _fs = os.environ.get('K_FRAMES', 'mid')
        _S = [(_i, _s) for _i, _s in sorted(f3d.SHOTS.items(), key=lambda kv: kv[1].f0) if not _only or _i in _only]
        if _fs == 'mid':
            _FR = [(_i, (_s.f0 + _s.f1) // 2) for _i, _s in _S]
        elif _fs == 'three':
            _FR = [(_i, _f) for _i, _s in _S for _f in (_s.f0 + 1, (_s.f0 + _s.f1) // 2, _s.f1 - 2)]
        else:
            _FR = [(f3d.shot_at(int(x)), int(x)) for x in _fs.split(',') if x.strip()]
        _pct = int(os.environ.get('K_PCT', '30'))
        os.makedirs(os.path.join(_BB, 'prev', 'r'), exist_ok=True)
        for _i, _fr in _FR:
            f3d.still(os.path.join(_BB, 'prev', 'r', 'r%03d_%04d.jpg' % (_i, _fr)), _fr, pct=_pct)
        _msg = 'DONE build %.0fs stills %.0fs %s' % (_t1 - _t, time.time() - _t1, _FR)
    elif _mode == 'prev':
        _clips = render_final(_only or None, preview=True)
        _msg = 'DONE preview %.0fs clips %d' % (time.time() - _t, len(_clips))
    else:
        _clips = render_final(_only or None)
        _msg = 'DONE render %.0fs clips %d' % (time.time() - _t, len(_clips))
except SystemExit:
    raise
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-3000:]
open(_res, 'w').write(_msg + '\n')
print(_msg)
