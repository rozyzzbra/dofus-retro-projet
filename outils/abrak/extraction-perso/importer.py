# -*- coding: utf-8 -*-
"""Importe dans StarLoco les personnages extraits par extraire.py (export.json).

Ecrit un fichier SQL (tables pleinement qualifiees) puis l'applique via le client
mariadb (sauf --essai). Reversible : installe.json enregistre tout ce qui a ete cree.

  python -I importer.py export.json --compte <guid> [--essai]
  python -I importer.py export.json --compte-nom equipe3 [--essai]   (cherche le guid)
  python -I importer.py --annuler installe.json           (tout defaire)

Options :
  --compte-nom <nom>       compte cible par son nom (au lieu de --compte <guid>)
  --sql <chemin>           ou ecrire le SQL genere (defaut import.sql a cote)
  --etat <chemin>          ou ecrire la fiche d'annulation (defaut installe.json)
  --ignorer-collisions     importer meme si des noms de persos existent deja (deconseille)

IDs attribues dynamiquement (MAX+1) : world_objects >= 4000, world_players >= 10001,
jamais en collision avec l'existant. La banque est FUSIONNEE (kamas additionnes,
objets ajoutes), jamais ecrasee. Stats investies (force/vita/sagesse/chance/agi/inte)
reprises depuis le paquet As. Stop si un nom de perso existe deja (sauf --ignorer-collisions).

Formats (verifies dans les sources StarLoco PlayerData/ObjectData/BankData) :
  world_objects(id,template,quantity,position,stats,puit)   stats = jets Abrak copies tels quels
  world_players(...,spells,objets,storeObjets,...)  objets = "id|id|...|"  spells = "id;niv;pos,..."
  banks(id=compte, kamas, items="id|id|...|")   storeObjets = mode marchand -> laisse vide
"""
import os, json, sys, subprocess, re

BASE = os.path.dirname(os.path.abspath(__file__))
CNF = r"C:/DofusLocal/secrets/client-starloco.cnf"
MARIADB = r"C:/DofusLocal/outils/mariadb/bin/mariadb.exe"
OBJ_ID_START = 4000
PLAYER_ID_START = 10001
SERVER = 601
MAP, CELL = 7411, 311          # Astrub
SAVEPOS = "7411,311"

