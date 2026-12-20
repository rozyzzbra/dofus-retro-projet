package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.client.other.Party;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.fight.Fight;
import org.starloco.locos.game.world.World;

import java.util.ArrayList;
import java.util.List;

/** Mode heros pilote depuis la page web/heros.html (API sur le port 8082, /heros/...). */
public final class AbrakHeros {
    private AbrakHeros() {}

    /** Persos dans le groupe d'un maitre (un combat en prend 8 par equipe, dans l'ordre du groupe). */
    public static final int MAX_HEROS = 16;

    // Options "rassembler drops / kamas" du perso principal (actives par defaut), gardees dans abrak-heros-options.txt
    private static java.util.Set<String> sans;

    private static synchronized java.util.Set<String> sans() {
        if (sans == null) {
            sans = new java.util.HashSet<>();
            try {
                for (String l : java.nio.file.Files.readAllLines(java.nio.file.Paths.get("abrak-heros-options.txt")))
                    if (!l.trim().isEmpty()) sans.add(l.trim());
            } catch (Exception ignored) {}
        }
        return sans;
    }

    private static synchronized void sauver() {
        try {
            java.nio.file.Files.write(java.nio.file.Paths.get("abrak-heros-options.txt"), sans());
        } catch (Exception e) {
            System.out.println("abrak-heros-options.txt : " + e);
        }
    }

    public static boolean rassembleDrops(Player maitre) { return maitre != null && !sans().contains("drops:" + maitre.getId()); }

    public static boolean rassembleKamas(Player maitre) { return maitre != null && !sans().contains("kamas:" + maitre.getId()); }

    // options desactivees par defaut : cle "+..." presente = active
    public static boolean pretAuto(Player maitre) { return maitre != null && sans().contains("+pret:" + maitre.getId()); }

    public static boolean sansXp(Player p) { return p != null && sans().contains("+noxp:" + p.getId()); }

    public static boolean soins(Player maitre) { return maitre != null && sans().contains("+soins:" + maitre.getId()); }

    /** Le maitre utilise un objet de soin hors combat : ses heros (groupe) sont soignes de la meme valeur. */
    public static boolean soignerHeros(Player m, int val) {
        if (m == null || val <= 0 || m.getParty() == null || m.getParty().getMaster() != m || !soins(m)) return false;
        boolean fait = false;
        for (Player o : new ArrayList<>(m.getParty().getPlayers())) {
            if (o == m || !o.isOnline() || o.getFight() != null || o.getCurPdv() >= o.getMaxPdv()) continue;
            int v = Math.min(val, o.getMaxPdv() - o.getCurPdv());
            o.setPdv(o.getCurPdv() + v);
            org.starloco.locos.common.SocketManager.GAME_SEND_STATS_PACKET(o);
            org.starloco.locos.common.SocketManager.GAME_SEND_Im_PACKET(o, "01;" + v);
            fait = true;
        }
        return fait;
    }

    // Pierre d'ame automatique (options du perso lui-meme)
    public static boolean pierreBoss(Player p) { return p != null && sans().contains("+paBoss:" + p.getId()); }

    public static boolean pierreArchi(Player p) { return p != null && sans().contains("+paArchi:" + p.getId()); }

    public static boolean pierreTout(Player p) { return p != null && sans().contains("+paTout:" + p.getId()); }

    // perso -> {guid pierre equipee, guid ancienne arme ou -1}
    private static final java.util.Map<Integer, int[]> armes = new java.util.concurrent.ConcurrentHashMap<>();

