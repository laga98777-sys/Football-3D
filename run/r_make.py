# python run/r_make.py  ->  videi/robertson/robertson.py (osnova iz kanu.py + vardy_cast + beckham_cast + robertson_cast + robertson_sc), run/r_run.py, r_sheet.py, r_prevsheet.py
import os, re
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
t = open(os.path.join(B, 'videi', 'kanu', 'kanu.py'), encoding='utf-8').read()
head = t.split('# =================================================================== FACE TEST')[0]


def rep(a, b):
    global head
    assert head.count(a) == 1, (a, head.count(a))
    head = head.replace(a, b)


rep('"""Kanu & Harry Redknapp - "he\'s 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""',
    '"""Andy Robertson - "need a job" 2012 -> Liga prvaka 2019 -> kapiten Skotske na Hampdenu.\n'
    'GENERISANO iz kanu.py (run/r_make.py) - ne mijenjati rucno; mijenjaj robertson_cast.py i robertson_sc.py."""')
rep("NAME = 'kanu'", "NAME = 'robertson'")
rep("SH[28] = (SH[28][0], END + 1)", "SH[31] = (SH[31][0], END + 1)")
tail = '''
exec(compile(open(os.path.join(BASE, 'videi', 'vardy', 'vardy_cast.py'), encoding='utf-8').read(), 'vardy_cast.py', 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', 'beckham', 'beckham_cast.py'), encoding='utf-8').read(), 'beckham_cast.py', 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'robertson_cast.py'), encoding='utf-8').read(), 'robertson_cast.py', 'exec'))
if os.environ.get('S_TEST'):
    exec(compile(open(os.path.join(BASE, 'run', os.environ['S_TEST']), encoding='utf-8').read(), os.environ['S_TEST'], 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'robertson_sc.py'), encoding='utf-8').read(), 'robertson_sc.py', 'exec'))
'''
open(os.path.join(B, 'videi', 'robertson', 'robertson.py'), 'w', encoding='utf-8', newline='\n').write(head + tail)
r = open(os.path.join(B, 'run', 'k_run.py'), encoding='utf-8').read()
for a, b in (("'videi', 'kanu', 'kanu.py'), encoding='utf-8').read(), 'kanu.py'", "'videi', 'robertson', 'robertson.py'), encoding='utf-8').read(), 'robertson.py'"),
             ("'run', 'result_k.txt'", "'run', 'result_r.txt'"), ("'prev', 'k', 'k%03d_%04d.jpg'", "'prev', 'r', 'r%03d_%04d.jpg'"),
             ("os.path.join(_BB, 'prev', 'k'), exist_ok", "os.path.join(_BB, 'prev', 'r'), exist_ok")):
    assert r.count(a) == 1, a
    r = r.replace(a, b)
open(os.path.join(B, 'run', 'r_run.py'), 'w', encoding='utf-8', newline='\n').write(r)
s = open(os.path.join(B, 'run', 's_sheet.py'), encoding='utf-8').read()
s = s.replace("'prev', 's')", "'prev', 'r')").replace("'s[0-9][0-9][0-9]_*.jpg'", "'r[0-9][0-9][0-9]_*.jpg'")
open(os.path.join(B, 'run', 'r_sheet.py'), 'w', encoding='utf-8', newline='\n').write(s)
scp = os.path.join(B, 'videi', 'robertson', 'robertson_sc.py')
sc = open(scp, encoding='utf-8').read() if os.path.exists(scp) else ''
m = re.search(r'^CUTS = \[.*?\]', sc, re.S | re.M)
p = open(os.path.join(B, 'run', 's_prevsheet.py'), encoding='utf-8').read()
if m:
    p = re.sub(r'^CUTS = \[.*?\]', lambda _: m.group(0), p, flags=re.S | re.M)
p = p.replace("'prev', 's', '_pv'", "'prev', 'r', '_pv'").replace("'prev', 's', 'pv_", "'prev', 'r', 'pv_")
open(os.path.join(B, 'run', 'r_prevsheet.py'), 'w', encoding='utf-8', newline='\n').write(p)
print('ok')
