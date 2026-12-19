# -*- coding: utf-8 -*-
"""Extraction de personnages Abrak (dont mode heros) depuis le journal client.

Le client Abrak ecrit EN CLAIR tout ce qu'il recoit du serveur dans
    %APPDATA%\\Godot\\app_userdata\\Abrak Retro\\logs\\*.log
en lignes `[net ...] << MESSAGE`. On n'utilise QUE les lignes `<<` (recues).
Les lignes `>>` (envoyees, contiennent le jeton de connexion) ne sont JAMAIS lues.

Messages :
  ASK|id|nom|niv|classe|sexe|gfx|c1|c2|c3|obj;obj;...   perso ACTIF + inventaire
  NLK+id;nom;niv;gfx;classe;c1;c2;c3;apparence;...;obj_obj_..._obj;kamas;...   HEROS + inventaire
  As...|kamas|...|niv|idPerso|...                        kamas, associe par id
  SL  spellId~niv~pos;...                                barre de sorts (perso actif)
  ECK<t>                                                 ouverture d'un echange (t=type)
  ELO guid~tmpl~qte~pos~jets;...;G<kamas>                contenu d'un coffre (banque si ECK5)

Objet (meme format partout) : guid~template(hex)~qte(hex)~pos(hex|vide)~jets
  template/qte : hexa -> decimal ; pos vide -> -1 (inventaire) ; jets copies tels quels
  (format jets = world_objects.stats de StarLoco).
Separateur d'objets : ASK/ELO = ';' , NLK = '_'.

Usage : python -I extraire.py [dossier_logs] [--sortie export.json]
"""
import os, re, json, sys, glob

TRUNC = 22000          # alerte troncature possible au-dela
BANQUE_ECK = "5"       # type d'echange = banque (ECK5) ; coffres maison/malle = autres

def dossier_logs_defaut():
    return os.path.join(os.environ.get("APPDATA", ""), "Godot", "app_userdata", "Abrak Retro", "logs")

RE_RECU = re.compile(r"<< (.*)$")

def parse_objet(tok):
    p = tok.split("~")
    if len(p) < 4:
        return None
    tmpl_hex, qte_hex, pos = p[1], p[2], p[3]
    jets = p[4] if len(p) >= 5 else ""
    try:
        template = int(tmpl_hex, 16)
    except ValueError:
        return None
    try:
        qte = int(qte_hex, 16) if qte_hex else 1
    except ValueError:
        qte = 1
    position = -1 if pos in ("", "-1") else (int(pos, 16) if re.fullmatch(r"[0-9a-f]+", pos) else -1)
    return {"template": template, "quantite": qte, "position": position, "jets": jets.rstrip(",")}

def objets_depuis(blob, sep):
    res = []
    for tok in blob.split(sep):
        tok = tok.strip()
        if "~" not in tok:
            continue
        o = parse_objet(tok)
        if o:
            res.append(o)
    return res

def nouveau_perso(pid, nom, niveau, classe, sexe, gfx, couleurs):
    return {"id": pid, "nom": nom, "niveau": niveau, "classe": classe, "sexe": sexe,
            "gfx": gfx, "couleurs": couleurs, "kamas": None, "sorts": None,
            "as_brut": None, "source": None, "objets": []}

