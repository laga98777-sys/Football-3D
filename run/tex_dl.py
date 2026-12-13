# Downloads a CC0 texture + HDRI library (Poly Haven, ambientCG) to Fudbal3D\lib\tex and lib\hdri.
# Runs in a background thread so Blender stays usable. Progress -> run\result.txt
import os, json, threading, urllib.request, urllib.parse, zipfile, io, time, traceback
_BB = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
_RES = os.path.join(_BB, 'run', 'result.txt')
_TEX = os.path.join(_BB, 'lib', 'tex'); _HDR = os.path.join(_BB, 'lib', 'hdri')
_UA = {'User-Agent': 'Fudbal3D-Blender/1.0 (personal texture library)'}
R = '4k'

# slot: (source, [keywords that must appear], tile size in metres)
_PH_TEX = {
    'concrete_floor': (['concrete'], ['floor'], 2.0),
    'plaster_wall':   (['plaster'], ['wall', 'painted'], 2.0),
    'brick_wall':     (['brick'], ['wall', 'red'], 2.0),
    'wood_floor':     (['wood_floor', 'wood floor', 'parquet', 'laminate'], [], 2.0),
    'asphalt':        (['asphalt'], ['road'], 3.0),
    'tiles_white':    (['tiles'], ['white', 'bathroom', 'square'], 1.0),
    'stone_paving':   (['paving'], ['stone'], 2.0),
}
_ACG = {   # ambientCG search query
    'grass_pitch':   ('Grass', 4.0),
    'carpet':        ('Carpet', 1.0),
    'fabric':        ('Fabric', 1.0),
    'leather':       ('Leather', 0.5),
    'wood_planks':   ('Planks', 2.0),
    'painted_metal': ('PaintedMetal', 1.0),
    'plastic':       ('Plastic', 0.5),
    'gravel':        ('Gravel', 2.0),
}
_PH_HDRI = {
    'sky_sunny':    (['clear', 'sunny', 'puresky'], ['day', 'outdoor']),
    'sky_overcast': (['overcast'], ['outdoor']),
    'indoor_room':  (['office', 'interior', 'room'], ['indoor']),
    'stadium':      (['stadium', 'football', 'pitch', 'sports'], []),
}
# exact assets tried first (falls back to keyword search)
_PREFER = {
    'sky_sunny': ['kloofendal_43d_clear_puresky', 'qwantani_puresky', 'kloppenheim_06_puresky'],
    'sky_overcast': ['kloofendal_overcast_puresky', 'kloofendal_48d_partly_cloudy_puresky'],
    'stadium': ['stadium_01'],
    'painted_metal': ['PaintedMetal004', 'PaintedMetal009', 'PaintedMetal017', 'Metal032'],
}
_NOT = ('night', 'moon', 'dusk', 'sunset', 'sunrise', 'dark', 'evening')
_REDO = ['sky_sunny', 'stadium']

def _log(msg):
    with open(_RES, 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + msg + '\n')

def _get(url, timeout=120):
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def _json(url):
    return json.loads(_get(url).decode('utf-8'))

def _save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return 'cached'
    data = _get(url, 600)
    tmp = path + '.part'
    open(tmp, 'wb').write(data); os.replace(tmp, path)
    return '%.1f MB' % (len(data) / 1e6)

def _text(a):
    return ' '.join([a.get('name', '')] + a.get('categories', []) + a.get('tags', [])).lower()

def _pick(assets, must, prefer, used, exclude=()):
    best = None
    for k, a in assets.items():
        if k in used:
            continue
        t = _text(a) + ' ' + k.lower()
        if not any(m in t for m in must) or any(x in t for x in exclude):
            continue
        sc = a.get('download_count', 0) * (1.5 if any(p in t for p in prefer) else 1.0)
        if best is None or sc > best[0]:
            best = (sc, k)
    return best[1] if best else None

