import glob, random, os
from PIL import Image
random.seed(7)
def montage(dossier_glob, cols, rows, cell, titre_y):
    fichiers = glob.glob(dossier_glob)
    random.shuffle(fichiers)
    fichiers = fichiers[:cols*rows]
    W,H = cols*cell, rows*cell
    img = Image.new('RGBA',(W,H),(43,43,51,255))
    # damier leger
    for y in range(0,H,16):
        for x in range(0,W,16):
            if (x//16+y//16)%2: 
                img.paste((51,51,60,255),(x,y,min(x+16,W),min(y+16,H)))
    for i,f in enumerate(fichiers):
        try: s=Image.open(f).convert('RGBA')
        except: continue
        s.thumbnail((cell-8,cell-8))
        cx=(i%cols)*cell+(cell-s.width)//2; cy=(i//cols)*cell+(cell-s.height)//2
        img.alpha_composite(s,(cx,cy))
    return img
a = montage('persos-familiers-montures/*.png', 16, 9, 64, 0)
b = montage('equipements/*/*.png', 16, 5, 64, 0)
W = a.width
out = Image.new('RGBA',(W, a.height+b.height+70),(30,30,36,255))
from PIL import ImageDraw
d=ImageDraw.Draw(out)
d.text((10,8),'ABRAK - Persos / familiers / montures / PNJ  (1074 skins, echantillon)',fill=(220,220,220,255))
out.alpha_composite(a,(0,30))
d.text((10,a.height+40),'ABRAK - Apparences d\'equipement  (3579, echantillon)',fill=(220,220,220,255))
out.alpha_composite(b,(0,a.height+62))
out.convert('RGB').save('apercu.png')
print('apercu.png', out.size)