def _liste_zaaps():
    """Tous les zaaps du serveur = cartes dont le Lua a un zaapCell.
    Un perso transfere les recoit tous (sinon il doit tous les redecouvrir a pied :
    le serveur a allZaap=false, donc il ne les donne pas a la creation)."""
    import glob
    ids = []
    for f in glob.glob(r"C:/DofusLocal/serveur/game/scripts/data/maps/**/*.lua", recursive=True):
        try:
            t = open(f, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        if "zaapCell" in t:
            m = re.search(r"MapData\((\d+)", t) or re.search(r"MapDef\((\d+)", t)
            if m:
                ids.append(int(m.group(1)))
            else:
                mm = re.match(r"(\d+)", os.path.basename(f))
                if mm:
                    ids.append(int(mm.group(1)))
    return ",".join(str(i) for i in sorted(set(ids)))

ZAAPS_ALL = _liste_zaaps()

# 13 objets propres a Abrak absents du serveur (nom, type, niveau) ; type non-equipement
MISSING = {
    14100: ("Mimibiote", 97, 1), 41148: ("Points de succes", 0, 1),
    41171: ("Objet special Abrak 41171", 0, 1), 41172: ("Objet special Abrak 41172", 0, 1),
    43453: ("Clef du Donjon de Nowel", 24, 50), 43454: ("Clef de la Caverne du Papa Nowel", 24, 100),
    43455: ("Clef de la Maison du Pere Fwetar", 24, 150), 43557: ("Clef du Village Kanniboul", 24, 60),
    43719: ("Barbe du Wa Wobot", 55, 80), 43720: ("Boulon Wabbit", 55, 80),
    44330: ("Parchemin de titre: Vagabond", 0, 1), 44331: ("Parchemin de titre: Baroudeur", 0, 1),
    44513: ("Jeton d'Halouine", 55, 1),
}

def esc(s):
    return s.replace("\\", "\\\\").replace("'", "\\'")

def sql_lit(s):
    return "'" + esc(s) + "'"

def convertir_sorts(sl):
    """SL Abrak 'id~niv~pos;...' -> StarLoco 'id;niv;pos,...' (pos<1 ou >30 -> vide)."""
    out = []
    for e in sl.split(";"):
        e = e.strip()
        if not e:
            continue
        p = e.split("~")
        if len(p) < 2:
            continue
        sid, niv = p[0], p[1]
        pos = p[2] if len(p) >= 3 else "-1"
        try:
            pv = int(pos)
        except ValueError:
            pv = -1
        out.append(f"{sid};{niv};{pv if 1 <= pv <= 30 else ''}")
    return ",".join(out)

def valeur_as(brut, idx):
    if not brut:
        return 0
    champs = brut.split("|")
    if idx >= len(champs):
        return 0
    v = champs[idx].split(",")[0]
    try:
        return int(v)
    except ValueError:
        return 0

def stats_investies(brut):
    """Stats de base investies depuis le paquet As (ordre confirme dans Player.getAsPacket) :
    index 11=Force 12=Vitalite 13=Sagesse 14=Chance 15=Agilite 16=Intelligence ; on prend la
    valeur 'base' (1er nombre du quadruplet), = exactement la colonne world_players. 0 si absent.
    Renvoie (vitalite, force, sagesse, intelligence, chance, agilite)."""
    base = {"force": 0, "vita": 0, "sage": 0, "chance": 0, "agi": 0, "inte": 0}
    if brut:
        champs = brut.split("|")
        def q(i):
            if i < len(champs):
                v = champs[i].split(",")[0]
                try:
                    return max(0, int(v))
                except ValueError:
                    return 0
            return 0
        base = {"force": q(11), "vita": q(12), "sage": q(13),
                "chance": q(14), "agi": q(15), "inte": q(16)}
    return base["vita"], base["force"], base["sage"], base["inte"], base["chance"], base["agi"]

def charger_db(req):
    r = subprocess.run([MARIADB, f"--defaults-extra-file={CNF}", "-N", "-B", "-e", req],
                       capture_output=True, text=True)
    return r.stdout.strip(), r.returncode, r.stderr

def appliquer_sql(chemin):
    with open(chemin, encoding="utf-8") as f:
        r = subprocess.run([MARIADB, f"--defaults-extra-file={CNF}"], stdin=f,
                           capture_output=True, text=True)
    return r.returncode, r.stderr

# ----------------------------------------------------------------- ANNULER
def annuler(chemin):
    info = json.load(open(chemin, encoding="utf-8"))
    sql = []
    if info.get("object_ids"):
        sql.append(f"DELETE FROM starloco_login.world_objects WHERE id IN ({','.join(map(str, info['object_ids']))});")
    if info.get("player_ids"):
        sql.append(f"DELETE FROM starloco_login.world_players WHERE id IN ({','.join(map(str, info['player_ids']))});")
    b = info.get("bank_before")
    if b is not None:
        sql.append(f"UPDATE starloco_game.banks SET kamas={b['kamas']}, items={sql_lit(b['items'])} WHERE id={info['compte']};")
    elif info.get("bank_cree"):
        sql.append(f"DELETE FROM starloco_game.banks WHERE id={info['compte']};")
    if info.get("templates_crees"):
        sql.append(f"DELETE FROM starloco_game.item_template WHERE id IN ({','.join(map(str, info['templates_crees']))});")
    f = os.path.join(BASE, "annuler.sql")
    open(f, "w", encoding="utf-8").write("\n".join(sql) + "\n")
    rc, err = appliquer_sql(f)
    print("Annulation appliquee." if rc == 0 else f"ERREUR annulation : {err}")

# ----------------------------------------------------------------- IMPORT
def main():
    args = list(sys.argv[1:])
    if "--annuler" in args:
        annuler(args[args.index("--annuler") + 1]); return
    essai = "--essai" in args
    if essai: args.remove("--essai")
    ignorer_collisions = "--ignorer-collisions" in args
    if ignorer_collisions: args.remove("--ignorer-collisions")
    sql_path = os.path.join(BASE, "import.sql")
    etat_path = os.path.join(BASE, "installe.json")
    if "--sql" in args:
        i = args.index("--sql"); sql_path = args[i + 1]; del args[i:i + 2]
    if "--etat" in args:
        i = args.index("--etat"); etat_path = args[i + 1]; del args[i:i + 2]
    compte = None
    if "--compte" in args:
        i = args.index("--compte"); compte = int(args[i + 1]); del args[i:i + 2]
    compte_nom = None
    if "--compte-nom" in args:
        i = args.index("--compte-nom"); compte_nom = args[i + 1]; del args[i:i + 2]
    src = args[0] if args else "export.json"
    if compte is None and compte_nom is not None:
        r, _, _ = charger_db("SELECT guid FROM starloco_login.world_accounts WHERE account="
                             + sql_lit(compte_nom) + " LIMIT 1")
        r = r.strip()
        if not r.isdigit():
            sys.exit(f"Compte introuvable : {compte_nom!r}. Cree-le d'abord (ou verifie le nom).")
        compte = int(r)
        print(f"Compte '{compte_nom}' -> guid {compte}")
    if compte is None:
        sys.exit("Donner --compte <guid> ou --compte-nom <nom>")
    chemin_src = src if os.path.exists(src) else os.path.join(BASE, src)
    data = json.load(open(chemin_src, encoding="utf-8"))

    # collision de noms (les noms de persos sont uniques sur le serveur) : on s'arrete AVANT d'ecrire
    noms = [p["nom"] for p in data["personnages"] if p.get("nom")]
    if noms and not ignorer_collisions:
        liste = ",".join(sql_lit(n) for n in noms)
        dup, _, _ = charger_db(f"SELECT name FROM starloco_login.world_players WHERE name IN ({liste})")
        dup = [x for x in dup.split("\n") if x.strip()]
        if dup:
            print("STOP : ces noms de persos existent deja sur le serveur :")
            for n in dup:
                print("   - " + n)
            print("Rien n'a ete importe. Renomme/supprime ces persos cote serveur,")
            print("ou relance avec --ignorer-collisions (deconseille : l'INSERT echouerait sur un doublon).")
            sys.exit(2)

    # templates existants
    existants, _, _ = charger_db("SELECT id FROM starloco_game.item_template")
    existants = set(int(x) for x in existants.split("\n") if x.strip())
    # etat banque avant (pour annuler)
    bq, _, _ = charger_db(f"SELECT kamas,items FROM starloco_game.banks WHERE id={compte}")
    if bq:
        k, it = (bq.split("\t") + [""])[:2]
        bank_before = {"kamas": int(k or 0), "items": it}
        bank_existe = True
    else:
        bank_before, bank_existe = {"kamas": 0, "items": ""}, False

    sql = ["SET NAMES utf8;", "START TRANSACTION;"]
    # IDs dynamiques : MAX+1 (jamais en collision avec l'existant ni entre comptes importes)
    mo, _, _ = charger_db("SELECT COALESCE(MAX(id),0) FROM starloco_login.world_objects")
    mp, _, _ = charger_db("SELECT COALESCE(MAX(id),0) FROM starloco_login.world_players")
    obj_id = max(OBJ_ID_START, int(mo.strip() or 0) + 1)
    pid = max(PLAYER_ID_START, int(mp.strip() or 0) + 1)
    object_ids, player_ids, templates_crees = [], [], []
    tmpls_vus = set()
    # sorts par classe (repli pour les heros sans SL)
    sorts_actif = None
    for p in data["personnages"]:
        if p.get("sorts"):
            sorts_actif = convertir_sorts(p["sorts"]); break
    sorts_actif = sorts_actif or "161;1;"

    def inserer_objets(liste):
        nonlocal obj_id
        ids = []
        for o in liste:
            t = o["template"]
            tmpls_vus.add(t)
            sql.append(
                f"INSERT INTO starloco_login.world_objects (id,template,quantity,position,stats,puit) "
                f"VALUES ({obj_id},{t},{o['quantite']},{o['position']},{sql_lit(o['jets'])},0);")
            ids.append(obj_id)
            object_ids.append(obj_id)
            obj_id += 1
        return ids

    # personnages
    for p in data["personnages"]:
        ids = inserer_objets(p["objets"])
        objets_col = "".join(f"{i}|" for i in ids)
        sorts = convertir_sorts(p["sorts"]) if p.get("sorts") else sorts_actif
        classe = p["classe"]
        try:
            gfx = int(p["gfx"]); sexe = gfx % 10 if gfx >= 10 else 0
        except (ValueError, TypeError):
            gfx = classe * 10; sexe = 0
        kamas = p["kamas"] or 0
        xp = valeur_as(p.get("as_brut"), 0)
        capital = valeur_as(p.get("as_brut"), 2)
        spellboost = valeur_as(p.get("as_brut"), 3)
        vita, forc, sage, inte, chan, agil = stats_investies(p.get("as_brut"))
        c1, c2, c3 = (int(c, 16) if c and re.fullmatch(r"-?[0-9a-f]+", c) else -1 for c in p["couleurs"])
        sql.append(
            "INSERT INTO starloco_login.world_players "
            "(id,name,account,groupe,sexe,class,color1,color2,color3,kamas,spellboost,capital,"
            "vitalite,`force`,sagesse,intelligence,chance,agilite,"
            "energy,level,xp,size,gfx,spells,objets,storeObjets,map,cell,savepos,zaaps,server,pdvper,morphMode) VALUES "
            f"({pid},{sql_lit(p['nom'])},{compte},0,{sexe},{classe},{c1},{c2},{c3},{kamas},"
            f"{spellboost},{capital},{vita},{forc},{sage},{inte},{chan},{agil},"
            f"10000,{p['niveau']},{xp},100,{gfx},{sql_lit(sorts)},"
            f"{sql_lit(objets_col)},'',{MAP},{CELL},{sql_lit(SAVEPOS)},{sql_lit(ZAAPS_ALL)},{SERVER},100,'0;0');")
        player_ids.append(pid)
        pid += 1

    # banque (compte) : on FUSIONNE (on n'ecrase jamais ce qui est deja dans la banque du compte)
    ids_bank = inserer_objets(data["banque"])
    ajout_kamas = data.get("banque_kamas") or 0
    if bank_existe:
        items_fusion = (bank_before["items"] or "") + "".join(f"{i}|" for i in ids_bank)
        kamas_fusion = (bank_before["kamas"] or 0) + ajout_kamas
        sql.append(f"UPDATE starloco_game.banks SET kamas={kamas_fusion}, items={sql_lit(items_fusion)} WHERE id={compte};")
        bank_kamas = kamas_fusion
    else:
        items_fusion = "".join(f"{i}|" for i in ids_bank)
        sql.append(f"INSERT INTO starloco_game.banks (id,kamas,items) VALUES ({compte},{ajout_kamas},{sql_lit(items_fusion)});")
        bank_kamas = ajout_kamas

    # objets manquants -> item_template
    manquants = sorted(t for t in tmpls_vus if t not in existants)
    for t in manquants:
        nom, typ, niv = MISSING.get(t, (f"Objet Abrak {t}", 0, 1))
        sql.append(
            f"INSERT IGNORE INTO starloco_game.item_template (id,type,name,level,statsTemplate,pod,panoplie,prix) "
            f"VALUES ({t},{typ},{sql_lit(nom)},{niv},'',1,-1,0);")
        templates_crees.append(t)

    sql.append("COMMIT;")
    chemin = sql_path
    os.makedirs(os.path.dirname(os.path.abspath(chemin)), exist_ok=True)
    open(chemin, "w", encoding="utf-8").write("\n".join(sql) + "\n")

    # fiche d'annulation
    installe = {"compte": compte, "object_ids": object_ids, "player_ids": player_ids,
                "bank_before": bank_before if bank_existe else None,
                "bank_cree": not bank_existe, "templates_crees": templates_crees}
    os.makedirs(os.path.dirname(os.path.abspath(etat_path)), exist_ok=True)
    json.dump(installe, open(etat_path, "w", encoding="utf-8"), indent=1)

    print(f"Compte cible : {compte}")
    print(f"Personnages : {len(player_ids)}  | objets crees : {len(object_ids)} "
          f"(persos+banque) | banque : {len(ids_bank)} obj, {bank_kamas} kamas")
    print(f"Objets manquants crees en item_template : {len(templates_crees)} -> {templates_crees}")
    print(f"SQL : {chemin}")
    if essai:
        print("MODE ESSAI : rien ecrit en base.")
        return
    rc, err = appliquer_sql(chemin)
    if rc == 0:
        print("IMPORT APPLIQUE. Annuler : python -I importer.py --annuler installe.json")
    else:
        print(f"ERREUR (transaction annulee) : {err}")

if __name__ == "__main__":
    main()
