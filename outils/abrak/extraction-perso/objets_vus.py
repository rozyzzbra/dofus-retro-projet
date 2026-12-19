# -*- coding: utf-8 -*-
"""Extrait les objets VUS dans les logs mais que le joueur ne possede pas :
objets lies dans le chat (cMK) et annonces de marche (EHl), avec leurs jets exacts.

cMK:|id|nom|message|template(hex)!jets!template2(hex)!jets2!...    (jets = format StarLoco)

  python -I objets_vus.py [dossier_logs] [--sortie objets_vus.json]
Compare a export.json (objets du joueur) pour ne garder que ceux qu'il n'a pas.
"""
import os, re, json, sys, glob

def dossier_defaut():
    return os.path.join(os.environ.get("APPDATA", ""), "Godot", "app_userdata", "Abrak Retro", "logs")

BASE = os.path.dirname(os.path.abspath(__file__))
RX_RECU = re.compile(r"<< (.*)$")
TMPL = re.compile(r"^[0-9a-f]{1,5}$")

def parse_liens(data):
    """data = 'tmplHex!jets!tmplHex!jets...' -> [(template_dec, jets), ...]."""
    out = []
    bouts = data.split("!")
    i = 0
    while i + 1 < len(bouts):
        th = bouts[i].strip()
        if TMPL.fullmatch(th):
            try:
                out.append((int(th, 16), bouts[i + 1].strip().rstrip(",")))
            except ValueError:
                pass
            i += 2
        else:
            i += 1
    return out

def main():
    args = list(sys.argv[1:])
    sortie = "objets_vus.json"
    if "--sortie" in args:
        i = args.index("--sortie"); sortie = args[i + 1]; del args[i:i + 2]
    dossier = args[0] if args else dossier_defaut()

    vus = {}  # template -> set de chaines de jets
    for f in glob.glob(os.path.join(dossier, "*.log")):
        for l in open(f, encoding="utf-8", errors="replace"):
            m = RX_RECU.search(l)
            if not m:
                continue
            msg = m.group(1)
            if msg.startswith("cMK"):
                champs = msg.split("|")
                if len(champs) < 5:
                    continue
                data = "|".join(champs[4:])
                for t, jets in parse_liens(data):
                    vus.setdefault(t, set()).add(jets)
            elif msg.startswith("EHl") or msg.startswith("EHL"):
                for t, jets in parse_liens(msg):
                    vus.setdefault(t, set()).add(jets)

    # objets deja possedes par le joueur
    possede = set()
    p = os.path.join(BASE, "export.json")
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        for c in d["personnages"]:
            possede |= {o["template"] for o in c["objets"]}
        possede |= {o["template"] for o in d["banque"]}

    nouveaux = {t: sorted(j) for t, j in vus.items() if t not in possede}
    res = [{"template": t, "variantes_jets": v} for t, v in sorted(nouveaux.items())]
    json.dump(res, open(os.path.join(BASE, sortie), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"Objets vus (chat+marche) : {len(vus)}  | pas a toi : {len(nouveaux)}")
    with open(os.path.join(BASE, "objets_vus_templates.txt"), "w") as f:
        f.write(",".join(str(t) for t in sorted(nouveaux)))
    print("Export :", os.path.join(BASE, sortie))

if __name__ == "__main__":
    main()
