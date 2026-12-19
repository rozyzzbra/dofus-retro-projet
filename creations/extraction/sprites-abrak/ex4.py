import sys; sys.path.insert(0,'.'); import lire
for g,a in ((20100,'walkR'),(20105,'anim0R'),(50403,'walkR')):
    P=lire.pieces(g); v=P['anims'][a]; off,cmd,f=v[0],v[1],v[2]
    ex={4:[],5:[],6:[],7:[]}
    for i in range(len(off)-1):
        for j in range(off[i],off[i+1]):
            k,x=cmd[2*j],cmd[2*j+1]
            if k%8>=4 and len(ex[k%8])<12: ex[k%8].append((i,k//8,x))
    print(g,a,ex, [ round(t,3) for t in f[-8:]])
