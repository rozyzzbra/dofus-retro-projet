# Extrait un modele anime de Dofus 3 (lecture seule) : python extraire_os.py 1219 [1220 ...]
# -> d3_<os>\ : atlas.png, mb_graphics.json, mb_<os>.json, <os>_<Anim>.bin
import os, sys, json
sys.path.insert(0, 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
BONES = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Characters/Bones'
ICI = os.path.dirname(os.path.abspath(__file__))
for os_id in sys.argv[1:]:
    out = os.path.join(ICI, 'd3_' + os_id); os.makedirs(out, exist_ok=True)
    e = UnityPy.load(os.path.join(BONES, 'bones_assets_bone_%s.bundle' % os_id))
    for o in e.objects:
        n = o.type.name
        if n == 'Texture2D': o.read().image.save(os.path.join(out, 'atlas.png'))
        elif n == 'TextAsset':
            d = o.read(); b = d.m_Script.encode('utf-8', 'surrogateescape') if isinstance(d.m_Script, str) else bytes(d.m_Script)
            open(os.path.join(out, d.m_Name + '.bin'), 'wb').write(b)
        elif n == 'MonoBehaviour':
            t = o.read_typetree(); json.dump(t, open(os.path.join(out, 'mb_%s.json' % (t.get('m_Name') or 'graphics')), 'w'), default=str)
    print(os_id, sorted(f for f in os.listdir(out) if 'Statique' in f or 'Marche' in f))
