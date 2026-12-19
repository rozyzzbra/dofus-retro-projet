# planche des 5 salles avec les cases : rouge = joueurs, bleu = monstres
import sys,glob; sys.path.insert(0,'C:/DofusLocal/outils/cartes')
import mapio as m
from PIL import Image, ImageDraw
B='C:/DofusLocal/creations/donjons/sakai/'; out=Image.new('RGB',(1484,1380))
for k,i in enumerate(range(16040,16045)):
    im=Image.open(B+'sortie/apercus/fond_%d.png'%i).convert('RGB'); dr=ImageDraw.Draw(im)
    p=glob.glob(B+'sortie/cartes/%d_*.lua'%i)[0]; s,_,key,data=m.lire_lua(p); c=m.dechiffrer(data,key)
    pos=s.split('map.positions = "')[1].split('"')[0].split('|'); J,M=[set(m.decoder_pos(x)) for x in pos]
    for n in range(479):
        f=m.info(c[n*10:n*10+10])
        if f['active'] and f['mov']>0:
            x,y=m.xy(n); X,Y=x*26.5,y*13.5
            col=(255,60,60) if n in J else (80,140,255) if n in M else (150,150,150)
            dr.polygon([(X-26.5,Y),(X,Y-13.5),(X+26.5,Y),(X,Y+13.5)],outline=col,width=3 if n in J|M else 1)
    im.load(); out.paste(im,((k%2)*742,(k//2)*460))
out.save(B+'apercus/planche_salles.png')
