#!/bin/bash
# Usage : outils/compile-check.sh [racine du depot]
# Compile serveur/game (+ frigost/serveur/src) et serveur/login dans un dossier temporaire, sans rien ecrire dans le depot.
# Compilateur : JDK 25 (variable JAVA_HOME_25, sinon recherche automatique), bytecode Java 21 (--release 21), comme Gradle.
# Les dependances Maven (MariaDB Connector/J, reflections, jedis...) doivent etre dans le cache Gradle :
# lancer une fois `gradle compileJava` dans serveur/game et serveur/login pour les telecharger.
R="${1:-.}"; T=$(mktemp -d)

J="${JAVA_HOME_25:-}"
[ -z "$J" ] && J=$(/usr/libexec/java_home -v 25 2>/dev/null)
[ -z "$J" ] && for d in /opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home /usr/lib/jvm/*25*; do [ -x "$d/bin/javac" ] && J=$d && break; done
[ -x "$J/bin/javac" ] || { echo "JDK 25 introuvable (definir JAVA_HOME_25)"; exit 2; }
JAVAC="$J/bin/javac"

C=~/.gradle/caches/modules-2/files-2.1
dep() { find "$C/$1" -name "$2" 2>/dev/null | head -1; }
MARIADB=$(dep org.mariadb.jdbc 'mariadb-java-client-3.5.11.jar')
[ -n "$MARIADB" ] || { echo "Pilote MariaDB absent du cache Gradle : lancer gradle compileJava"; exit 2; }
GAMECP="$R/serveur/game/libs/*:$MARIADB"
for spec in "redis.clients jedis-5.1.2.jar" "com.google.code.gson gson-*.jar" "org.apache.commons commons-pool2-*.jar" \
            "org.json json-*.jar" "org.reflections reflections-0.10.2.jar" "org.slf4j slf4j-api-*.jar" "org.javassist javassist-*.jar"; do
  set -- $spec; f=$(dep "$1" "$2"); [ -n "$f" ] && GAMECP="$GAMECP:$f"
done

find "$R/serveur/game/src" "$R/frigost/serveur/src" -name '*.java' > $T/g.txt
"$JAVAC" -nowarn -encoding UTF-8 -proc:none --release 21 -cp "$GAMECP" -d $T/g @$T/g.txt 2>&1 | grep -E "error:|^[0-9]+ errors?" ; echo "GAME javac exit: ${PIPESTATUS[0]}"
find "$R/serveur/login/src" -name '*.java' > $T/l.txt
"$JAVAC" -nowarn -encoding UTF-8 -proc:none --release 21 -cp "$R/serveur/login/libs/*:$MARIADB" -d $T/l @$T/l.txt 2>&1 | grep -E "error:|^[0-9]+ errors?" ; echo "LOGIN javac exit: ${PIPESTATUS[0]}"
rm -rf $T
