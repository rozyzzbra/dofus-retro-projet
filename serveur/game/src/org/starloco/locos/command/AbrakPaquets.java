package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.common.Formulas;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.data.login.ObjectData;
import org.starloco.locos.game.action.ExchangeAction;
import org.starloco.locos.game.world.World;
import org.starloco.locos.object.GameObject;
import org.starloco.locos.object.ObjectTemplate;
import org.starloco.locos.object.entity.Fragment;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Objets a ouvrir : Fragment Magique (runes du concasseur) et paquets de cartes Tragic The Gardening.
 * Chaque refus est explique dans le chat (avant : rien ne se passait).
 */
public final class AbrakPaquets {
    private AbrakPaquets() {}

    private static final int FRAGMENT = 8378;
    private static final int TYPE_PAQUET = 123;
    private static final int CLASSEUR = 12805;
    private static final int PAQUET_COMMUNES = 14050; // 14050 communes, 14051 rares, 14052 epiques
    private static final int PAQUET_ULTIMES = 14053; // une carte unique (rarete 4) de n'importe quelle famille
    /** Chances par rarete : commune, rare, epique, unique. */
    private static final int[] CHANCES = {70, 22, 7, 1};

    /** famille:communes/rares/epiques/uniques|... (creations/objets/cartes-paquets/generer.py, donnees du client 1.50) */
    private static final String CARTES = "1:15001,15002,15003,15004/15005,15006/15007/15008|2:15009,15010,15011,15012,15013/15014/15015,15016,15017,15018,15019,15020/15021|3:15022,15023,15024,15025,15026/15027,15028,15029/15030,15031/15032|4:15033,15034,15035,15036,15037,15038,15039,15040,15041,15042,15043,15044,15045/15046,15047,15048,15049,15050,15051,15052,15053/15054,15055,15056/15057,15058,15059|5:15060,15061,15062/15063/15064,15065,15066/15067|6:15068,15069,15070,15073/15074,15075,15076,15077,15078/15079/15080|7:15081,15082,15083/15084,15088,15089/15085,15086/15087|8:15090,15091,15092,15095,15096,15097,15098,15100,15282/15099/15093/15094|9:15101,15102,15103/15104,15105,15106,15107//15108|10:15109,15110,15111,15112,15117/15113,15114,15115,15116,15118,15119/15120,15461/15121|12:15122,15123/15124,15125//15126|13:15127,15128/15129,15130,15131,15132,15133/15134,15136,15463/15135|14:/15137,15138,15139,15140,15141,15142,15143,15144,15145,15146,15147,15148//15149|15:15150/15151,15152/15153,15154,15155,15156,15157/15158|16:15159,15160,15161/15162,15163,15164,15165/15166,15167,15168/15169|18:15170,15171,15172,15173/15174,15175,15462/15176,15177,15178/15179|19:15180,15181,15182,15183,15184,15185,15186,15187/15188,15189,15190/15191,15192,15193,15194/15195|20:15196,15197,15198,15202,15203,15204,15206/15199,15200,15205,15207/15201,15208,15209,15210,15211/15212|21:15213,15214,15215,15216,15222/15217,15223,15224,15225/15218,15219,15220/15221|22:15226,15227,15228,15229/15230,15231,15232,15233,15234,15235,15236/15237,15238,15239,15240,15241,15242/15243|23:15244,15245,15246,15247/15248,15249,15250,15251/15252,15253,15254,15255,15256/15257|26:15258,15259,15260,15261,15262,15263,15264,15265/15266,15267//15268|27:15270,15272,15273/15274,15275/15271/15269|28:15276,15280,15281,15460/15277,15283,15284/15278,15464/15279|29:15285,15286/15289/15287/15288|30:15290,15291,15292,15293,15294/15295/15296,15297,15298,15299,15300,15301/15302|31:15303,15304/15305,15306,15307,15308,15309/15310,15311/15312|33:15313/15314,15315,15316//15317|34:15318,15319,15321,15322,15323,15324,15325,15326,15327/15328,15329,15330,15331,15332/15320,15333/15335|35:15336,15341,15342,15343/15334,15337,15338,15339,15340/15344,15345,15347,15348/15349|36:/15346,15350,15351,15352,15353,15354,15355/15356,15357,15358/15359|37:15360,15361,15362,15363,15364,15365/15366,15367/15368/15369|38:15370,15371,15372/15373,15374,15375//15376|39:15377,15378,15379,15380,15381,15382,15383,15384/15385//15386|40:15071,15072/15387,15388,15389/15390/15391|41:/15392,15393,15394,15395,15396/15397,15398/15399,15400,15401,15402|42:/15403,15404,15405/15406,15407/15408|43:/15409,15410,15411,15459//15412|44:/15413,15414,15415,15416/15417/15418|45:15419,15420,15421,15422,15423//15425/15424|46:15427,15428,15429,15431,15432/15430/15426/15433|47:15434,15440,15441/15435,15436,15437,15438,15439/15443/15442|48:15444,15448/15445,15446,15447//15449|49:/15450,15453,15456/15451,15452,15454,15455,15457/15458";
    private static final Map<Integer, List<List<Integer>>> FAMILLES = new HashMap<>();

