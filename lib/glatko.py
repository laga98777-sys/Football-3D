"""glatko - dodaci za f3d preuzeti iz Roblox Blender motora (roblox/university-huss/scene.py).
f3d.py se NE mijenja: ovaj modul se samo uveze pored njega i radi s istim f3d.Shot kadrovima.

Sta donosi:
  path(sh, ...)      kamera klizi meko (ubrzanje/usporenje), ali NIKAD ne stane - bez trzaja na pocetku/kraju kadra
  dof(sh, ...)       fokus na liku, pozadina blago mutna (filmski izgled)
  punch(sh, frame)   lagani zum-udarac na kljucnoj rijeci (umjesto teksta na sredini ekrana)
  Rijeci(timing)     rez TACNO na rijec:  W.f('rejected')  -> frejm te rijeci
  gpu()              ukljuci GTX 1650 (CUDA/OptiX) ako se renderuje u Cycles-u
  izgled(punchy)     AgX boje kao u Roblox videima (svjetlije, zivlje) - opcija, nije obavezno

Primjer u skripti videa (poslije `import f3d`):
    import glatko
    W = glatko.Rijeci(os.path.join(BASE, 'glas', 'ime_timing.json'))
    sh = Shot(5, f0, f1, 42, SET.o)
    glatko.path(sh, (1, -5, 1.6), (0.4, -4.2, 1.55), (0, 0, 1.4))      # umjesto sh.path(...)
    glatko.dof(sh, fstop=2.8)
    glatko.punch(sh, W.f('rejected'))
"""
import bpy, json, math, os, re, difflib
import f3d

FPS = 30
F = lambda t: int(round(t * FPS)) + 1


# ----------------------------------------------------------------- kamera
def _ease_fcurves(o, f0, f1, ease):
    """LINEAR -> BEZIER izmedju f0 i f1, s rucicama tako da brzina na krajevima ostane (1-ease) prosjecne."""
    a = (1.0 - ease) / 3.0
    for fc in f3d._fcurves(o):
        if fc.data_path != 'location':
            continue
        kps = {int(round(k.co.x)): k for k in fc.keyframe_points}
        k0, k1 = kps.get(int(f0)), kps.get(int(f1))
        if not (k0 and k1):
            continue
        d = k1.co.x - k0.co.x
        dv = k1.co.y - k0.co.y
        for k in (k0, k1):
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'FREE'
        k0.handle_right = (k0.co.x + d / 3, k0.co.y + dv * a)
        k0.handle_left = (k0.co.x - d / 3, k0.co.y - dv * a)
        k1.handle_left = (k1.co.x - d / 3, k1.co.y - dv * a)
        k1.handle_right = (k1.co.x + d / 3, k1.co.y + dv * a)
        fc.update()


def path(sh, c0, c1, t0, t1=None, ease=0.35):
    """Kao sh.path(...), ali meko: ease=0 je stari konstantni pokret, 0.35 je preporuka
    (krene 35 % sporije od prosjeka, u sredini malo brze, nikad ne stoji)."""
    sh.path(c0, c1, t0, t1)
    for o in (sh.cam, sh.tgt):
        d = f3d._IK.get((o.name, 'location'))          # f3d.finalize() bi ih vratio na LINEAR
        if d:
            d.pop(int(sh.f0), None); d.pop(int(sh.f1), None)
        _ease_fcurves(o, sh.f0, sh.f1, ease)
    return sh


def dof(sh, fstop=2.8, focus=None):
    """Fokus na metu kadra (ili na `focus` objekt, npr. glavu lika). fstop 2-4: manji broj = mutnija pozadina.
    Za siroke kadrove stadiona ne koristiti (ili fstop 8+)."""
    cd = sh.cam.data
    cd.dof.use_dof = True
    cd.dof.focus_object = focus or sh.tgt
    cd.dof.aperture_fstop = fstop
    return sh


def punch(sh, frame, amount=1.08, hold=1.03):
    """Zum-udarac na kljucnoj rijeci: za 3 frejma udje `amount`, pa se smiri na `hold` do kraja kadra.
    Zamjena za veliki tekst na sredini (koji vise ne zelimo)."""
    cd = sh.cam.data
    base = cd.lens
    frame = max(sh.f0 + 1, min(int(frame), sh.f1 - 6))
    for f, v, ip in ((sh.f0, base, 'BEZIER'), (frame - 1, base, 'BEZIER'),
                     (frame + 3, base * amount, 'BEZIER'), (frame + 12, base * hold, 'BEZIER')):
        cd.lens = v
        cd.keyframe_insert('lens', frame=f)
    cd.lens = base
    return sh


