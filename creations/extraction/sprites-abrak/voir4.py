import sys; sys.path.insert(0,'.'); import lire
P=lire.pieces(20100)
for s in ('staticL','walkL'):
    v=P['anims'][s]; print(s,P['anim_meta'][s]['frames'])
    print(' off',v[0][:12],'... len',len(v[0]))
    print(' cmd len',len(v[1]), [tuple(v[1][i:i+2]) for i in range(0,140,2)])
    print(' f len',len(v[2]), len(v[2])/14)
    for i in range(min(6,len(v[2])//14)): print('  ',i,[round(x,3) for x in v[2][i*14:i*14+14]])
    print(' v3',v[3][:20])