    static {
        for (String bloc : CARTES.split("\\|")) {
            String[] s = bloc.split(":");
            List<List<Integer>> raretes = new ArrayList<>();
            for (String ids : s[1].split("/", -1)) {
                List<Integer> l = new ArrayList<>();
                for (String id : ids.split(",")) if (!id.isEmpty()) l.add(Integer.parseInt(id));
                raretes.add(l);
            }
            FAMILLES.put(Integer.parseInt(s[0]), raretes);
        }
    }

    /** Famille d'une carte (id objet), 0 si inconnue. */
    static int familleDe(int objet) {
        if (objet > 15464) objet -= 464; // carte brillante : meme famille que la carte normale
        for (Map.Entry<Integer, List<List<Integer>>> e : FAMILLES.entrySet())
            for (List<Integer> l : e.getValue()) if (l.contains(objet)) return e.getKey();
        return 0;
    }

    /** Cartes existantes d'une famille (toutes raretes). */
    static List<Integer> cartesDeFamille(int famille) {
        List<Integer> r = new ArrayList<>();
        List<List<Integer>> f = FAMILLES.get(famille);
        if (f != null) for (List<Integer> l : f) r.addAll(existantes(l));
        return r;
    }

    static java.util.Set<Integer> familles() { return FAMILLES.keySet(); }

    /** Donne des objets (sac + message du chat). */
    static boolean donnerObjet(Player p, int tpl, int quantite) { return donner(p, tpl, quantite, "RECYCLEUR"); }

    /** Paquet "OU guid|cible|case|quantite". Vrai si l'objet est un fragment ou un paquet de cartes (demande traitee). */
    public static boolean utiliser(Player p, String packet) {
        if (p == null) return false;
        int guid, quantite = 1;
        try {
            String[] infos = packet.substring(2).split("\\|");
            guid = Integer.parseInt(infos[0]);
            if (infos.length > 3) quantite = Integer.parseInt(infos[3]);
        } catch (Exception e) {
            return false;
        }
        GameObject o = p.getItems().get(guid);
        if (o == null || o.getTemplate() == null) return false;
        boolean fragment = o.getTemplate().getId() == FRAGMENT;
        int type = o.getTemplate().getType();
        boolean classeur = o.getTemplate().getId() == CLASSEUR, carte = type >= 119 && type <= 122;
        if (!fragment && !classeur && !carte && type != TYPE_PAQUET) return false;

        if (p.getFight() != null) {
            p.sendMessage("Impossible d'ouvrir cet objet en combat.");
            return true;
        }
        ExchangeAction<?> ea = p.getExchangeAction();
        if (ea != null && ea.getType() != ExchangeAction.BREAKING_OBJECTS) {
            p.sendMessage("Ferme d'abord la fen\u00eatre ouverte (\u00e9change, banque, atelier...).");
            return true;
        }
        // heros joue depuis la fenetre de son maitre : c'est le classeur du maitre
        Player maitre = org.starloco.locos.fight.Fight.abrakPiloteur(p);
        if (maitre == null) maitre = p;
        if (classeur) {
            AbrakClasseur.ouvrir(maitre);
            return true;
        }
        if (carte) {
            if (AbrakClasseur.utiliserCarte(maitre, o.getTemplate().getId())) {
                org.starloco.locos.kernel.JournalMouvements.objet("PAQUET", "perso:" + p.getId(), "neant", guid, o.getTemplate().getId(), 1, "carte rangee au classeur du compte " + maitre.getAccID());
                p.removeItem(guid, 1, true, true);
            }
            donnerClasseur(maitre);
            SocketManager.GAME_SEND_Ow_PACKET(p);
            return true;
        }
        if (fragment) ouvrirFragment(p, o);
        else ouvrirPaquet(p, o, Math.max(1, Math.min(quantite, Math.min(100, o.getQuantity()))));
        SocketManager.GAME_SEND_Ow_PACKET(p);
        return true;
    }

