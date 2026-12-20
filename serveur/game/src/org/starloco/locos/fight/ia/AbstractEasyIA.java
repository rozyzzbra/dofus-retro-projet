package org.starloco.locos.fight.ia;

import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractIA;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.spells.Spell;
import org.starloco.locos.fight.spells.SpellEffect;

import java.util.ArrayList;
import java.util.List;

/**
 * Created by Locos on 09/04/2018.
 */
public abstract class AbstractEasyIA extends AbstractIA {

    protected byte flag = 0;
    protected short time = 0;
    protected List<Spell.SortStats> attacks, friendBuffs, enemyBuffs, heals, teleportations, traps, invocations;

    public AbstractEasyIA(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
        this.attacks = getListSpellOf(fighter, "ATTACK");
        this.friendBuffs = getListSpellOf(fighter, "FRIEND-BUFF");
        this.enemyBuffs = getListSpellOf(fighter, "ENEMY-BUFF");
        this.heals = getListSpellOf(fighter, "HEAL");
        this.teleportations = getListSpellOf(fighter, "TP");
        this.traps = getListSpellOf(fighter, "TRAP");
        this.invocations = getListSpellOf(fighter, "INVOCATION");
    }

    protected void setNextParams(int flag, int count, int time) {
        this.flag = (byte) flag;
        this.count = (byte) count;
        this.time = (short) (time);
    }

    /** Abrak IA : sort de type 4 (bond / teleportation) sur une case libre au contact de la cible, avant de marcher.
     *  Avant, aucune IA ne lancait les sorts de type 4 (ex. Bond Malefique d'Hell Mina). */
    protected boolean tryTeleportNear(Fighter target) {
        if (teleportations.isEmpty() || target == null || target.getCell() == null || fighter.getCell() == null || fight.getMap() == null)
            return false;
        if (org.starloco.locos.common.PathFinding.getDistanceBetween(fight.getMap(), fighter.getCell().getId(), target.getCell().getId()) <= 1)
            return false;
        final int w = fight.getMap().getW(), c = target.getCell().getId();
        for (Spell.SortStats s : teleportations) {
            for (int d : new int[]{w - 1, w, -(w - 1), -w}) {
                final org.starloco.locos.area.map.GameCase cell = fight.getMap().getCase(c + d);
                if (cell == null || !cell.getFighters().isEmpty() || !cell.isWalkable(true, true, cell.getId())) continue;
                if (fight.tryCastSpell(fighter, s, cell.getId()) == 0) {
                    setNextParams(2, 5, s.getSpell().getDuration()); // puis attaque
                    return true;
                }
            }
        }
        return false;
    }

    protected Function get() {
        return Function.getInstance();
    }

    /** Correctif (audit E-2, E-3) : la relance du dernier sort (`last`) ne sert qu'aux attaques, et seulement si
     *  la cible est un ennemi vivant, toujours sur sa case, visible, et si le sort est encore lancable.
     *  Avant, le monstre tapait dans la case vide d'une cible morte, re-soignait un allie plein, re-buffait
     *  au-dela de sa reserve de PA, ou frappait un allie en boucle (Crocodaille). */
    protected boolean relanceValide(org.starloco.locos.game.world.World.Couple<Fighter, Spell.SortStats> last) {
        if (last == null || last.first == null || last.second == null)
            return false;
        final Fighter cible = last.first;
        if (cible == this.fighter || cible.isDead() || cible.hasLeft() || cible.isHidden() || cible.getCell() == null
                || cible.getCell().getFirstFighter() != cible || cible.getTeam() == this.fighter.getTeam())
            return false;
        if (this.fight.getCurFighterPa() < last.second.getPACost())
            return false;
        return this.fight.canCastSpell1(this.fighter, last.second, cible.getCell(), -1);
    }

    /** Correctif (audit M-1) : vrai si le monstre a au moins une attaque utilisable a distance (PO max >= 3).
     *  Un monstre de corps a corps ne doit pas fuir apres avoir frappe. */
    protected boolean aUneAttaqueADistance() {
        for (Spell.SortStats s : this.attacks)
            if (s != null && s.getMaxPO() >= 3)
                return true;
        return false;
    }

    @Override
    public void apply() {
        if (!this.stop && this.fighter.canPlay() && this.count > 0) {
            if(!fight.getCurAction().isEmpty() && !fight.libererActionBloquee()) {
                this.addNext(this::apply, 100);
                return;
            }
            if(this.time == 0 && this.fighter.getCurPa(this.fight) == 0 && this.fighter.getCurPm(this.fight) == 0) {
                this.stop = true;
                time = 1000;
            }

            try {
                this.run();
            } catch (Throwable e) {
                // Correctif (audit E-4) : une erreur dans une etape ne fige plus le monstre, on passe a l'etape suivante
                System.err.println("[IA] erreur a l'etape " + this.flag + " de " + this.getClass().getSimpleName() + " pour "
                        + this.fighter.getPacketsName() + " (" + this.fighter.getId() + ") sur la carte "
                        + (this.fight.getMap() != null ? this.fight.getMap().getId() : -1) + " : " + e);
                e.printStackTrace();
            }
            this.flag++;
            if(!this.fighter.isDead())
                this.addNext(this::decrementCount, (int) time);
            else if(this.fight.getFighterByGameOrder() != null && this.fighter.getId() == this.fight.getFighterByGameOrder().getId())
                this.endTurn();
        } else {
            this.stop = true;
            this.time = 500;
            // audit F-8 : rien n'etait planifie ; si c'est encore son tour, on le termine au lieu d'attendre le minuteur
            if (this.fighter.canPlay() && this.fight.getFighterByGameOrder() == this.fighter)
                this.endTurn();
        }
    }

    public abstract void run();

    private List<Spell.SortStats> getListSpellOf(Fighter fighter, String type) {
        final List<Spell.SortStats> spells = new ArrayList<>();

        for(Spell.SortStats spell : fighter.getMob().getSpells().values()) {
            if(spells.contains(spell)) continue;
            switch(type) {
                case "ATTACK":
                    if(spell.getSpell().getType() == 0)
                        spells.add(spell);
                    break;
                case "FRIEND-BUFF":
                    if(spell.getSpell().getType() == 1) spells.add(spell);
                    break;
                case "ENEMY-BUFF":
                    if(spell.getSpell().getType() == 2) spells.add(spell);
                    break;
                case "HEAL":
                    if(spell.getSpell().getType() == 3) spells.add(spell);
                    break;
                case "TP":
                    if(spell.getSpell().getType() == 4)
                        spells.add(spell);
                    break;
                case "TRAP":
                    if(spell.getSpell().getType() == 5) spells.add(spell);
                    break;
                case "INVOCATION":
                    for(SpellEffect effect : spell.getEffects())
                        if(effect.getEffectID() == 181) {
                            spells.add(spell);
                            break;
                        }
                    break;
            }
        }
        return spells;
    }

    public List<Spell.SortStats> getAttacksSpells() {
        return attacks;
    }

    public List<Spell.SortStats> getFriendBuffsSpells() {
        return friendBuffs;
    }

    public List<Spell.SortStats> getHealsSpells() {
        return heals;
    }

    public List<Spell.SortStats> getTeleportations() {
        return teleportations;
    }

    public List<Spell.SortStats> getInvocations() {
        return invocations;
    }
}
