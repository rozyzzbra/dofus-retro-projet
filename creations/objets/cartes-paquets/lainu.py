# Lainu Prof, recycleur de cartes, quete du classeur, paquets 14050-14052 et butin des paquets (comparatif Abrak du 13/12/2026).
# python -I lainu.py  -> ecrit sortie\ (n'installe rien). Installation : installer_lainu.py
import csv, io, json, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = ICI + '/sortie'; os.makedirs(OUT, exist_ok=True)
CSV = 'C:/DofusLocal/travail/abrak-recuperation/comparaison-2026-12-13/drops-manquants.csv'
PNJ, GFX, CARTE, CELLULE = 1452, 9041, 3414, 239   # carte 3414 (-10,-39) : Foire du Trool
Q0, A0 = 91400, 191400   # numeros de dialogue (questions / reponses) libres

# ---------------------------------------------------------------- textes (Abrak ANKXTRASO_0_D 7867-7881 ; reponses ecrites ici)
T = {
 'intro': "Bonjour je suis Lainu Prof, érudit excentrique, génie incompris et surtout scientifique modeste. Ancien disciple d'Otomaï, j'ai décidé de tracer mon propre chemin. Je trouvais ses méthodes trop portées sur la préservation. Au bout de quelques années de stagnation avec lui, j'ai réalisé que seul le résultat comptait qu'importe les pertes.",
 'classeur': "A la bonne heure ! Voici le classeur.",
 'regle': "C'est simple ! Vous collerez les cartes que vous trouverez dans la famille du monstre correspondante. Elles ont toutes leur propre intercalaire et chaque fois que vous en avez terminé une, ramenez-moi le classeur pour que je puisse vous évaluer et récupérer les informations. \n \nL'ordre dans lequel vous le complétez n'a pas d'importance. \n \nVous vouliez savoir autre chose ?",
 'paquets': "Lorsque vous remportez un combat contre une créature, vous avez une chance de retrouver un paquet de cartes sur sa dépouille. Une fois ouverte, vous obtiendrez une carte de cette famille. Si vous l'avez déjà, à vous de voir si vous préférez la vendre, l'échanger ou la recycler.",
 'recycleur': "Le recycleur est une machine formidable qui vous aidera à compléter votre classeur. Elle fait revenir vos cartes, une fois réduites en poussière et grâce à un procédé très complexe, à l'état de paquet de carte. Plus vous mettez des cartes rares et plus sa magie a des chances de fonctionner. \n \nGénial n'est-ce pas ? C'est normal, vous ne devriez pas douter de mon intelligence.",
 'bravo': "Impressionnant ! Vous avez terminé de nouvelles familles de monstres : voici votre récompense. Continuez, le classeur n'a pas encore livré tous ses secrets.",
 'rien': "Je ne vois aucune nouvelle famille terminée dans votre classeur. Revenez me voir quand vous en aurez complété une.",
 'erreur': "Mes instruments sont en panne... Revenez me voir dans un instant.",
 'table': "Vous êtes fin observateur à ce que je vois ! En effet, voici deux chefs-d'œuvre de ma création. La table magique et le recycleur de cartes ! \n \nLa première vous servira à fusionner trois fois la même carte afin d'en obtenir une version brillante. Cette table est particulièrement intelligente car elle pourra utiliser une carte déjà insérée dans votre classeur, vous n'aurez ainsi plus que deux exemplaires à ajouter. La carte ainsi obtenue ira directement dans le classeur. \n \nOn raconte qu'une personne chercherait quelqu'un ayant accompli l'exploit de remplir tout le classeur de cette façon... Mais je ne sais pas qui ça peut bien être.",
 'recyc_ok': "Le recycleur est prêt. Déposez vos cartes communes, rares ou épiques, je m'occupe du reste.",
 'question': "Que puis-je faire pour vous ?",
}
REP = {
 'retour': "Je voudrais te poser une autre question.",
 'regle': "Comment fonctionne le classeur ?",
 'paquets': "D'où viennent les paquets de cartes ?",
 'recycleur': "À quoi sert le recycleur de cartes ?",
 'recycler': "Je voudrais recycler des cartes.",
 'table': "Qu'est-ce que la table magique ?",
 'fusion': "Je voudrais fusionner des cartes en version brillante.",
 'eval': "J'ai terminé une famille du classeur.",
 'classeur': "Je voudrais un classeur.",
 'adieu': "Merci, au revoir.",
}
QID = {k: Q0 + i for i, k in enumerate(['intro', 'classeur', 'regle', 'paquets', 'recycleur', 'bravo', 'rien', 'erreur', 'table'])}
AID = {k: A0 + i for i, k in enumerate(['retour', 'regle', 'paquets', 'recycleur', 'recycler', 'eval', 'classeur', 'adieu', 'table', 'fusion'])}
q_as = lambda s: s.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\n', '\\n')

