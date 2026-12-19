package org.starloco.locos.fight.ia.util.newia;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractEasyIA;
import org.starloco.locos.fight.ia.util.AStarPathFinding;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.ia.util.newia.action.AttackAction;
import org.starloco.locos.fight.ia.util.newia.action.MoveAction;
import org.starloco.locos.fight.spells.Spell;
import org.starloco.locos.kernel.Constant;

import java.util.Comparator;
import java.util.LinkedList;

/**
 * Created by Locos on 28/04/2018.
 */
public class InvocationFighterMind extends FighterMind {

    public InvocationFighterMind(AbstractEasyIA ia) {
        super(ia);

        if(ia.getFighter().getNbrInvoc() >= ia.getFighter().getTotalStats().get(Constant.STATS_SUMMON_COUNT))
            return;

        for(Fighter target : this.getEnemies(false)) {
            final AStarPathFinding aStar = new AStarPathFinding(ia.getFight(), ia.getFighter().getCell().getId(), target.getCell().getId());

            final LinkedList<Spell.SortStats> sortedSpells = new LinkedList<>();
            for(Spell.SortStats spell : ia.getInvocations()) {
                if (spell != null && ia.getFight().canLaunchSpell(ia.getFighter(), spell, target.getCell()))
                    sortedSpells.addLast(spell);
            }
            this.fightersCases.addLast(new FighterCase(target, aStar, sortedSpells));
        }

        this.fightersCases.sort(Comparator.comparingInt(t0 -> t0 != null && t0.getShortestPath() != null ? t0.getShortestPath().size() : 999));
        this.init();
    }

    public void init() {
        for(FighterCase cas : this.fightersCases) {
            for(Spell.SortStats spell : cas.getSortedSpells()) {
                // Si invocation de corps-à-corps
                if(spell.getMaxPO() <= 1) {
                    GameCase cell = ia.getFight().getMap().getCase(PathFinding.getAvailableCellArround(ia.getFight(), ia.getFighter().getCell().getId(), null));
                    if (cell != null && cell.isWalkableFight() && cell.getFirstFighter() == null && ia.getFight().canCastSpell1(ia.getFighter(), spell, cell, -1)) {
                        this.highPriorityActions.addFirst(new AttackAction(ia.getFighter(), cell, spell));
                    }
                // Sinon, sort de distance
                } else {
                    // Abrak IA : Lancer de Tofu / Batofu : sur la case juste devant un ennemi aligne, jamais dans le vide
                    GameCase cell = lancer(spell) ? celluleLancer(cas.getFighter(), spell)
                            : ia.getFight().getMap().getCase(PathFinding.getAvailableCellArround(ia.getFight(), cas.getFighter().getCell().getId(), null));
                    if (cell != null && cell.getFirstFighter() == null && cell.isWalkableFight() && ia.getFight().canCastSpell1(ia.getFighter(), spell, cell, -1)) {
                        this.highPriorityActions.addLast(new AttackAction(ia.getFighter(), cell, spell));
                    }
                }
            }
        }

        if(this.highPriorityActions != null && !this.highPriorityActions.isEmpty())
            return;

        // Gérer les priorités basse
        for(FighterCase cas : this.fightersCases) {
            for (Spell.SortStats spell : cas.getSortedSpells()) {
                if (lancer(spell)) continue; // Abrak IA : seulement quand un ennemi est deja aligne (voir init)
                GameCase cell = ia.getFight().getMap().getCase(PathFinding.getAvailableCellArround(ia.getFight(), cas.getFighter().getCell().getId(), null));

                if (cell != null && cell.isWalkableFight() && cell.getFirstFighter() == null &&  ia.getFight().canLaunchSpell(ia.getFighter(), spell, cell) && Function.getInstance().moveToAttack(ia.getFight(), ia.getFighter(), cell, spell, false)) {
                    this.lowPriorityActions.addLast(new MoveAction(ia.getFighter(), spell, cell));
                    this.lowPriorityActions.addLast(new AttackAction(ia.getFighter(), cell, spell));
                }
            }
        }

        // Abrak IA : ennemi hors de portee -> invoquer quand meme sur une case libre a cote de soi (sinon l'invocateur n'invoque jamais de loin)
        if (this.highPriorityActions.isEmpty() && this.lowPriorityActions.isEmpty() && ia.getFighter().getCell() != null) {
            for (Spell.SortStats spell : ia.getInvocations()) {
                if (spell == null || lancer(spell)) continue;
                final GameCase cell = ia.getFight().getMap().getCase(PathFinding.getAvailableCellArround(ia.getFight(), ia.getFighter().getCell().getId(), null));
                if (cell != null && cell.isWalkableFight() && cell.getFirstFighter() == null && ia.getFight().canCastSpell1(ia.getFighter(), spell, cell, -1)) {
                    this.highPriorityActions.addLast(new AttackAction(ia.getFighter(), cell, spell));
                    break;
                }
            }
        }
    }
    // Abrak IA : sorts qui invoquent sur la case visee et frappent/poussent l'ennemi juste derriere (zone en ligne)
    // 245 Lancer de Tofu (Minotoror), 825 Lancer de Degelee (Mominotor, capture Abrak 14/12 : case libre devant la cible), 618 Lancer de Cadeau, 2206 Lancer de Batofu
    private static boolean lancer(Spell.SortStats spell) {
        if (spell == null) return false;
        final int id = spell.getSpellID();
        return id == 245 || id == 825 || id == 618 || id == 2206;
    }

    /** Case libre juste avant la cible, sur une ligne droite depuis le lanceur ; null si la cible n'est pas alignee. */
    private GameCase celluleLancer(Fighter cible, Spell.SortStats spell) {
        if (cible == null || cible.getCell() == null || ia.getFighter().getCell() == null) return null;
        final org.starloco.locos.area.map.GameMap map = ia.getFight().getMap();
        final int but = cible.getCell().getId();
        for (char d : new char[]{'b', 'd', 'f', 'h'}) {
            int avant = -1, c = ia.getFighter().getCell().getId();
            for (int a = 0; a <= spell.getMaxPO(); a++) {
                final int suivante = PathFinding.GetCaseIDFromDirection(c, d, map, true);
                if (suivante == -1) break;
                if (suivante == but) {
                    if (avant == -1) break;
                    final GameCase cell = map.getCase(avant);
                    if (cell != null && cell.isWalkableFight() && cell.getFirstFighter() == null && ia.getFight().canCastSpell1(ia.getFighter(), spell, cell, -1))
                        return cell;
                    break;
                }
                avant = suivante;
                c = suivante;
            }
        }
        return null;
    }
}
