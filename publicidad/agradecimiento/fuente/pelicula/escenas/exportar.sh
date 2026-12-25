#!/bin/bash
# Arma los 1850 cuadros, hace los sonidos y exporta el video en dos versiones: con canción y sin canción.
# Uso: ./exportar.sh cancion.mp3
# Los renders de la fachada ya vienen en ../fachada/fin; los de las escenas se hacen antes con ./render_escenas.sh
set -e
[ -f "$1" ] || { echo "Uso: ./exportar.sh cancion.mp3" >&2; exit 1; }
CANCION=$(realpath "$1"); cd "$(dirname "$0")"; PY=${PY:-python3}; D=${D:-../../..}; C=${CUADROS:-cuadros}; A=$C/audio; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for p in 1 2 3 4; do "$PY" pelicula.py "$C" 0-1849 $p/4 & done; wait
[ "$(ls "$C" | grep -cE '^[0-9]{4}\.png$')" = 1850 ] || { echo "Faltan cuadros en $C" >&2; exit 1; }
mkdir -p "$A"; ffmpeg -y -v error -i "$CANCION" -ar 44100 -ac 2 "$A/cancion.wav"; "$PY" ../sonido/sonidos.py "$A/cancion.wav" "$A"
ffmpeg -y -v error -framerate 25 -i "$C/%04d.png" -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset ${PRE:-slower} -crf ${CRF:-23.4} -profile:v high -level 4.1 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv "$C/imagen.mp4"
une(){ ffmpeg -y -v error -i "$C/imagen.mp4" -i "$A/$1.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 74 -movflags +faststart "$D/$2"; }
une mezcla gracias-carta-con-cancion.mp4; une solo_efectos gracias-carta.mp4
cp "$C/${PORTADA:-1580}.png" "$D/gracias-carta.png"
