# python run/s_make.py  ->  videi/steve/steve.py  (osnova iz kanu.py + steve_cast.py + steve_sc.py)
import os
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
t = open(os.path.join(B, 'videi', 'kanu', 'kanu.py'), encoding='utf-8').read()
head = t.split('# =================================================================== FACE TEST')[0]


def rep(a, b):
    global head
    assert head.count(a) == 1, (a, head.count(a))
    head = head.replace(a, b)


rep('"""Kanu & Harry Redknapp - "he\'s 48".  28 recenica, kratki kadrovi (stil od 6. 12.), 1080x1920."""',
    '"""Steve Davies - navijac kojeg je Harry Redknapp ubacio u igru (West Ham v Oxford City, 27. 7. 1994).\n'
    'GENERISANO iz kanu.py (run/s_make.py) - ne mijenjati rucno; mijenjaj steve_cast.py i steve_sc.py."""')
rep("NAME = 'kanu'", "NAME = 'steve'")
rep("SH[28] = (SH[28][0], END + 1)", "SH[26] = (SH[26][0], END + 1)")
tail = '''
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'steve_cast.py'), encoding='utf-8').read(), 'steve_cast.py', 'exec'))
if os.environ.get('S_TEST'):
    exec(compile(open(os.path.join(BASE, 'run', os.environ['S_TEST']), encoding='utf-8').read(), os.environ['S_TEST'], 'exec'))
exec(compile(open(os.path.join(BASE, 'videi', NAME, 'steve_sc.py'), encoding='utf-8').read(), 'steve_sc.py', 'exec'))
'''
open(os.path.join(B, 'videi', 'steve', 'steve.py'), 'w', encoding='utf-8', newline='\n').write(head + tail)
r = open(os.path.join(B, 'run', 'k_run.py'), encoding='utf-8').read()
for a, b in (("'videi', 'kanu', 'kanu.py'), encoding='utf-8').read(), 'kanu.py'", "'videi', 'steve', 'steve.py'), encoding='utf-8').read(), 'steve.py'"),
             ("'run', 'result_k.txt'", "'run', 'result_s.txt'"), ("'prev', 'k', 'k%03d_%04d.jpg'", "'prev', 's', 's%03d_%04d.jpg'"),
             ("os.path.join(_BB, 'prev', 'k'), exist_ok", "os.path.join(_BB, 'prev', 's'), exist_ok")):
    assert r.count(a) == 1, a
    r = r.replace(a, b)
open(os.path.join(B, 'run', 's_run.py'), 'w', encoding='utf-8', newline='\n').write(r)
print('ok')
