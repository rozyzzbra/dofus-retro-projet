import sys; sys.path.insert(0,'.'); import lire
P=lire.pieces(int(sys.argv[1]))
def res(v,prof=0,nom=''):
    s=' '*prof*2+str(nom)+' '
    if isinstance(v,dict):
        print(s+'{%d}'%len(v)); 
        for i,(k,x) in enumerate(v.items()):
            if i<4 and prof<6: res(x,prof+1,repr(k))
    elif isinstance(v,(list,bytes)):
        print(s+'[%s %d] %s'%(type(v).__name__,len(v),v[:12] if not (v and isinstance(v[0],(dict,list))) else ''))
        if v and isinstance(v[0],(dict,list)) and prof<6: res(v[0],prof+1,'[0]')
    else: print(s+repr(v))
res(P)
print('cles', list(P))
