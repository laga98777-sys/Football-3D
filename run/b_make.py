# python run/b_make.py  ->  videi/beckham/beckham.py (osnova iz kanu.py + vardy_cast.py + beckham_cast.py + beckham_sc.py), run/b_run.py, b_sheet.py, b_prevsheet.py
import os, re
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
t = open(os.path.join(B, 'videi', 'kanu', 'kanu.py'), encoding='utf-8').read()
head = t.split('# =================================================================== FACE TEST')[0]


def rep(a, b):
    global head
    assert head.count(a) == 1, (a, head.count(a))
    head = head.replace(a, b)


rep('"""Kanu & Harry Redknapp - "he\'s 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""',
    '"""Beckham - crveni karton 1998 -> slobodnjak protiv Grcke 2001.\n'
    'GENERISANO iz kanu.py (run/b_make.py) - ne mijenjati rucno; mijenjaj beckham_cast.py i beckham_sc.py."""')
rep("NAME = 'kanu'", "NAME = 'beckham'")
rep("SH[28] = (SH[28][0], END + 1)", "SH[41] = (SH[41][0], END + 1)")
tail = '''
exec(compile(open(os.path.join(BASE, 'videi', 'vardy', 'vardy_cast.py'), encoding='utf-8').read(), 'vardy_cast.py', 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'beckham_cast.py'), encoding='utf-8').read(), 'beckham_cast.py', 'exec'))
if os.environ.get('S_TEST'):
    exec(compile(open(os.path.join(BASE, 'run', os.environ['S_TEST']), encoding='utf-8').read(), os.environ['S_TEST'], 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'beckham_sc.py'), encoding='utf-8').read(), 'beckham_sc.py', 'exec'))
'''
open(os.path.join(B, 'videi', 'beckham', 'beckham.py'), 'w', encoding='utf-8', newline='\n').write(head + tail)
r = open(os.path.join(B, 'run', 'k_run.py'), encoding='utf-8').read()
for a, b in (("'videi', 'kanu', 'kanu.py'), encoding='utf-8').read(), 'kanu.py'", "'videi', 'beckham', 'beckham.py'), encoding='utf-8').read(), 'beckham.py'"),
             ("'run', 'result_k.txt'", "'run', 'result_b.txt'"), ("'prev', 'k', 'k%03d_%04d.jpg'", "'prev', 'b', 'b%03d_%04d.jpg'"),
             ("os.path.join(_BB, 'prev', 'k'), exist_ok", "os.path.join(_BB, 'prev', 'b'), exist_ok")):
    assert r.count(a) == 1, a
    r = r.replace(a, b)
open(os.path.join(B, 'run', 'b_run.py'), 'w', encoding='utf-8', newline='\n').write(r)
s = open(os.path.join(B, 'run', 's_sheet.py'), encoding='utf-8').read()
s = s.replace("'prev', 's')", "'prev', 'b')").replace("'s[0-9][0-9][0-9]_*.jpg'", "'b[0-9][0-9][0-9]_*.jpg'")
open(os.path.join(B, 'run', 'b_sheet.py'), 'w', encoding='utf-8', newline='\n').write(s)
scp = os.path.join(B, 'videi', 'beckham', 'beckham_sc.py')
sc = open(scp, encoding='utf-8').read() if os.path.exists(scp) else ''
m = re.search(r'^CUTS = \[.*?\]', sc, re.S | re.M)
p = open(os.path.join(B, 'run', 's_prevsheet.py'), encoding='utf-8').read()
if m:
    p = re.sub(r'^CUTS = \[.*?\]', lambda _: m.group(0), p, flags=re.S | re.M)
p = p.replace("'prev', 's', '_pv'", "'prev', 'b', '_pv'").replace("'prev', 's', 'pv_", "'prev', 'b', 'pv_")
open(os.path.join(B, 'run', 'b_prevsheet.py'), 'w', encoding='utf-8', newline='\n').write(p)
print('ok')
