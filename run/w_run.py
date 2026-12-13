"""Wright video - pokretac (radi i bez prozora:  blender -b -P run\\w_run.py)
W_MODE = stills (default) | prev | final | fix      W_FRAMES = "120,300" ili "mid"     W_ONLY = "3,17"     W_PCT = 30"""
import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result_w.txt')
open(_res, 'w').write('RUNNING\n')
_mode = os.environ.get('W_MODE', 'stills')
try:
    _t = time.time()
    exec(compile(open(os.path.join(_BB, 'videi', 'wright', 'wright.py'), encoding='utf-8').read(), 'wright.py', 'exec'))
    import f3d
    _t1 = time.time()
    if _mode == 'stills':
        bpy.context.scene.eevee.taa_render_samples = 16
        _fs = os.environ.get('W_FRAMES', 'mid')
        _only = [int(x) for x in os.environ.get('W_ONLY', '').split(',') if x.strip()]
        if _fs == 'mid':
            _FR = [(_i, (_s.f0 + _s.f1) // 2) for _i, _s in sorted(f3d.SHOTS.items(), key=lambda kv: kv[1].f0) if not _only or _i in _only]
        elif _fs == 'three':
            _FR = [(_i, _f) for _i, _s in sorted(f3d.SHOTS.items(), key=lambda kv: kv[1].f0) if not _only or _i in _only
                   for _f in (_s.f0 + 2, (_s.f0 + _s.f1) // 2, _s.f1 - 3)]
        else:
            _FR = [(f3d.shot_at(int(x)), int(x)) for x in _fs.split(',') if x.strip()]
        _pct = int(os.environ.get('W_PCT', '30'))
        for _i, _fr in _FR:
            f3d.still(os.path.join(_BB, 'prev', 'w%02d_%04d.jpg' % (_i, _fr)), _fr, pct=_pct)
        _msg = 'DONE build %.0fs stills %.0fs %s' % (_t1 - _t, time.time() - _t1, _FR)
    elif _mode == 'prev':
        _clips = render_final(None, preview=True)
        _msg = 'DONE preview %.0fs clips %d' % (time.time() - _t, len(_clips))
    else:
        _only = [int(x) for x in os.environ.get('W_ONLY', '').split(',') if x.strip()] or None
        _clips = render_final(_only)
        if _only:
            reassemble()
        _msg = 'DONE render %.0fs clips %d' % (time.time() - _t, len(_clips))
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-3000:]
open(_res, 'w').write(_msg + '\n')
print(_msg)
