# -*- coding: utf-8 -*-
"""Construit un rapport lisible a partir de export.json + noms.tsv (id<TAB>nom).
Usage : python -I rapport.py [export.json]"""
import json, sys, os

CLASSES = {1:"Feca",2:"Osamodas",3:"Enutrof",4:"Sram",5:"Xelor",6:"Ecaflip",
           7:"Eniripsa",8:"Iop",9:"Cra",10:"Sadida",11:"Sacrieur",12:"Pandawa"}
POS = {0:"Amulette",1:"Arme",2:"Anneau",3:"Ceinture",4:"Anneau",5:"Bottes",
       6:"Coiffe",7:"Cape",8:"Familier/Monture",9:"Dofus",10:"Dofus",11:"Dofus",
       12:"Dofus",13:"Dofus",14:"Dofus",15:"Bouclier",25:"Monture"}

src = sys.argv[1] if len(sys.argv) > 1 else "export.json"
data = json.load(open(src, encoding="utf-8"))
noms = {}
if os.path.exists("noms.tsv"):
    for l in open("noms.tsv", encoding="utf-8"):
        if "\t" in l:
            i, n = l.rstrip("\n").split("\t", 1)
            noms[int(i)] = n

def nom(t):
    return noms.get(t, f"(ABSENT du serveur #{t})")

out = []
tmpls_abs = set()
# objets absents du serveur : calcul sur TOUT (pas seulement l'affichage)
for p in data["personnages"]:
    for o in p["objets"]:
        if o["template"] not in noms: tmpls_abs.add(o["template"])
for o in data["banque"]:
    if o["template"] not in noms: tmpls_abs.add(o["template"])
for p in data["personnages"]:
    cl = CLASSES.get(p['classe'], f"classe {p['classe']}")
    out.append(f"=== {p['nom']}  —  niveau {p['niveau']}, {cl}  [{p.get('source','')}] ===")
    out.append(f"    kamas : {p['kamas']:,}".replace(",", " ") if p['kamas'] is not None else "    kamas : ?")
    out.append(f"    couleurs : {p['couleurs']}   sorts : {'oui' if p['sorts'] else 'non'}")
    eq = [o for o in p["objets"] if o["position"] >= 0]
    inv = [o for o in p["objets"] if o["position"] < 0]
    out.append(f"    --- Equipement ({len(eq)}) ---")
    for o in sorted(eq, key=lambda x: x["position"]):
        if o["template"] not in noms: tmpls_abs.add(o["template"])
        slot = POS.get(o["position"], f"pos{o['position']}")
        out.append(f"      [{slot:16}] {nom(o['template'])}")
        if o["jets"]:
            out.append(f"                         jets: {o['jets']}")
    out.append(f"    --- Inventaire ({len(inv)} objets) ---")
    for o in sorted(inv, key=lambda x: -x["quantite"])[:12]:
        if o["template"] not in noms: tmpls_abs.add(o["template"])
        out.append(f"      x{o['quantite']:<5} {nom(o['template'])}")
    if len(inv) > 12:
        out.append(f"      ... et {len(inv)-12} autres")
    out.append("")

b = data["banque"]
out.append(f"=== BANQUE DU COMPTE : {len(b)} objets ===")
for o in sorted(b, key=lambda x: -x["quantite"])[:20]:
    if o["template"] not in noms: tmpls_abs.add(o["template"])
    out.append(f"      x{o['quantite']:<6} {nom(o['template'])}")
if len(b) > 20:
    out.append(f"      ... et {len(b)-20} autres")
out.append("")

out.append(f"=== OBJETS ABSENTS DU SERVEUR (a creer) : {len(tmpls_abs)} ===")
out.append("    templates : " + ", ".join(str(t) for t in sorted(tmpls_abs)))

txt = "\n".join(out)
open("rapport.txt", "w", encoding="utf-8").write(txt)
print(txt)