# ---------------------------------------------------------------- Lua
lua = '''-- Lainu Prof (Abrak PNJ 1452) : classeur de cartes, recycleur, quete "Un jour je serai le meilleur collectionneur".
-- Genere par C:\\DofusLocal\\creations\\objets\\cartes-paquets\\lainu.py (ne pas modifier a la main).
-- Pour annuler : retirer la ligne requireReload("data/CartesLainu") de Data.lua.
local CLASSEUR = 12805

local npc = Npc(%(pnj)d, %(gfx)d)

local TOUTES = {%(r_regle)d, %(r_paquets)d, %(r_recycleur)d, %(r_table)d, %(r_recycler)d, %(r_fusion)d, %(r_eval)d, %(r_classeur)d, %(r_adieu)d}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 or answer == %(r_retour)d then
        p:ask(%(q_intro)d, TOUTES)
    elseif answer == %(r_regle)d then
        p:ask(%(q_regle)d, {%(r_retour)d, %(r_adieu)d})
    elseif answer == %(r_paquets)d then
        p:ask(%(q_paquets)d, {%(r_retour)d, %(r_adieu)d})
    elseif answer == %(r_recycleur)d then
        p:ask(%(q_recycleur)d, {%(r_retour)d, %(r_recycler)d, %(r_adieu)d})
    elseif answer == %(r_table)d then
        p:ask(%(q_table)d, {%(r_retour)d, %(r_fusion)d, %(r_adieu)d})
    elseif answer == %(r_fusion)d then
        p:cartesMachine(855)
    elseif answer == %(r_recycler)d then
        p:cartesMachine(854)
    elseif answer == %(r_classeur)d then
        if not p:getItem(CLASSEUR, 1) then p:addItem(CLASSEUR, 1) end
        p:ask(%(q_classeur)d, {%(r_retour)d, %(r_adieu)d})
    elseif answer == %(r_eval)d then
        local n = p:cartesQuete()
        if n > 0 then p:ask(%(q_bravo)d, {%(r_retour)d, %(r_adieu)d})
        elseif n == 0 then p:ask(%(q_rien)d, {%(r_retour)d, %(r_adieu)d})
        else p:ask(%(q_erreur)d, {%(r_adieu)d}) end
    else
        p:endDialog()
    end
end

RegisterNPCDef(npc)

local depart = MAPS[%(carte)d]
if depart then
    depart.npcs[%(pnj)d] = {%(cell)d, 1}
end
''' % dict(pnj=PNJ, gfx=GFX, carte=CARTE, cell=CELLULE, **{'q_' + k: v for k, v in QID.items()}, **{'r_' + k: v for k, v in AID.items()})
open(OUT + '/CartesLainu.lua', 'w', encoding='utf-8', newline='\n').write(lua)

# ---------------------------------------------------------------- client AS2
qs = {QID['intro']: T['intro'] + ' \n \n' + T['question'], QID['classeur']: T['classeur'], QID['regle']: T['regle'], QID['paquets']: T['paquets'],
      QID['recycleur']: T['recycleur'], QID['table']: T['table'], QID['bravo']: T['bravo'], QID['rien']: T['rien'], QID['erreur']: T['erreur']}
