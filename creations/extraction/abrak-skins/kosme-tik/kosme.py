"""Genere le PNJ de test "Kosme Tik" (donne 24 cosmetiques Abrak) : SQL items + KosmeTik.lua + LangKosmeTik.as.
Ecrit dans sortie/. N'installe rien. python kosme.py
"""
import os, re, json

ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
OUT = ICI + '/sortie'; os.makedirs(OUT, exist_ok=True)
SEL = ICI + '/selection_test.json'
LANG_AS = 'C:/RetroClient/src/classes/dofus/LangObjetsAbrak.as'

PNJ, GFX = 1501, 9013
CARTE, CELL = 7411, 309          # Astrub (zaap) : case marchable a cote de l'arrivee 311, ne bloque rien
Q_INTRO, Q_MERCI = 91500, 91501
A_DONNE, A_ADIEU = 191500, 191501
T_INTRO = "Bonjour ! Je suis Kosme Tik, pourvoyeuse d'apparences venues d'ailleurs. Tu veux essayer mes tenues de demonstration ?"
T_MERCI = "Voila ! Equipe-les pour admirer le resultat. Reviens quand tu veux."
R_DONNE = "Oui, donne-moi les 24 cosmetiques de test."
R_ADIEU = "Non merci, au revoir."

def ascii_fr(s):
    import unicodedata
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().replace('?', '').strip()
qas = lambda s: s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
qsql = lambda s: s.replace('\\', '\\\\').replace("'", "''")

choix = json.loads(open(SEL, 'rb').read().decode('latin-1'))
# familiers (type 18) exclus : creature suiveuse (table pets + cycle de marche), traitee a part, pas portee.
choix = [c for c in choix if c['t'] != 18 and not str(c['key']).startswith('18_')]
src = open(LANG_AS, 'rb').read().decode('utf-8', 'replace')

def nettoyer(body):
    # retire s: (panoplie) et c: (condition) : la DB a panoplie=-1 et conditions vides
    body = re.sub(r'\bs:\d+,?', '', body)
    body = re.sub(r'\bc:"[^"]*",?', '', body)
    return body.replace(',,', ',').replace('{,', '{').replace(',}', '}')

# corps {...} de chaque item dans LangObjetsAbrak.as + nom/niveau
items = []
for c in choix:
    m = re.search(r'o\[%d\]\s*=\s*(\{.*?\});' % c['id'], src)
    body = nettoyer(m.group(1)) if m else '{t:%d,g:%d,n:"%s"}' % (c['t'], c['g'], ascii_fr(c['n']))
    n = re.search(r'\bn:"([^"]*)"', body); nom = ascii_fr(n.group(1)) if n else ascii_fr(c['n'])
    l = re.search(r'\bl:(\d+)', body); niv = int(l.group(1)) if l else 1
    items.append(dict(id=c['id'], t=c['t'], g=c['g'], nom=nom, niv=niv, body=body))

# ---- SQL : creer les 24 items (cosmetiques, sans stats) ----
vals = ["(%d,%d,'%s',%d,'',1,-1,0,'','')" % (it['id'], it['t'], qsql(it['nom']), it['niv']) for it in items]
sql = ["SET NAMES utf8;",
       "INSERT IGNORE INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos) VALUES",
       ",\n".join(vals) + ";"]
open(OUT + '/kosme.sql', 'w', encoding='utf-8', newline='\n').write("\n".join(sql) + "\n")

# ---- Lua : PNJ donneur + spawn Astrub ----
dons = "\n".join("        p:addItem(%d, 1)" % it['id'] for it in items)
lua = '''-- PNJ de test "Kosme Tik" (1501) : donne 24 cosmetiques Abrak pour valider l'affichage porte.
-- Genere par creations/extraction/abrak-skins/kosme-tik/kosme.py. Annuler : retirer requireReload("data/KosmeTik") de Data.lua.
local npc = Npc(%(pnj)d, %(gfx)d)

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 then
        p:ask(%(q_intro)d, {%(a_donne)d, %(a_adieu)d})
    elseif answer == %(a_donne)d then
%(dons)s
        p:ask(%(q_merci)d, {%(a_adieu)d})
    else
        p:endDialog()
    end
end

RegisterNPCDef(npc)

local depart = MAPS[%(carte)d]
if depart then
    depart.npcs[%(pnj)d] = {%(cell)d, 1}
end
''' % dict(pnj=PNJ, gfx=GFX, carte=CARTE, cell=CELL, q_intro=Q_INTRO, q_merci=Q_MERCI, a_donne=A_DONNE, a_adieu=A_ADIEU, dons=dons)
open(OUT + '/KosmeTik.lua', 'w', encoding='utf-8', newline='\n').write(lua)

# ---- client AS2 : nom PNJ (N) + dialogue (D) + donnees items (I) ----
inj_i = "\n".join('               o.u[%d] = %s;' % (it['id'], it['body']) for it in items)
AS = '''// Client de test "Kosme Tik" : nom du PNJ, dialogue, et donnees des 24 cosmetiques (apparence g + nom).
// Genere par creations/extraction/abrak-skins/kosme-tik/kosme.py. Appele par DofusTranslator.getValueFromSOXtra.
class dofus.LangKosmeTik
{
   static var _oFait = {};
   function LangKosmeTik()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || dofus.LangKosmeTik._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangKosmeTik._oFait[sKey] = o;
      switch(sKey)
      {
         case "N":
            if(o.d != undefined)
            {
               o.d[%(pnj)d] = {n:"Kosme Tik",a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined)
            {
               o.q[%(q_intro)d] = "%(t_intro)s";
               o.q[%(q_merci)d] = "%(t_merci)s";
               o.a[%(a_donne)d] = "%(r_donne)s";
               o.a[%(a_adieu)d] = "%(r_adieu)s";
            }
            break;
         case "I":
            if(o.u != undefined)
            {
%(inj_i)s
            }
            break;
      }
   }
}
''' % dict(pnj=PNJ, q_intro=Q_INTRO, q_merci=Q_MERCI, a_donne=A_DONNE, a_adieu=A_ADIEU,
           t_intro=qas(T_INTRO), t_merci=qas(T_MERCI), r_donne=qas(R_DONNE), r_adieu=qas(R_ADIEU), inj_i=inj_i)
open(OUT + '/LangKosmeTik.as', 'w', encoding='utf-8', newline='\n').write(AS)

print('genere : %d items' % len(items))
print('  kosme.sql, KosmeTik.lua (PNJ %d gfx %d @ carte %d cell %d), LangKosmeTik.as' % (PNJ, GFX, CARTE, CELL))
print('  items :', ', '.join('%d(%s)' % (it['id'], it['nom'][:14]) for it in items[:6]), '...')
