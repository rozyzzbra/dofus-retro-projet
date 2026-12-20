package org.starloco.locos.fight.ia.util.newia;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractEasyIA;
import org.starloco.locos.fight.ia.util.AStarPathFinding;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.ia.util.newia.action.AttackAction;
import org.starloco.locos.fight.ia.util.newia.action.MoveAction;
import org.starloco.locos.fight.ia.util.newia.action.IAAction;
import org.starloco.locos.fight.spells.Spell;
import org.starloco.locos.fight.spells.SpellEffect;
import org.starloco.locos.kernel.Constant;

import java.util.*;

/**
 * Created by Locos on 28/04/2018.
 */
public class AttackFighterMind extends FighterMind {

    public AttackFighterMind(AbstractEasyIA ia) {
        super(ia);

        boolean attackInvocation = ia.getFighter().getMob().getTemplate().getId() == 676;

        for(Fighter target : attackInvocation ? this.getInvocations() : this.getEnemies(true)) {
            final FighterCase cas = new FighterCase(target, null, new LinkedList<>());
            final GameCase cell = cas.getFighterCell();
            if(cell == null) continue;
            final AStarPathFinding aStar = new AStarPathFinding(ia.getFight(), ia.getFighter().getCell().getId(), cell.getId());

            for(Spell.SortStats spell : ia.getAttacksSpells()) {
                if(spell.getEffects().stream().filter(effect -> effect.getEffectID() == 6).count() == 1 && !org.starloco.locos.fight.Declencheurs.attaqueQuiAttire(spell.getSpellID()))
                    if(aStar.getShortestPath().size() - 1 <= ia.getFighter().getCurPm(ia.getFight()))
                        continue;
                if (spell.getEffects().stream().filter(effect -> effect.getEffectID() == 4).count() == 1 || ia.getFight().canLaunchSpell(ia.getFighter(), spell, target.getCell()))
                    cas.getSortedSpells().addLast(spell);
            }

            cas.setShortestPath(aStar.getShortestPath());
            this.fightersCases.addLast(cas);
        }

        this.attaqueInvocation = attackInvocation;
        // Abrak IA : a distance egale, viser d'abord les vrais combattants plutot que les invocations
        this.fightersCases.sort(Comparator.comparingInt(t0 -> t0 != null && t0.getShortestPath() != null ? t0.getShortestPath().size() + (t0.getFighter().isHidden() ? t0.getFighter().getPm() : 0) + (!attackInvocation && t0.getFighter().isInvocation() ? 3 : 0) : 999));
        this.init();
        this.trierAttaques();
    }

    // ===================== Abrak IA : choix de la meilleure attaque =====================
    private boolean attaqueInvocation = false;
    private final Map<IAAction, Fighter> cibles = new IdentityHashMap<>();

    private void ajouterAttaque(AttackAction action, Fighter cible) {
        if (this.bilanZone(action.getSpell(), action.getCell(), cible) < 0)
            return; // audit M-4 : la zone toucherait trop d'allies (moins de 2 ennemis en plus par allie)
        this.highPriorityActions.addLast(action);
        this.cibles.put(action, cible);
    }

    /** Correctif (audit M-4) : bilan des degats de zone d'un sort lance sur `cellule`.
     *  Renvoie (ennemis touches en plus de la cible) - 2 x (allies touches). Le lanceur n'est pas compte :
     *  beaucoup de sorts de monstre centres sur lui n'excluent pas le lanceur dans la base (effectTarget 0) ;
     *  0 si le sort n'a pas de zone. Memes filtres de cibles (effectTarget) que Spell.applySpellEffectToFight. */
    private int bilanZone(Spell.SortStats sort, GameCase cellule, Fighter cible) {
        try {
            final Fighter lanceur = ia.getFighter();
            final String zone = sort.getPorteeType();
            if (zone == null || cellule == null || lanceur.getCell() == null) return 0;
            final Set<Fighter> ennemis = new HashSet<>(), allies = new HashSet<>();
            final List<Integer> cibles = sort.getSpell() != null ? sort.getSpell().getEffectTargets() : null;
            int num = 0;
            for (SpellEffect e : sort.getEffects()) {
                final int id = e.getEffectID();
                final int te = cibles != null && cibles.size() > num ? cibles.get(num) : 0;
                final int po = num * 2;
                num++;
                if (!(id >= 91 && id <= 100) || zone.length() < po + 2) continue; // seulement les degats
                for (GameCase c : PathFinding.getCellListFromAreaString(ia.getFight().getMap(), cellule.getId(), lanceur.getCell().getId(), zone, po, false)) {
                    if (c == null) continue;
                    final Fighter f = c.getFirstFighter();
                    if (f == null || f.isDead() || f == lanceur) continue;
                    final boolean allie = f.getTeam() == lanceur.getTeam();
                    if ((te & 1) != 0 && allie) continue;
                    if ((te & 2) != 0 && f == lanceur) continue;
                    if ((te & 4) != 0 && !allie) continue;
                    if ((te & 8) != 0 && !f.isInvocation()) continue;
                    if ((te & 16) != 0 && f.isInvocation()) continue;
                    if ((te & 32) != 0 && f != lanceur) continue;
                    if ((te & 64) != 0 && (!allie || f == lanceur)) continue;
                    if ((te & 1024) != 0) continue;
                    if (allie) allies.add(f);
                    else if (f != cible) ennemis.add(f);
                }
            }
            return ennemis.size() - 2 * allies.size();
        } catch (Throwable e) {
            return 0;
        }
    }

