package org.starloco.locos.fight.ia;

import org.starloco.locos.entity.monster.MonsterGrade;
import org.starloco.locos.fight.CollectorFighter;
import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.CloneFighter;
import org.starloco.locos.fight.ia.type.*;
import org.starloco.locos.fight.ia.type.boss.*;
import org.starloco.locos.fight.ia.type.invocations.*;
import org.starloco.locos.fight.ia.type.invocations.dopeuls.*;

/**
 * Created by Locos on 18/09/2015.
 */
public class IAHandler {

    private static final java.util.Set<Integer> IA_INCONNUES = java.util.concurrent.ConcurrentHashMap.newKeySet();

    public static void select(final Fight fight, final Fighter fighter) {
        IA ia = new Blank(fight, fighter);
        MonsterGrade monsterGrade = fighter.getMob();

        if (monsterGrade == null) {
            if (fighter instanceof CloneFighter)
                ia = new Blocker(fight, fighter, (byte) 4);
            if (fighter instanceof CollectorFighter)
                ia = new IAPerco(fight, fighter, (byte) 7);
        } else if (monsterGrade.getTemplate() == null) {
            ia.setStop(true);
            ia.endTurn();
        } else if (monsterGrade.getTemplate().getId() == 605) {
            ia = new IAPeki(fight, fighter, (byte) 12); // Abrak IA : boss Peki Peki
        } else if (monsterGrade.getTemplate().getId() == 1072 || monsterGrade.getTemplate().getId() >= 1085 && monsterGrade.getTemplate().getId() <= 1087) {
            ia = new IATynril(fight, fighter, (byte) 12); // Abrak IA : les 4 Tynrils
        } else {
            //region select ia
            switch (monsterGrade.getTemplate().getIa()) {
                case 1: // Random attack friend/enemy
                    ia = new IA1(fight, fighter, (byte) 4);
                    break;
                case 2: // Aggressif
                    ia = new IA2(fight, fighter, (byte) 7);
                    break;
                case 3:// Mi distance
                    ia = new IA3(fight, fighter, (byte) 7);
                    break;

                case 10: // Kralamour géant
                    ia = new IA10(fight, fighter, (byte) 4);
                    break;
                case 11:// Tentacule du Kralamour
                    ia = new IA11(fight, fighter, (byte) 2);
                    break;

                case 17://IA KIMBO
                    ia = new IA17(fight, fighter, (byte) 6);
                    break;
                case 18://Disciple
                    ia = new IA18(fight, fighter, (byte) 4);
                    break;
                case 20: //IA Kaskargo
                    ia = new IA20(fight, fighter, (byte) 2);
                    break;

                case 22: //IA Rasboul
                    ia = new IA22(fight, fighter, (byte) 4);
                    break;
                case 23: //IA Rasboul mineur
                    ia = new IA23(fight, fighter, (byte) 3);
                    break;

                //region Player invocations
                case 100: // Invocation du Chafer/Chaferfu lancier
                    ia = new Chafer(fight, fighter, (byte) 4);
                    break;
                case 102: // Lapino & Gonflabe & Sac animé
                    ia = new Lapino(fight, fighter, (byte) 4);
                    break;
                case 107: // Tonneau
                    ia = new Tonneau(fight, fighter, (byte) 4);
                    break;
                //endregion

                //region Dopeuls
                case 110: //Pandawa
                    ia = new Pandawa(fight, fighter, (byte) 5);
                    break;
                case 111: //Feca
                    ia = new Feca(fight, fighter, (byte) 4);
                    break;
                case 112: //Sacrieur
                    ia = new Sacrieur(fight, fighter, (byte) 4);
                    break;
                case 113: //Sadida
                    ia = new Sadida(fight, fighter, (byte) 4);
                    break;
                case 114: //Osamodas
                    ia = new Osamodas(fight, fighter, (byte) 4);
                    break;
                case 115: //Enutrof
                    ia = new Enutrof(fight, fighter, (byte) 5);
                    break;
                case 116: //Sram
                    ia = new Sram(fight, fighter, (byte) 4);
                    break;
                case 117: //Xélor
                    ia = new Xelor(fight, fighter, (byte) 4);
                    break;
                case 118: //Ecaflip
                    ia = new Ecaflip(fight, fighter, (byte) 4);
                    break;
                case 119: //Eniripsa
                    ia = new Eniripsa(fight, fighter, (byte) 4);
                    break;
                case 120: //Iop
                    ia = new Iop(fight, fighter, (byte) 4);
                    break;
                case 121: //Cra
                    ia = new Cra(fight, fighter, (byte) 4);
                    break;
                case 15: // Abrak IA : Serviteur de Zonos (3001), passait son tour
                case 16: // Abrak IA : Snaï Pweur (3002), passait son tour
                    ia = new IA2(fight, fighter, (byte) 7);
                    break;
                default:
                    // audit E-1 : un AI_Type inconnu fait passer le tour ; on le signale une fois par monstre
                    if (monsterGrade.getTemplate().getIa() != 0 && IA_INCONNUES.add(monsterGrade.getTemplate().getId()))
                        System.err.println("[IA] AI_Type inconnu " + monsterGrade.getTemplate().getIa() + " pour le monstre "
                                + monsterGrade.getTemplate().getId() + " : il passera son tour (corriger monsters.AI_Type)");
                    ia = new Blank(fight, fighter);
                    break;
                //endregion
            }
            //endregion
            // Abrak IA : les boss en IA 2/3 jouent une tactique de boss (soin, malus) avant l'IA normale
            if (monsterGrade.getTemplate().isBoss()) {
                if (monsterGrade.getTemplate().getIa() == 2)
                    ia = new IABoss2(fight, fighter, (byte) 10);
                else if (monsterGrade.getTemplate().getIa() == 3)
                    ia = new IABoss3(fight, fighter, (byte) 10);
            }
        }

        final IA finalIA = ia;
        ia.addNext(finalIA::apply, 250);
    }
}