def handheld(sh, amt=1.0, seed=0):
    """Kamera iz ruke (stil od 6. 12. 2026): blagi sum na kameri i meti, kadar nikad ne stoji mirno.
    amt 0.7 za krupne kadrove, 1.0-1.2 za srednje/siroke. Pozvati POSLIJE path(...)."""
    for o, st, sc in ((sh.cam, 0.010 * amt, 22.0), (sh.tgt, 0.014 * amt, 16.0)):
        for fc in f3d._fcurves(o):
            if fc.data_path == 'location':
                m = fc.modifiers.new('NOISE')
                m.strength, m.scale = st, sc
                m.phase = seed * 7.31 + fc.array_index * 3.7 + (0 if o is sh.cam else 11.0)
                m.depth = 1
    return sh


def ostro(sh, focus=None, fstop=None):
    """Fokus za novi stil: lik(ovi) u kadru UVIJEK ostri, mutna samo pozadina (zelja korisnika 6. 12.).
    fstop se bira po udaljenosti kamere od mete: krupno 2.8, srednje 3.5, sire 5.6.
    Kad su dva lika na razlicitoj udaljenosti, fokus na sredinu medju njima i fstop >= 4.
    Nikad prebacivanje fokusa koje zamuti lika koji je u kadru."""
    if fstop is None:
        d = (sh.cam.matrix_world.translation - sh.tgt.matrix_world.translation).length if sh.tgt else 1.5
        fstop = 2.8 if d < 1.2 else (3.5 if d < 2.2 else 5.6)
    return dof(sh, fstop, focus)


# ----------------------------------------------------------------- rijeci -> frejmovi
def _norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


class Rijeci:
    """Cita glas/<ime>_timing.json. Ako ima 'words' (alati/rijeci.py ga pravi), rez moze ici na tacnu rijec.
        W.f('rejected')        prvi put kad se rijec cuje -> frejm
        W.f('the', 3)          treci put
        W.f('million', s=7)    prvi put unutar 7. recenice
        W.t(...)               isto, ali u sekundama
        W.sh                   {broj_recenice: (f0, f1)} kao SH u starim skriptama"""

    def __init__(self, timing_path, fps=30):
        self.fps = fps
        self.T = json.load(open(timing_path, encoding='utf-8'))
        self.words = self.T.get('words', [])
        Fx = lambda t: int(round(t * fps)) + 1
        self.sh = {s['i']: (Fx(s['start']), Fx(s['end'])) for s in self.T.get('sentences', [])}

    def t(self, word, n=1, s=None):
        if not self.words:
            raise RuntimeError('timing nema rijeci - pokreni alati/rijeci.py')
        w = _norm(word)
        hits = [x for x in self.words if _norm(x['w']) == w and (s is None or x.get('s') == s)]
        if len(hits) < n:
            raise KeyError('rijec "%s" (%d. put) nije nadjena' % (word, n))
        return hits[n - 1]['start']

    def f(self, word, n=1, s=None):
        return int(round(self.t(word, n, s) * self.fps)) + 1


# ----------------------------------------------------------------- render / boje
def gpu():
    """Za Cycles: nadji GTX 1650 (OptiX pa CUDA). Eevee ionako koristi grafiku sam."""
    sc = bpy.context.scene
    try:
        cp = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                cp.compute_device_type = kind
                cp.get_devices()
                g = [d for d in cp.devices if d.type == kind]
                if g:
                    for d in cp.devices:
                        d.use = (d.type == kind)
                    sc.cycles.device = 'GPU'
                    print('GPU', kind, [d.name for d in g])
                    return kind
            except Exception as e:
                print('nema', kind, e)
    except Exception as e:
        print('CPU', e)
    sc.cycles.device = 'CPU'
    return 'CPU'


def izgled(punchy=True, exposure=0.0):
    """AgX boje iz Roblox motora: realisticnije svjetlo, bez izgorjelih bijelih, 'Punchy' = zivlje boje.
    Pozvati POSLIJE f3d.render_setup(...) jer on postavlja 'Standard'."""
    vs = bpy.context.scene.view_settings
    try:
        vs.view_transform = 'AgX'
        vs.look = 'AgX - Punchy' if punchy else 'None'
    except Exception as e:
        print('izgled', e)
    vs.exposure = exposure
