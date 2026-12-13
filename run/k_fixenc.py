import os
p = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'videi', 'kanu', 'kanu_sc.py')
b = open(p, 'rb').read()
print('bom', b[:3] == b'\xef\xbb\xbf')
t = b.decode('utf-8-sig')
try:
    raw = t.encode('cp1252')
    t2 = raw.decode('utf-8')
    print('roundtrip ok', len(t), len(t2))
except Exception as e:
    print('ERR', e)
    bad = sorted(set(c for c in t if ord(c) > 127))
    print(bad)
    raise
assert 'CUP27_Z, CUP27_T = 1.94, 2.6' in t2
compile(t2, 'kanu_sc.py', 'exec')
open(p, 'w', encoding='utf-8', newline='').write(t2)
print('nonascii', sorted(set(c for c in t2 if ord(c) > 127)))
