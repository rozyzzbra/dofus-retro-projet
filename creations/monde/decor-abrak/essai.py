import sys; sys.path.insert(0,'.'); from o17 import *
def compte(n): return 1 if 'vb' in n else sum(map(compte,n['enfants']))
for g in range(9500,9514):
    try: n,*r=image(g); print(g,'ok',compte(n),r)
    except Exception as e: print(g,str(e)[:300])
