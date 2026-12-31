#!/usr/bin/env bash
# Saca el video de Año Nuevo completo. Uso: [TARJETA=1] ./exportar.sh cancion.mp3
# Deja ../../gracias-anio-nuevo.mp4 (solo sonidos) y con-cancion.mp4 (con la canción; no se sube al repositorio).
set -euo pipefail
cd "$(dirname "$0")"; PY="${PYTHON:-python3}"; export PYTHONUTF8=1; mkdir -p r tmp
"$PY" -B noche.py "$PWD/r/%04d" --k 0-1058 --spp 48 --esc 1 --faltantes
"$PY" -B arma.py "r/%04d.exr" --mp4 tmp/mudo.mp4 --proc "${PROCESOS:-4}"
ffmpeg -v error -y -i "$1" -ss 93.06 -t 43.5 -ar 44100 -ac 2 -c:a pcm_s24le tmp/tramo.wav
"$PY" -B sonido.py tmp/tramo.wav tmp
junta() { ffmpeg -v error -y -i tmp/mudo.mp4 -i "$1" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$2"; }
junta tmp/solo_efectos.wav ../../gracias-anio-nuevo.mp4
junta tmp/mezcla.wav con-cancion.mp4
