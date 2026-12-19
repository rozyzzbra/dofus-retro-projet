package org.starloco.locos.fight;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.Formulas;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.fight.spells.LaunchedSpell;
import org.starloco.locos.fight.spells.Spell;
import org.starloco.locos.fight.spells.SpellEffect;
import org.starloco.locos.game.world.World;
import org.starloco.locos.kernel.Constant;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * Sorts declenches des donjons Mine de Sakai et Aquadome de Merkator.
 * Un sort pose une marque (effets 2950 a 2962, ids libres dans le client officiel ; textes dans LangSakai.as) ;
 * quand la condition arrive (coup recu, soin recu, mort, debut de tour), le sort note dans la marque part tout seul.
 * Les coups sont notes pendant l'action puis traites une fois l'action finie : une marque part une seule fois par sort
 * ou coup d'arme, et les dommages d'un sort declenche n'en declenchent pas d'autre.
 * Grolloum : invulnerable (etat 56) ; si l'allie marque par Gelee blanche meurt, il est vulnerable jusqu'a la fin de son prochain tour.
 * Securite : sans allie vivant, il est toujours vulnerable (le combat reste gagnable).
 * Accroches : creations\systemes\abrak-mecaniques\java\accroches.py (source de verite ici, ne pas modifier la copie du serveur).
 */
public final class Declencheurs {
    public static final int GROLLOUM = 4107, GOBUS = 4106;
    public static final int GOBSTRUCTION = 4318, DETOURAGE = 4316;
    private static final int INVULNERABLE = 56;                 // etat officiel "Invulnerable"
    private static final int EBOULIS_PC = 10;

    private static final int NOWEL = 2950, SHATTE = 2951, ESCAMOTAGE = 2952, KRAPE = 2953, DJATTE = 2954, MINAGE = 2955,
            GELEE = 2956, FLOU = 2957, PREDATEUR = 2958, RELOU = 2959, CAMPEUR = 2960, BAPHE = 2961, VITALITE = 2962;
    private static final int COUP = 0, SOIN = 1;

    private static final class Evt {
        final int type; final Fighter cible, auteur; final boolean contact;
        Evt(int type, Fighter cible, Fighter auteur, boolean contact) { this.type = type; this.cible = cible; this.auteur = auteur; this.contact = contact; }
    }
    private static final class Etat {
        final List<Evt> file = new ArrayList<>();
        final Map<Integer, GameCase> depart = new HashMap<>();  // case de debut de tour de chacun
        final Set<Integer> gobus = new java.util.HashSet<>(), debuts = new java.util.HashSet<>();
        boolean enCours, pret, vulnerable, aJoue;
    }
    private static final Map<Fight, Etat> ETATS = new WeakHashMap<>();

    private Declencheurs() {}

    private static Etat etat(Fight fight) {
        synchronized (ETATS) { return ETATS.computeIfAbsent(fight, k -> new Etat()); }
    }
    private static boolean est(Fighter f, int id) {
        return f != null && f.getMob() != null && f.getMob().getTemplate() != null && f.getMob().getTemplate().getId() == id;
    }
    private static boolean actif(Fight fight) { return fight != null && fight.getState() == Constant.FIGHT_STATE_ACTIVE; }

