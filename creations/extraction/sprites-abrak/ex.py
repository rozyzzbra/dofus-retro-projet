import sys, json, collections; sys.path.insert(0,'.'); import lire
M=json.load(open('C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_M.json',encoding='utf-8'))['_Data']['M']
for i in range(10214,10222):
    m=M.get(str(i)); print(i, m and (m.get('n'), m.get('g')))
for g in (20100,20101,20102,20104,20105,50403):
    try: P=lire.pieces(g)
    except Exception as e: print(g,'ERR',e); continue
    c=collections.Counter(); par=set()
    for a,v in P['anims'].items():
        c.update(x%8 for x in v[1][0::2])
    print(g,P['zoom'],P['fps'],len(P['nodes']),'atlas',P['atlas'],'slots',P['slot_keys'][:4],'champs',dict(c),'parents',set(n[1] for n in P['nodes']),'types',set(n[2] for n in P['nodes']), 'anims',len(P['anims']), [k for k in P['anims'] if k.startswith('anim')])
