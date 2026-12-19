import re,sys,glob,json
from collections import Counter
def lire(d): return "\n".join(open(f,encoding='utf8').read() for f in sorted(glob.glob(d+'/**/*.as',recursive=True)))
t=lire(sys.argv[1]); s=lire(sys.argv[2])
cards=[tuple(map(int,x)) for x in re.findall(r'TTG\.c\[(\d+)\] = \{i:\d+,o:(\d+),e:(\d+),v:(\d+)',t)]
ent=dict(re.findall(r'TTG\.e\[(\d+)\] = (\{.*?\});',t)); fam=dict(re.findall(r'TTG\.f\[(\d+)\] = (\{.*?\});',t))
print(len(cards),len(ent),len(fam)); print(list(ent.items())[:4]); print(fam)
R=Counter(re.search(r'a:(\d+)',v)[1] for v in ent.values()); print('raretes',R,Counter(c[3] for c in cards))
noms={int(i):(json.loads('"'+n.replace("\\'","'")+'"'),int(ty)) for i,n,ty in re.findall(r'I\.u\[(\d+)\] = \{n:"((?:[^"\\]|\\.)*)",nn:"(?:[^"\\]|\\.)*",t:(\d+)',s)}
x={}
for i,o,e,v in cards:
    E=ent[str(e)]; a=re.search(r'a:(\d+)',E)[1]; f=re.search(r'f:(\d+)',E)[1]
    x.setdefault((a,noms.get(o,('?',0))[1]),0); x[(a,noms.get(o,('?',0))[1])]+=1
print(x); print([c for c in cards if c[1] not in noms][:5])
import os
out='C:/DofusLocal/creations/objets/cartes-paquets/'
par={}
for i,o,e,v in cards:
    E=ent[str(e)]; a=int(re.search(r'a:(\d+)',E)[1]); f=int(re.search(r'f:(\d+)',E)[1]); par.setdefault(f,{}).setdefault(a,[]).append(o)
txt="|".join("%d:%s"%(f,"/".join(",".join(map(str,par[f].get(a,[]))) for a in (1,2,3,4))) for f in sorted(par))
open(out+'cartes.txt','w').write(txt); print(len(txt), [f for f in par if str(f) not in fam], [f for f in fam if int(f) not in par])
q=lambda n:n.replace("\\","").replace("'","''")
L=[]
for i,o,e,v in cards:
    n,ty=noms[o]; n=n.replace('“','').replace('”','')
    L.append("(%d,%d,'%s',1,'836#0#0#%x',1,-1,2,'PO=12805','')"%(o,ty,q(n[:50]),i))
P=[]
for f,b in fam.items():
    o=int(re.search(r'o:(\d+)',b)[1])
    if o in noms: P.append("(%d,123,'%s',1,'835#0#0#%x',1,-1,100,'','')"%(o,q(noms[o][0][:50]),int(f)))
open(out+'cartes.sql','w',encoding='utf8').write("SET NAMES utf8;\nINSERT IGNORE INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos) VALUES\n"+",\n".join(L+P)+";\n")
print(len(L),len(P),L[0],P[1])