    private static void ouvrirFragment(Player p, GameObject o) {
        List<World.Couple<Integer, Integer>> runes = o instanceof Fragment ? new ArrayList<>(((Fragment) o).getRunes()) : new ArrayList<>();
        org.starloco.locos.kernel.JournalMouvements.objet("PAQUET", "perso:" + p.getId(), "neant", o.getGuid(), o.getTemplate().getId(), 1, "fragment ouvert");
        p.removeItem(o.getGuid(), 1, true, true);
        boolean vide = true;
        for (World.Couple<Integer, Integer> c : runes)
            if (donner(p, c.first, c.second, "PAQUET")) vide = false;
        if (vide) p.sendMessage("Ce fragment ne contenait aucune rune.");
    }

    private static void ouvrirPaquet(Player p, GameObject o, int quantite) {
        int tpl = o.getTemplate().getId();
        Map<Integer, Integer> gains = new HashMap<>();
        int ouverts = 0;
        for (int i = 0; i < quantite; i++) {
            int carte = tirer(tpl);
            if (carte == -1) break;
            gains.merge(carte, 1, Integer::sum);
            ouverts++;
        }
        if (ouverts == 0) {
            p.sendMessage("Aucune carte n'existe pour ce paquet.");
            return;
        }
        org.starloco.locos.kernel.JournalMouvements.objet("PAQUET", "perso:" + p.getId(), "neant", o.getGuid(), tpl, ouverts, "paquets de cartes ouverts");
        p.removeItem(o.getGuid(), ouverts, true, true);
        for (Map.Entry<Integer, Integer> e : gains.entrySet()) donner(p, e.getKey(), e.getValue(), "PAQUET");
        Player maitre = org.starloco.locos.fight.Fight.abrakPiloteur(p);
        donnerClasseur(maitre == null ? p : maitre);
    }

    /** Le classeur est offert avec la premiere carte. */
    private static void donnerClasseur(Player p) {
        if (p.getItemTemplate(CLASSEUR) == null) donner(p, CLASSEUR, 1, "PAQUET");
    }

    /** Carte au hasard pour ce paquet (-1 = aucune). */
    static int tirer(int paquet) {
        List<List<Integer>> choix = new ArrayList<>();
        if (paquet == PAQUET_ULTIMES) {
            for (int i = 0; i < 4; i++) choix.add(new ArrayList<>());
            for (List<List<Integer>> f : FAMILLES.values()) choix.get(3).addAll(existantes(f.get(3)));
        } else if (paquet >= PAQUET_COMMUNES && paquet < PAQUET_ULTIMES) {
            // paquets "communes / rares / epiques" : une carte de cette rarete, toutes familles confondues
            int r = paquet - PAQUET_COMMUNES;
            for (int i = 0; i < 4; i++) choix.add(new ArrayList<>());
            for (List<List<Integer>> f : FAMILLES.values()) choix.get(r).addAll(existantes(f.get(r)));
        } else {
            List<List<Integer>> f = FAMILLES.get(paquet - 14000);
            if (f == null) return -1;
            for (List<Integer> l : f) choix.add(existantes(l));
        }
        int total = 0;
        for (int i = 0; i < 4; i++) if (!choix.get(i).isEmpty()) total += CHANCES[i];
        if (total == 0) return -1;
        int de = Formulas.getRandomValue(1, total);
        for (int i = 0; i < 4; i++) {
            List<Integer> l = choix.get(i);
            if (l.isEmpty()) continue;
            de -= CHANCES[i];
            if (de <= 0) return l.get(Formulas.getRandomValue(0, l.size() - 1));
        }
        return -1;
    }

    private static List<Integer> existantes(List<Integer> ids) {
        List<Integer> l = new ArrayList<>();
        for (int id : ids) if (World.world.getObjTemplate(id) != null) l.add(id);
        return l;
    }

    /** Ajoute l'objet au sac (empile si possible) et l'annonce dans le chat. */
    private static boolean donner(Player p, int tpl, int quantite, String type) {
        ObjectTemplate t = World.world.getObjTemplate(tpl);
        if (t == null || quantite < 1) return false;
        GameObject n = t.createNewItem(quantite, true);
        if (n == null) return false;
        org.starloco.locos.kernel.JournalMouvements.objet(type, "monde", "perso:" + p.getId(), n.getGuid(), tpl, quantite, "objet donne");
        if (p.addItem(n, true, false)) World.world.addGameObject(n);
        else ((ObjectData) DatabaseManager.get(ObjectData.class)).delete(n); // empile sur un objet existant
        SocketManager.GAME_SEND_Im_PACKET(p, "021;" + quantite + "~" + tpl);
        return true;
    }
}