    /** Placement d'un combat PvM : equipe une pierre d'ame vide si l'option le demande. */
    public static void pierreDebut(Player p, boolean boss, boolean archi) {
        if (p == null || !p.isOnline() || p.getGameClient() == null) return;
        if (!(pierreTout(p) || boss && pierreBoss(p) || archi && pierreArchi(p))) return;
        org.starloco.locos.object.GameObject arme = p.getObjetByPos(org.starloco.locos.kernel.Constant.ITEM_POS_ARME);
        if (arme != null && arme.getTemplate().getType() == org.starloco.locos.kernel.Constant.ITEM_TYPE_PIERRE_AME) return;
        org.starloco.locos.object.GameObject pierre = null;
        for (org.starloco.locos.object.GameObject o : new ArrayList<>(p.getItems().values()))
            if (o.getPosition() == org.starloco.locos.kernel.Constant.ITEM_POS_NO_EQUIPED && o.getTemplate().getType() == org.starloco.locos.kernel.Constant.ITEM_TYPE_PIERRE_AME) {
                pierre = o;
                break;
            }
        if (pierre == null) {
            org.starloco.locos.common.SocketManager.GAME_SEND_MESSAGE(p, "Pierre d'ame automatique : aucune pierre d'ame vide dans l'inventaire.");
            return;
        }
        int ancienne = arme == null ? -1 : arme.getGuid();
        if (arme != null) p.getGameClient().movementObject("OM" + ancienne + "|-1");
        p.getGameClient().movementObject("OM" + pierre.getGuid() + "|1");
        org.starloco.locos.object.GameObject mise = p.getObjetByPos(org.starloco.locos.kernel.Constant.ITEM_POS_ARME);
        if (mise != null && mise.getTemplate().getType() == org.starloco.locos.kernel.Constant.ITEM_TYPE_PIERRE_AME) {
            armes.put(p.getId(), new int[]{mise.getGuid(), ancienne});
        } else if (ancienne != -1 && p.getObjetByPos(org.starloco.locos.kernel.Constant.ITEM_POS_ARME) == null) {
            p.getGameClient().movementObject("OM" + ancienne + "|1"); // echec : on remet l'arme
        }
    }

    /** Fin de combat : on remet l'arme d'avant la pierre d'ame. */
    public static void pierreFin(final Player p) {
        final int[] a = p == null ? null : armes.remove(p.getId());
        if (a == null) return;
        org.starloco.locos.util.TimerWaiter.addNext(() -> {
            try {
                if (p.getFight() != null || p.getGameClient() == null) return;
                org.starloco.locos.object.GameObject cur = p.getObjetByPos(org.starloco.locos.kernel.Constant.ITEM_POS_ARME);
                if (cur != null && cur.getGuid() == a[0]) p.getGameClient().movementObject("OM" + a[0] + "|-1");
                if (a[1] != -1 && p.getObjetByPos(org.starloco.locos.kernel.Constant.ITEM_POS_ARME) == null && p.getItems().get(a[1]) != null)
                    p.getGameClient().movementObject("OM" + a[1] + "|1");
            } catch (Exception e) {
                e.printStackTrace();
            }
        }, 1500);
    }

    // ---------- Equipes : groupes de heros enregistres par perso principal (abrak-equipes.txt) ----------
    // ligne : idPerso <tab> nom <tab> icone <tab> nom1,nom2,...
    private static List<String[]> equipes;

    private static synchronized List<String[]> equipes() {
        if (equipes == null) {
            equipes = new ArrayList<>();
            try {
                for (String l : java.nio.file.Files.readAllLines(java.nio.file.Paths.get("abrak-equipes.txt"), java.nio.charset.StandardCharsets.UTF_8)) {
                    String[] t = l.split("\t", -1);
                    if (t.length == 4) equipes.add(t);
                }
            } catch (Exception ignored) {}
        }
        return equipes;
    }

    private static synchronized void sauverEquipes() {
        List<String> l = new ArrayList<>();
        for (String[] t : equipes()) l.add(String.join("\t", t));
        try {
            java.nio.file.Files.write(java.nio.file.Paths.get("abrak-equipes.txt"), l, java.nio.charset.StandardCharsets.UTF_8);
        } catch (Exception e) {
            System.out.println("abrak-equipes.txt : " + e);
        }
    }

    private static synchronized String[] equipe(Player p, String nom) {
        for (String[] t : equipes())
            if (t[0].equals(String.valueOf(p.getId())) && t[1].equalsIgnoreCase(nom)) return t;
        return null;
    }

    static synchronized String equipesJson(Player p, java.util.function.Function<String, String> js) {
        StringBuilder b = new StringBuilder("[");
        boolean first = true;
        for (String[] t : equipes()) {
            if (!t[0].equals(String.valueOf(p.getId()))) continue;
            if (!first) b.append(',');
            first = false;
            b.append("{\"nom\":").append(js.apply(t[1])).append(",\"icone\":").append(t[2].isEmpty() ? "0" : t[2])
             .append(",\"membres\":").append(js.apply(t[3].replace(",", ", "))).append(",\"taille\":").append(t[3].isEmpty() ? 0 : t[3].split(",").length).append('}');
        }
        return b.append(']').toString();
    }

