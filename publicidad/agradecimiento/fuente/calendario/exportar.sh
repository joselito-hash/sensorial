#!/bin/bash
# Vuelve a generar gracias-calendario.png, .mp4 y .gif con los renders ya hechos (carpetas fin/ y ola/).
# Para cambiar el agradecimiento: edita capas.html, corre "node capas.cjs" y luego este script.
# Para cambiar los testimonios: lee LEEME.md.
# requiere: python con numpy, pillow, scipy y opencv-python-headless; ffmpeg y gifsicle.   PY=python3 ./exportar.sh
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; D=${1:-../..}; mkdir -p "$D"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
if [ -n "$CUADROS" ]; then T=$CUADROS; mkdir -p "$T"; else T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; fi     # con CUADROS=carpeta se conservan los cuadros sueltos
$PY armar.py cartel "$D/gracias-calendario.png"
N=$($PY -c "import armar; print(armar.N)")
completo(){ [ "$(ls "$1" | wc -l)" = "$2" ] || { echo "Faltan cuadros en $1" >&2; exit 1; }; }
# cada proceso toma 1 de cada 4 bloques de 20 cuadros, para repartir parejo los tramos pesados
for q in 0 1 2 3; do ( for ((a=q*20; a<N; a+=80)); do echo $a $((a+20<N ? a+20 : N)); done | $PY armar.py bloques "$T/v" ) & done; wait; completo "$T/v" $N
ffmpeg -y -v error -framerate 25 -i "$T/v/f%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 -profile:v high -level 4.1 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart "$D/gracias-calendario.mp4"
# para el GIF la cámara se queda quieta en las pausas: pesa menos y se ve igual
for q in 0 1 2 3; do ( for ((a=q*20; a<N; a+=80)); do echo $a $((a+20<N ? a+20 : N)) 2; done | SIN_DERIVA=1 $PY armar.py bloques "$T/g" ) & done; wait; completo "$T/g" $(((N+1)/2))
$PY exportar_gif.py "$T/g" "$D/gracias-calendario.gif" 540 2 40 "$($PY -c "import armar; print(armar.CORTES)")"
