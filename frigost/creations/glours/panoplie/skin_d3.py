# rend chaque partie (cle) d'un skin Dofus 3 : maillage texture -> PNG + origine
import sys, json, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'C:/DofusLocal/outils/d3/pylib')
import UnityPy; UnityPy.config.FALLBACK_UNITY_VERSION='2022.3.10f1'
from PIL import Image, ImageDraw
B='C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Characters/Skins/skins_assets_skin_%s.bundle'
def charger(sid):
    e=UnityPy.load(B%sid); tex=None; t=None
    for o in e.objects:
        if o.type.name=='Texture2D': tex=o.read().image.convert('RGBA')
        if o.type.name=='MonoBehaviour': t=o.read_typetree()
    return t, tex
def rendre(t, tex, key, Z=4):
    i=t['m_keys'].index(key); v=t['m_values'][i]; V=t['vertices']; T=t['triangles']
    tris=[]
    for ch in v['skinChunks']:
        s=ch['startIndexIndex']; n=ch['indexCount']; b=ch['startVertexIndex']
        tris+= [[b+j for j in T[k:k+3]] if max(T[s:s+n] or [0]) < ch['vertexCount'] else T[k:k+3] for k in range(s, s+n, 3)]
    pts=[V[j] for tr in tris for j in tr]
    xs=[p['pos']['x'] for p in pts]; ys=[-p['pos']['y'] for p in pts]
    x0,y0=min(xs),min(ys); W=int((max(xs)-x0)*Z)+2; H=int((max(ys)-y0)*Z)+2
    out=Image.new('RGBA',(W,H)); tw,th=tex.size
    for tr in tris:
        P=[((V[j]['pos']['x']-x0)*Z, (-V[j]['pos']['y']-y0)*Z) for j in tr]
        U=[(V[j]['uv']['x']*tw, (1-V[j]['uv']['y'])*th) for j in tr]
        # affine dest->src
        import numpy as np
        A=np.array([[P[k][0],P[k][1],1] for k in range(3)]); 
        try: cx=np.linalg.solve(A,[u[0] for u in U]); cy=np.linalg.solve(A,[u[1] for u in U])
        except Exception: continue
        warped=tex.transform((W,H), Image.AFFINE, (*cx,*cy), resample=Image.BILINEAR)
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(P,fill=255)
        out.paste(warped,(0,0),Image.composite(warped.getchannel('A'),Image.new('L',(W,H),0),m).point(lambda a:a))
    return out, (x0,y0)
if __name__=='__main__':
    sid=sys.argv[1]; t,tex=charger(sid)
    print(json.dumps(t['m_values'][0]['skinChunks'][0])[:300]); print(len(t['vertices']), len(t['triangles']))
    for k in t['m_keys']:
        im,o=rendre(t,tex,k); im.save('r_%s_%s.png'%(sid,k)); print(k, im.size, [round(x,1) for x in o])