as_q = '\n'.join('               o.q[%d] = "%s";' % (i, q_as(t)) for i, t in qs.items())
as_a = '\n'.join('               o.a[%d] = "%s";' % (AID[k], q_as(t)) for k, t in REP.items())
AS = '''// Textes du client pour Lainu Prof (classeur de cartes, recycleur, quete). Genere par creations\\objets\\cartes-paquets\\lainu.py : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra (ligne dofus.LangCartes.appliquer ajoutee par installer_lainu.py).
class dofus.LangCartes
{
   static var _oFait = {};
   function LangCartes()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(dofus.LangCartes._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangCartes._oFait[sKey] = o;
      switch(sKey)
      {
         case "N":
            if(o.d != undefined)
            {
               o.d[%d] = {n:"Lainu Prof",a:[1,3]};
            }
            break;
         case "TTG":
            // cartes brillantes : la carte n + 464 est la version brillante de la carte n (meme entite, variante 1)
            if(o.c != undefined)
            {
               var i = 1;
               while(i <= 464)
               {
                  if(o.c[i] != undefined && o.c[i + 464] == undefined)
                  {
                     o.c[i + 464] = {i:i + 464,o:o.c[i].o + 464,e:o.c[i].e,v:1};
                  }
                  i = i + 1;
               }
            }
            break;
         case "I":
            if(o.u != undefined)
            {
               var j = 1;
               var s;
               var t;
               var k;
               while(j <= 464)
               {
                  s = o.u[15000 + j];
                  if(s != undefined && o.u[15000 + j + 464] == undefined)
                  {
                     t = {};
                     for(k in s)
                     {
                        t[k] = s[k];
                     }
                     t.n = s.n + " (brillante)";
                     t.nn = s.nn + " (BRILLANTE)";
                     t.g = j + 464;
                     o.u[15000 + j + 464] = t;
                  }
                  j = j + 1;
               }
            }
            break;
         case "D":
            if(o.q != undefined)
            {
%s
%s
            }
            break;
      }
   }
}
''' % (PNJ, as_q, as_a)
open(OUT + '/LangCartes.as', 'w', encoding='utf-8', newline='\n').write(AS)

# ---------------------------------------------------------------- SQL : paquets 14050-14052 + butin manquant (comparatif)
L = ["(%d,123,'Paquet de cartes : %s',1,'83b#0#0#%d',1,-1,100,'','')" % (14049 + r, n, r) for r, n in ((1, 'communes'), (2, 'rares'), (3, 'épiques'))]
sql = ["SET NAMES utf8;", "INSERT IGNORE INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos) VALUES\n" + ",\n".join(L) + ";"]
sql.append("INSERT IGNORE INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos) "
           "SELECT id+464,type,CONCAT(name,' (brillante)'),level,CONCAT('836#0#0#',LOWER(CONV(CONV(SUBSTRING_INDEX(statsTemplate,'#',-1),16,10)+464,10,16))),"
           "pod,panoplie,prix*5,conditions,armesInfos FROM item_template WHERE id BETWEEN 15001 AND 15464;")
rows = []
for r in csv.reader(io.open(CSV, encoding='utf-8-sig'), delimiter=';'):
    if len(r) >= 7 and r[3].startswith('Paquet de cartes') and r[3] != 'Paquet de cartes : Gobelins de Sakaï':
        rows.append((int(r[0]), r[1], int(r[2]), r[3], round(float(r[6]), 3)))
q = lambda s: s.replace("\\", "").replace("'", "''")
V = ["('%s',%d,'%s',%d,%s,%s,%s,%s,%s,0,'-1',-1)" % (q(n), m, q(on), o, t, t, t, t, t) for m, n, o, on, t in rows]
sql.append("INSERT IGNORE INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES\n" + ",\n".join(V) + ";")
open(OUT + '/lainu.sql', 'w', encoding='utf-8', newline='\n').write("\n".join(sql) + "\n")
print('dialogue', len(qs), 'questions', len(REP), 'reponses', '; butin ajoute', len(rows), 'lignes pour', len({r[2] for r in rows}), 'paquets')
