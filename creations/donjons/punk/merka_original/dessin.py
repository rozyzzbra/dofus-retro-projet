# Merkator original : scaphandrier de casse, casque cuivre cabosse, bras-grue rouille.
from PIL import Image, ImageDraw
import math, sys
S = 3; W, H = 340, 650
img = Image.new('RGBA', (W*S, H*S), (0,0,0,0)); d = ImageDraw.Draw(img)
OL = (34, 22, 16, 255); LW = 5*S
def P(pts): return [(x*S, y*S) for x, y in pts]
def poly(pts, c, w=LW): d.polygon(P(pts), fill=c, outline=OL, width=w)
def ell(b, c, w=LW): d.ellipse([b[0]*S,b[1]*S,b[2]*S,b[3]*S], fill=c, outline=OL, width=w)
def line(pts, c, w): d.line(P(pts), fill=c, width=w*S, joint='curve')
def tube(pts, c, w):
    line(pts, OL, w+4)
    for x,y in (pts[0], pts[-1]):
        r=(w+4)/2; d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S], fill=OL)
    line(pts, c, w)
def rivet(x, y, r=4): ell((x-r,y-r,x+r,y+r), (190,200,190,255), 2*S)
CU=(196,112,58,255); CUc=(232,156,90,255); CUf=(130,66,34,255)
VG=(92,128,112,255); VGc=(126,164,140,255); VGf=(58,84,74,255)
RO=(150,74,40,255); ROc=(186,104,58,255); PB=(70,74,82,255); PBc=(104,110,120,255)
GL=(170,240,190,255); GLc=(236,255,220,255)
# tuyau d'air (derriere)
pts=[(100+ 60*math.cos(a), 250+ 70*math.sin(a)) for a in [i*0.12+1.6 for i in range(0,22)]]
tube([(95,170),(55,200),(38,260)]+[(40,330),(70,370)], (52,52,58,255), 14)
for y in range(200,360,22): line([(30,y),(52,y+4)],(90,90,98,255),2)
# jambe arriere + botte
poly([(95,470),(150,470),(148,595),(100,595)], VGf)
poly([(80,585),(152,585),(156,640),(72,640),(74,610)], PB)
poly([(78,628),(156,628),(156,642),(72,642)], (44,46,52,255))
# bras arriere (gauche) + cle a molette
poly([(70,300),(105,310),(95,420),(62,425),(55,360)], VGf)
ell((48,405,98,450), (88,62,44,255))
poly([(62,430),(80,430),(86,520),(68,522)], PBc)                       # manche de la cle
poly([(54,505),(100,500),(108,545),(90,560),(82,540),(70,545),(62,560),(46,545)], PBc)
# jambe avant + botte
poly([(165,470),(220,470),(222,590),(170,595)], VG)
poly([(160,585),(235,580),(250,640),(150,642),(152,610)], PB)
poly([(150,628),(250,626),(252,642),(150,644)], (44,46,52,255))
for x in (172,196,220): rivet(x,600,4)
# corps (combinaison)
ell((62,262,248,505), VG)
ell((80,280,170,470), VGc, 0)                                              # reflet
# lest a la ceinture
poly([(66,440),(244,440),(240,476),(70,476)], (78,54,38,255))
for x in (78,128,178,222): poly([(x,446),(x+30,446),(x+30,490),(x,490)], PB, 3*S); line([(x+5,452),(x+5,484)],PBc,3)
# plastron cuivre
poly([(92,292),(218,292),(206,388),(160,408),(104,388)], CU)
poly([(100,298),(150,298),(140,380),(108,378)], CUc, 0)
for x,y in [(104,302),(206,302),(112,378),(198,378),(156,400)]: rivet(x,y)
ell((138,325,178,365), (60,40,30,255)); ell((146,333,170,357), (240,170,60,255), 2*S)   # manometre
line([(158,345),(166,336)], OL, 3)
# ---- tete : casque ----
ell((70,252,240,306), CUf)                                                 # col
for x in (84,118,158,198,228): rivet(x, 280 if x in(84,228) else 290, 5)
ell((78,96,236,280), CU)
ell((96,110,170,200), CUc, 0)                                             # reflet
d.arc([110*S,120*S,150*S,150*S], 200, 320, fill=OL, width=3*S)            # bosses
d.arc([200*S,230*S,230*S,256*S], 190, 300, fill=OL, width=3*S)
poly([(140,78),(170,78),(172,100),(138,100)], PB)                          # valve
ell((128,64,182,84), (150,50,40,255))
ell((84,160,124,206), CUf); ell((92,168,116,198), (70,110,100,255), 3*S)  # hublot lateral
ell((148,150,232,234), CUf)                                                # hublot avant
ell((158,160,222,224), GL, 3*S)
ell((166,166,194,192), GLc, 0)
for x in (174,190,206): line([(x,162),(x,222)], (60,52,40,255), 3)
for a in range(0,360,45):
    rivet(190+40*math.cos(math.radians(a)), 192+40*math.sin(math.radians(a)), 3)
# ---- bras-grue (avant, droite) ----
tube([(232,318),(282,392)], RO, 30)
tube([(282,392),(296,470)], RO, 24)
line([(240,312),(282,382)], ROc, 6)
for t in (0.3,0.7): rivet(232+50*t,318+74*t,4)
ell((206,292,258,344), ROc); ell((222,308,242,328), PB, 3*S)               # epaule
ell((266,376,300,410), ROc); ell((276,386,290,400), PB, 2*S)               # coude
poly([(284,462),(310,462),(306,486),(288,486)], PB)                        # poulie
line([(297,486),(297,520)], (60,56,50,255), 4)                              # cable
d.arc([276*S,510*S,318*S,556*S], 300, 200, fill=OL, width=11*S)            # crochet
d.arc([276*S,510*S,318*S,556*S], 300, 200, fill=PBc, width=6*S)
out = img.resize((W, H), Image.LANCZOS)
out.save(sys.argv[1])
prev = Image.new('RGBA',(W*2,H*2),(60,140,90,255)); prev.alpha_composite(out.resize((W*2,H*2),Image.NEAREST))
prev.convert('RGB').save(sys.argv[2])
