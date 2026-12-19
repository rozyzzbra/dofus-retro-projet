"""d3.py : interroger les donnees Dofus 3 depuis le cache local (rapide, sortie courte). Lecture seule.

  python -I d3.py cherche <texte>          ids des monstres / objets / donjons / sous-zones / sorts dont le nom contient <texte>
  python -I d3.py monstre <id|nom>         grades, PV, PA/PM, res, stats, xp, sorts, drops
  python -I d3.py sort <id>                niveaux : PA, PO, effets (id action, valeurs, zone, cibles), critique
  python -I d3.py donjon <id|nom>          niveau, clef, cartes (+ monstres et sous-zone)
  python -I d3.py carte <id>               coordonnees, sous-zone, bundle (pour d3_carte.py)
  python -I d3.py objet <id|nom>           type, niveau, effets, recette
  ajouter --json pour la donnee brute.
Cache : C:\\DofusLocal\\outils\\d3\\cache\\ (construire avec d3cache.py).
"""
import sys, os, json
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
_t = {}


def T(nom):
    if nom not in _t:
        p = os.path.join(CACHE, nom + '.json')
        _t[nom] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return _t[nom]


def fr(i):
    return T('fr').get(str(i), '?') if i is not None else '?'


def trouver(table, cle):
    if str(cle).lstrip('-').isdigit() and str(cle) in T(table): return T(table)[str(cle)]
    c = str(cle).lower()
    res = [d for d in T(table).values() if c in fr(d.get('nameId')).lower()]
    exact = [d for d in res if fr(d.get('nameId')).lower() == c]
    if exact: return exact[0]
    if len(res) == 1: return res[0]
    if not res: sys.exit('rien trouve pour %r dans %s' % (cle, table))
    sys.exit('plusieurs : ' + ', '.join('%s %s' % (d['id'], fr(d.get('nameId'))) for d in res[:20]))


def effet_txt(e):
    z = '%s%s' % (e.get('zoneShape', ''), e.get('zoneSize', '')) if e.get('zoneShape') else ''
    vals = [str(e.get(k)) for k in ('diceNum', 'diceSide', 'value') if e.get(k) not in (None, 0)]
    extra = []
    if e.get('duration'): extra.append('%d tours' % e['duration'])
    if e.get('delay'): extra.append('delai %d' % e['delay'])
    if e.get('random'): extra.append('%d%%' % e['random'])
    if e.get('targetMask'): extra.append('cibles %s' % e['targetMask'])
    if z: extra.append('zone ' + z)
    desc = fr(T('effects').get(str(e.get('effectId', e.get('actionId'))), {}).get('descriptionId'))
    return '[%s] %s %s %s' % (e.get('effectId', e.get('actionId')), desc[:60], '/'.join(vals), ' '.join(extra))


def monstre(m):
    g = m['grades']
    print('%s %s (race %s) gfx D3 %s, sorts %s' % (m['id'], fr(m['nameId']), m.get('race'), m.get('gfxId'), m.get('spells')))
    for x in g:
        print('  g%d niv %d PV %d PA %d PM %d | for %d sag %d int %d cha %d agi %d | res N%d T%d F%d E%d A%d | xp %d'
              % (x['grade'], x['level'], x['lifePoints'], x['actionPoints'], x['movementPoints'], x['strength'], x['wisdom'],
                 x['intelligence'], x['chance'], x['agility'], x['reductionNeutral'], x['reductionEarth'], x['reductionFire'],
                 x['reductionWater'], x['reductionAir'], x['xp']))
    for d in m.get('drops', []):
        o = T('items').get(str(d['objectId']), {})
        print('  drop %s %s : %s%%' % (d['objectId'], fr(o.get('nameId')), '/'.join(str(d.get('percentDropForGrade%d' % i, '')) for i in range(1, 6))))


def sort(s):
    print('%s %s : %s' % (s['id'], fr(s.get('nameId')), fr(s.get('descriptionId'))[:200]))
    for lid in s.get('spellLevels', []):
        n = T('spelllevels').get(str(lid))
        if not n: continue
        print('  niv %s : %s PA, PO %s-%s%s, %s/tour, %s/cible, relance %s, crit %s%%' % (
            n.get('grade'), n.get('apCost'), n.get('minRange'), n.get('range'), ' modif' if n.get('rangeCanBeBoosted') else '',
            n.get('maxCastPerTurn'), n.get('maxCastPerTarget'), n.get('minCastInterval'), n.get('criticalHitProbability')))
        for e in n.get('effects', []): print('     ', effet_txt(e))
        for e in n.get('criticalEffect', []) or []: print('     crit', effet_txt(e))


def donjon(d):
    print('%s %s : niveau %s' % (d['id'], fr(d.get('nameId')), d.get('optimalPlayerLevel')))
    for k, v in d.items():
        if k not in ('nameId', 'id') and v not in (None, [], 0, ''): print('  %s : %s' % (k, str(v)[:200]))


def carte(i):
    mi = T('mapsinformation').get(str(i), {}); mc = T('mapscoordinates')
    print('carte %s : %s' % (i, json.dumps(mi, ensure_ascii=False, default=str)[:400]))
    idx = T('cartes_index').get(str(i))
    print('  bundle', idx)


def objet(o):
    print('%s %s : type %s niveau %s' % (o['id'], fr(o.get('nameId')), o.get('typeId'), o.get('level')))
    for e in o.get('possibleEffects', []) or []: print('   ', effet_txt(e))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--json']; brut = '--json' in sys.argv
    if len(a) < 2: sys.exit(__doc__)
    cmd, arg = a[0], ' '.join(a[1:])
    if cmd == 'cherche':
        c = arg.lower()
        for table in ('monsters', 'items', 'dungeons', 'subareas', 'spells', 'npcs'):
            for d in T(table).values():
                n = fr(d.get('nameId'))
                if c in n.lower(): print('%-9s %s %s' % (table, d.get('id'), n))
    elif cmd == 'monstre': m = trouver('monsters', arg); print(json.dumps(m, ensure_ascii=False, indent=1)) if brut else monstre(m)
    elif cmd == 'sort': s = trouver('spells', arg); print(json.dumps(s, ensure_ascii=False, indent=1)) if brut else sort(s)
    elif cmd == 'donjon': d = trouver('dungeons', arg); print(json.dumps(d, ensure_ascii=False, indent=1)) if brut else donjon(d)
    elif cmd == 'objet': o = trouver('items', arg); print(json.dumps(o, ensure_ascii=False, indent=1)) if brut else objet(o)
    elif cmd == 'carte': carte(arg)
    else: sys.exit(__doc__)