def main():
    args = list(sys.argv[1:])
    sortie = "export.json"
    if "--sortie" in args:
        i = args.index("--sortie"); sortie = args[i + 1]; del args[i:i + 2]
    dossier = args[0] if args else dossier_logs_defaut()
    if not os.path.isdir(dossier):
        sys.exit(f"Dossier de logs introuvable : {dossier}")

    persos = {}            # id -> perso (le plus recent gagne)
    banque = []
    banque_kamas = None
    as_en_attente = []     # (kamas, ids, brut) rencontres avant le perso
    sorts_heros = {}       # idAbrak -> barre de sorts du heros (message Nh), dernier gagnant
    dernier_ask_id = None
    dernier_eck = None
    alertes = []

    fichiers = sorted(f for f in glob.glob(os.path.join(dossier, "*.log"))
                      if os.path.basename(f) != "godot.log")
    courant = os.path.join(dossier, "godot.log")
    if os.path.exists(courant):
        fichiers.append(courant)   # session courante en dernier (la plus recente)

    def appliquer_as(kamas, ids, brut):
        for pid in ids:
            if pid in persos:
                if kamas is not None:
                    persos[pid]["kamas"] = kamas
                persos[pid]["as_brut"] = brut
                return True
        return False

    for fichier in fichiers:
        try:
            lignes = open(fichier, encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        for ligne in lignes:
            m = RE_RECU.search(ligne)
            if not m:
                continue
            msg = m.group(1)
            if len(msg) >= TRUNC and msg[:3] in ("ASK", "NLK", "ELO", "EL"):
                alertes.append(f"paquet d'objets >= {TRUNC} car. (troncature possible) : {msg[:20]}...")

            if msg.startswith("ASK|"):
                c = msg[4:].split("|")
                if len(c) >= 10:
                    pid = int(c[0])
                    p = nouveau_perso(pid, c[1], int(c[2]), int(c[3]), int(c[4]), c[5], [c[6], c[7], c[8]])
                    p["source"] = "actif(ASK)"
                    p["objets"] = objets_depuis("|".join(c[9:]), ";")
                    persos[pid] = p
                    dernier_ask_id = pid

            elif msg.startswith("NLK+"):
                c = msg[4:].split(";")
                if len(c) >= 9:
                    try:
                        pid = int(c[0])
                    except ValueError:
                        continue
                    p = nouveau_perso(pid, c[1], int(c[2]), int(c[4]), None, c[3], [c[5], c[6], c[7]])
                    p["source"] = "heros(NLK)"
                    # le bloc d'objets est le 1er champ contenant '~' (objets separes par '_')
                    for champ in c[8:]:
                        if "~" in champ:
                            p["objets"] = objets_depuis(champ, "_")
                            break
                    persos[pid] = p

            elif msg.startswith("As"):
                champs = msg[2:].split("|")
                kamas = None
                if len(champs) >= 2 and champs[1].lstrip("-").isdigit():
                    kamas = int(champs[1])
                ids = [int(x) for x in champs if x.isdigit()]
                if not appliquer_as(kamas, ids, msg[2:]):
                    as_en_attente.append((kamas, ids, msg[2:]))

            elif msg.startswith("Nh"):
                # barre de sorts d'un heros : Nh<idAbrak>|id~niv~pos;... (meme format que SL)
                corps = msg[2:]
                if "|" in corps:
                    idstr, body = corps.split("|", 1)
                    try:
                        sorts_heros[int(idstr)] = body
                    except ValueError:
                        pass

            elif msg.startswith("SL"):
                if dernier_ask_id in persos:
                    persos[dernier_ask_id]["sorts"] = msg[2:]

            elif msg.startswith("ECK"):
                dernier_eck = msg[3:4]   # chiffre du type d'echange

            elif msg.startswith("ELO") or (msg.startswith("EL") and "~" in msg):
                corps = msg[2:]
                trailer = re.search(r"G(\d+)\s*$", corps)
                complet = trailer is not None
                if not complet:
                    alertes.append("ELO sans trailer G<kamas> : contenu peut-etre tronque")
                objs = objets_depuis(re.sub(r"G\d+\s*$", "", corps), ";")
                if objs and (dernier_eck in (None, BANQUE_ECK)):
                    banque = objs
                    banque_kamas = int(trailer.group(1)) if trailer else banque_kamas
                elif objs:
                    alertes.append(f"coffre ignore (echange type {dernier_eck}, pas la banque) : {len(objs)} obj")

        # fin de fichier : retenter les As en attente contre les persos connus
        for kamas, ids, brut in as_en_attente:
            appliquer_as(kamas, ids, brut)
        as_en_attente.clear()

    # sorts propres a chaque heros (message Nh) : ne pas ecraser le SL du perso actif
    for p in persos.values():
        if not p.get("sorts") and p["id"] in sorts_heros:
            p["sorts"] = sorts_heros[p["id"]]

    resultat = {"source": dossier, "personnages": list(persos.values()),
                "banque": banque, "banque_kamas": banque_kamas, "alertes": alertes}
    with open(sortie, "w", encoding="utf-8") as f:
        json.dump(resultat, f, ensure_ascii=False, indent=1)

    print(f"Logs lus depuis : {dossier}")
    print(f"Personnages : {len(persos)}")
    for p in sorted(persos.values(), key=lambda x: x["id"]):
        eq = sum(1 for o in p["objets"] if o["position"] >= 0)
        inv = sum(1 for o in p["objets"] if o["position"] < 0)
        print(f"  - {p['nom']:14} niv {p['niveau']:<3} classe {p['classe']:<2} [{p['source']}]  "
              f"kamas={p['kamas']}  equipes={eq} inventaire={inv}")
    print(f"Banque (compte) : {len(banque)} objets, kamas={banque_kamas}")
    if alertes:
        print("ALERTES :")
        for a in dict.fromkeys(alertes):
            print("  ! " + a)
    tmpls = {o["template"] for p in persos.values() for o in p["objets"]} | {o["template"] for o in banque}
    with open(os.path.splitext(sortie)[0] + "_templates.txt", "w") as f:
        f.write(",".join(str(t) for t in sorted(tmpls)))
    print(f"Templates uniques : {len(tmpls)}")
    print(f"Export : {os.path.abspath(sortie)}")

if __name__ == "__main__":
    main()
