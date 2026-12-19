import sys, glob, os, re
sys.path.insert(0,'C:/DofusLocal/creations/donjons/frigost')
from PIL import Image, ImageOps
from mapio import lire_lua, dechiffrer; from cellio import dec, xy
M='C:/Users/utilisateur/AppData/Local/Temp/claude/s/392680579406/scratchpad'
def charger(dsvg, dpng):
    T={}
    for f in glob.glob(dsvg+'/*/1.svg'):
        nom=re.search(r'_(\d+)$',os.path.dirname(f)).group(1); s=open(f).read(2000)
        w,h=[float(v) for v in re.search(r'height="([\d.]+)px" width="([\d.]+)px"',s).groups()][::-1]
        tx,ty=[float(v) for v in re.search(r'matrix\([^,]+, [^,]+, [^,]+, [^,]+, ([-\d.]+), ([-\d.]+)\)',s).groups()]
        p=glob.glob(dpng+'/*_'+nom+'/1.png')[0]; im=Image.open(p).convert('RGBA')
        ox=tx+(im.width-w)/2; oy=ty+(im.height-h)/2
        T[int(nom)]=(im,ox,oy)
    return T
T=charger(M+'/svg',M+'/png2'); BG=charger(M+'/svgbg',M+'/pngbg')[341]
import glob as G
LUA=sys.argv[1]; OUT=sys.argv[2]
s,date,key,data=lire_lua(LUA)
d=dechiffrer(data,key); C=[dec(d[i:i+10]) for i in range(0,len(d),10)]
MX,MY=0,80
can=Image.new('RGBA',(742,432+MY),(0,0,0,255))
def poser(t,x,y,flip=False):
    im,ox,oy=t
    if flip: im=ImageOps.mirror(im); ox=im.width-ox
    can.alpha_composite(im,(int(round(x-ox+MX)),int(round(y-oy+MY)))) if x-ox+MX>=0 and y-oy+MY>=0 else can.paste(im,(int(round(x-ox+MX)),int(round(y-oy+MY))),im)
poser(BG,0,0)
for k in ('o1','o2'):
    for n,c in enumerate(C):
        if c[k] in T:
            gx,gy=xy(n); poser(T[c[k]],gx*26.5+26.5,gy*13.5+13.5,bool(c[k+'flip']))
can=can.crop((0,MY-20,742,432+MY)).convert('RGB')
can.save(OUT); print(can.size)
