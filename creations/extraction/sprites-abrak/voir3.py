import sys; sys.path.insert(0,'.'); import lire
P=lire.pieces(20100)
a=P['anims']; print(list(a))
s=next(k for k in a if k.startswith('static') or k.startswith('Static') or k.lower().startswith('static'))
v=a[s]; print(s, P['anim_meta'][s])
for i,x in enumerate(v): print(i,type(x).__name__,len(x), str(x[:60])[:700])
