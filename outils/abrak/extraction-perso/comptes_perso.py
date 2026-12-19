# -*- coding: utf-8 -*-
"""Cree un compte par personnage importe et reaffecte chaque perso a son compte.
Mot de passe commun. Hachage StarLoco = SHA-512( hex( MD5(mdp) ) ) (cf Creer-compte.ps1).
La banque va sur le compte du perso principal (Perso1).

  python -I comptes_perso.py [--mdp MOT_DE_PASSE] [--essai]
  python -I comptes_perso.py --annuler            (defait comptes + reaffectation + banque)

SERVEUR DE JEU ARRETE obligatoire (il tient les persos en memoire sinon).
"""
import os, json, sys, hashlib, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
CNF = r"C:/DofusLocal/secrets/client-starloco.cnf"
MARIADB = r"C:/DofusLocal/outils/mariadb/bin/mariadb.exe"
GUID_START = 100
INSTALLE = os.path.join(BASE, "installe.json")
UNDO = os.path.join(BASE, "comptes_installe.json")

def hash_pass(mdp):
    md5 = hashlib.md5(mdp.encode("utf-8")).hexdigest()
    return hashlib.sha512(md5.encode("ascii")).hexdigest()

def db(req):
    r = subprocess.run([MARIADB, f"--defaults-extra-file={CNF}", "-N", "-B", "-e", req],
                       capture_output=True, text=True)
    return r.stdout.strip(), r.returncode, r.stderr

def appliquer(path):
    with open(path, encoding="utf-8") as f:
        r = subprocess.run([MARIADB, f"--defaults-extra-file={CNF}"], stdin=f,
                           capture_output=True, text=True)
    return r.returncode, r.stderr

def esc(s): return s.replace("\\", "\\\\").replace("'", "\\'")
def lit(s): return "'" + esc(s) + "'"

def annuler():
    u = json.load(open(UNDO, encoding="utf-8"))
    sql = []
    # remettre les persos sur le compte d'origine
    ids = ",".join(str(p) for p in u["player_ids"])
    sql.append(f"UPDATE starloco_login.world_players SET account={u['compte_origine']} WHERE id IN ({ids});")
    # remettre la banque sur le compte d'origine
    b = u["bank_origine"]
    sql.append(f"UPDATE starloco_game.banks SET kamas={b['kamas']}, items={lit(b['items'])} WHERE id={u['compte_origine']};")
    if u.get("bank_guid"):
        sql.append(f"DELETE FROM starloco_game.banks WHERE id={u['bank_guid']};")
    # supprimer les comptes crees
    if u["guids"]:
        sql.append(f"DELETE FROM starloco_login.world_accounts WHERE guid IN ({','.join(map(str,u['guids']))});")
    f = os.path.join(BASE, "comptes_annuler.sql")
    open(f, "w", encoding="utf-8").write("\n".join(sql) + "\n")
    rc, err = appliquer(f)
    print("Annulation comptes OK." if rc == 0 else f"ERREUR : {err}")

def main():
    args = list(sys.argv[1:])
    if "--annuler" in args:
        annuler(); return
    essai = "--essai" in args
    if essai: args.remove("--essai")
    mdp = "MOT_DE_PASSE"
    if "--mdp" in args:
        i = args.index("--mdp"); mdp = args[i+1]; del args[i:i+2]

    inst = json.load(open(INSTALLE, encoding="utf-8"))
    compte_origine = inst["compte"]
    player_ids = inst["player_ids"]
    # persos importes (id, nom) dans l'ordre
    rows, _, _ = db(f"SELECT id,name FROM starloco_login.world_players WHERE id IN ({','.join(map(str,player_ids))}) ORDER BY id")
    persos = [tuple(r.split("\t")) for r in rows.split("\n") if r.strip()]
    if not persos:
        sys.exit("Aucun perso importe trouve (installe.json ?).")

    ph = hash_pass(mdp)
    # banque actuelle (sur compte_origine) a deplacer
    bq, _, _ = db(f"SELECT kamas,items FROM starloco_game.banks WHERE id={compte_origine}")
    kb, ib = (bq.split("\t") + ["", ""])[:2] if bq else ("0", "")
    bank_origine = {"kamas": int(kb or 0), "items": ib}

    sql = ["SET NAMES utf8;", "START TRANSACTION;"]
    guid = GUID_START
    guids, mapping = [], []
    rozi_guid = None
    for pid, nom in persos:
        sql.append("INSERT INTO starloco_login.world_accounts (guid,account,pass,pseudo,logged,lastIP) "
                   f"VALUES ({guid},{lit(nom)},{lit(ph)},{lit(nom)},0,'127.0.0.1');")
        sql.append(f"UPDATE starloco_login.world_players SET account={guid} WHERE id={pid};")
        if nom == "Perso1":
            rozi_guid = guid
        guids.append(guid); mapping.append({"perso": nom, "id": int(pid), "compte": nom, "guid": guid})
        guid += 1
    if rozi_guid is None:
        rozi_guid = guids[0]  # repli : 1er perso

    # deplacer la banque vers le compte de Perso1, vider celle du compte d'origine
    bank_guid = None
    if bank_origine["items"] or bank_origine["kamas"]:
        sql.append(f"INSERT INTO starloco_game.banks (id,kamas,items) VALUES ({rozi_guid},{bank_origine['kamas']},{lit(bank_origine['items'])}) "
                   f"ON DUPLICATE KEY UPDATE kamas=VALUES(kamas), items=VALUES(items);")
        sql.append(f"UPDATE starloco_game.banks SET kamas=0, items='' WHERE id={compte_origine};")
        bank_guid = rozi_guid
    sql.append("COMMIT;")

    path = os.path.join(BASE, "comptes.sql")
    open(path, "w", encoding="utf-8").write("\n".join(sql) + "\n")
    json.dump({"compte_origine": compte_origine, "player_ids": player_ids, "guids": guids,
               "bank_origine": bank_origine, "bank_guid": bank_guid, "mapping": mapping},
              open(UNDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"Comptes a creer (mdp commun '{mdp}') :")
    for m in mapping:
        tag = "  <= BANQUE" if m["guid"] == rozi_guid and bank_guid else ""
        print(f"  compte '{m['compte']}' (guid {m['guid']}) -> perso {m['perso']} (id {m['id']}){tag}")
    print(f"SQL : {path}")
    if essai:
        print("MODE ESSAI : rien ecrit."); return
    # garde-fou : serveur arrete
    import socket
    s = socket.socket(); s.settimeout(0.5)
    if s.connect_ex(("127.0.0.1", 5555)) == 0:
        s.close(); sys.exit("STOP : le serveur de jeu ecoute sur 5555. Arrete-le (Arreter-StarLoco.bat) avant d'appliquer.")
    s.close()
    rc, err = appliquer(path)
    print("COMPTES CREES + PERSOS REAFFECTES." if rc == 0 else f"ERREUR (annulee) : {err}")
    if rc == 0:
        print("Annuler : python -I comptes_perso.py --annuler")

if __name__ == "__main__":
    main()
