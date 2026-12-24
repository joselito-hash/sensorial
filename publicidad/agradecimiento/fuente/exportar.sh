#!/bin/bash
# Vuelve a generar gracias.png, gracias.gif y gracias.mp4.
# Para cambiar la frase: edita capas.html, corre "node capas.cjs" y luego este script.
# requiere: python con numpy, pillow y scipy; ffmpeg y gifsicle.   PY=python3 ./exportar.sh
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
$PY armar.py fijo ../gracias.png
for p in "0 38" "38 76" "76 113" "113 150"; do $PY armar.py cuadros "$T" $p & done; wait
$PY exportar_gif.py "$T" ../gracias.gif 720 1 50
# el video da dos vueltas (12 s) para que dure lo suficiente en una historia
ffmpeg -y -v error -stream_loop 1 -framerate 25 -i "$T/f%03d.png" -t 12 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 17 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart ../gracias.mp4
