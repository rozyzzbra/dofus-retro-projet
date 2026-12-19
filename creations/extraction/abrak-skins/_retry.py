import json, sys, os
sys.path.insert(0, 'C:/DofusLocal/creations/extraction/sprites-abrak')
import rendu
OUT = 'C:/DofusLocal/creations/extraction/abrak-skins/persos-familiers-montures'
POSES = ('staticR','staticL','walkR','walkL','runR','runL','anim0R','anim0L','anim1R','anim2R')
echecs = [g for g,_ in json.load(open('_rapport_sprites.json'))['erreurs']]
ok=[]; ko=[]
for g in echecs:
    fait=False
    for res in (1.0, 0.5, 0.35):
        try:
            s=rendu.Sprite(g); A=s.P['anims']; image=None
            for k in list(POSES)+list(A):
                if k in A:
                    et=s.etats(k)
                    if et and et[0]: image=et[0]; break
            if image is None: break
            im,_=s.dessiner(image, res)
            im.save('%s/%d.png'%(OUT,g)); ok.append((g,res)); fait=True; break
        except Exception as e:
            last=repr(e)[:80]
    if not fait: ko.append((g, last if 'last' in dir() else '?'))
print('recuperes', len(ok), ok)
print('toujours KO', len(ko), ko)
json.dump({'recuperes':ok,'ko':ko}, open('_rapport_retry.json','w'))
