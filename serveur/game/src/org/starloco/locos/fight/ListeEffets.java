package org.starloco.locos.fight;

import org.starloco.locos.fight.spells.SpellEffect;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Iterator;
import java.util.function.Consumer;
import java.util.function.Predicate;
import java.util.stream.Stream;

/**
 * Effets poses sur un combattant. Les minuteries (Kraken du Kralamoure, desenvoutement...) y touchent en meme temps que le
 * tour en cours : avec une ArrayList simple, des cases "null" apparaissaient et la fin de tour bouclait a l'infini.
 * Ici chaque modification est verrouillee et tout parcours se fait sur une copie.
 */
public class ListeEffets extends ArrayList<SpellEffect> {

    @Override public synchronized boolean add(SpellEffect e) { return e != null && super.add(e); }
    @Override public synchronized boolean addAll(Collection<? extends SpellEffect> c) { return super.addAll(c); }
    @Override public synchronized boolean remove(Object o) { return super.remove(o); }
    @Override public synchronized boolean removeIf(Predicate<? super SpellEffect> p) { return super.removeIf(p); }
    @Override public synchronized void clear() { super.clear(); }
    @Override public synchronized boolean contains(Object o) { return super.contains(o); }
    @Override public synchronized int size() { return super.size(); }
    @Override public synchronized boolean isEmpty() { return super.isEmpty(); }
    @Override public synchronized Object[] toArray() { return super.toArray(); }
    @Override public synchronized <T> T[] toArray(T[] a) { return super.toArray(a); }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private ArrayList<SpellEffect> copie() { return new ArrayList<>((java.util.List) java.util.Arrays.asList(this.toArray())); }

    @Override public void forEach(Consumer<? super SpellEffect> action) { copie().forEach(action); }
    @Override public Stream<SpellEffect> stream() { return copie().stream(); }

    @Override
    public Iterator<SpellEffect> iterator() {
        final Iterator<SpellEffect> it = copie().iterator();
        return new Iterator<SpellEffect>() {
            private SpellEffect courant;
            @Override public boolean hasNext() { return it.hasNext(); }
            @Override public SpellEffect next() { return courant = it.next(); }
            @Override public void remove() { ListeEffets.this.remove(courant); }
        };
    }
}