    private static synchronized String equipeCreer(Player p, String arg) {
        String nom = arg == null ? "" : arg, icone = "0";
        int i = nom.lastIndexOf('|');
        if (i >= 0) {
            icone = nom.substring(i + 1).replaceAll("[^0-9]", "");
            nom = nom.substring(0, i);
        }
        nom = nom.replaceAll("[\\t\\r\\n|,]", " ").trim();
        if (nom.isEmpty()) return "Donne un nom a l'equipe.";
        if (nom.length() > 20) nom = nom.substring(0, 20);
        List<String> noms = new ArrayList<>();
        if (p.getParty() != null) for (Player o : p.getParty().getPlayers()) noms.add(o.getName());
        else noms.add(p.getName());
        if (noms.size() < 2) return "Groupe d'abord les heros a mettre dans l'equipe (Rechercher les heros).";
        String[] t = equipe(p, nom);
        if (t == null) {
            int n = 0;
            for (String[] e : equipes()) if (e[0].equals(String.valueOf(p.getId()))) n++;
            if (n >= 12) return "12 equipes maximum.";
            equipes().add(new String[]{String.valueOf(p.getId()), nom, icone.isEmpty() ? "0" : icone, String.join(",", noms)});
        } else {
            t[2] = icone.isEmpty() ? "0" : icone;
            t[3] = String.join(",", noms);
        }
        sauverEquipes();
        return "Equipe " + nom + " enregistree (" + noms.size() + " personnages).";
    }

    private static synchronized String equipeSuppr(Player p, String nom) {
        String[] t = equipe(p, nom == null ? "" : nom);
        if (t == null) return "Equipe introuvable.";
        equipes().remove(t);
        sauverEquipes();
        return "Equipe " + t[1] + " supprimee.";
    }

    /** Met o dans le groupe de p (cree le groupe si besoin). */
    static void grouper(Player p, Player o) {
        if (p.getParty() == null) {
            Party party = new Party(p, o);
            SocketManager.GAME_SEND_GROUP_CREATE(p.getGameClient(), party);
            SocketManager.GAME_SEND_PL_PACKET(p.getGameClient(), party);
            SocketManager.GAME_SEND_GROUP_CREATE(o.getGameClient(), party);
            SocketManager.GAME_SEND_PL_PACKET(o.getGameClient(), party);
            p.setParty(party);
            o.setParty(party);
            SocketManager.GAME_SEND_ALL_PM_ADD_PACKET(p.getGameClient(), party);
            SocketManager.GAME_SEND_ALL_PM_ADD_PACKET(o.getGameClient(), party);
        } else {
            SocketManager.GAME_SEND_GROUP_CREATE(o.getGameClient(), p.getParty());
            SocketManager.GAME_SEND_PL_PACKET(o.getGameClient(), p.getParty());
            SocketManager.GAME_SEND_PM_ADD_PACKET_TO_GROUP(p.getParty(), o);
            p.getParty().addPlayer(o);
            o.setParty(p.getParty());
            SocketManager.GAME_SEND_ALL_PM_ADD_PACKET(o.getGameClient(), p.getParty());
            SocketManager.GAME_SEND_PR_PACKET(o);
        }
    }

    /** Forme le groupe de l'equipe : p devient le maitre, seuls les membres de l'equipe connectes sur ce PC sont groupes. */
    private static String equipeGrouper(Player p, String nom) {
        String[] t = equipe(p, nom == null ? "" : nom);
        if (t == null) return "Equipe introuvable.";
        if (p.getFight() != null) return "Impossible en combat.";
        java.util.Set<String> noms = new java.util.HashSet<>();
        for (String n : t[3].split(",")) noms.add(n.toLowerCase());
        for (Player o : equipe(p))
            if (o.getParty() != null && o.getFight() == null) o.getParty().leave(o);
        int n = 0;
        for (Player o : equipe(p)) {
            if (o == p || !noms.contains(o.getName().toLowerCase()) || o.getParty() != null || o.getFight() != null || o.isInPrison()) continue;
            if (p.getParty() != null && p.getParty().getPlayers().size() >= MAX_HEROS) break;
            grouper(p, o);
            n++;
        }
        if (p.getParty() == null) return "Aucun membre de l'equipe " + t[1] + " n'est connecte sur ce PC.";
        p.getParty().setMaster(p);
        return "Equipe " + t[1] + " groupee : " + n + " heros, " + p.getName() + " est le maitre.";
    }

