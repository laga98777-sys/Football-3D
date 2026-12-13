# python run/bd_make.py  ->  videi/boxing/boxing.py (osnova iz kanu.py + vardy_cast + beckham_cast + boxing_cast + boxing_sc), run/bd_run.py, bd_sheet.py, bd_prevsheet.py
import os, re
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
t = open(os.path.join(B, 'videi', 'kanu', 'kanu.py'), encoding='utf-8').read()
head = t.split('# =================================================================== FACE TEST')[0]


def rep(a, b):
    global head
    assert head.count(a) == 1, (a, head.count(a))
    head = head.replace(a, b)


rep('"""Kanu & Harry Redknapp - "he\'s 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""',
    '"""Why England plays on Boxing Day (EEVEE, 30 fps).\n'
    'GENERISANO iz kanu.py (run/bd_make.py) - ne mijenjati rucno; mijenjaj boxing_cast.py i boxing_sc.py."""')
rep("NAME = 'kanu'", "NAME = 'boxing'")
rep("SH[28] = (SH[28][0], END + 1)", "SH[27] = (SH[27][0], END + 1)")
tail = '''
exec(compile(open(os.path.join(BASE, 'videi', 'vardy', 'vardy_cast.py'), encoding='utf-8').read(), 'vardy_cast.py', 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', 'beckham', 'beckham_cast.py'), encoding='utf-8').read(), 'beckham_cast.py', 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'boxing_cast.py'), encoding='utf-8').read(), 'boxing_cast.py', 'exec'))
if os.environ.get('S_TEST'):
    exec(compile(open(os.path.join(BASE, 'run', os.environ['S_TEST']), encoding='utf-8').read(), os.environ['S_TEST'], 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'boxing_sc.py'), encoding='utf-8').read(), 'boxing_sc.py', 'exec'))
'''
open(os.path.join(B, 'videi', 'boxing', 'boxing.py'), 'w', encoding='utf-8', newline='\n').write(head + tail)
r = open(os.path.join(B, 'run', 'k_run.py'), encoding='utf-8').read()
for a, b in (("'videi', 'kanu', 'kanu.py'), encoding='utf-8').read(), 'kanu.py'", "'videi', 'boxing', 'boxing.py'), encoding='utf-8').read(), 'boxing.py'"),
             ("'run', 'result_k.txt'", "'run', 'result_bd.txt'"), ("'prev', 'k', 'k%03d_%04d.jpg'", "'prev', 'bd', 'bd%03d_%04d.jpg'"),
             ("os.path.join(_BB, 'prev', 'k'), exist_ok", "os.path.join(_BB, 'prev', 'bd'), exist_ok")):
    assert r.count(a) == 1, a
    r = r.replace(a, b)
open(os.path.join(B, 'run', 'bd_run.py'), 'w', encoding='utf-8', newline='\n').write(r)
s = open(os.path.join(B, 'run', 's_sheet.py'), encoding='utf-8').read()
s = s.replace("'prev', 's')", "'prev', 'bd')").replace("'s[0-9][0-9][0-9]_*.jpg'", "'bd[0-9][0-9][0-9]_*.jpg'").replace('n[1:4]', 'n[2:5]')
open(os.path.join(B, 'run', 'bd_sheet.py'), 'w', encoding='utf-8', newline='\n').write(s)
scp = os.path.join(B, 'videi', 'boxing', 'boxing_sc.py')
sc = open(scp, encoding='utf-8').read() if os.path.exists(scp) else ''
m = re.search(r'^CUTS = \[.*?\]', sc, re.S | re.M)
p = open(os.path.join(B, 'run', 's_prevsheet.py'), encoding='utf-8').read()
if m:
    p = re.sub(r'^CUTS = \[.*?\]', lambda _: m.group(0), p, flags=re.S | re.M)
p = p.replace("'prev', 's', '_pv'", "'prev', 'bd', '_pv'").replace("'prev', 's', 'pv_", "'prev', 'bd', 'pv_")
open(os.path.join(B, 'run', 'bd_prevsheet.py'), 'w', encoding='utf-8', newline='\n').write(p)
print('ok')
