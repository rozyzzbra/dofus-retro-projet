import sys; sys.path.insert(0,'.'); import lire
for g,a in ((20100,'walkR'),(20105,'anim0R'),(50403,'staticR')):
    P=lire.pieces(g); v=P['anims'][a]; off,cmd,f=v[0],v[1],v[2]
    print(g,a,'frames',len(off)-1)
    for i in range(min(4,len(off)-1)):
        e=[(cmd[2*j]//8,cmd[2*j]%8,cmd[2*j+1]) for j in range(off[i],off[i+1])]
        print(i,[x for x in e if x[1]>=4][:25])