    /**
     * Fenetre "Rechercher les heros" : noms = persos coches. Connecte (sans fenetre) ceux qui ne le sont pas,
     * retire du groupe les heros decoches, groupe les autres ; p devient le maitre.
     */
    private static String valider(Player p, String noms) {
        if (p.getFight() != null || p.isInPrison()) return "Impossible en combat ou en prison.";
        if (p.getExchangeAction() != null) return "Termine d'abord l'echange en cours.";
        java.util.LinkedHashSet<String> choix = new java.util.LinkedHashSet<>();
        for (String n : (noms == null ? "" : noms).split(","))
            if (!n.trim().isEmpty() && !n.trim().equalsIgnoreCase(p.getName())) choix.add(n.trim().toLowerCase());
        if (choix.size() > MAX_HEROS - 1) return MAX_HEROS + " persos maximum (toi compris).";
        List<String> refus = new ArrayList<>();
        if (p.getParty() != null && p.getParty().getMaster() != p && p.getParty().getChief() != p) p.getParty().leave(p);
        for (Player o : equipe(p))
            if (o != p && !choix.contains(o.getName().toLowerCase()) && o.getParty() != null && o.getParty() == p.getParty() && o.getFight() == null) o.getParty().leave(o);
        int n = 0;
        for (String nom : choix) {
            Player h = null;
            for (Player o : equipe(p)) if (o.getName().equalsIgnoreCase(nom)) h = o;
            if (h == null) {
                String err = AbrakSansFenetre.ouvrir(p, nom);
                if (err != null) { refus.add(err); continue; }
                h = World.world.getPlayerByName(nom);
            }
            if (h == null) continue;
            if (h.getParty() != null && h.getParty() == p.getParty()) { n++; continue; }
            if (h.getFight() != null || h.isInPrison()) { refus.add(h.getName() + " est occupe."); continue; }
            if (h.getParty() != null) h.getParty().leave(h);
            if (p.getParty() != null && p.getParty().getPlayers().size() >= MAX_HEROS) { refus.add("groupe complet"); break; }
            grouper(p, h);
            n++;
        }
        if (p.getParty() != null && p.getParty().getMaster() != p) p.getParty().setMaster(p);
        return n + " heros dans ton groupe." + (refus.isEmpty() ? "" : " " + String.join(" ", refus));
    }

    /** Bouton "Sauvegarder" des options : liste "cle~perso~0|1" separee par des virgules. */
    private static String options(Player p, String liste) {
        int n = 0;
        StringBuilder err = new StringBuilder();
        for (String l : (liste == null ? "" : liste).split(",")) {
            String[] t = l.split("~");
            if (t.length != 3) continue;
            Player o = null;
            for (Player x : equipe(p)) if (x.getName().equalsIgnoreCase(t[1])) o = x;
            if (o == null) { err.append(' ').append(t[1]).append(" n'est plus connecte."); continue; }
            boolean veut = t[2].equals("1"), est;
            Party party = o.getParty();
            switch (t[0]) {
                case "drops": est = rassembleDrops(o); break;
                case "kamas": est = rassembleKamas(o); break;
                case "pret": est = pretAuto(o); break;
                case "soins": est = soins(o); break;
                case "noxp": est = sansXp(o); break;
                case "paBoss": est = pierreBoss(o); break;
                case "paArchi": est = pierreArchi(o); break;
                case "paTout": est = pierreTout(o); break;
                case "passe":
                    if (party == null || party.getMaster() == null) { if (veut) err.append(" Groupe d'abord tes heros pour passer leurs tours."); continue; }
                    est = party.getOptionByPlayer(o).passAuto();
                    break;
                default: continue;
            }
            if (veut == est) continue;
            action(p, t[0], o.getName());
            n++;
        }
        return (n == 0 ? "Aucun changement." : "Options sauvegardees.") + err;
    }

