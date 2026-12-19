"""Objets, panoplies et recettes d'Abrak absents chez moi -> SQL + patch client (LangObjetsAbrak.as) + icones.
   python -I generer_objets.py [--icones]   (lecture seule ; --icones convertit les icones manquantes dans sortie\\clips\\items)
A lancer APRES generer.py (lit sortie\\gfx.json : butins des monstres importes).
Pris : objets d'un type utilisable chez moi (equipements, armes, ressources, potions, clefs...) + objets des butins,
panoplies et recettes importes. Ecartes : systemes propres a Abrak (apparat, cadeaux, Alteres, toniques, sorts temporis,
titres, suiveurs, objets vivants, boxes...), doublons de nom, zones exclues, effets inconnus de mon serveur."""
import json, csv, os, re, sys, collections, unicodedata
ICI = os.path.dirname(os.path.abspath(__file__)); os.chdir(ICI); os.makedirs('sortie', exist_ok=True)
R = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/'
L = lambda n: json.load(open(R + n, encoding='utf-8'))['_Data']
I = L('ANKXTRASO_0_I.json')['I']; U, T = I['u'], I['t']
ISTA = L('ANKXTRASO_0_ISTA.json')['ISTA']; IS = L('ANKXTRASO_0_IS.json')['IS']; CR = L('ANKXTRASO_0_CR.json')['CR']
SK = L('ANKXTRASO_0_SK.json')['SK']; MD = L('ANKXTRASO_0_MD.json')['MD']
def tsv(f): return [r for r in csv.reader(open('donnees/' + f, encoding='utf-8'), delimiter='\t') if r and r[0].lstrip('-').isdigit()]
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
def ascii_fr(s): return unicodedata.normalize('NFKD', s.replace('Œ', 'Oe').replace('œ', 'oe')).encode('ascii', 'ignore').decode().replace('?', 'e').strip()
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "''") + "'"
liste = lambda d: [] if not d else [d[k] for k in sorted(d, key=int)] if isinstance(d, dict) else list(d)

loc = {int(r[0]): r for r in tsv('objets_locaux.tsv')}; noms_loc = {norm(r[1]) for r in loc.values()}
panos_loc = {norm(r[1]): int(r[0]) for r in tsv('panos_locales.tsv')}; ids_panos_loc = set(panos_loc.values())
crafts_loc = {int(r[0]) for r in tsv('crafts_locaux.tsv')}
EFF_OK = set()
for r in csv.reader(open('donnees/objets_stats.tsv', encoding='utf-8'), delimiter='\t'):
    for e in (r[0] if r else '').split(','):
        x = e.split('#')[0]
        if re.fullmatch(r'[0-9a-f]+', x or 'z'): EFF_OK.add(int(x, 16))
EXCL = ('chocolat', 'kanniboul', 'kwakwa', 'pwak')
TYPES = {'Amulette', 'Anneau', 'Ceinture', 'Botte', 'Chapeau', 'Cape', 'Bouclier', 'Dofus', 'Familier', 'Arc', 'Baguette', 'Bâton', 'Dague',
         'Épée', 'Marteau', 'Pelle', 'Hache', 'Faux', 'Pioche', 'Ressource', 'Peau', 'Poil', 'Os', 'Viande', 'Viande comestible',
         'Viande conservée', 'Pierre précieuse', 'Minerai', 'Etoffe', 'Queue', 'Oeil', 'Oreille', 'Racine', 'Ecorce', 'Plume', 'Planche',
         'Gemme', 'Plante', 'Bois', 'Céréale', 'Fleur', 'Oeuf', 'Patte', 'Poudre', 'Potion', 'Clefs', 'Parchemin de caractéristique',
         'Pierre magique', 'Pain', 'Boisson', 'Carapace', 'Aile', 'Fruit', 'Champignon', 'Teinture', 'Alliage', 'Poisson', 'Coquille',
         'Rune de forgemagie', 'Pierre d\'âme de gardien de donjon'}
TYPES = {norm(t) for t in TYPES}
typ_nom = lambda v: T.get(str(v['t']), {}).get('n', '?')

# ------------------------------------------------------------------ objets voulus
ECART = {}
def statut(i):
    v = U.get(str(i))
    if v is None: return 'inconnu chez Abrak'
    if i in loc: return 'deja chez moi'
    if any(e in norm(v['n']) for e in EXCL): return 'zone exclue'
    if norm(v['n']) in noms_loc: return 'meme nom deja chez moi'
    return None
