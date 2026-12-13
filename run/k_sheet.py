from PIL import Image
import os
os.chdir(os.path.join(os.path.expanduser('~'),'Videos','Fudbal3D','prev','kcast'))
ns=['harry','adams','kanu','kanu_cas']
S=Image.new('RGB',(3*460+279,len(ns)*520))
for j,n in enumerate(ns):
    for i,t in enumerate('fskb'):
        im=Image.open('kc_%s_%s.jpg'%(n,t))
        if t=='b': im=im.resize((279,520))
        S.paste(im,(i*460,j*520))
S.save('sheet.jpg',quality=88)
