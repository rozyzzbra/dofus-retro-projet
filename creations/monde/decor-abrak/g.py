import sys,collections; sys.path.insert(0,'.'); from o17 import *
R=enregistrements()
def gaps(g):
    b,a,z=R[I['frames'][I['symbols'][str(g)][0]][0]]; v=V[b]; p=prev=a; out=[]
    while p<z:
        c=chemin(v,p,z)
        if c: out.append((v[prev:p],c)); p=prev=c[2]
        else: p+=1
    return out,v[prev:z]
if __name__=='__main__':
    C=collections.Counter(); ex={}
    for g in range(9500,9514):
        out,fin=gaps(g)
        for x,c in out:
            C[len(x)]+=1; ex.setdefault(len(x),(g,x))
    print(C.most_common())
    for n,(g,x) in sorted(ex.items()): print(n,g,x.hex(' ')[:420])
    print('fin 9501', gaps(9501)[1][:200].hex(' '), len(gaps(9501)[1]))
