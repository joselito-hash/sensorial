#!/bin/bash
# El perfume moviéndose dentro del frasco: primero el frasco quieto en alta calidad y luego 4.4 s de oleaje (25 cuadros por segundo).
# Desde el cuadro 41 la cámara ya se alejó y basta con menos resolución; desde el 66 se calcula uno sí y uno no. Se puede interrumpir y retomar.
set -e
PY=${PY:-python}; A=$(cd "$(dirname "$0")" && pwd); S=${1:-$A/ola}; mkdir -p "$S"; R=".135 .135 .660 .640"
[ -s "$S/frasco.png" ] || "$PY" "$A/atomizador.py" "$S/frasco.png" --px 1300 --spp 200 --region $R 2>&1 | grep -E "Error|PUNTO" || true
o(){ "$PY" "$A/atomizador.py" "$S/o%03d.png" --region $R "$@" 2>&1 | grep --line-buffered -E "OLA|Error" || true; }
o --px 960 --spp 32 --oleaje 1-40
o --px 800 --spp 28 --oleaje 41-64
o --px 800 --spp 28 --oleaje $(seq -s, 66 2 108)
echo LISTO
