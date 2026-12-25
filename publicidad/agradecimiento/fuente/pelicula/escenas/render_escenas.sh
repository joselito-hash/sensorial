#!/bin/bash
# Calcula los renders de las ocho escenas (unas cuatro o cinco horas en cuatro núcleos).
# Se puede interrumpir y volver a correr: retoma donde se quedó.   PY=python3 ./render_escenas.sh
# Con tarjeta gráfica es mucho más rápido y sale a tamaño completo:   TARJETA=1 ./render_escenas.sh
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; export PYTHONUNBUFFERED=1
r(){ local m=$3 t=$4; if [ -n "$TARJETA" ]; then m=24 t=1; fi; mkdir -p r/$1; "$PY" $1.py r/$1/%04d --k $2 --spp $m --esc $t --faltantes 2>&1 | grep --line-buffered -E "CUADRO|Error" | sed "s/^/$1 /" || true; }
"$PY" pueblo.py x --k 0-134 --camara cam/pueblo.json
r pueblo 0-128 8 .75
mkdir -p r/carta; SOLO_CARTA=1 "$PY" pueblo.py r/carta/%04d --k 104-128 --spp 6 --esc .5 --png       # silueta de la carta, para que pase por delante del texto
r libro   0-104 5 .75
r esferas 0-104 4 .75
r flor    0-102 4 .667
r liston  0-102 4 .75
r cartas  0-199 4 .667
r camion  0-199 4 .75
r arbol   0-149 4 .667
r arbol   150-316 4 .75
echo LISTO
