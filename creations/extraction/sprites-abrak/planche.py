import sys; sys.path.insert(0,'.'); from rendu import Sprite
from PIL import Image, ImageDraw
out=sys.argv[1]; G=[20100,50403,20105,20102,20101,20104]; anims=[('staticR',0),('staticL',0),('walkR',.3),('walkR',.7),('anim0R',.3),('anim0R',.6),('anim1R',.5),('hitR',.4),('dieR',.9)]
C,L=170,190; can=Image.new('RGB',(C*len(anims),L*len(G)),(120,140,100)); d=ImageDraw.Draw(can)
for j,g in enumerate(G):
    s=Sprite(g)
    h=s.dessiner(s.etats('staticR')[0],1)[0].height; print(g,'hauteur repos (unites)',h)
    for i,(a,t) in enumerate(anims):
        if a not in s.P['anims']: continue
        e=s.etats(a); im,p=s.dessiner(e[int(t*(len(e)-1))],2.2)
        can.paste(im,(int(i*C+C/2-p[0]),int(j*L+L*.8-p[1])),im); d.text((i*C+3,j*L+3),'%d %s'%(g,a),fill=(0,0,0))
can.save(out)
