# Gracias, versión calendario de adviento

Video de 27 segundos que se repite sin corte. La fachada, las ventanas, los perfumes y el atomizador están modelados en 3D con Blender.

## Cambiar el texto del agradecimiento
1. Edita las tres líneas en `capas.html`.
2. Corre `node capas.cjs`.
3. Corre `./exportar.sh`.

## Cambiar los testimonios
1. Edita `TESTIMONIOS` en `fachada.py`.
2. Borra de `fin/` las tomas donde se ven: `abierta`, `ola_*`, `olac_*`, `v21_*`, `v22_*` y `v23_*`.
3. Corre `./render_fachada.sh` (tarda más de una hora) y luego `./exportar.sh`.

## Qué hace cada archivo
- `fachada.py` y `render_fachada.sh`: la tienda en 3D y todas sus tomas, en `fin/`.
- `atomizador.py`, `oleaje.py` y `render_liquido.sh`: el perfume moviéndose dentro del frasco, en `ola/`.
- `bruma.py`: los dos sprays que escriben "Gracias".
- `armar.py`: cámara, tiempos, nieve y montaje. Los tiempos están al principio del archivo.
- `exportar.sh` y `exportar_gif.py`: el PNG, el MP4 y el GIF.

## Qué se necesita
Python con `bpy==5.2.6 numpy scipy pillow opencv-python-headless`, además de `ffmpeg`, `gifsicle` y Node con Playwright. Se indica el Python con `PY=python3 ./exportar.sh`.

Letra: Oswald, de The Oswald Project Authors, con licencia SIL Open Font License 1.1 (https://scripts.sil.org/OFL).