G = json.load(open('sortie/gfx.json'))
butin = {int(o) for m in G['monstres'] for o in (MD.get(str(m)) or {})}
PANOS = {}
for k, p in IS.items():
    pid = int(k)
    if pid in ids_panos_loc or norm(p['n']) in panos_loc or any(e in norm(p['n']) for e in EXCL): continue
    objs = [int(x) for x in liste(p['i'])]
    if all(statut(o) is None or o in loc for o in objs): PANOS[pid] = (p['n'], objs, p.get('b') or {})
EQUIP = {norm(t) for t in ('Amulette', 'Anneau', 'Ceinture', 'Botte', 'Chapeau', 'Cape', 'Bouclier', 'Dofus', 'Arc', 'Baguette', 'Bâton',
                            'Dague', 'Épée', 'Marteau', 'Pelle', 'Hache', 'Faux', 'Pioche')}
def a_stats(i):
    return any(len(f) >= 4 and re.fullmatch(r'[0-9a-f]+', f[0]) and int(f[0], 16) in EFF_OK and int(f[0], 16) not in (0x29d, 0x3e6, 0x3e7)
               for f in (e.split('#') for e in (ISTA.get(str(i)) or '').split(',')))
voulus = {o for p in PANOS.values() for o in p[1]}
for k, v in U.items():
    if norm(typ_nom(v)) in EQUIP and a_stats(int(k)): voulus.add(int(k))
for o in butin:                     # butin des monstres importes : ressources et objets utilisables seulement
    v = U.get(str(o))
    if v and norm(typ_nom(v)) in TYPES and (norm(typ_nom(v)) not in EQUIP or a_stats(o)): voulus.add(o)
voulus |= {int(k) for k in U}       # demande du 14/12 : TOUS les objets, systemes Abrak compris (objets inertes si le systeme manque)
for i in list(voulus):              # ingredients des recettes des objets voulus
    for x in liste(CR.get(str(i))):
        v = U.get(str(int(x['0'])))
        if v and norm(typ_nom(v)) in TYPES: voulus.add(int(x['0']))
OBJ = {}
for i in sorted(voulus):
    s = statut(i)
    if s is None: OBJ[i] = U[str(i)]
    elif s != 'deja chez moi': ECART[i] = s
for k, v in U.items():
    i = int(k)
    if i not in OBJ and i not in ECART and statut(i) is None:
        ECART[i] = ('sans stats ou inutilise (%s)' if norm(typ_nom(v)) in TYPES else 'systeme Abrak absent de mon serveur (%s)') % ascii_fr(typ_nom(v))

# recettes : objets pris dont tous les ingredients existent (chez moi ou importes)
skill_de = {int(c): int(k) for k, s in SK.items() for c in liste(s.get('cl'))}
RECETTES = {}
for i in sorted(OBJ):
    r = CR.get(str(i))
    if not r or i in crafts_loc: continue
    ing = [(int(x['0']), int(x['1'])) for x in liste(r)]
    manque = [o for o, _ in ing if o not in loc and o not in OBJ]
    sk = skill_de.get(i)
    if manque: ECART.setdefault('recette %d' % i, 'ingredients absents : %s' % manque); continue
    if not sk: ECART.setdefault('recette %d' % i, 'aucun metier Abrak'); continue
    RECETTES[i] = (SK[str(sk)]['j'], sk, ing)

# ------------------------------------------------------------------ icones
ITEMS = [p + '/resources/app/retroclient/clips/items/' for p in ('C:/RetroClient/overlay-local', 'C:/RetroClient/dist/windows')]
ico_loc = {(int(t), int(f[:-4])) for d in ITEMS for t in os.listdir(d) if t.isdigit() for f in os.listdir(d + t) if f[:-4].isdigit()}
ico_faites = {(int(t), int(f[:-4])) for t in (os.listdir('sortie/clips/items') if os.path.isdir('sortie/clips/items') else [])
              for f in os.listdir('sortie/clips/items/' + t) if f[:-4].isdigit()}
a_faire = sorted({(v['t'], v['g']) for v in OBJ.values() if v.get('g') is not None and (v['t'], v['g']) not in ico_loc})
if '--icones' in sys.argv:
    sys.path.insert(0, 'C:/DofusLocal/creations/donjons/hell-mina'); import icones
    icones.ICI = ICI.replace('\\', '/'); rates = []
    for t, g in a_faire:
        if (t, g) in ico_faites: continue
        try: icones.icone(t, g); ico_faites.add((t, g))
        except Exception as e: rates.append((t, g, repr(e)[:80]))
    json.dump(rates, open('sortie/icones-ratees.json', 'w'), indent=0)
sans_icone = [i for i, v in OBJ.items() if v.get('g') is None or ((v['t'], v['g']) not in ico_loc and (v['t'], v['g']) not in ico_faites)]

