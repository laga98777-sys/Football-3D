"""svijet - realne slike iz ChatGPT-a u Blender sceni (lib\\ai_slike).

PLOČE (pozadina iza likova):  plate('tribina_dan', S.p(0, 14, 0), visina=11)
    slika na ravni koja gleda prema -Y (prema kameri), donja ivica na z=0 tačke loc.
    Kamera vidi sliku kakva jeste (emisija), a za ostatak scene ploča je obična površina
    iste boje, pa daje i malo odbijenog svjetla. Neka bude 8-20 m iza likova, uz plitku
    oštrinu (glatko.dof) da bude malo mutna kao u pravom snimku.
    Slike: tribina_dan, tribina_noc, svlacionica, tunel, kancelarija (sve 9:16).

TEKSTURE (bešavne):  ai_mat('tex_trava_s', tile=2.0)  -> materijal za pod/teren (box projekcija, metri)

LIKOVI:  dorada()  - poslije gradnje svih likova (prije rendera): na kožu lica sitne pore
    (tex_koza_s kao bump), na dres tkanina s rupicama i blagi sjaj (tex_dres_s) samo gdje je dres,
    koža ruku ostaje glatka. Radi na materijalima MHT_*_sk / MH*_sk i MKIT_*.
"""
import bpy, os
import numpy as np

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ai_slike')
_cache = {}


def img(ime, cs='sRGB'):
    p = os.path.join(D, ime + '.png')
    im = bpy.data.images.load(p, check_existing=True)
    im.colorspace_settings.name = cs
    return im


# ----------------------------------------------------------------- ploče
def plate_mat(ime, jacina=1.0, boja=(1, 1, 1), zasic=1.0):
    k = ('plate', ime, jacina, tuple(boja), zasic)
    if k in _cache:
        return _cache[k]
    m = bpy.data.materials.new('PL_' + ime)
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    tx = N.new('ShaderNodeTexImage'); tx.image = img(ime); tx.extension = 'EXTEND'
    col = tx.outputs['Color']
    if zasic != 1.0:
        hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = zasic
        L.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    if tuple(boja) != (1, 1, 1):
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = tuple(boja) + (1,)
        L.new(col, mx.inputs['A']); col = mx.outputs['Result']
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = jacina
    L.new(col, em.inputs['Color'])
    df = N.new('ShaderNodeBsdfDiffuse'); L.new(col, df.inputs['Color'])
    lp = N.new('ShaderNodeLightPath')
    mix = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    L.new(df.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs['Surface'])
    _cache[k] = m
    return m


def plate(ime, loc, visina=10.0, rot_z=0.0, jacina=1.0, boja=(1, 1, 1), zasic=1.0, name=None, coll=None):
    """loc = sredina donje ivice; ploča stoji uspravno, lice prema -Y (zarotiraj rot_z)"""
    import f3d
    im = img(ime)
    w = visina * im.size[0] / float(im.size[1])
    me = bpy.data.meshes.new(name or 'pl_' + ime)
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, visina), (-w / 2, 0, visina)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    o = bpy.data.objects.new(name or 'pl_' + ime, me)
    (coll or f3d.COL).objects.link(o)
    o.location = loc
    o.rotation_euler = (0, 0, rot_z)
    me.materials.append(plate_mat(ime, jacina, boja, zasic))
    try:
        o.visible_shadow = False
    except Exception:
        pass
    return o


