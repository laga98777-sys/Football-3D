# python run/al_make.py  ->  videi/alisson/alisson.py  (osnova iz kanu.py + vardy_cast.py + alisson_cast.py + alisson_sc.py), run/al_run.py, al_sheet.py, al_prevsheet.py, al_cast.py
# (prefiks a_ je zauzet: Aston video)
import os, re
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
t = open(os.path.join(B, 'videi', 'kanu', 'kanu.py'), encoding='utf-8').read()
head = t.split('# =================================================================== FACE TEST')[0]


def rep(a, b):
    global head
    assert head.count(a) == 1, (a, head.count(a))
    head = head.replace(a, b)


rep('"""Kanu & Harry Redknapp - "he\'s 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""',
    '"""Alisson - gol glavom u 95. minuti za oca.\n'
    'GENERISANO iz kanu.py (run/al_make.py) - ne mijenjati rucno; mijenjaj alisson_cast.py i alisson_sc.py."""')
rep("NAME = 'kanu'", "NAME = 'alisson'")
rep("SH[28] = (SH[28][0], END + 1)", "SH[32] = (SH[32][0], END + 1)")
tail = '''
exec(compile(open(os.path.join(BASE, 'videi', 'vardy', 'vardy_cast.py'), encoding='utf-8').read(), 'vardy_cast.py', 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'alisson_cast.py'), encoding='utf-8').read(), 'alisson_cast.py', 'exec'))
if os.environ.get('S_TEST'):
    exec(compile(open(os.path.join(BASE, 'run', os.environ['S_TEST']), encoding='utf-8').read(), os.environ['S_TEST'], 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'alisson_sc.py'), encoding='utf-8').read(), 'alisson_sc.py', 'exec'))
'''
open(os.path.join(B, 'videi', 'alisson', 'alisson.py'), 'w', encoding='utf-8', newline='\n').write(head + tail)
r = open(os.path.join(B, 'run', 'k_run.py'), encoding='utf-8').read()
for a, b in (("'videi', 'kanu', 'kanu.py'), encoding='utf-8').read(), 'kanu.py'", "'videi', 'alisson', 'alisson.py'), encoding='utf-8').read(), 'alisson.py'"),
             ("'run', 'result_k.txt'", "'run', 'result_al.txt'"), ("'prev', 'k', 'k%03d_%04d.jpg'", "'prev', 'al', 'al%03d_%04d.jpg'"),
             ("os.path.join(_BB, 'prev', 'k'), exist_ok", "os.path.join(_BB, 'prev', 'al'), exist_ok")):
    assert r.count(a) == 1, a
    r = r.replace(a, b)
open(os.path.join(B, 'run', 'al_run.py'), 'w', encoding='utf-8', newline='\n').write(r)
s = open(os.path.join(B, 'run', 's_sheet.py'), encoding='utf-8').read()
s = s.replace("'prev', 's')", "'prev', 'al')").replace("'s[0-9][0-9][0-9]_*.jpg'", "'al[0-9][0-9][0-9]_*.jpg'").replace('n[1:4]', 'n[2:5]')
open(os.path.join(B, 'run', 'al_sheet.py'), 'w', encoding='utf-8', newline='\n').write(s)
scp = os.path.join(B, 'videi', 'alisson', 'alisson_sc.py')
sc = open(scp, encoding='utf-8').read() if os.path.exists(scp) else ''
m = re.search(r'^CUTS = \[.*?\]', sc, re.S | re.M)
p = open(os.path.join(B, 'run', 's_prevsheet.py'), encoding='utf-8').read()
if m:
    p = re.sub(r'^CUTS = \[.*?\]', lambda _: m.group(0), p, flags=re.S | re.M)
p = p.replace("'prev', 's', '_pv'", "'prev', 'al', '_pv'").replace("'prev', 's', 'pv_", "'prev', 'al', 'pv_")
open(os.path.join(B, 'run', 'al_prevsheet.py'), 'w', encoding='utf-8', newline='\n').write(p)
c = open(os.path.join(B, 'run', 'v_cast.py'), encoding='utf-8').read()
for a, b in (("'prev', 'vcast'", "'prev', 'alcast'"),
             ("[('vardy', None), ('vst', None), ('vcas', None), ('boy', None), ('harry', None)]",
              "[('ali_a', None), ('ali_b', None), ('ali_c', None), ('jose', None), ('trent', None)]"),
             ("    if n in ('vst', 'vcas'):\n        ankle_tag(a, 50)\n", ""),
             ("{'vardy': 'smile', 'vst': 'stern', 'boy': 'sad'}", "{'jose': 'smile', 'ali_c': 'sad'}"),
             ("'run', 'result_v.txt'", "'run', 'result_al.txt'")):
    assert a in c, a
    c = c.replace(a, b)
open(os.path.join(B, 'run', 'al_cast.py'), 'w', encoding='utf-8', newline='\n').write(c)
print('ok')

