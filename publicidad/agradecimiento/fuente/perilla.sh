#!/bin/bash
# Vuelve a renderizar el atomizador y los 23 cuadros en que se aprieta la perilla (unos 13 minutos).
# requiere: python con bpy, numpy y pillow.   PY=python3 ./perilla.sh
set -e
cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p perilla
$PY atomizador.py "$PWD/atomizador.png" --px 1300 --spp 240
for k in $(seq 1 23); do
  read -r s b < <($PY -c "import perilla_tiempo as K; print(round(K.apretar($k*.04),4), round(K.borla($k*.04),3))")
  n=perilla/p$(printf %02d "$k"); $PY atomizador.py "$PWD/$n.png" --px 1300 --spp 44 --apretar "$s" --borla "$b" --region .64 .02 .965 .645
  $PY -c "from PIL import Image; Image.open('$n.png').convert('RGBA').save('$n.webp', quality=95, method=6)"; rm "$n.png"
done