    /** Commande .tuto : le mode heros en quelques lignes. */
    public static boolean tuto(Player p) {
        String[] l = {
            "<b>Mode heros</b>",
            "1. Clique sur la couronne au-dessus du chat (ou /heros) pour ouvrir <b>Mes heros</b>.",
            "2. <b>Creer un heros</b> : choisis un compte, puis la classe et le nom. Il faut un compte par heros.",
            "3. <b>Rechercher les heros</b> : coche ceux a jouer puis Valider. Jusqu'a " + MAX_HEROS + " persos, dont 8 par combat.",
            "4. Touche <b>W</b> : passe d'un perso a l'autre. En combat la fenetre change toute seule a chaque tour.",
            "5. Inventaire, icone coffre (ou touche <b>X</b>) : coffre partage entre tes heros.",
            "6. <b>Mes options</b> : drops, kamas, XP, tours automatiques, pierre d'ame. Clique sur Sauvegarder."
        };
        for (String s : l) p.sendMessage(s);
        return true;
    }

    private static String guilde(Player o) {
        try {
            return o == null || o.getGuildMember() == null ? "" : o.getGuildMember().getGuild().getName();
        } catch (Exception e) {
            return "";
        }
    }

    private static synchronized boolean basculer(String cle) {
        boolean actif = sans().remove(cle);
        if (!actif) sans().add(cle);
        sauver();
        return actif;
    }

    /** Persos en ligne joues depuis la meme IP que p (p compris) ET dont le compte a autorise celui de p (securite : AbrakLiens). */
    public static List<Player> equipe(Player p) {
        List<Player> l = new ArrayList<>();
        String ip = p.getAccount().getCurrentIp();
        for (Player o : World.world.getOnlinePlayers())
            if (o.getAccount() != null && ip.equals(o.getAccount().getCurrentIp()) && AbrakLiens.autorise(p.getAccount(), o.getAccount())) l.add(o);
        return l;
    }

    private static final java.util.Map<String, Object[]> cachePersos = new java.util.concurrent.ConcurrentHashMap<>();
    /** Persos des comptes joues depuis cette IP (cache 15 s : la fenetre rafraichit souvent). */
    @SuppressWarnings("unchecked")
    private static List<String[]> persosDeIp(String ip) {
        Object[] c = cachePersos.get(ip == null ? "" : ip);
        if (c != null && System.currentTimeMillis() - (Long) c[0] < 15000) return (List<String[]>) c[1];
        List<String[]> l = org.starloco.locos.database.DatabaseManager.get(org.starloco.locos.database.data.login.PlayerData.class).abrakPersosDeIp(ip);
        if (ip != null) cachePersos.put(ip, new Object[]{System.currentTimeMillis(), l});
        return l;
    }