# ------------------------------------------------------------------ SQL
rap_eff = collections.Counter()
def stats(i):
    out = []
    for e in (ISTA.get(str(i)) or '').split(','):
        f = e.split('#')
        if len(f) < 4 or not re.fullmatch(r'[0-9a-f]+', f[0]): continue
        if int(f[0], 16) not in EFF_OK: rap_eff[int(f[0], 16)] += 1; continue
        out.append('#'.join(f[:4]) + '#' + (f[4] if len(f) > 4 else '0d0+0'))
    return ','.join(out)
def cond(c):
    c = c or ''
    return c if re.fullmatch(r'([A-Za-z]{2}[<>=!~][^&|()]*|[&|()])*', c) else ''
def armes(v):
    e = v.get('e')
    if not isinstance(e, dict): return ''
    return '%d;%d;%d;%d;%d;%d;%d' % (e['1'], e['2'], e['3'], e['4'], e['5'], e['0'], 1 if e.get('7') else 0)
pano_de = {o: pid for pid, p in PANOS.items() for o in p[1]}
ids = sorted(OBJ)
sql = ['-- Objets d\'Abrak absents (genere par creations\\monstres\\abrak-monstres\\generer_objets.py)', 'SET NAMES utf8;',
       'DELETE FROM item_template WHERE id IN (%s);' % ','.join(map(str, ids)),
       'DELETE FROM itemsets WHERE id IN (%s);' % (','.join(map(str, PANOS)) or '0'),
       'DELETE FROM crafts WHERE id IN (%s);' % (','.join(map(str, RECETTES)) or '0')]
for i in ids:
    v = OBJ[i]
    sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
               "(%d,%d,%s,%d,%s,%d,%d,%d,%s,%s,0,0,0,0,0);" % (i, v['t'], q(ascii_fr(v['n'])), v.get('l', 1), q(stats(i)), v.get('w', 1), pano_de.get(i, -1),
                                                               v.get('p', 0), q(cond(v.get('c'))), q(armes(v))))
for o, pid in pano_de.items():
    if o in loc: sql.append('UPDATE item_template SET panoplie=%d WHERE id=%d;' % (pid, o))
for pid, (nom, objs, b) in PANOS.items():
    bonus = []
    for n in range(2, 10):
        x = b.get('e%d' % n) or ''
        bonus.append(','.join('%d:%d' % (int(f.split('#')[0], 16), int(f.split('#')[1], 16)) for f in x.split(',') if f and int(f.split('#')[0], 16) in EFF_OK))
    sql.append('INSERT INTO itemsets VALUES (%d, %s, %s, %s);' % (pid, q(ascii_fr(nom)), q(', '.join(map(str, objs))), q(';'.join(bonus))))
for oid, (job, sk, ing) in RECETTES.items():
    sql.append("INSERT INTO crafts (id,craft) VALUES (%d,%s);" % (oid, q(';'.join('%d*%d' % x for x in ing))))
    sql.append("UPDATE jobs_data SET crafts=SUBSTRING(REPLACE(CONCAT('|',crafts),'|%d;','|%d;%d,'),2) WHERE id=%d "
               "AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%%,%d,%%';" % (sk, sk, oid, job, oid))
open('sortie/objets-abrak.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')
annul = sql[:5] + ['-- (les ajouts dans jobs_data.crafts et les panoplie= des objets existants : revenir par le dump de sauvegarde)']
open('sortie/annuler-objets.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(annul) + '\n')

# ------------------------------------------------------------------ client
def as_val(v):
    if v is None: return 'null'
    if v is True: return 'true'
    if v is False: return 'false'
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, str): return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '') + '"'
    if isinstance(v, list): return '[' + ','.join(as_val(x) for x in v) + ']'
    if isinstance(v, dict):
        if not v: return '{}'
        if all(k.isdigit() for k in v) and sorted(map(int, v)) == list(range(len(v))): return as_val(liste(v))
        return '{' + ','.join('%s:%s' % (k if re.fullmatch(r'[A-Za-z_]\w*', k) else '"%s"' % k, as_val(x)) for k, x in v.items()) + '}'
    raise TypeError(v)
def o_client(i):
    v = {k: x for k, x in OBJ[i].items() if k not in ('drop', 'dispopup', 'mu', 'ma', 'du', 'tw', 'ut')}
    if i in pano_de: v['s'] = pano_de[i]
    return as_val(v)
