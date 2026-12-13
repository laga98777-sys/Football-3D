"""Steve video - where does the render time per frame go?  blender -b -P run\\s_prof.py   (S_PROF_SHOT=1)"""
import bpy, os, sys, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_res = os.path.join(_BB, 'run', 'result_prof.txt')
open(_res, 'w').write('RUNNING\n')
_log = []


def _say(m):
    _log.append(m); print(m); open(_res, 'w').write('\n'.join(_log) + '\n')


try:
    exec(compile(open(os.path.join(_BB, 'videi', 'steve', 'steve.py'), encoding='utf-8').read(), 'steve.py', 'exec'))
    import f3d
    _s = bpy.context.scene
    _idx = int(os.environ.get('S_PROF_SHOT', '1'))
    _T = []
    bpy.app.handlers.render_post.append(lambda *a: _T.append(time.time()))
    _s.render.image_settings.media_type = 'IMAGE'
    _s.render.image_settings.file_format = 'JPEG'
    _s.render.use_sequencer = False
    _s.render.resolution_percentage = int(os.environ.get('S_PROF_PCT', '30'))
    _s.eevee.taa_render_samples = int(os.environ.get('S_PROF_SMP', '8'))

    def _objs(a):
        return [a.root] + list(a.root.children_recursive)

    def _run(tag, n=5):
        sh = f3d.SHOTS[_idx]
        keep = set(sh.cols) | {'world'}
        for lc in bpy.context.view_layer.layer_collection.children:
            lc.exclude = lc.name not in keep
        _s.camera = sh.cam
        _s.frame_start, _s.frame_end = sh.f0 + 3, sh.f0 + 3 + n - 1
        _s.render.filepath = os.path.join(_BB, 'prev', 'prof', tag + '_')
        del _T[:]
        t = time.time()
        bpy.ops.render.render(animation=True)
        d = [_T[0] - t] + [b - a for a, b in zip(_T, _T[1:])]
        _say('%-28s first %.1fs  then %s' % (tag, d[0], ' '.join('%.2f' % x for x in d[1:])))

    _sh = f3d.SHOTS[_idx]
    _in = [a for a in ACTORS if a.f0 < _sh.f1 and a.f1 > _sh.f0]
    _out = [a for a in ACTORS if a not in _in]
    _say('shot %d: actors in time %d (%s), all %d' % (_idx, len(_in), ' '.join(a.name for a in _in), len(ACTORS)))
    _run('A_base')
    for a in _out:
        for o in _objs(a):
            o.hide_render = True
    _run('B_hide_others')
    _main = ('steve', 'steve_k', 'harry', 'chapman', 'martin', 'kitman', 'lino', 'announcer', 'lad')
    for a in _in:
        if not any(a.name.startswith(p) for p in ('st', 'hr', 'km', 'k4', 'k5')):
            for o in _objs(a):
                for m in getattr(o, 'modifiers', []):
                    if m.type == 'SUBSURF':
                        m.show_render = False
    _run('C_no_subsurf_extras')
    for a in _in:
        for o in _objs(a):
            if o.type == 'CURVES':
                o.hide_render = True
    _run('D_no_hair')
    for a in _in:
        for o in _objs(a):
            for m in getattr(o, 'modifiers', []):
                if m.type == 'SUBSURF':
                    m.show_render = False
    _run('E_no_subsurf_at_all')
    for a in _in:
        for o in _objs(a):
            if o.type == 'MESH' and o is not a.mesh:
                o.hide_render = True
    _run('F_only_body_meshes')
    _say('DONE')
except SystemExit:
    raise
except Exception:
    _say('ERR ' + traceback.format_exc()[-3000:])
