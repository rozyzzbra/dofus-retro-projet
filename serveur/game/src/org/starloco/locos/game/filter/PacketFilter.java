package org.starloco.locos.game.filter;

import java.util.HashMap;
import java.util.Map;

public class PacketFilter {

    private final int maxConnections;
    private final int restrictedTime;
    private final Map<String, IpInstance> ipInstances = new HashMap<>();
    private boolean safe;

    public PacketFilter() {
        this.maxConnections = 16;
        this.restrictedTime = 1000;
    }

    private synchronized boolean safeCheck(String ip) {
        return unSafeCheck(ip);
    }

    private boolean unSafeCheck(String ip) {
        IpInstance ipInstance = find(ip);

        if (ipInstance.isBanned()) {
            return false;
        } else {
            ipInstance.addConnection();

            if (ipInstance.getLastConnection() + this.restrictedTime >= System.currentTimeMillis()) {
                if (ipInstance.getConnections() < this.maxConnections)
                    return true;
                else {
                    ipInstance.ban();
                    return false;
                }
            } else {
                ipInstance.updateLastConnection();
                ipInstance.resetConnections();
            }
            return true;
        }
    }

    public boolean authorizes(String ip) {
        return safe ? safeCheck(ip) : unSafeCheck(ip);
    }

    public PacketFilter activeSafeMode() {
        this.safe = true;
        return this;
    }

    private IpInstance find(String ip) {
        ip = clearIp(ip);
        if (ipInstances.size() > 10_000) { // securite : la table ne grossit plus sans fin (IPv6, rotation d'adresses)
            long limite = System.currentTimeMillis() - IpInstance.DUREE_BAN_MS;
            ipInstances.values().removeIf(i -> !i.isBanned() && i.getLastConnection() < limite);
        }

        IpInstance result = ipInstances.get(ip);
        if (result != null)
            return result;

        result = new IpInstance();
        ipInstances.put(ip, result);
        return result;
    }

    private String clearIp(String ip) {
        return ip.contains(".") && ip.contains(":") ? ip.split(":")[0] : ip; // "a.b.c.d:port" ; une IPv6 reste entiere
    }
}
