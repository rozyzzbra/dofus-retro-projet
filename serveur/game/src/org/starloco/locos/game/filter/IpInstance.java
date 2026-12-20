package org.starloco.locos.game.filter;

class IpInstance {

    /**
     * Declaring config *
     */
    private int connections;
    private long lastConnection;
    private boolean banned;

    public IpInstance() {
        this.connections = 0;
    }

    public void addConnection() {
        this.connections++;
    }

    public void resetConnections() {
        this.connections = 0;
    }

    public void updateLastConnection() {
        this.lastConnection = System.currentTimeMillis();
    }

    // securite : ban temporaire (10 minutes) au lieu d'un ban jusqu'au redemarrage
    static final long DUREE_BAN_MS = 10 * 60_000L;
    private long bannedUntil;

    public void ban() {
        this.banned = true;
        this.bannedUntil = System.currentTimeMillis() + DUREE_BAN_MS;
    }

    public boolean isBanned() {
        if (this.banned && System.currentTimeMillis() >= this.bannedUntil) {
            this.banned = false;
            this.connections = 0;
        }
        return this.banned;
    }

    public long getLastConnection() {
        return lastConnection;
    }

    public int getConnections() {
        return connections;
    }
}