    public static String etat(Player p, java.util.function.Function<String, String> js) {
        StringBuilder b = new StringBuilder("{\"ok\":true,\"persos\":[");
        boolean first = true;
        for (Player o : equipe(p)) {
            if (!first) b.append(',');
            first = false;
            Party party = o.getParty();
            b.append("{\"nom\":").append(js.apply(o.getName()))
             .append(",\"classe\":").append(o.getClasse())
             .append(",\"niveau\":").append(o.getLevel())
             .append(",\"pv\":").append(o.getCurPdv()).append(",\"pvMax\":").append(o.getMaxPdv())
             .append(",\"pods\":").append(o.getPodUsed()).append(",\"podsMax\":").append(o.getMaxPod())
             .append(",\"pp\":").append((o.getClasse() == 3 ? 120 : 100) + o.getTotalStats(false).getEffect(org.starloco.locos.kernel.Constant.STATS_ADD_PROS)
                     + o.getTotalStats(false).getEffect(org.starloco.locos.kernel.Constant.STATS_ADD_CHAN) / 10)
             .append(",\"sexe\":").append(o.getSexe())
             .append(",\"carte\":").append(o.getCurMap() == null ? 0 : o.getCurMap().getId())
             .append(",\"combat\":").append(o.getFight() != null)
             .append(",\"groupe\":").append(party != null)
             .append(",\"passe\":").append(party != null && party.getMaster() != null && party.getOptionByPlayer(o) != null && party.getOptionByPlayer(o).passAuto())
             .append(",\"tour\":").append(o.getFight() != null && o.getFight().getFighterByGameOrder() != null && o.getFight().getFighterByGameOrder().getPlayer() == o)
             .append(",\"maitre\":").append(party != null && party.getMaster() != null && party.getMaster().getId() == o.getId())
             .append(",\"drops\":").append(rassembleDrops(o))
             .append(",\"kamas\":").append(rassembleKamas(o))
             .append(",\"pret\":").append(pretAuto(o))
             .append(",\"soins\":").append(soins(o))
             .append(",\"noxp\":").append(sansXp(o))
             .append(",\"look\":").append(js.apply(o.getGfxId() + "|" + o.getColor1() + "|" + o.getColor2() + "|" + o.getColor3() + "|" + o.getGMStuffString())).append(",\"compte\":").append(js.apply(o.getAccount().getName()))
             .append(",\"guilde\":").append(js.apply(guilde(o)))
             .append(",\"paBoss\":").append(pierreBoss(o))
             .append(",\"paArchi\":").append(pierreArchi(o))
             .append(",\"paTout\":").append(pierreTout(o))
             .append(",\"sansFenetre\":").append(AbrakSansFenetre.sansFenetre(o))
             .append('}');
        }
        // heros deconnectes : persos des comptes deja joues depuis ce PC (bouton Connecter)
        java.util.Set<Integer> comptesEnLigne = new java.util.HashSet<>();
        for (Player o : World.world.getOnlinePlayers()) if (o.getAccount() != null) comptesEnLigne.add(o.getAccount().getId());
        for (String[] h : persosDeIp(p.getAccount().getCurrentIp())) {
            if (comptesEnLigne.contains(Integer.parseInt(h[4]))) continue;
            if (!AbrakLiens.autorise(p.getAccount().getId(), Integer.parseInt(h[4]))) continue; // securite : seulement les comptes lies
            if (!first) b.append(',');
            first = false;
            b.append("{\"nom\":").append(js.apply(h[0])).append(",\"classe\":").append(h[1]).append(",\"sexe\":").append(h[2])
             .append(",\"niveau\":").append(h[3])
             .append(",\"look\":").append(js.apply(h[1] + h[2] + "|" + h[6] + "|" + h[7] + "|" + h[8] + "|")).append(",\"compte\":").append(js.apply(h[5] == null ? "" : h[5]))
             .append(",\"guilde\":").append(js.apply(guilde(World.world.getPlayerByName(h[0])))).append(",\"horsLigne\":true}");
        }
        return b.append("],\"equipes\":").append(equipesJson(p, js)).append('}').toString();
    }

    /** Execute une action du mode heros pour le perso p (le maitre). Renvoie le message a afficher. */
    public static String action(Player p, String a) {
        return action(p, a, null);
    }

