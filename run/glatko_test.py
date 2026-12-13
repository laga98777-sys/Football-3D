import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result.txt')
open(_res, 'w').write('RUNNING glatko_test\n')
try:
    sys.path.insert(0, os.path.join(_BB, 'lib'))
    import importlib, f3d, glatko
    importlib.reload(f3d); importlib.reload(glatko)
    _t = time.time()
    f3d.reset(30)
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, 120
    f3d.collection('world'); f3d.world()
    f3d.collection('shot01')
    f3d.box('pod', (12, 12, 0.1), (0, 0, -0.05), f3d.pbr('grass_pitch', fallback=(0.1, 0.45, 0.12)))
    f3d.box('igrac', (0.45, 0.3, 1.8), (0, 0, 0.9), f3d.mat('dres', (0.82, 0.06, 0.08)))
    f3d.box('pozadina', (0.45, 0.3, 1.8), (2.5, 6, 0.9), f3d.mat('dres2', (0.95, 0.95, 0.95)))
    sh = f3d.Shot(1, 1, 120, 40)
    glatko.path(sh, (2.0, -6.0, 1.6), (0.6, -4.2, 1.5), (0, 0, 1.3))
    glatko.dof(sh, 2.8)
    glatko.punch(sh, 70)
    f3d.finalize()
    f3d.render_setup(os.path.join(_BB, 'render', 'glatko_test_'), samples=16)
    glatko.izgled()
    for fr in (5, 60, 75):
        f3d.still(os.path.join(_BB, 'prev', 'glatko_%03d.jpg' % fr), fr, pct=50)
    _msg = 'DONE glatko_test %.0fs  Blender %s  slike u prev\\glatko_*.jpg' % (time.time() - _t, bpy.app.version_string)
except Exception:
    _msg = 'ERR ' + traceback.format_exc()[-1500:]
open(_res, 'w').write(_msg + '\n')
print(_msg)
