package org.starloco.locos.fight.ia.type.boss;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.type.IA2;
import org.starloco.locos.fight.ia.util.AStarPathFinding;
import org.starloco.locos.fight.spells.Spell;

import java.util.List;

/**
 * Abrak IA : les 4 Tynrils (1072, 1085, 1086, 1087). A chaque tour, une seule cible :
 * 1. la rejoindre : a pied si possible, sinon Forque (1060) avec l'allie le mieux place (jamais pour s'en eloigner) ;
 * 2. Hiffe (1058, enleve ses resistances) AVANT Helse (1059, le gros coup au contact).
 * Ensuite IA2 utilise ce qui reste (Hiffe sur un autre ennemi, Bisouille si personne a frapper).
 */
public class IATynril extends IA2 {

    private static final int HIFFE = 1058, HELSE = 1059, FORQUE = 1060, TREVE = 4163, MAX_ACTIONS = 10;

    private int actions = 0;
    private boolean fini = false, echange = false, affaibli = false, treve = false;
    private Fighter cible = null;

    public IATynril(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
        this.friendBuffs.clear(); // Forque est jouee ici, plus au hasard par IA2
    }

    @Override
    public void run() {
        if (!fini) {
            try {
                if (actions++ < MAX_ACTIONS && agir()) return;
            } catch (Throwable ignored) { }
            fini = true;
            this.flag = 1; // IA2 : pas d'invocation, il commence a son etape 1
        }
        super.run();
    }

    /** Une action ; false quand il n'y a plus rien d'utile a faire. */
    private boolean agir() {
        if (fighter.getCell() == null) return false;
        if (!treve) { // Treve (sort Abrak 4163) : lancee sur lui-meme en debut de tour quand elle est disponible
            treve = true;
            final Spell.SortStats t = sort(TREVE);
            if (t != null && fight.canCastSpell1(fighter, t, fighter.getCell(), -1) && lancer(t, fighter.getCell())) return true;
        }
        if (!ennemi(cible)) {
            cible = choisirCible();
            affaibli = false;
        }
        if (cible == null) return false;

        final Spell.SortStats helse = sort(HELSE);
        final boolean contact = PathFinding.isNextTo(fight.getMap(), fighter.getCell().getId(), cible.getCell().getId());
        if (!contact && peutLancer(helse)) {
            final int pm = fighter.getCurPm(fight), dist = distance(fighter, cible);
            if (dist - 1 <= pm && marcher()) return true;
            if (!echange && echanger(dist)) return true;
            if (marcher()) return true;
        }
        if (!affaibli) {
            affaibli = true;
            if (lancer(sort(HIFFE), cible.getCell())) return true;
        }
        return contact && lancer(helse, cible.getCell());
    }

    private boolean marcher() {
        if (fighter.getCurPm(fight) <= 0 || !get().moveToAttack(fight, fighter, cible, null)) return false;
        setNextParams(-1, this.count + 1, 1250);
        return true;
    }

    /** Forque avec l'allie le plus proche de la cible, seulement si on y gagne au moins 2 cases et qu'il reste assez de PA pour frapper. */
    private boolean echanger(int dist) {
        final Spell.SortStats forque = sort(FORQUE), helse = sort(HELSE), hiffe = sort(HIFFE);
        if (forque == null || helse == null) return false;
        if (fight.getCurFighterPa() < forque.getPACost() + helse.getPACost() + (hiffe == null ? 0 : hiffe.getPACost())) return false;
        Fighter meilleur = null;
        int min = dist - 1;
        for (Fighter f : fight.getFighters(3)) {
            if (f == null || f == fighter || f.isDead() || f.getCell() == null || f.getTeam() != fighter.getTeam()) continue;
            final int d = distance(f, cible);
            if (d < min) {
                min = d;
                meilleur = f;
            }
        }
        if (meilleur == null || !lancer(forque, meilleur.getCell())) return false;
        echange = true;
        return true;
    }

    /** Parmi les ennemis atteignables ce tour : le plus faible ; sinon le plus proche d'un des Tynrils. */
    private Fighter choisirCible() {
        Fighter faible = null, proche = null;
        int min = Integer.MAX_VALUE;
        final int portee = fighter.getCurPm(fight) + 1;
        for (int passe = 0; passe < 2 && proche == null; passe++) { // passe 0 : vrais combattants, passe 1 : invocations aussi
            for (Fighter e : fight.getFighters(3)) {
                if (!ennemi(e) || passe == 0 && e.isInvocation()) continue;
                int d = distance(fighter, e);
                for (Fighter f : fight.getFighters(3))
                    if (f != null && !f.isDead() && f.getCell() != null && f.getTeam() == fighter.getTeam()) d = Math.min(d, distance(f, e));
                if (d < min) {
                    min = d;
                    proche = e;
                }
                if (d <= portee && (faible == null || e.getPdv() < faible.getPdv())) faible = e;
            }
        }
        return faible != null ? faible : proche;
    }

    private boolean ennemi(Fighter f) {
        return f != null && !f.isDead() && !f.isHidden() && f.getCell() != null && f.getTeam() != fighter.getTeam();
    }

    private boolean peutLancer(Spell.SortStats s) {
        return s != null && fight.canLaunchSpell(fighter, s, cible.getCell());
    }

    private boolean lancer(Spell.SortStats s, GameCase cell) {
        if (s == null || cell == null || fight.getCurFighterPa() < s.getPACost()) return false;
        if (fight.tryCastSpell(fighter, s, cell.getId()) != 0) return false;
        setNextParams(-1, this.count + 1, s.getSpell().getDuration());
        return true;
    }

    private Spell.SortStats sort(int id) {
        return fighter.getMob() == null ? null : fighter.getMob().getSpells().get(id);
    }

    /** Nombre de pas jusqu'a la cible, murs et combattants compris (getDistanceBetweenTwoCase est faux hors alignement). */
    private int distance(Fighter a, Fighter b) {
        final int c1 = a.getCell().getId(), c2 = b.getCell().getId();
        if (PathFinding.isNextTo(fight.getMap(), c1, c2)) return 1;
        final List<GameCase> chemin = new AStarPathFinding(fight, c1, c2).getShortestPath();
        if (chemin == null || chemin.isEmpty() || chemin.get(chemin.size() - 1).getId() != c2)
            return 100 + PathFinding.getDistanceBetween(fight.getMap(), c1, c2);
        return chemin.size();
    }
}
