import bpy, os, glob
_B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
out = []
for f in sorted(glob.glob(os.path.join(_B, 'lib', 'actors*.blend'))):
    with bpy.data.libraries.load(f, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith('ACT')]
for o in bpy.data.objects:
    if o.name.startswith('ACTM_'):
        me = o.data
        sk = me.shape_keys.key_blocks.keys() if me.shape_keys else []
        out.append('%s verts %d polys %d shapekeys %d %s mods %s' % (o.name, len(me.vertices), len(me.polygons), len(sk), sk[:6], [m.type for m in o.modifiers]))
        if o.name in ('ACTM_redknapp', 'ACTM_weah', 'ACTM_souness', 'ACTM_dean'):
            for m in me.materials:
                if not m:
                    continue
                out.append('   MAT %s blend %s' % (m.name, getattr(m, 'blend_method', '?')))
                for n in m.node_tree.nodes:
                    extra = ''
                    if n.type == 'TEX_IMAGE' and n.image:
                        extra = '%s %dx%d' % (n.image.name, n.image.size[0], n.image.size[1])
                    if n.type == 'BSDF_PRINCIPLED':
                        extra = ' '.join('%s=%s' % (i.name, (round(i.default_value, 3) if isinstance(i.default_value, float) else 'L' if i.is_linked else '-')) for i in n.inputs
                                         if i.name in ('Roughness', 'Metallic', 'Subsurface Weight', 'Specular IOR Level', 'Normal', 'Coat Weight', 'Sheen Weight'))
                    out.append('      %s %s' % (n.type, extra))
    if o.name in ('ACT_redknapp',):
        out.append('BONES ' + ' | '.join(b.name for b in o.data.bones))
open(os.path.join(_B, 'run', 'result_diag.txt'), 'w', encoding='utf-8').write('\n'.join(out))