    public static String action(Player p, String a, String cibleNom) {
        switch (a) {
            case "equipeCreer":
                return equipeCreer(p, cibleNom);
            case "equipeSuppr":
                return equipeSuppr(p, cibleNom);
            case "equipe":
                return equipeGrouper(p, cibleNom);
            case "valider":
                return valider(p, cibleNom);
            case "options":
                return options(p, cibleNom);
            case "suivant":
                return AbrakSansFenetre.suivant(p, cibleNom);
            case "connecter":
                return AbrakSansFenetre.connecter(p, cibleNom);
            case "deconnecter":
                return AbrakSansFenetre.deconnecter(p, cibleNom);
            case "inv":
            case "equiper":
            case "kamasDeposer":
            case "kamasRetirer":
            case "deposer":
            case "retirer": {
                // cible = nom[|guid|quantite]
                String[] t = (cibleNom == null ? "" : cibleNom).split("\\|");
                Player h = null;
                for (Player o : equipe(p)) if (o.getName().equalsIgnoreCase(t[0])) h = o;
                if (h == null) return "Perso introuvable sur ce PC.";
                if (a.equals("inv")) return AbrakCoffreHeros.inventaire(h);
                if (a.equals("equiper")) return AbrakCoffreHeros.equiper(p, h, t);
                if (a.startsWith("kamas")) return t.length < 3 ? "Requete invalide." : AbrakCoffreHeros.kamas(p, h, Long.parseLong(t[2]), a.equals("kamasDeposer"));
                if (t.length < 3) return "Requete invalide.";
                int guid = Integer.parseInt(t[1]), qua = Integer.parseInt(t[2]);
                return a.equals("deposer") ? AbrakCoffreHeros.deposer(p, h, guid, qua) : AbrakCoffreHeros.retirer(p, h, guid, qua);
            }
        }
        Player cible = p;
        if (cibleNom != null && !cibleNom.isEmpty()) {
            cible = null;
            for (Player o : equipe(p)) if (o.getName().equalsIgnoreCase(cibleNom)) cible = o;
            if (cible == null) return "Perso introuvable sur ce PC.";
        }
        switch (a) {
            case "passe": {
                Party party = cible.getParty();
                if (party == null || party.getMaster() == null) return "Groupe tes heros d'abord (Rechercher les heros).";
                party.getOptionByPlayer(cible).togglePass();
                return cible.getName() + (party.getOptionByPlayer(cible).passAuto() ? " passera ses tours automatiquement." : " jouera ses tours.");
            }
            case "finTour": {
                Fight f = cible.getFight();
                if (f == null) return cible.getName() + " n'est pas en combat.";
                org.starloco.locos.fight.Fighter cur = f.getFighterByGameOrder();
                if (cur == null || cur.getPlayer() != cible) return "Ce n'est pas le tour de " + cible.getName() + ".";
                f.endTurn(false, cur);
                return "Tour de " + cible.getName() + " passe.";
            }
            case "groupe":
                CommandPlayer.analyse(p, ".groupe");
                return p.getParty() == null ? "Aucun autre perso a grouper (meme PC, hors combat, sans groupe)." : "Groupe forme, " + p.getName() + " est le maitre.";
            case "rappel":
                CommandPlayer.analyse(p, ".rappel");
                return "Heros rappeles sur " + p.getName() + ".";
            case "maitre":
                CommandPlayer.analyse(p, ".maitre");
                return "Mode maitre bascule.";
            case "combat": {
                Fight f = p.getFight();
                if (f == null) return p.getName() + " n'est pas en combat.";
                if (f.getState() > 2) return "Le combat a deja commence.";
                int n = 0;
                for (Player o : equipe(p)) {
                    if (o == p || o.getFight() != null || o.isAway()) continue;
                    if (o.getCurMap() == null || p.getCurMap() == null || o.getCurMap().getId() != p.getCurMap().getId())
                        o.teleport(p.getCurMap().getId(), p.getCurCell().getId());
                    f.joinFight(o, p.getId());
                    n++;
                }
                return n + " heros envoyes dans le combat.";
            }
            case "drops":
                return basculer("drops:" + cible.getId()) ? "Les drops des heros iront sur " + cible.getName() + " (quand il est le principal)." : "Chaque heros garde ses drops.";
            case "kamas":
                return basculer("kamas:" + cible.getId()) ? "Les kamas des heros iront sur " + cible.getName() + " (quand il est le principal)." : "Chaque heros garde ses kamas.";
            case "pret":
                return basculer("+pret:" + cible.getId()) ? "Les heros ne se mettront plus prets tout seuls." : "Les heros de " + cible.getName() + " se mettront prets automatiquement en combat.";
            case "noxp":
                return basculer("+noxp:" + cible.getId()) ? cible.getName() + " gagne de nouveau de l'experience." : cible.getName() + " ne gagne plus d'experience.";
            case "soins":
                return basculer("+soins:" + cible.getId()) ? "Les objets de soin de " + cible.getName() + " ne soignent plus les heros." : "Les objets de soin de " + cible.getName() + " soigneront aussi ses heros (hors combat).";
            case "paBoss":
            case "paArchi":
            case "paTout":
                return basculer("+" + a + ":" + cible.getId()) ? "Pierre d'ame automatique desactivee pour " + cible.getName() + "." : "Pierre d'ame automatique activee pour " + cible.getName() + " (il faut une pierre vide dans son inventaire).";
            case "quitter": {
                if (cible == p) return "Choisis un heros a retirer.";
                if (cible.getParty() == null) return cible.getName() + " n'est pas dans le groupe.";
                if (cible.getFight() != null) return "Impossible pendant un combat.";
                cible.getParty().leave(cible);
                return cible.getName() + " a quitte le groupe.";
            }
            case "coffre":
                return AbrakCoffreHeros.ouvrir(p);
            case "dissoudre": {
                int n = 0;
                for (Player o : equipe(p))
                    if (o.getParty() != null && o.getFight() == null) { o.getParty().leave(o); n++; }
                return n + " perso(s) sortis du groupe.";
            }
            default:
                return "Action inconnue.";
        }
    }
}
