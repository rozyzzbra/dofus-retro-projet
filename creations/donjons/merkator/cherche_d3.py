import sys,json,collections,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'C:/DofusLocal/outils/cartes'); sys.path.insert(0,'C:/DofusLocal/creations/donjons/donjons-abrak'); import mapio, d3_carte as D; from cartes import ij
A='C:/DofusLocal/travail/abrak-recuperation/cartes/data_misc.pck__%d_AME.json'
ab=[]
for i in range(5):
    d=json.load(open(A%(29700+i)))['mapData']; c=[mapio.info(d[k:k+10]) for k in range(0,7960,10)]; ab.append({ij(k,19) for k,q in enumerate(c) if q['mov']>1})
idx=json.load(open(D.D3_INDEX)); lo,hi=int(sys.argv[1]),int(sys.argv[2])
par=collections.defaultdict(dict)
for k,(b,p) in idx.items():
    if lo<=int(k)<=hi: par[b][p]=int(k)
print(sum(len(v) for v in par.values()),'cartes',len(par),'paquets',flush=True)
sys.path.append('C:/DofusLocal/outils/d3/pylib'); import UnityPy; UnityPy.config.FALLBACK_UNITY_VERSION='2022.3.10f1'
best=[[] for _ in ab]
for b,pp in par.items():
    env=UnityPy.load(D.D3_JEU+b)
    for o in env.objects:
        if o.path_id not in pp: continue
        try: t=o.read_typetree()
        except Exception: continue
        w=set()
        for c in t['cellsData']:
            r,k=divmod(c['cellNumber'],14)
            if c.get('mov',0)>0: w.add((2*k+r%2,r))
        for n,a in enumerate(ab):
            for dx in range(0,12):
                for dy in range(-2,6):
                    if (dx+dy)%2: continue
                    s=len(a^{(p+dx,q+dy) for p,q in w}); best[n].append((s,pp[o.path_id],dx,dy,len(w)))
            best[n]=sorted(best[n])[:4]
for n,b in enumerate(best): print(29700+n,len(ab[n]),b)
