import sys, json; sys.path.insert(0,'.'); import lire
M=json.load(open('C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_M.json',encoding='utf-8'))['_Data']['M']
for i in (10214,10215,10216,10217,10218,10221): print(i,{k:v for k,v in M[str(i)].items() if not k.startswith('g') or k=='g'})
P=lire.pieces(20105); v=P['anims']['dieR']; off,cmd=v[0],v[1]; st={}
prev=None
for i in range(len(off)-1):
    for j in range(off[i],off[i+1]): st.setdefault(cmd[2*j]//8,{})[cmd[2*j]%8]=cmd[2*j+1]
    vis=[P['nodes'][n][0] for n,s in sorted(st.items()) if s.get(0) and P['nodes'][n][0].startswith(('m','s'))]
    if vis!=prev: print(i,vis); prev=vis
