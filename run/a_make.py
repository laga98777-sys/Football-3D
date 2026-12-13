# python run/a_make.py  ->  videi/aston/aston.py  (osnova iz kanu.py + aston_cast.py + aston_sc.py), run/a_run.py, a_sheet.py, a_prevsheet.py
import os, re
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
t = open(os.path.join(B, 'videi', 'kanu', 'kanu.py'), encoding='utf-8').read()
head = t.split('# =================================================================== FACE TEST')[0]


def rep(a, b):
    global head
    assert head.count(a) == 1, (a, head.count(a))
    head = head.replace(a, b)


rep('"""Kanu & Harry Redknapp - "he\'s 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""',
    '"""Ken Aston - zuti i crveni karton (Wembley 1966, semafor na Kensington High Streetu).\n'
    'GENERISANO iz kanu.py (run/a_make.py) - ne mijenjati rucno; mijenjaj aston_cast.py i aston_sc.py."""')
rep("NAME = 'kanu'", "NAME = 'aston'")
rep("SH[28] = (SH[28][0], END + 1)", "SH[26] = (SH[26][0], END + 1)")
tail = '''
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'aston_cast.py'), encoding='utf-8').read(), 'aston_cast.py', 'exec'))
if os.environ.get('S_TEST'):
    exec(compile(open(os.path.join(BASE, 'run', os.environ['S_TEST']), encoding='utf-8').read(), os.environ['S_TEST'], 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'aston_sc.py'), encoding='utf-8').read(), 'aston_sc.py', 'exec'))
'''
open(os.path.join(B, 'videi', 'aston', 'aston.py'), 'w', encoding='utf-8', newline='\n').write(head + tail)
r = open(os.path.join(B, 'run', 'k_run.py'), encoding='utf-8').read()
for a, b in (("'videi', 'kanu', 'kanu.py'), encoding='utf-8').read(), 'kanu.py'", "'videi', 'aston', 'aston.py'), encoding='utf-8').read(), 'aston.py'"),
             ("'run', 'result_k.txt'", "'run', 'result_a.txt'"), ("'prev', 'k', 'k%03d_%04d.jpg'", "'prev', 'a', 'a%03d_%04d.jpg'"),
             ("os.path.join(_BB, 'prev', 'k'), exist_ok", "os.path.join(_BB, 'prev', 'a'), exist_ok")):
    assert r.count(a) == 1, a
    r = r.replace(a, b)
open(os.path.join(B, 'run', 'a_run.py'), 'w', encoding='utf-8', newline='\n').write(r)
# sheets
s = open(os.path.join(B, 'run', 's_sheet.py'), encoding='utf-8').read()
s = s.replace("'prev', 's')", "'prev', 'a')").replace("'s[0-9][0-9][0-9]_*.jpg'", "'a[0-9][0-9][0-9]_*.jpg'")
open(os.path.join(B, 'run', 'a_sheet.py'), 'w', encoding='utf-8', newline='\n').write(s)
sc = open(os.path.join(B, 'videi', 'aston', 'aston_sc.py'), encoding='utf-8').read() if os.path.exists(os.path.join(B, 'videi', 'aston', 'aston_sc.py')) else ''
m = re.search(r'^CUTS = \[.*?\]', sc, re.S | re.M)
p = open(os.path.join(B, 'run', 's_prevsheet.py'), encoding='utf-8').read()
if m:
    p = re.sub(r'^CUTS = \[.*?\]', lambda _: m.group(0), p, flags=re.S | re.M)
p = p.replace("'prev', 's', '_pv'", "'prev', 'a', '_pv'").replace("'prev', 's', 'pv_", "'prev', 'a', 'pv_")
open(os.path.join(B, 'run', 'a_prevsheet.py'), 'w', encoding='utf-8', newline='\n').write(p)
print('ok')
