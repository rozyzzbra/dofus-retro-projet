# Sorts complets (tous niveaux), textes FR des effets, scripts de sorts, etats. Lecture seule.
import sys, json, warnings
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib")
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad")
warnings.filterwarnings("ignore")
from extraire_royalmouth import fr, lire_bundle
S = 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/fouille/'
import os; os.makedirs(S, exist_ok=True)

SORTS = [931, 2217, 2218, 2219, 2220, 2221, 2222, 2223, 2224, 2225, 2226, 2229, 2230, 2231, 2355, 2356, 32603]
MONSTRE_SORTS = {2850: [2217, 2218, 2219], 2851: [2220, 2221, 2222], 2852: [2223, 2224, 2225],
                 2853: [931, 2226], 2854: [2230, 2231, 2355, 2356]}

sorts = {}
for r in lire_bundle('data_assets_spellsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in SORTS:
        sorts[d['id']] = d
niv_ids = set()
for d in sorts.values():
    niv_ids.update(d['spellLevels'])
niveaux = {}
for r in lire_bundle('data_assets_spelllevelsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in niv_ids:
        niveaux[d['id']] = d

actions, etats, scripts = set(), set(), set()
for d in sorts.values():
    for u in (d.get('boundScriptUsageData') or []) + (d.get('criticalHitBoundScriptUsageData') or []):
        scripts.add(u.get('scriptId'))
for n in niveaux.values():
    for e in n['effects'] + (n.get('criticalEffect') or []):
        actions.add(e['actionId'])
        if e['actionId'] in (950, 951, 952):
            etats.add(e['value'])

effets = {}
for r in lire_bundle('data_assets_effectsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in actions:
        effets[d['id']] = {'texte': fr(d.get('descriptionId')) if d.get('descriptionId') else None,
                           'categorie': d.get('category'), 'element': d.get('elementId'), 'brut': d}
etd = {}
for r in lire_bundle('data_assets_spellstatesdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in etats:
        etd[d['id']] = {'nom': fr(d.get('nameId')), 'description': fr(d.get('descriptionId')), 'brut': d}
scr = {}
for r in lire_bundle('data_assets_spellscriptsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in scripts:
        scr[d['id']] = d

json.dump({'sorts': sorts, 'niveaux': niveaux, 'effets': effets, 'etats': etd, 'scripts': scr},
          open(S + 'sorts_complets.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)

# rapport lisible
L = []
for mid, ss in MONSTRE_SORTS.items():
    L.append('\n## Monstre %d' % mid)
    for sid in ss:
        d = sorts.get(sid)
        if not d:
            L.append('- sort %d : absent' % sid); continue
        L.append('\n### %d - %s' % (sid, fr(d['nameId'])))
        desc = fr(d.get('descriptionId')) if d.get('descriptionId') else ''
        if desc: L.append('> ' + desc.replace('\n', ' ')[:400])
        for nid in d['spellLevels']:
            n = niveaux.get(nid)
            if not n: continue
            L.append('- grade %d : %d PA, PO %d-%d, CC %d%%, max/tour %d, max/cible %d, relance %d (init %d), lancer en ligne/LdV voir brut'
                     % (n['grade'], n['apCost'], n['minRange'], n['range'], n['criticalHitProbability'],
                        n['maxCastPerTurn'], n['maxCastPerTarget'], n['minCastInterval'], n['initialCooldown']))
            for e in n['effects']:
                t = (effets.get(e['actionId']) or {}).get('texte') or ''
                z = e['zoneDescr']
                L.append('    - [%d] %s | des %d-%d val %d | duree %d | cible %s | zone %s%d | declencheur %s | element %d'
                         % (e['actionId'], t.replace('\n', ' ')[:90], e['diceNum'], e['diceSide'], e['value'], e['duration'],
                            e['targetMask'], chr(z['shape']) if z['shape'] else '-', z['param1'], e.get('triggers'), e['effectElement']))
            if n.get('criticalEffect'):
                L.append('    - critique : ' + ', '.join('[%d] %d-%d' % (e['actionId'], e['diceNum'], e['diceSide']) for e in n['criticalEffect']))
L.append('\n## Etats')
for k, v in etd.items():
    L.append('- %d %s : %s' % (k, v['nom'], (v['description'] or '').replace('\n', ' ')[:300]))
L.append('\n## Scripts de sorts')
for k, v in scr.items():
    L.append('- %d : %s' % (k, json.dumps(v, ensure_ascii=False, default=str)[:400]))
open(S + 'sorts_rapport.md', 'w', encoding='utf-8').write('\n'.join(L))
print('sorts', len(sorts), 'niveaux', len(niveaux), 'effets', len(effets), 'etats', len(etd), 'scripts', len(scr), flush=True)
