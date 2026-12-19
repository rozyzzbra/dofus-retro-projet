import sys; sys.path.insert(0,'.'); from o17 import *
R=enregistrements(); print('images',struct.unpack_from('<I',m)[0],'trouvees',len(R))
for g in range(9500,9514):
    f=I['symbols'][str(g)][0]; fr=I['frames'][f]; b,a,z=R[fr[0]]
    p=a; L=[]; gaps=[]; prev=a
    while p<z:
        c=chemin(V[b],p,z)
        if c: gaps.append(V[b][prev:p]); L.append(c); p=prev=c[2]
        else: p+=1
    X=[x for c in L for x in c[1][0::2]]; Y=[y for c in L for y in c[1][1::2]]
    print(g,'rec',fr[0],'blob',b,z-a,'octets',len(L),'chemins','reste',z-prev,'boite',[round(q,1) for q in (min(X),min(Y),max(X),max(Y))] if X else None,'attendu',(fr[3],fr[4],fr[5],fr[6]))
    if g==9501:
        for x in gaps[:5]: print('   ',x.hex(' '))
