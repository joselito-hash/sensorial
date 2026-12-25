#!/bin/bash
# Renders finales de la fachada-calendario. Cada línea es una toma: zona del cartel, cuadros de apertura y resolución.
# Se puede interrumpir y volver a correr: retoma donde se quedó. De la apertura se calculan los cuadros 1 a 10; del 11 al 13 las hojas ya
# están en su lugar y se usa el 14.
set -e
PY=${PY:-python}; A=$(cd "$(dirname "$0")" && pwd); S=${1:-$A/fin}; mkdir -p "$S"
r(){ local n=$1; shift; "$PY" "$A/fachada.py" "$S/$n" --faltantes "$@" 2>&1 | grep --line-buffered -E "CUADRO|Error" | sed "s/^/$n /" || true; }
P="300 1100 780 1920"; Q="290 1050 790 1920"; F="0 0 1080 1040"
r base.png         --k 0    --zoom 2   --spp 18
r abierta.png      --k 14   --zoom 2   --spp 18 --region $F
r mixta_a.png      --k 14   --zoom 2   --spp 18 --region $F --abiertas 4,7,9,12,15,18           # antes de los testimonios
r mixta_b.png      --k 14   --zoom 2   --spp 18 --region 205 0 875 715 --abiertas 7,9            # vecinas a medio abrir, para que las sombras sean las correctas
r puerta_%02d.png  --k 0,14 --zoom 3.3 --spp 18 --region $P
r mate_%02d.png    --k 14   --zoom 3.3 --spp 24 --region $P --mate
V21="85 0 325 416"; V22="755 330 995 746"; V23="420 664 660 1080"
r v21_%02d.png     --k 0,14 --zoom 4.8 --spp 20 --region $V21
r v22_%02d.png     --k 0,14 --zoom 4.8 --spp 20 --region $V22
r v23_%02d.png     --k 0,14 --zoom 4.8 --spp 20 --region $V23
r mate_%02d.png    --k 1-10 --zoom 2   --spp 24 --region $Q --mate --borroso
r cmate_%02d.png   --k 0-11 --zoom 1.5 --spp 24 --region $Q --mate --borroso --cerrar
r ola_%02d.png     --k 1-10 --zoom 1.1 --spp 9  --region $F --borroso --abiertas 21,9,18,15,22,4         # columnas de las orillas
r olac_%02d.png    --k 1-10 --zoom 1.1 --spp 9  --region 340 0 740 1040 --borroso --abiertas 7,12,23       # columna de en medio
r puerta_%02d.png  --k 1-10 --zoom 2   --spp 9  --region $Q --borroso
r v21_%02d.png     --k 1-10 --zoom 2.8 --spp 10 --region $V21 --borroso
r v22_%02d.png     --k 1-10 --zoom 2.8 --spp 10 --region $V22 --borroso
r v23_%02d.png     --k 1-10 --zoom 2.8 --spp 10 --region $V23 --borroso
r cierre_%02d.png  --k 0-11 --zoom 1.5 --spp 10 --region $Q --borroso --cerrar
echo LISTO
