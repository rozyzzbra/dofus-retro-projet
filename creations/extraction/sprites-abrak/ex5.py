import sys, collections; sys.path.insert(0,'.'); import lire
C={5:collections.Counter(),6:collections.Counter()}
for g in (20100,20101,20102,20104,20105,50403):
    P=lire.pieces(g)
    for a,v in P['anims'].items():
        off,cmd,f=v[0],v[1],v[2]
        for k,x in zip(cmd[0::2],cmd[1::2]):
            if k%8 in C: C[k%8][tuple(round(t,2) for t in f[x:x+4])]+=1
for k in C: print(k,len(C[k]),C[k].most_common(12))
