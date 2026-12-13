import os
p = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'lib', 'lice.py')
t = open(p, encoding='utf-8').read()


def rep(a, b):
    global t
    assert t.count(a) == 1, (a, t.count(a))
    t = t.replace(a, b)


rep("""    'blink': [('REyeBlinkTop', -0.0075, 0, 0, 0), ('LEyeBlinkTop', -0.0075, 0, 0, 0),
              ('REyeBlinkBottom', 0.0015, 0, 0, 0), ('LEyeBlinkBottom', 0.0015, 0, 0, 0)],""",
    """    'blink': [('REyeBlinkTop', -0.0115, 0, 0, 0), ('LEyeBlinkTop', -0.0115, 0, 0, 0),
              ('REyeBlinkBottom', 0.002, 0, 0, 0), ('LEyeBlinkBottom', 0.002, 0, 0, 0)],""")
rep("""    'surprised': [('RInnerEyebrow', 0.006, 0, 0, 0), ('LInnerEyebrow', 0.006, 0, 0, 0), ('MMiddleEyebrow', 0.006, 0, 0, 0),
                  ('ROuterEyebrow', 0.005, 0, 0, 0), ('LOuterEyebrow', 0.005, 0, 0, 0),
                  ('REyeBlinkTop', 0.0015, 0, 0, 0), ('LEyeBlinkTop', 0.0015, 0, 0, 0),
                  ('MJaw', -0.011, 0, 0, 0)],""",
    """    'surprised': [('RInnerEyebrow', 0.010, 0, 0, 0), ('LInnerEyebrow', 0.010, 0, 0, 0), ('MMiddleEyebrow', 0.009, 0, 0, 0),
                  ('ROuterEyebrow', 0.008, 0, 0, 0), ('LOuterEyebrow', 0.008, 0, 0, 0),
                  ('REyeBlinkTop', 0.0025, 0, 0, 0), ('LEyeBlinkTop', 0.0025, 0, 0, 0),
                  ('MJaw', -0.009, 0, 0, 0)],""")
rep("""    'angry': [('RInnerEyebrow', -0.004, 0, -0.002, 0), ('LInnerEyebrow', -0.004, 0, -0.002, 0), ('MMiddleEyebrow', -0.003, 0, 0, 0),""",
    """    'angry': [('RInnerEyebrow', -0.007, 0, -0.003, 0), ('LInnerEyebrow', -0.007, 0, -0.003, 0), ('MMiddleEyebrow', -0.005, 0, 0, 0),""")
rep("""    'smile': [('RMouthCorner', 0.005, -0.003, 0.005, 0), ('LMouthCorner', 0.005, -0.003, 0.005, 0),
              ('RCheek', 0.003, 0.001, 0, 0), ('LCheek', 0.003, 0.001, 0, 0),""",
    """    'smile': [('RMouthCorner', 0.007, -0.003, 0.007, 0), ('LMouthCorner', 0.007, -0.003, 0.007, 0),
              ('RCheek', 0.004, 0.001, 0, 0), ('LCheek', 0.004, 0.001, 0, 0),""")
open(p, 'w', encoding='utf-8', newline='').write(t)
print('ok')
