# Pandocre : Pandawa 200 (build abrakbook pUuSp2JvEn8o). Ecrit pandocre.sql + annuler.sql et controle les totaux.
import sys,subprocess,time,datetime,json
XP=int(sys.argv[1]); G=int(sys.argv[2]); PID=int(sys.argv[3])  # xp niv 200, 1er id objet, id perso
def q(s): return subprocess.run(['bash','C:/DofusLocal/outils/base/q.sh',s],capture_output=True,text=True,encoding='utf-8').stdout
ids=[14878,11539,14879,11545,11543,9139,14877,11542,6716,8072,972,6980,7754,739,694]
T={}
for l in q("SELECT id,statsTemplate FROM item_template WHERE id IN (%s)"%','.join(map(str,ids))).splitlines()[1:]:
    a,b=l.split('\t'); T[int(a)]=b
PA,PM,PP=0x6f,0x80,0xb0
DEG={0x64,0x5b,0x5c}
# template, position, valeurs remplacees/ajoutees
OBJ=[(14878,0,{PP:33,PM:1}),(11539,1,{PP:28,PM:1}),(14879,2,{PA:1}),(11545,3,{PP:33,PM:1}),(11543,4,{PP:23,PM:1}),
 (9139,5,{PA:1}),(14877,6,{PA:1}),(11542,7,{PA:1}),(6716,8,None),(8072,9,{'seul':{PP:30}}),(972,10,{'seul':{0x7c:20,PP:20}}),
 (6980,11,{}),(7754,12,{}),(739,13,{}),(694,14,{'seul':{0x8a:15,PP:20}})]
tot={}; sql=[]; ob=[]
for n,(t,pos,m) in enumerate(OBJ):
    deg=[];st={}
    if m is None: st={PP:95}
    elif 'seul' in m: st=dict(m['seul'])
    else:
        for e in T[t].split(','):
            p=e.split('#'); i=int(p[0],16)
            if i in DEG: deg.append(e); continue
            a=int(p[1] or '0',16); b=int(p[2] or '0',16); st[i]=max(a,b)
        st.update(m)
    for k,v in st.items(): tot[k]=tot.get(k,0)+v
    s=deg+['%x#%x#0#0#0d0+%d'%(k,v,v) for k,v in sorted(st.items())]
    if t==6716:
        d=datetime.datetime.now(); s=['320#a#0#a','326#0#0#0','328#%x#%x#%x'%(d.year,int('%02d%02d'%(d.month-1,d.day)),d.hour*100+d.minute)]+s
        sql.append("INSERT INTO starloco_login.world_pets (id,template,lastEatDate,quantityEat,pdv,corpulence,isEPO) VALUES (%d,6716,'%d',0,10,0,0);"%(G+n,time.time()*1000))
    sql.append("INSERT INTO starloco_login.world_objects (id,template,quantity,position,stats,puit) VALUES (%d,%d,1,%d,'%s',0);"%(G+n,t,pos,','.join(s))); ob.append(str(G+n))
# bonus de panoplie : Ilyzaelle 4 pieces, Abysses 3 pieces
for k,v in {126:50,119:50,115:4,111:1}.items(): tot[k]=tot.get(k,0)+v
for k,v in {119:50,126:50,123:50,176:20,112:10,182:1}.items(): tot[k]=tot.get(k,0)+v
sp='686;1;1,692;1;2,687;1;3,'+','.join('%d;1;'%i for i in [689,690,691,688,693,694,695,696,697,698,699,700,701,702,703,704,705,1912])
P='118,101;119,101;123,101;124,101;125,101;126,101'
sql.append("INSERT INTO starloco_login.world_players (id,name,account,groupe,sexe,class,color1,color2,color3,kamas,spellboost,capital,energy,level,xp,size,gfx,vitalite,`force`,sagesse,intelligence,chance,agilite,map,cell,pdvper,spells,objets,storeObjets,savepos,zaaps,jobs,morphMode,emotes,server,parcho) VALUES (%d,'Pandocre',5,0,0,12,-1,-1,-1,10000,199,2,10000,200,%d,100,120,101,101,101,101,465,101,7411,311,100,'%s','%s','','7411,311','','','0;0','0;1',601,'%s');"%(PID,XP,sp,'|'.join(ob),P))
c=lambda i:tot.get(i,0)
val=dict(PdV=1050+c(125)+101,Vita=c(125)+101,Sagesse=c(124)+101,Force=c(118)+101,Intel=c(126)+101,Chance=c(123)+465,Agi=c(119)+101,PA=7+c(111),PM=3+c(128),PO=c(117),pctDom=c(138),Dom=c(112)+c(121),CC=c(115),Invoc=1+c(182),PP=100+c(176)+(c(123)+465)//10)
site=dict(PdV=3151,Vita=2101,Sagesse=401,Force=301,Intel=251,Chance=825,Agi=261,PA=14,PM=9,PO=4,pctDom=85,Dom=75,CC=45,Invoc=4,PP=589)
for k in site: print(f"{k:8} {val[k]:5} site {site[k]:5} {'ok' if val[k]==site[k] else '<<< ECART'}")
D='C:/DofusLocal/creations/donjons/pandocre/'
open(D+'pandocre.sql','w',newline='\n').write('\n'.join(sql)+'\n')
open(D+'annuler.sql','w',newline='\n').write("DELETE FROM starloco_login.world_players WHERE id=%d AND name='Pandocre';\nDELETE FROM starloco_login.world_pets WHERE id=%d;\nDELETE FROM starloco_login.world_objects WHERE id IN (%s);\n"%(PID,G+8,','.join(ob)))
