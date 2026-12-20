#!/usr/bin/env sh

# check if config file exists
if ! test -f "${STARLOCO_CONFIG_PATH}"; then
  echo "Config file does not exist, using default file"
  cp /embedded/game.config.properties ${STARLOCO_CONFIG_PATH}
fi


# check if scripts directory exists
if ! test -f /app/scripts/Data.lua; then
  echo "Script directory does not exist, using default package"
  cp -r /embedded/scripts /app/
fi

# Run game server
# Audit 3 (F9) : tas à 75 % de la mémoire du conteneur, G1, vidage du tas si OutOfMemoryError.
# Surchargeable par la variable JAVA_OPTS.
exec java ${JAVA_OPTS:--XX:MaxRAMPercentage=75 -XX:+UseCompactObjectHeaders -XX:+UseG1GC -XX:MaxGCPauseMillis=50 -XX:+UseStringDeduplication -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/app/config} -jar game.jar