lo = ['      o[%d] = %s;' % (i, o_client(i)) for i in ids]
TYPES_UTILISES = sorted({v['t'] for v in OBJ.values()})
lt = ['      if(t[%d] == undefined) { t[%d] = %s; }' % (k, k, as_val(T[str(k)])) for k in TYPES_UTILISES if str(k) in T]
lp = ['      o[%d] = %s;' % (pid, as_val(IS[str(pid)])) for pid in PANOS]
lo += ['      if(o[%d] != undefined) { o[%d].s = %d; }' % (o, o, pid) for o, pid in pano_de.items() if o in loc]
lc = ['      o[%d] = [%s];' % (oid, ','.join('[%d,%d]' % x for x in ing)) for oid, (j, sk, ing) in RECETTES.items()]
lk = ['      if(o[%d] != undefined && o[%d].cl != undefined) { o[%d].cl.push(%d); }' % (sk, sk, sk, oid) for oid, (j, sk, ing) in RECETTES.items()]
def morceaux(nom, lignes, taille=20):
    fn, appels = [], []
    for n in range(0, len(lignes), taille):
        fn.append('   static function %s%d(o)\n   {\n%s\n   }' % (nom, n // taille, '\n'.join(lignes[n:n + taille])))
        appels.append('dofus.LangObjetsAbrak.%s%d(o);' % (nom, n // taille))
    return '\n'.join(fn), '\n            '.join(appels) or ';'
fo, ao = morceaux('u', lo); fp, ap = morceaux('p', lp); fc, ac = morceaux('c', lc); fk, ak = morceaux('k', lk)
AS = '''// Objets, panoplies et recettes d'Abrak absents du serveur local (%d objets, %d panoplies, %d recettes).
// Genere par C:\\\\DofusLocal\\\\creations\\\\abrak-monstres\\\\generer_objets.py
class dofus.LangObjetsAbrak
{
   static var _oFait = {};
   function LangObjetsAbrak()
   {
   }
   static function types(t)
   {
      if(t == undefined)
      {
         return undefined;
      }
%s
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || dofus.LangObjetsAbrak._oFait[sKey] == o)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "I":
            if(o.u == undefined)
            {
               return undefined;
            }
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            dofus.LangObjetsAbrak.types(o.t);
            o = o.u;
            %s
            break;
         case "IS":
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            %s
            break;
         case "CR":
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            %s
            break;
         case "SK":
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            %s
      }
      return undefined;
   }
%s
%s
%s
%s
}
''' % (len(ids), len(PANOS), len(RECETTES), '\n'.join(lt), ao, ap, ac, ak, fo, fp, fc, fk)
open('sortie/LangObjetsAbrak.as', 'w', encoding='utf-8', newline='\n').write(AS)

# ------------------------------------------------------------------ rapport
par_type = collections.Counter(ascii_fr(typ_nom(v)) for v in OBJ.values())
raisons = collections.Counter(r.split(' (')[0] for r in ECART.values())
rap = ['# Objets d\'Abrak importes', '', 'Genere par `generer_objets.py`.', '',
       'Objets importes : **%d** ; panoplies : **%d** (%s) ; recettes : **%d** ; icones converties : %d ; objets sans icone : %d.' % (
           len(ids), len(PANOS), ', '.join(ascii_fr(p[0]) for p in PANOS.values()), len(RECETTES), len(ico_faites), len(sans_icone)), '',
       '## Importes par type', ''] + ['- %s : %d' % kv for kv in par_type.most_common()] + [
       '', '## Ecartes (raison : nombre)', ''] + ['- %s : %d' % kv for kv in raisons.most_common()] + [
       '', 'Systemes Abrak absents par type :', ''] + ['- %s : %d' % kv for kv in collections.Counter(r.split(' (')[1][:-1] for r in ECART.values() if r.startswith('systeme')).most_common()] + [
       '', '## Effets d\'objets retires (inconnus de mon serveur) : id hexa x nombre', '', ', '.join('%x x%d' % kv for kv in rap_eff.most_common()),
       '', '## Objets sans icone', ''] + ['- %d %s (type %d, gfx %s)' % (i, ascii_fr(OBJ[i]['n']), OBJ[i]['t'], OBJ[i].get('g')) for i in sans_icone] + [
       '', '## Recettes ecartees', ''] + ['- %s : %s' % (k, v) for k, v in ECART.items() if str(k).startswith('recette')]
open('sortie/RAPPORT-objets.md', 'w', encoding='utf-8').write('\n'.join(rap) + '\n')
json.dump(dict(objets=ids, panoplies=sorted(PANOS), recettes=sorted(RECETTES), icones=a_faire, sans_icone=sans_icone), open('sortie/objets.json', 'w'), indent=0)
print('objets', len(ids), 'panoplies', len(PANOS), [ascii_fr(p[0]) for p in PANOS.values()], 'recettes', len(RECETTES), 'icones a faire', len(a_faire),
      'faites', len(ico_faites), 'sans icone', len(sans_icone), 'AS %.0f Ko' % (len(AS) / 1024))
print(par_type.most_common(12)); print(raisons.most_common(8))