    // ---------------------------------------------------------------- poser une marque (SpellEffect, effets 2950-2962)
    public static void poser(SpellEffect se, Fight fight, Fighter caster, List<Fighter> cibles) {
        for (Fighter c : new ArrayList<>(cibles)) {
            if (c.isDead()) continue;
            if (se.getEffectID() == VITALITE) {                  // retire de la vitalite pendant quelques tours
                int v = Math.min(Formulas.getRandomJet(caster, c, se.getJet()), c.getPdv() - 1);
                if (v <= 0) continue;
                SpellEffect b = c.addBuff(Constant.STATS_ADD_VITA, -v, se.getTurn(), false, se.getSpell(), se.getArgs(), caster, false, false);
                SpellEffect vu = new SpellEffect(153, v, b.getTurn(), false, caster, se.getArgs(), se.getSpell());
                SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 153, caster.getId() + "", c.getId() + "," + v + "," + se.getTurn());
                fight.sendBuffPacket(c, vu, fight.getFighters(7), null, se.getTurn());
            } else
                c.addBuff(se.getEffectID(), se.getValue(), se.getTurn(), true, se.getSpell(), se.getArgs(), caster, false, true);
        }
    }

    // ---------------------------------------------------------------- vie perdue (> 0) ou rendue (< 0) : Fighter.removePdv
    /** retourne la vie a retirer vraiment */
    public static int vie(Fighter cible, Fighter auteur, int pdv) {
        Fight fight = cible.getFight();
        if (pdv == 0 || !actif(fight)) return pdv;
        if (pdv > 0) {
            if (invulnerable(auteur, cible)) return 0;
            int erosion = 0;
            for (SpellEffect b : cible.getBuffsByEffectID(776)) if (b.getSpell() >= 4300 && b.getSpell() < 4400) erosion += b.getValue();
            if (erosion > 0) cible.removePdvMax(pdv * erosion / 100);
        }
        if (!marque(cible)) return pdv;
        Etat e = etat(fight);
        synchronized (e) {
            if (!e.enCours) e.file.add(new Evt(pdv > 0 ? COUP : SOIN, cible, auteur, distance(fight, auteur, cible) <= 1));
        }
        return pdv;
    }
    private static boolean marque(Fighter f) {
        for (SpellEffect b : new ArrayList<>(f.getFightBuff())) if (b != null && b.getEffectID() >= NOWEL && b.getEffectID() <= CAMPEUR) return true;
        return false;
    }

    // ---------------------------------------------------------------- traitement apres un sort / une arme / en debut de tour
    public static void apresAction(Fight fight) {
        if (fight == null) return;
        Etat e = etat(fight);
        List<Evt> file;
        synchronized (e) {
            if (e.enCours || e.file.isEmpty()) return;
            file = new ArrayList<>(e.file); e.file.clear(); e.enCours = true;
        }
        try {
            Set<SpellEffect> faits = Collections.newSetFromMap(new IdentityHashMap<>());
            for (Evt v : file)
                for (SpellEffect b : new ArrayList<>(v.cible.getFightBuff())) {
                    if (b == null || !actif(fight)) continue;
                    int id = b.getEffectID();
                    if (id < NOWEL || id > CAMPEUR || id == GELEE || (id == DJATTE) != (v.type == SOIN) || (id == RELOU && !v.contact)) continue;
                    if (v.cible.isDead() || v.cible.getCell() == null || b.getCaster() == null || b.getCaster().isDead()) continue;
                    if (!faits.add(b)) continue;
                    if (id == FLOU) retour(fight, e, v);
                    lancer(fight, b.getCaster(), b.getValue(), v.cible.getCell());
                }
        } catch (Exception ex) {
            ex.printStackTrace();
        } finally {
            synchronized (e) { e.enCours = false; e.file.clear(); }
        }
    }

    /** Flou de mer : l'attaquant revient sur sa case de debut de tour */
    private static void retour(Fight fight, Etat e, Evt v) {
        Fighter a = v.auteur, courant = fight.getFighterByGameOrder();
        if (a == null || a.isDead() || a.getCell() == null || courant == null || a.getId() != courant.getId() || a.getTeam() == v.cible.getTeam()) return;
        if (a.haveState(Constant.ETAT_PESANTEUR) || a.haveState(Constant.ETAT_ENRACINE) || a.getIsHolding() != null || a.getHoldedBy() != null) return;
        GameCase c = e.depart.get(a.getId());
        if (c == null || c.getId() == a.getCell().getId() || c.getFirstFighter() != null) return;
        a.getCell().removeFighter(a);
        a.setCell(c);
        c.addFighter(a);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 4, v.cible.getId() + "", a.getId() + "," + c.getId());
        fight.checkTraps(a);
    }

    /** lance un sort declenche (gratuit, sans echec) */
    private static void lancer(Fight fight, Fighter lanceur, int sort, GameCase cell) {
        Spell s = World.world.getSort(sort);
        if (s == null || cell == null) return;
        Set<SpellEffect> avant = Collections.newSetFromMap(new IdentityHashMap<>());
        avant.addAll(lanceur.getFightBuff());
        Spell.SortStats st = s.getStatsByLevel(1);
        // annonce le sort (texte de combat + compteur du robot de test), comme un lancer normal
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 300, lanceur.getId() + "", sort + "," + cell.getId() + "," + st.getSpriteID() + "," + st.getLevel() + "," + st.getSpriteInfos());
        st.applySpellEffectToFight(fight, lanceur, cell, false, false);
        // addBuff compte un tour de plus quand on se booste pendant son propre tour : pas le cas ici
        for (SpellEffect b : lanceur.getFightBuff()) if (b != null && !avant.contains(b) && b.getTurn() > 1) b.setTurn(b.getTurn() - 1);
    }

    // ---------------------------------------------------------------- debut de tour : Fight.startTurn
    public static void debutTour(Fight fight, Fighter courant) {
        if (!actif(fight) || courant == null) return;
        try {
            apresAction(fight);                                  // poisons du debut de tour
            Etat e = etat(fight);
            if (courant.isDead()) return;
            if (courant.getCell() != null) e.depart.put(courant.getId(), courant.getCell());
            grolloum(fight, e, courant);
            if (est(courant, GOBUS) && e.gobus.add(courant.getId())) {
                // un Gobus (pose ou deja la) n'explose pas a son premier tour
                Spell s = World.world.getSort(GOBSTRUCTION);
                if (s != null) courant.getLaunchedSorts().add(new LaunchedSpell(null, s.getStatsByLevel(1), courant));
            }
            if (courant.getMob() != null && e.debuts.add(courant.getId()))
                for (int[] d : DELAIS) {
                    Spell s = est(courant, d[0]) ? World.world.getSort(d[1]) : null;
                    if (s != null) courant.getLaunchedSorts().add(new LaunchedSpell(null, s.getStatsByLevel(1), courant).bloquer(d[2]));
                }
            for (SpellEffect b : new ArrayList<>(courant.getBuffsByEffectID(BAPHE))) {
                courant.getFightBuff().remove(b);
                lancerPayant(fight, courant, b.getValue(), courant.getCell());          // Maree Descendante : attire
                if (actif(fight) && !courant.isDead()) sondage(fight, courant);         // puis Sondage de Bronze
            }
        } catch (Exception ex) {
            ex.printStackTrace();
        }
    }

    // ---------------------------------------------------------------- Merkator : Baphe Thysca
    private static final int SONDAGE = 4331, MAREE = 4334, MAREE_PO = 11;
    /** delais initiaux d'Abrak : monstre, sort, tours d'attente au debut du combat */
    private static final int[][] DELAIS = {
        {Merkator.BOSS, 4332, 1},   // Baphe Thysca
        {Merkator.BOSS, 4333, 5},   // Bouche-a-Bouche
        {3535, 4337, 1},            // Pikoleur : Perforage
        {3538, 4340, 1},            // Harpo : Campeur et sans reproches
    };

    /** sort declenche au tour du lanceur, paye avec ses PA et compte comme lance ; rien si le lancer est impossible */
    private static boolean lancerPayant(Fight fight, Fighter lanceur, int sort, GameCase cell) {
        Spell s = World.world.getSort(sort);
        if (s == null || cell == null) return false;
        Spell.SortStats st = s.getStatsByLevel(1);
        if (!fight.canCastSpellMob(lanceur, st, cell, -1)) return false;
        Fighter cible = cell.getFirstFighter();
        boolean cc = st.getTauxCC() > 0 && lanceur.critStrikeCheck(st.getTauxCC(), st, lanceur);
        fight.setCurFighterPa(fight.getCurFighterPa() - st.getPACost());
        String txt = sort + "," + cell.getId() + "," + st.getSpriteID() + "," + st.getLevel() + "," + st.getSpriteInfos();
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 300, lanceur.getId() + "", txt);
        if (cc) SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 301, lanceur.getId() + "", txt);
        st.applySpellEffectToFight(fight, lanceur, cell, cc, false);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 102, lanceur.getId() + "", lanceur.getId() + ",-" + st.getPACost());
        lanceur.addLaunchedSort(cible, st, lanceur);
        return true;
    }
    /** Sondage de Bronze sur l'ennemi aligne le plus proche */
    private static void sondage(Fight fight, Fighter boss) {
        List<Fighter> l = new ArrayList<>();
        for (Fighter f : fight.getFighters(3))
            if (!f.isDead() && f.getCell() != null && f.getTeam() != boss.getTeam() && !f.isHidden()) l.add(f);
        l.sort(java.util.Comparator.comparingInt(f -> distance(fight, boss, f)));
        for (Fighter f : l) if (lancerPayant(fight, boss, SONDAGE, f.getCell())) return;
    }

    // ---------------------------------------------------------------- Grolloum
    public static boolean invulnerable(Fighter auteur, Fighter cible) {
        return est(cible, GROLLOUM) && cible != auteur && cible.haveState(INVULNERABLE);
    }
    private static boolean allieVivant(Fight fight, Fighter boss, Fighter sauf) {
        for (Fighter f : fight.getFighters(3))
            if (f != boss && f != sauf && !f.isDead() && f.getTeam() == boss.getTeam()) return true;
        return false;
    }
    private static void grolloum(Fight fight, Etat e, Fighter courant) {
        for (Fighter b : fight.getFighters(3)) {
            if (!est(b, GROLLOUM) || b.isDead()) continue;
            if (!allieVivant(fight, b, null)) { invulnerabilite(fight, e, b, false); continue; }
            if (!e.pret) { e.pret = true; invulnerabilite(fight, e, b, true); continue; }
            if (!e.vulnerable) continue;
            if (courant == b) e.aJoue = true;
            else if (e.aJoue) invulnerabilite(fight, e, b, true);
        }
    }
    private static void invulnerabilite(Fight fight, Etat e, Fighter b, boolean oui) {
        e.pret = true; e.vulnerable = !oui; e.aJoue = false;
        if (b.haveState(INVULNERABLE) == oui) return;
        b.setState(INVULNERABLE, oui ? 9999 : 0);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 950, b.getId() + "", b.getId() + "," + INVULNERABLE + "," + (oui ? 1 : 0));
        SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Grolloum",
                oui ? "Dur comme la roche ! Tuez un allié touché par Gelée blanche pour me blesser." : "Ma carapace de glace se brise...");
    }
    /** Fight.onFighterDie */
    public static void mort(Fight fight, Fighter f) {
        if (!actif(fight) || f == null) return;
        try {
            boolean gelee = !f.getBuffsByEffectID(GELEE).isEmpty();
            for (Fighter b : fight.getFighters(3))
                if (b != f && est(b, GROLLOUM) && !b.isDead() && b.getTeam() == f.getTeam() && (gelee || !allieVivant(fight, b, f)))
                    invulnerabilite(fight, etat(fight), b, false);
        } catch (Exception ex) {
            ex.printStackTrace();
        }
    }
    /** fin de SpellEffect.applyToFight : pousser ou attirer le Grolloum fait tomber des pierres sur le responsable */
    public static void apresEffet(Fight fight, Fighter caster, int effet, List<Fighter> cibles) {
        if ((effet != 5 && effet != 6) || cibles == null || caster == null || caster.isDead() || !actif(fight)) return;
        for (Fighter c : new ArrayList<>(cibles))
            if (est(c, GROLLOUM) && c.getTeam() != caster.getTeam()) {
                int dmg = Math.min(Math.max(1, caster.getPdvMax() * EBOULIS_PC / 100), caster.getPdv());
                caster.removePdv(c, dmg);
                SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 100, c.getId() + "", caster.getId() + ",-" + dmg + "," + Constant.ELEMENT_TERRE);
                if (caster.getPdv() <= 0) {
                    fight.onFighterDie(caster, c);
                    if (caster.canPlay() && caster.getPlayer() != null) fight.endTurn(false);
                    else if (caster.canPlay()) caster.setCanPlay(false);
                }
                return;
            }
    }

    // ---------------------------------------------------------------- Affaibli (Detourage) : arme inutilisable
    public static boolean armeInterdite(Fighter f) {
        for (SpellEffect b : f.getBuffsByEffectID(950))
            if (b.getSpell() == DETOURAGE) {
                if (f.getPlayer() != null) SocketManager.GAME_SEND_MESSAGE(f.getPlayer(), "Vous êtes affaibli : impossible d'utiliser votre arme.");
                return true;
            }
        return false;
    }

    // ---------------------------------------------------------------- Aquadome : glyphe en croix, cibles gardees, IA
    private static final int GLYCOL = 4347, PAR_ICI = 4336, GRAS = 4352, PINCENDIE = 4343, PERFORAGE = 4337;
    private static final int FLAGELLATION = 1057; // Floribonde (Tynril) : croix de 6 autour du lanceur
    private static final int GLYCOL_PO = 6, PERFORAGE_PO = 4;
    private static final int GOBUS_PO = 63; // Gobus (comme Abrak) : Gobstruction touche toute la croix (zone X_)
    private static final Map<Fighter, ArrayList<Fighter>> CIBLES = new WeakHashMap<>();

    /** glyphes qui agissent en fin de tour (476 : Blop) */
    public static boolean finDeTour(int sort) { return sort == 476 || sort == GLYCOL; }

    /** Par ici, Gras de maree : tous les effets du sort visent la cible du depart, meme deplacee par un effet precedent */
    public static ArrayList<Fighter> cibles(Fighter lanceur, int sort, int effet, ArrayList<Fighter> cibles) {
        if (sort != PAR_ICI && sort != GRAS) return cibles;
        synchronized (CIBLES) {
            if (effet == 0) { CIBLES.put(lanceur, new ArrayList<>(cibles)); return cibles; }
            ArrayList<Fighter> l = new ArrayList<>(CIBLES.getOrDefault(lanceur, new ArrayList<>()));
            l.removeIf(Fighter::isDead);
            return l;
        }
    }
    /** case de l'effet : pour repousser une cible deja deplacee, il faut partir de sa case actuelle */
    public static GameCase caseEffet(int sort, int effet, GameCase cell, List<Fighter> cibles) {
        return sort == GRAS && effet == 5 && !cibles.isEmpty() ? cibles.get(0).getCell() : cell;
    }

    /** IA : sorts qui attirent mais font aussi des dommages -> lances comme une attaque normale */
    private static final int CHAUPAGE = 4317; // Courtilieur : degats puis attire de 4 (lance meme si la cible est a portee de marche)
    public static boolean attaqueQuiAttire(int sort) { return sort == PAR_ICI || sort == GRAS || sort == PINCENDIE || sort == MAREE || sort == CHAUPAGE; }
    /** IA : sort lance sur soi dont la zone touche l'ennemi */
    public static boolean dansLaZone(Fight fight, Fighter lanceur, int sort, GameCase ennemi) {
        int d = PathFinding.getDistanceBetween(fight.getMap(), lanceur.getCell().getId(), ennemi.getId());
        if (sort == PERFORAGE) return d <= PERFORAGE_PO;
        return (sort == FLAGELLATION && d <= GLYCOL_PO || sort == GLYCOL && d <= GLYCOL_PO || sort == MAREE && d <= MAREE_PO || sort == GOBSTRUCTION && d <= GOBUS_PO) && PathFinding.casesAreInSameLine(fight.getMap(), lanceur.getCell().getId(), ennemi.getId(), 'z', 70);
    }

    private static int distance(Fight fight, Fighter a, Fighter b) {
        if (a == null || a.getCell() == null || b.getCell() == null) return 99;
        return PathFinding.getDistanceBetween(fight.getMap(), a.getCell().getId(), b.getCell().getId());
    }
}