# ----------------------------------------------------------------- bešavne teksture
def ai_mat(ime, tile=2.0, rough=0.8, bump=0.3, tint=None):
    k = ('mat', ime, tile, rough, bump, tint)
    if k in _cache:
        return _cache[k]
    m = bpy.data.materials.new('AI_' + ime)
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N.get('Principled BSDF')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / tile,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    tx = N.new('ShaderNodeTexImage'); tx.image = img(ime); tx.projection = 'BOX'; tx.projection_blend = 0.2
    L.new(mp.outputs['Vector'], tx.inputs['Vector'])
    col = tx.outputs['Color']
    if tint:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = tuple(tint) + (1,)
        L.new(col, mx.inputs['A']); col = mx.outputs['Result']
    L.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.004
        L.new(tx.outputs['Color'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    _cache[k] = m
    return m


# ----------------------------------------------------------------- likovi
def _bump_chain(nt, b, height_socket, strength, distance, mask=None):
    N, L = nt.nodes, nt.links
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = distance
    L.new(height_socket, bp.inputs['Height'])
    if mask is not None:
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = strength
        L.new(mask, mm.inputs[0]); L.new(mm.outputs[0], bp.inputs['Strength'])
    old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    if old is not None:
        L.new(old, bp.inputs['Normal'])
    L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return bp


def _uvtex(nt, ime, scale):
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, 1)
    L.new(tc.outputs['UV'], mp.inputs['Vector'])
    tx = N.new('ShaderNodeTexImage'); tx.image = img(ime, 'Non-Color')
    L.new(mp.outputs['Vector'], tx.inputs['Vector'])
    return tx


def skin(m, jacina=0.6, gustina=22.0):
    if m.get('ai_skin'):
        return
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return
    tx = _uvtex(m.node_tree, 'tex_koza_s', gustina)
    _bump_chain(m.node_tree, b, tx.outputs['Color'], jacina, 0.0006)
    m['ai_skin'] = 1


def _kit_mask(m):
    """dres = pikseli koji se razlikuju od originalne teksture lika (koža je kopirana iz nje)"""
    tex = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('KIT_')), None)
    if tex is None:
        return None, None
    parts = m.name.split('_')            # MKIT_<actor>_<kit>_<n>
    src = bpy.data.images.get('IB_' + parts[1]) if len(parts) > 2 else None
    if src is None or tuple(src.size) != tuple(tex.image.size):
        return tex, None
    k = ('mask', tex.image.name)
    if k not in _cache:
        w, h = tex.image.size
        a = np.empty(w * h * 4, np.float32); tex.image.pixels.foreach_get(a)
        s = np.empty(w * h * 4, np.float32); src.pixels.foreach_get(s)
        a3, s3 = a.reshape(h, w, 4)[..., :3], s.reshape(h, w, 4)[..., :3]
        ok = (s3.min(-1) > 0.08) & (a3.max(-1) < 0.99)
        ratio = np.ones(3, np.float32)
        for c in range(3):                   # koža je možda posvijetljena/potamnjena istim faktorom: oštar vrh histograma
            lr = np.log(a3[..., c][ok] / s3[..., c][ok])
            hist, edges = np.histogram(lr, bins=400, range=(-1.5, 1.5))
            i = int(hist.argmax()); ratio[c] = float(np.exp((edges[i] + edges[i + 1]) / 2))
        d = np.abs(a3 - np.clip(s3 * ratio, 0, 1)).max(-1) > 0.03
        print('svijet mask', m.name, 'kit %.3f src %.3f ratio %s dres %.2f' % (a3.mean(), s3.mean(), np.round(ratio, 3), d.mean()))
        M = np.zeros((h, w, 4), np.float32); M[..., 0] = M[..., 1] = M[..., 2] = d; M[..., 3] = 1
        im = bpy.data.images.new('MASK_' + tex.image.name, w, h)
        im.pixels.foreach_set(M.ravel()); im.colorspace_settings.name = 'Non-Color'; im.pack()
        _cache[k] = im
    return tex, _cache[k]


def fabric(m, jacina=1.0, gustina=28.0, sjaj=0.35):
    if m.get('ai_fab'):
        return
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return
    tex, mask = _kit_mask(m)
    msk = None
    if mask is not None:
        mn = N.new('ShaderNodeTexImage'); mn.image = mask
        if tex is not None and tex.inputs['Vector'].links:
            L.new(tex.inputs['Vector'].links[0].from_socket, mn.inputs['Vector'])
        msk = mn.outputs['Color']
    if msk is None:                      # bez maske bi i koža ruku dobila rupice -> samo blagi sjaj
        try:
            b.inputs['Sheen Weight'].default_value = sjaj * 0.5
            b.inputs['Sheen Roughness'].default_value = 0.45
        except Exception:
            pass
        m['ai_fab'] = 1
        return
    tx = _uvtex(nt, 'tex_dres_s', gustina)
    _bump_chain(nt, b, tx.outputs['Color'], jacina, 0.0012, msk)
    try:
        if msk is not None:
            mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = sjaj
            L.new(msk, mm.inputs[0]); L.new(mm.outputs[0], b.inputs['Sheen Weight'])
        else:
            b.inputs['Sheen Weight'].default_value = sjaj * 0.5
        b.inputs['Sheen Roughness'].default_value = 0.45
    except Exception:
        pass
    m['ai_fab'] = 1


def dorada(koza=True, dres=True):
    """pozovi jednom poslije gradnje svih likova"""
    n1 = n2 = 0
    for m in list(bpy.data.materials):
        if not m.use_nodes:
            continue
        if koza and m.name.startswith('MH') and m.name.endswith('_sk'):
            skin(m); n1 += 1
        elif dres and m.name.startswith('MKIT_'):
            fabric(m); n2 += 1
    print('svijet.dorada: koza %d, dres %d' % (n1, n2))
    return n1, n2
