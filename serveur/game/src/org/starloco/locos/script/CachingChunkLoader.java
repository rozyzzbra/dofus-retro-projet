package org.starloco.locos.script;

import org.classdump.luna.Variable;
import org.classdump.luna.compiler.CompiledModule;
import org.classdump.luna.compiler.CompilerChunkLoader;
import org.classdump.luna.compiler.CompilerSettings;
import org.classdump.luna.compiler.LuaCompiler;
import org.classdump.luna.load.ChunkClassLoader;
import org.classdump.luna.load.ChunkFactory;
import org.classdump.luna.load.ChunkLoader;
import org.classdump.luna.load.LoaderException;
import org.classdump.luna.runtime.LuaFunction;
import org.classdump.luna.util.ByteVector;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Audit 3 (E6) : chargeur de scripts Lua avec cache disque du bytecode JVM produit par Luna.
 *
 * Au démarrage, les ~12 500 fichiers Lua (dont 9 520 cartes) étaient tous recompilés (analyse + génération de
 * classes) à chaque lancement. Ce chargeur fait exactement la même compilation (même LuaCompiler, mêmes
 * réglages, même nom de fichier source, donc mêmes messages d'erreur), mais range les classes produites dans
 * un dossier de cache (par défaut cache/luna/) sous une clé = SHA-256(version du cache + jar Luna + nom du
 * fichier + texte source). Au lancement suivant, un script inchangé est rechargé depuis le cache sans être
 * recompilé ; un script modifié change de clé et est recompilé. Le comportement des scripts est inchangé :
 * ce sont les mêmes classes, exécutées de la même façon.
 *
 * Désactivation : -Dstarloco.luaCache=off (ou un autre dossier : -Dstarloco.luaCache=chemin).
 * Le dossier peut être supprimé à tout moment (il sera recréé).
 */
final class CachingChunkLoader implements ChunkLoader {
    private static final String FORMAT = "starloco-luna-cache-1";

    private final CompilerChunkLoader fallback;
    private final LuaCompiler compiler;
    private final ChunkClassLoader classLoader;
    private final Path dir;
    private final String salt;
    private final String prefix;
    /** Même texte source déjà installé dans ce chargeur : on réutilise la classe (une classe ne peut être définie deux fois). */
    private final Map<String, Class<?>> installed = new HashMap<>();
    private int hits, misses;

    private CachingChunkLoader(String name, Path dir) {
        this.fallback = CompilerChunkLoader.of(name);
        this.compiler = new LuaCompiler(CompilerSettings.defaultSettings());
        this.classLoader = new ChunkClassLoader(CompilerChunkLoader.class.getClassLoader());
        this.dir = dir;
        this.prefix = "luna_cache_" + name.replaceAll("[^A-Za-z0-9_]", "_") + "_";
        this.salt = FORMAT + "|" + lunaJarId();
    }

    /** Chargeur à utiliser pour une VM : avec cache, sauf si désactivé ou si le dossier est inutilisable. */
    static ChunkLoader of(String name) {
        String opt = System.getProperty("starloco.luaCache", "cache/luna");
        if (opt.isEmpty() || opt.equalsIgnoreCase("off") || opt.equalsIgnoreCase("false"))
            return CompilerChunkLoader.of(name);
        try {
            Path dir = Paths.get(opt);
            Files.createDirectories(dir);
            return new CachingChunkLoader(name, dir);
        } catch (Exception e) {
            ScriptVM.logger.warn("Cache Lua indisponible (" + opt + "), compilation sans cache", e);
            return CompilerChunkLoader.of(name);
        }
    }

    @Override
    public LuaFunction<Variable, ?, ?, ?, ?> loadTextChunk(Variable env, String chunkName, String sourceText) throws LoaderException {
        return compileTextChunk(chunkName, sourceText).newInstance(env);
    }

    @Override
    @SuppressWarnings("unchecked")
    public synchronized ChunkFactory compileTextChunk(String chunkName, String sourceText) throws LoaderException {
        if ("command".equals(chunkName)) // commandes admin (ScriptVM.runCustomized) : pas de cache disque
            return fallback.compileTextChunk(chunkName, sourceText);
        final String key;
        try {
            key = sha256(salt + "\u0000" + chunkName + "\u0000" + sourceText);
        } catch (Exception e) {
            return fallback.compileTextChunk(chunkName, sourceText);
        }

        Class<?> clazz = installed.get(key);
        if (clazz == null) {
            CompiledModule module = read(key);
            if (module == null) {
                try {
                    module = compiler.compile(sourceText, chunkName, prefix + key);
                } catch (Throwable t) {
                    // Erreur de syntaxe : le chargeur d'origine produit l'exception habituelle (même message).
                    return fallback.compileTextChunk(chunkName, sourceText);
                }
                misses++;
                write(key, module);
            } else {
                hits++;
            }
            try {
                String main = classLoader.install(module);
                clazz = classLoader.loadClass(main);
            } catch (Throwable t) {
                // Cache illisible ou incompatible : on l'efface et on compile normalement.
                deleteQuietly(key);
                ScriptVM.logger.warn("Cache Lua ignoré pour " + chunkName, t);
                return fallback.compileTextChunk(chunkName, sourceText);
            }
            installed.put(key, clazz);
        }
        return new ChunkFactory((Class<? extends LuaFunction<Variable, ?, ?, ?, ?>>) clazz, chunkName);
    }

    int hits() { return hits; }
    int misses() { return misses; }

    // ---- fichiers de cache : [nom de la classe principale][nombre de classes]([nom][taille][octets])* ----

    private Path file(String key) {
        return dir.resolve(key.substring(0, 2)).resolve(key + ".bin");
    }

    private CompiledModule read(String key) {
        Path f = file(key);
        if (!Files.isRegularFile(f)) return null;
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(Files.newInputStream(f)))) {
            String main = in.readUTF();
            int n = in.readInt();
            if (n <= 0 || n > 100_000) throw new IOException("format");
            Map<String, ByteVector> classes = new LinkedHashMap<>();
            for (int i = 0; i < n; i++) {
                String name = in.readUTF();
                int len = in.readInt();
                if (len < 0 || len > 64 * 1024 * 1024) throw new IOException("format");
                byte[] b = new byte[len];
                in.readFully(b);
                classes.put(name, ByteVector.wrap(b));
            }
            if (!classes.containsKey(main)) throw new IOException("format");
            return new CompiledModule(classes, main);
        } catch (Exception e) {
            deleteQuietly(key);
            return null;
        }
    }

    private void write(String key, CompiledModule module) {
        Path f = file(key);
        try {
            Files.createDirectories(f.getParent());
            Path tmp = Files.createTempFile(f.getParent(), key, ".tmp");
            try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp)))) {
                out.writeUTF(module.mainClassName());
                out.writeInt(module.classMap().size());
                for (Map.Entry<String, ByteVector> e : module.classMap().entrySet()) {
                    byte[] b = e.getValue().copyToNewArray();
                    out.writeUTF(e.getKey());
                    out.writeInt(b.length);
                    out.write(b);
                }
            }
            try {
                Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            } catch (AtomicMoveNotSupportedException e) {
                Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING);
            }
        } catch (Exception e) {
            // Cache en écriture impossible : sans gravité, le script a été compilé normalement.
        }
    }

    private void deleteQuietly(String key) {
        try {
            Files.deleteIfExists(file(key));
        } catch (Exception ignored) {
        }
    }

    /** Empreinte du compilateur Luna (si la bibliothèque change, tout le cache est ignoré). */
    private static String lunaJarId() {
        StringBuilder sb = new StringBuilder();
        for (Class<?> c : new Class<?>[]{LuaCompiler.class, CompilerSettings.class}) {
            try (InputStream in = c.getResourceAsStream("/" + c.getName().replace('.', '/') + ".class")) {
                if (in == null) { sb.append("?"); continue; }
                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                byte[] buf = new byte[8192];
                for (int r; (r = in.read(buf)) > 0; ) bo.write(buf, 0, r);
                sb.append(sha256(new String(bo.toByteArray(), StandardCharsets.ISO_8859_1))).append(';');
            } catch (Exception e) {
                sb.append("?");
            }
        }
        return sb.toString();
    }

    private static String sha256(String s) throws Exception {
        byte[] d = MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8));
        StringBuilder sb = new StringBuilder(d.length * 2);
        for (byte b : d) sb.append(Character.forDigit((b >> 4) & 0xF, 16)).append(Character.forDigit(b & 0xF, 16));
        return sb.toString();
    }
}