    /** Trie les attaques directes : cible tuable d'abord, puis meilleurs degats par PA, puis cible la plus blessee. */
    private void trierAttaques() {
        try {
            if (this.cibles.size() < 2) return;
            final LinkedList<IAAction> avant = new LinkedList<>(), directes = new LinkedList<>(), apres = new LinkedList<>();
            boolean vuDirecte = false;
            for (IAAction a : this.highPriorityActions) {
                if (this.cibles.containsKey(a)) { directes.add(a); vuDirecte = true; }
                else if (!vuDirecte && a instanceof AttackAction && ((AttackAction) a).getSpell().getEffects().stream().anyMatch(e -> e.getEffectID() == 6)) avant.add(a);
                else apres.add(a);
            }
            final Map<IAAction, Long> scores = new IdentityHashMap<>();
            for (IAAction a : directes) scores.put(a, score((AttackAction) a, this.cibles.get(a)));
            directes.sort((x, y) -> Long.compare(scores.get(y), scores.get(x)));
            final LinkedList<IAAction> res = new LinkedList<>(avant);
            res.addAll(directes);
            res.addAll(apres);
            this.highPriorityActions = res;
        } catch (Throwable e) {
            // en cas de souci : on garde l'ordre d'origine
        }
    }

    private long score(AttackAction action, Fighter cible) {
        if (cible == null || cible.isDead()) return Long.MIN_VALUE / 2;
        final Fighter lanceur = ia.getFighter();
        final Spell.SortStats sort = action.getSpell();
        int degats = 0, bonus = 0;
        for (SpellEffect e : sort.getEffects()) {
            final int id = e.getEffectID();
            final int jet = jetMoyen(e.getJet());
            if (id >= 91 && id <= 100) {
                final int el = (id - 91) % 5; // 0 eau, 1 terre, 2 air, 3 feu, 4 neutre
                final int[] carac = {Constant.STATS_ADD_CHAN, Constant.STATS_ADD_FORC, Constant.STATS_ADD_AGIL, Constant.STATS_ADD_INTE, Constant.STATS_ADD_FORC};
                final int[] res = {Constant.STATS_ADD_RP_EAU, Constant.STATS_ADD_RP_TER, Constant.STATS_ADD_RP_AIR, Constant.STATS_ADD_RP_FEU, Constant.STATS_ADD_RP_NEU};
                int stat = 0, perdom = 0, dom = 0, rp = 0;
                try {
                    stat = lanceur.getTotalStats().getEffect(carac[el]);
                    perdom = lanceur.getTotalStats().getEffect(Constant.STATS_ADD_PERDOM);
                    dom = lanceur.getTotalStats().getEffect(Constant.STATS_ADD_DOMA);
                    rp = cible.getTotalStats().getEffect(res[el]);
                } catch (Throwable ignored) { }
                long d = (long) jet * Math.max(0, 100 + stat + perdom) / 100 + dom;
                d = d * (100 - Math.max(-100, Math.min(100, rp))) / 100;
                degats += (int) Math.max(0, d);
            } else if (id == 101 || id == 127 || id == 168 || id == 169) {
                bonus += 15 * Math.max(1, jet); // retrait PA / PM
            }
        }
        final int pa = Math.max(1, sort.getPACost());
        final int pdv = Math.max(1, cible.getPdv());
        final int pdvMax = Math.max(1, cible.getPdvMax());
        long s = (long) (degats + bonus) * 100 / pa;          // efficacite par PA
        s += (100 - Math.min(100, pdv * 100 / pdvMax)) * 20L; // cible deja blessee
        if (degats > 0 && degats >= pdv) s += 1_000_000L - pdv; // on peut l'achever
        if (!this.attaqueInvocation && cible.isInvocation()) s -= 5_000L;
        s += this.bilanZone(sort, action.getCell(), cible) * 20_000L; // audit M-4 : ennemis en plus dans la zone
        // Boss : vise en priorite le soigneur (Eniripsa) de l'equipe adverse
        try {
            if (lanceur.getMob() != null && lanceur.getMob().getTemplate() != null && lanceur.getMob().getTemplate().isBoss()
                    && cible.getPlayer() != null && cible.getPlayer().getClasse() == Constant.CLASS_ENIRIPSA)
                s += 3_000L;
        } catch (Throwable ignored) { }
        // Invisible : on ne sait pas ou il est, on prefere un ennemi visible
        if (cible.isHidden()) s -= 2_000_000L;
        if (cible.getTeam() == lanceur.getTeam()) s -= 10_000_000L;
        return s;
    }

