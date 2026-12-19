import sys; sys.path.insert(0,'.'); import lire
P=lire.pieces(20100)
print(P['nodes'])
for k in ('atlas','slot_keys','anim_meta','anims'):
    v=P[k]; print('==',k,type(v).__name__,len(v))
    if isinstance(v,dict):
        for kk in list(v)[:6]:
            x=v[kk]; print(' ',repr(kk), str(x)[:500])
    else: print(str(v[:30])[:900])