def _run():
    open(_RES, 'w', encoding='utf-8').write('RUNNING tex_dl\n')
    os.makedirs(_TEX, exist_ok=True); os.makedirs(_HDR, exist_ok=True)
    idx_p = os.path.join(_TEX, 'index.json'); hidx_p = os.path.join(_HDR, 'index.json')
    idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    hidx = json.load(open(hidx_p)) if os.path.exists(hidx_p) else {}
    ok = bad = 0
    for _k in _REDO:
        if hidx.get(_k, {}).get('id') in ('moonless_golf', 'lilienstein'):
            hidx.pop(_k)
    # ---------- Poly Haven textures
    try:
        assets = _json('https://api.polyhaven.com/assets?t=textures')
        used = set(v['id'] for v in idx.values() if v.get('source') == 'polyhaven')
        for slot, (must, prefer, tile) in _PH_TEX.items():
            if slot in idx:
                continue
            try:
                aid = _pick(assets, must, prefer, used)
                if not aid:
                    _log('PH %s: nothing found' % slot); bad += 1; continue
                used.add(aid)
                files = _json('https://api.polyhaven.com/files/' + aid)
                d = os.path.join(_TEX, 'polyhaven', aid); os.makedirs(d, exist_ok=True)
                maps = {}
                for key, role in (('Diffuse', 'color'), ('nor_gl', 'normal'), ('Rough', 'rough'), ('AO', 'ao')):
                    e = files.get(key, {}).get(R, {}).get('jpg') or files.get(key, {}).get(R, {}).get('png')
                    if not e:
                        continue
                    fn = os.path.join(d, os.path.basename(urllib.parse.urlparse(e['url']).path))
                    _save(e['url'], fn); maps[role] = os.path.relpath(fn, _TEX)
                if 'color' not in maps:
                    _log('PH %s (%s): no 4k colour map' % (slot, aid)); bad += 1; continue
                idx[slot] = {'source': 'polyhaven', 'id': aid, 'tile': tile, 'maps': maps,
                             'name': assets[aid].get('name', aid)}
                json.dump(idx, open(idx_p, 'w'), indent=1)
                _log('OK PH %s <- %s' % (slot, aid)); ok += 1
            except Exception as ex:
                _log('ERR PH %s: %s' % (slot, ex)); bad += 1
    except Exception as ex:
        _log('ERR Poly Haven list: %s' % ex); bad += 1
    # ---------- ambientCG materials
    for slot, (q, tile) in _ACG.items():
        if slot in idx:
            continue
        try:
            j = _json('https://ambientcg.com/api/v2/full_json?type=Material&q=%s&sort=Popular&limit=5&include=downloadData'
                      % urllib.parse.quote(q))
            found = j.get('foundAssets', [])
            aid = None; link = None
            for a in found:
                cand = a.get('assetId', '')
                if not cand.lower().startswith(q.lower()):
                    continue
                aid = cand
                try:
                    for dl in a['downloadFolders']['default']['downloadFiletypeCategories']['zip']['downloads']:
                        if dl.get('attribute') == '4K-JPG':
                            link = dl.get('downloadLink') or dl.get('fullDownloadPath')
                except Exception:
                    pass
                break
            if not aid:
                aid = (_PREFER.get(slot) or [None])[0]; link = None
            if not aid:
                _log('ACG %s: nothing found' % slot); bad += 1; continue
            link = link or ('https://ambientcg.com/get?file=%s_4K-JPG.zip' % aid)
            d = os.path.join(_TEX, 'ambientcg', aid); os.makedirs(d, exist_ok=True)
            z = zipfile.ZipFile(io.BytesIO(_get(link, 900)))
            maps = {}
            for n in z.namelist():
                low = n.lower()
                role = ('color' if '_color' in low else 'normal' if '_normalgl' in low else
                        'rough' if '_roughness' in low else 'ao' if '_ambientocclusion' in low else
                        'metal' if '_metalness' in low else 'opacity' if '_opacity' in low else None)
                if role and low.endswith(('.jpg', '.png')):
                    fn = os.path.join(d, os.path.basename(n))
                    open(fn, 'wb').write(z.read(n)); maps[role] = os.path.relpath(fn, _TEX)
            if 'color' not in maps:
                _log('ACG %s (%s): zip had no colour map' % (slot, aid)); bad += 1; continue
            idx[slot] = {'source': 'ambientcg', 'id': aid, 'tile': tile, 'maps': maps, 'name': aid}
            json.dump(idx, open(idx_p, 'w'), indent=1)
            _log('OK ACG %s <- %s' % (slot, aid)); ok += 1
        except Exception as ex:
            _log('ERR ACG %s: %s' % (slot, ex)); bad += 1
    # ---------- Poly Haven HDRIs
    try:
        assets = _json('https://api.polyhaven.com/assets?t=hdris')
        used = set(v['id'] for v in hidx.values())
        for slot, (must, prefer) in _PH_HDRI.items():
            if slot in hidx:
                continue
            try:
                aid = next((x for x in _PREFER.get(slot, []) if x in assets and x not in used), None) \
                    or _pick(assets, must, prefer, used, _NOT)
                if not aid:
                    _log('HDRI %s: nothing found' % slot); bad += 1; continue
                used.add(aid)
                e = _json('https://api.polyhaven.com/files/' + aid)['hdri'][R]['hdr']
                fn = os.path.join(_HDR, aid + '_' + R + '.hdr')
                _save(e['url'], fn)
                hidx[slot] = {'id': aid, 'file': os.path.basename(fn), 'name': assets[aid].get('name', aid)}
                json.dump(hidx, open(hidx_p, 'w'), indent=1)
                _log('OK HDRI %s <- %s' % (slot, aid)); ok += 1
            except Exception as ex:
                _log('ERR HDRI %s: %s' % (slot, ex)); bad += 1
    except Exception as ex:
        _log('ERR HDRI list: %s' % ex); bad += 1
    _log('DONE tex_dl ok %d failed %d' % (ok, bad))

def _safe():
    try:
        _run()
    except Exception:
        _log('ERR ' + traceback.format_exc()[-1200:])

threading.Thread(target=_safe, daemon=True).start()