    private static int jetMoyen(String jet) {
        try {
            if (jet == null || jet.isEmpty()) return 0;
            final String[] p = jet.split("d");
            final int des = Integer.parseInt(p[0].trim());
            final String[] q = p[1].split("\\+");
            final int faces = Integer.parseInt(q[0].trim());
            final int add = q.length > 1 ? Integer.parseInt(q[1].trim()) : 0;
            return des * (1 + faces) / 2 + add;
        } catch (Throwable e) {
            return 0;
        }
    }

    public void init() {
        for(FighterCase cas : this.fightersCases) {
            GameCase fighterCell = cas.getFighterCell();
            if(fighterCell == null) continue;

            for(Spell.SortStats spell : cas.getSortedSpells()) {
                if(spell.getEffects().stream().filter(effect -> effect.getEffectID() == 6).count() == 1 && !org.starloco.locos.fight.Declencheurs.attaqueQuiAttire(spell.getSpellID())) {
                    if(PathFinding.casesAreInSameLine(ia.getFight().getMap(), ia.getFighter().getCell(), fighterCell, spell.getMaxPO()))
                        this.highPriorityActions.addFirst(new AttackAction(ia.getFighter(), fighterCell, spell));
                    continue;
                }
                if(spell.getEffects().stream().filter(effect -> effect.getEffectID() == 4).count() == 1) {
                    if(cas.getShortestPath().size() - 1 > ia.getFighter().getCurPm(ia.getFight())) {
                        GameCase cell = ia.getFight().getMap().getCase(Function.getInstance().getMaxCellForTP(ia.getFight(), ia.getFighter(), cas.getFighter(), spell.getMaxPO()));
                        if (ia.getFight().canLaunchSpell(ia.getFighter(), spell, cell))
                            this.highPriorityActions.addLast(new AttackAction(ia.getFighter(), cell, spell));
                    }
                    continue;
                }
                // Si sort de corps-à-corps (fourvoiement)
                if(spell.getMaxPO() == 0) {
                    int dist = PathFinding.getDistanceBetween(ia.getFight().getMap(), ia.getFighter().getCell().getId(), fighterCell.getId());
                    // Si il est bien au corps à corps de la cible et qu'il peut le lancer sur lui
                    if ((dist == 1 || org.starloco.locos.fight.Declencheurs.dansLaZone(ia.getFight(), ia.getFighter(), spell.getSpellID(), fighterCell)) && ia.getFight().canCastSpell1(ia.getFighter(), spell, ia.getFighter().getCell(), -1)) {
                        this.ajouterAttaque(new AttackAction(ia.getFighter(), ia.getFighter().getCell(), spell), cas.getFighter());
                        continue;
                    }
                }
                // Sinon, sort de distance
                if (ia.getFight().canCastSpell1(ia.getFighter(), spell, fighterCell, -1)) {
                    this.ajouterAttaque(new AttackAction(ia.getFighter(), fighterCell, spell), cas.getFighter());
                }
            }
        }
        if(this.highPriorityActions != null && !this.highPriorityActions.isEmpty())
            return;
        // Gérer les priorités basse
        for(FighterCase cas : this.fightersCases) {
            GameCase fighterCell = cas.getFighterCell();
            if(fighterCell == null) continue;

            for (Spell.SortStats spell : cas.getSortedSpells()) {
                if (ia.getFight().canLaunchSpell(ia.getFighter(), spell, fighterCell) && this.bilanZone(spell, fighterCell, cas.getFighter()) >= 0
                        && Function.getInstance().moveToAttack(ia.getFight(), ia.getFighter(), fighterCell, spell, false)) {
                    this.lowPriorityActions.addLast(new MoveAction(ia.getFighter(), spell, fighterCell));
                    this.lowPriorityActions.addLast(new AttackAction(ia.getFighter(), fighterCell, spell));
                }
            }
        }
    }
}
