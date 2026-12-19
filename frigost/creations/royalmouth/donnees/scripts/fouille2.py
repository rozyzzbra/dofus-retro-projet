# Complements : 5e salle, coordonnees, panoplie, objets, recettes, defis, quetes, breche. Lecture seule.
import sys, json, warnings, glob
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib")
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad")
warnings.filterwarnings("ignore")
from extraire_royalmouth import fr, lire_bundle
S = 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/fouille/'
R = {}
L = []
def ref(nom):
    try:
        return json.load(open(S + 'ref_%s.json' % nom, encoding='utf-8'))
    except Exception:
        return []

# 5e salle : nameId 116830 dans mapsinformation
noms_salles = {3854, 3855, 116819, 116820, 116821, 116830, 3926, 1157040, 1157041, 1157042, 1157043, 845450}
salles = []
for r in lire_bundle('data_assets_mapsinformationdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('nameId') in noms_salles:
        salles.append({'map': d['id'], 'nom': fr(d['nameId']), 'sousZone': d.get('subAreaId'), 'x': d.get('posX'), 'y': d.get('posY'),
                       'brut': d})
R['salles'] = salles
L.append('## Salles (mapsinformation)')
for s in sorted(salles, key=lambda s: s['nom']):
    L.append('- %s : carte %s, sous-zone %s, pos %s,%s' % (s['nom'], s['map'], s['sousZone'], s['x'], s['y']))

# coordonnees
L.append('\n## Coordonnees (mapscoordinates)')
for x in ref('mapscoordinates'):
    d = x['data']
    L.append('- ' + json.dumps({k: v for k, v in d.items() if k != 'm_flags'}, ensure_ascii=False)[:200])

# panoplie + objets lies
pano = [x['data'] for x in ref('itemsets')]
R['panoplie'] = pano
eff_ids = set()
items = {x['data'].get('id'): x['data'] for x in ref('items') if isinstance(x['data'], dict) and isinstance(x['data'].get('id'), int)}
R['objets'] = items
for it in items.values():
    for e in it.get('possibleEffects') or []:
        eff_ids.add(e.get('effectId') or e.get('actionId'))
for p in pano:
    for b in p.get('bonuses') or []:
        for e in (b if isinstance(b, list) else b.get('effects', []) if isinstance(b, dict) else []):
            if isinstance(e, dict): eff_ids.add(e.get('effectId') or e.get('actionId'))
eff = {}
for r in lire_bundle('data_assets_effectsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in eff_ids:
        eff[d['id']] = fr(d.get('descriptionId')) if d.get('descriptionId') else ''
def txt_eff(e):
    a = e.get('effectId') or e.get('actionId')
    return '%s [%s] %s-%s' % ((eff.get(a) or '').replace('\n', ' ')[:40], a, e.get('diceNum'), e.get('diceSide'))
L.append('\n## Panoplie')
for p in pano:
    L.append('- %d %s : objets %s' % (p['id'], fr(p['nameId']), p.get('items')))
    L.append('  bonus : ' + json.dumps(p.get('bonuses') or p.get('effects'), ensure_ascii=False, default=str)[:900])
L.append('\n## Objets lies (nom, type, niveau, effets)')
for iid in sorted(items):
    it = items[iid]
    nom = fr(it['nameId']) if it.get('nameId') else ''
    if not any(w in nom for w in ('mouth', 'Mouth', 'Moutheu', 'Mourtheau', 'Mouthante', 'Bouflouth', 'Royalmou')):
        continue
    L.append('- %d %s (type %s, niv %s, panoplie %s)' % (iid, nom, it.get('typeId'), it.get('level'), it.get('itemSetId')))
    for e in it.get('possibleEffects') or []:
        L.append('    - ' + txt_eff(e))
    if it.get('criteria'): L.append('    - conditions : ' + str(it.get('criteria')))

# recettes
L.append('\n## Recettes')
for x in ref('recipes'):
    d = x['data']
    rid = d.get('resultId')
    if rid in items or rid == 11174:
        ing = list(zip(d.get('ingredientIds', []), d.get('quantities', [])))
        L.append('- %s %s : %s' % (rid, fr(d['resultNameId']) if d.get('resultNameId') else '',
                                    ', '.join('%dx %s' % (q, fr(items[i]['nameId']) if i in items and items[i].get('nameId') else i) for i, q in ing)))

# defis
L.append('\n## Defis du boss')
for x in ref('challenges'):
    d = x['data']
    L.append('- %d %s : %s' % (d['id'], fr(d['nameId']), (fr(d.get('descriptionId')) or '').replace('\n', ' ')[:200]))

# succes
L.append('\n## Succes du donjon')
for x in ref('achievements'):
    d = x['data']
    if d.get('id') in (72, 523, 718, 719, 6197):
        L.append('- %d %s : %s' % (d['id'], fr(d['nameId']), (fr(d.get('descriptionId')) or '').replace('\n', ' ')[:200]))
for r in lire_bundle('data_assets_achievementsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in (72, 523, 718, 719, 6197):
        L.append('- %d %s : %s' % (d['id'], fr(d['nameId']), (fr(d.get('descriptionId')) or '').replace('\n', ' ')[:200]))

# quetes, etapes
L.append('\n## Quetes / etapes')
for nom in ('quests', 'queststeps'):
    for x in ref(nom):
        d = x['data']
        n = fr(d['nameId']) if d.get('nameId') else ''
        L.append('- %s %s %s : %s' % (nom, d.get('id'), n, [p for p, v in x['trouves'][:3]]))

# breche, sous-zones, races, PNJ
for nom in ('breachbosses', 'subareas', 'monsterraces', 'monstersuperraces', 'worldeventsdungeons', 'npcs', 'skills', 'spellstates', 'activitysuggestions', 'hints', 'calendarevents', 'guildmissionobjectives', 'randomdropgroups', 'mapreferences'):
    X = ref(nom)
    if not X: continue
    L.append('\n## %s' % nom)
    for x in X[:12]:
        d = x['data']
        n = fr(d['nameId']) if isinstance(d, dict) and d.get('nameId') else ''
        L.append('- %s %s : %s' % (d.get('id') if isinstance(d, dict) else '', n, [(p[-40:], v) for p, v in x['trouves'][:3]]))

open(S + 'fouille2_rapport.md', 'w', encoding='utf-8').write('\n'.join(L))
json.dump(R, open(S + 'fouille2.json', 'w', encoding='utf-8'), ensure_ascii=False, default=str)
print('ok', len(salles), 'salles', len(items), 'objets', flush=True)
