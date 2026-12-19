import sys; sys.path.insert(0,'.'); import lire
for g,a in ((20100,'walkR'),(20105,'staticR')):
    P=lire.pieces(g); v=P['anims'][a]; off,cmd,f=v[0],v[1],v[2]
    print(g,a,'v3',v[3][:10] if v[3] else v[3], 'len f',len(f))
    st={}
    for k,x in zip(cmd[2*off[0]:2*off[1]:2], cmd[2*off[0]+1:2*off[1]:2]): st.setdefault(k//8,{})[k%8]=x
    for n,s in sorted(st.items()):
        if s.get(0):
            print(n,P['nodes'][n],s, [round(t,2) for t in f[s[1]:s[1]+6]] if 1 in s else '', f[s[2]:s[2]+4] if 2 in s else '', [round(t,2) for t in f[s[3]:s[3]+4]] if 3 in s else '')
for g in (20101,20104,20105):
    P=lire.pieces(g); print(g,[n for n in P['nodes'] if n[2] or n[1]>=0], P['slot_keys'])
