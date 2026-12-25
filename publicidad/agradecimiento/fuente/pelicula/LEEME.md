# Gracias, la carta de Navidad

Video de 74 segundos que se repite sin corte. Empieza en la tienda con sus ventanas, sigue con "Gracias", y después una carta recorre ocho escenas en 3D hasta el árbol. Todo está modelado con Blender y va al ritmo de la canción.

## La canción
No se guarda aquí porque este repositorio es público y la canción tiene derechos de autor. Por eso `gracias-carta.mp4` trae solo los sonidos de movimiento. Para sacar la versión con canción se corre `./exportar.sh cancion.mp3`.

Los tiempos del guion van contados sobre la canción, con tres cortes que se controlan en `fachada/reloj.py`:
- En los testimonios el video se salta seis segundos para que esa parte sea corta: la canción brinca del segundo 4.43 al 10.43, que son dos golpes con el mismo acorde.
- En el sol y en el camioncito la canción toca dos veces la misma frase de cuatro segundos, para que los textos se lean con calma. Por eso esas dos escenas duran ocho segundos y las demás cuatro.

El árbol y el regreso a la tienda están escritos con el reloj de la canción, ocho segundos antes que el guion.

## Cambiar un texto de la carta
1. En `escenas/escenas.py` busca `TXT`. Cada renglón trae el texto, su tamaño, su altura y el segundo en que entra cada palabra.
2. Corre `escenas/exportar.sh cancion.mp3`.

## Cambiar "Gracias" o los testimonios
- El texto de "Gracias" está en `fachada/capas.html`. Después corre `node capas.cjs`.
- Los testimonios están en `TESTIMONIOS`, en `fachada/fachada.py`. Hay que volver a calcular la fachada con `render_fachada.sh`.

## Cambiar una escena
Cada escena tiene su archivo en `escenas/`: `pueblo`, `libro`, `esferas`, `flor`, `liston`, `cartas`, `camion` y `arbol`. Después de cambiarla, borra su carpeta en `escenas/r/` y corre `render_escenas.sh`. Todas juntas tardan unas cuatro o cinco horas en cuatro núcleos.

En una computadora con tarjeta NVIDIA conviene correr `TARJETA=1 ./render_escenas.sh`: usa la tarjeta y calcula todo a tamaño completo. Con una RTX 5060 de laptop, en Windows, cada cuadro sale en unos 2 o 3 segundos; sin tarjeta tarda más de 12 y sale más chico. El sol y el camioncito de la versión actual se calcularon así: los 400 cuadros tardaron unos 20 minutos, con las dos escenas corriendo al mismo tiempo. En Windows, el script se corre desde Git Bash con `PYTHONUTF8=1`.

## Qué hace cada carpeta
- `fachada/`: la tienda, las ventanas, el perfume y "Gracias". Sus renders ya vienen en `fin/`. También usa las imágenes del perfume que están en `../calendario/ola`, `../perilla` y `../atomizador.png`, así que no hay que borrarlas.
- `escenas/`: las escenas en 3D, las letras animadas, la nevada y el montaje (`pelicula.py`).
- `sonido/`: los sonidos de movimiento. Ninguno está grabado, todos se fabrican en `sonidos.py`.

## Qué se necesita
Python con `bpy==5.2.6 numpy scipy pillow opencv-python-headless OpenEXR soundfile fonttools`, además de `ffmpeg` y Node con Playwright.

Letra: Sensorial Redonda, una versión con puntas más suaves de Gabriela (The Gabriela Project Authors), con licencia SIL Open Font License 1.1. La licencia completa está en `fachada/letra-LICENCIA-OFL.txt`.
