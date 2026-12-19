import sys,json
sys.path.insert(0,'C:/DofusLocal/outils/cartes'); sys.path.insert(0,'C:/DofusLocal/creations/donjons/donjons-abrak'); import mapio, d3_carte as D; from cartes import ij
A='C:/DofusLocal/travail/abrak-recuperation/cartes/data_misc.pck__%d_AME.json'
ids=[119276033,119277057,119278081,119276035,119277059]
d3=[]
for x in ids:
    t=D.charger_d3(x); w=set();lo=set()
    for c in t['cellsData']:
        r,k=divmod(c['cellNumber'],14); p=(2*k+r%2,r)
        if c.get('mov',0)>0: w.add(p)
        if c.get('los'): lo.add(p)
    d3.append((x,w,lo,t))
if __name__=='__main__':
  for i in range(5):
    d=json.load(open(A%(29700+i)))['mapData']; c=[mapio.info(d[k:k+10]) for k in range(0,7960,10)]; a={ij(k,19) for k,q in enumerate(c) if q['mov']>1}
    res=[]
    for x,w,lo,t in d3:
        for dx in range(-8,14):
            for dy in range(-8,14):
                if (dx+dy)%2: continue
                b={(p+dx,q+dy) for p,q in w}; res.append((len(a^b),len(a&b),len(a),len(b),x,dx,dy))
    print(29700+i,sorted(res)[:3])
