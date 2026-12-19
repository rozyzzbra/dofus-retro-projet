import sys, glob, zlib, struct; sys.path.insert(0,'.'); import lire
from rendu import Sprite
from PIL import Image
S=sys.argv[1]; D='C:/RetroClient/dist/windows/resources/app/retroclient/clips/sprites/%d.swf'
def tags(b,p):
    while p<len(b):
        h,=struct.unpack_from('<H',b,p); p+=2; c,n=h>>6,h&63
        if n==63: n,=struct.unpack_from('<I',b,p); p+=4
        yield c,b[p:p+n]; p+=n
        if c==0: break
for g in (101,1001,1003):
    b=open(D%g,'rb').read(); b=b[:8]+zlib.decompress(b[8:]) if b[:3]==b'CWS' else b
    nb=b[8]>>3; p=8+(5+4*nb+7)//8+4
    exp={}
    for c,d in tags(b,p):
        if c==56:
            i=2
            for _ in range(struct.unpack_from('<H',d)[0]):
                cid,=struct.unpack_from('<H',d,i); j=d.index(0,i+2); exp[d[i+2:j].decode()]=cid; i=j+1
    f=glob.glob(S+'/off/%d/DefineSprite_%d*/1.png'%(g,exp.get('staticR',-1)))
    if f:
        im=Image.open(f[0]).convert('RGBA'); bb=im.getbbox(); print(g,'officiel staticR',bb[2]-bb[0],bb[3]-bb[1])
    try:
        s=Sprite(g); a,_=s.dessiner(s.etats('staticR')[0],1); print(g,'abrak',a.size)
    except Exception as e: print(g,'abrak absent',e)

can=Image.new('RGB',(600,160),(120,140,100)); x=10
for g in (101,1001,1003):
    b=open(D%g,'rb').read()
    s=Sprite(g); a,_=s.dessiner(s.etats('staticR')[0],2); can.paste(a,(x,20),a); x+=a.width+6
    for f in glob.glob(S+'/off/%d/DefineSprite_*/1.png'%g):
        im=Image.open(f).convert('RGBA'); bb=im.getbbox()
        if bb and (bb[2]-bb[0],bb[3]-bb[1]) in ((18,50),(39,46),(39,36)):
            im=im.crop(bb); im=im.resize((im.width*2,im.height*2)); can.paste(im,(x,20),im); x+=im.width+30; break
can.save(S+'/sens.png')
