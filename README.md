# Fudbal3D

Python skripte za Blender koje prave fudbalske 3D videe (9:16, 1080×1920, EEVEE, 30 fps): realistični likovi, mocap animacije, izrazi lica, stadioni, svlačionica, tunel i kancelarija, kamera i finalni render.

## Šta treba

- Blender 4.x ili noviji
- Python 3.10+ (samo za pomoćne alate u `alati/` i za slike pregleda)
- ffmpeg u PATH-u (spajanje dijelova videa)
- Asseti koji **nisu** u repou (vidi ispod)

## Struktura

| Folder | Šta je unutra |
|---|---|
| `lib/` | biblioteka: `f3d.py` (osnova scene, svjetlo, kamera), `rb.py` (likovi + mocap), `lice.py` (izrazi lica, kosa), `izgled.py`, `sets.py` / `sets2.py` (setovi), `svijet.py`, `glatko.py` |
| `run/` | pokretači: `*_make.py`, `*_run.py`, pregledi (`*_sheet.py`, `*_prevsheet.py`), `s_prof.py` |
| `videi/<ime>/` | jedan video = `<ime>_cast.py` (likovi) + `<ime>_sc.py` (scene, kadrovi, render) |
| `alati/` | obrada glasa, miks zvuka, publika, ffmpeg pomoćnici |

## Pokretanje

```
blender -b -P run/s_run.py
```

Varijable okruženja:

- `K_MODE` = `stills` | `prev` | `final`
- `K_FRAMES` = `mid` | `three` | lista frejmova, npr. `"17,132"`
- `K_ONLY` = samo određeni kadrovi
- `K_PCT` = rezolucija u postocima (npr. 30 za pregled)
- `K_SMP` = broj uzoraka (16 za finalni)

Skripte traže projekat u `~/Videos/Fudbal3D`. Ako je kloniraš negdje drugo, napravi tamo link ili promijeni putanju na vrhu `run/*_run.py`.

## Asseti koji nisu u repou

Ovi fajlovi su preveliki ili imaju svoju licencu, pa ih treba skinuti posebno u `lib/`:

- `actors1-3.blend` – Microsoft Rocketbox avatari (MIT licenca): https://github.com/microsoft/Microsoft-Rocketbox
- `anims1-3.blend` – mocap animacije (ubačene iz izvornih paketa, nisu dio repoa)
- `lib/hdri/*.hdr`, `lib/tex/polyhaven/` – Poly Haven (CC0): https://polyhaven.com
- `lib/tex/ambientcg/` – ambientCG (CC0): https://ambientcg.com
- `lib/ai_slike/*.png` – skice napravljene u ChatGPT-u (samo kao referenca)

`run/tex_dl.py` može ponovo skinuti teksture s Poly Havena i ambientCG-a.

## Licenca

Kod u ovom repou je pod MIT licencom (vidi `LICENSE`). Asseti iz spiska iznad imaju svoje licence.
