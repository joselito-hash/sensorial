# Feliz Año Nuevo 2027

Video vertical de 42 segundos, en una sola toma. Es de noche frente a una bahía iluminada. Una estrella baja y prende un frasco con forma de luna, como la del logo. Su luz brinca a los demás frascos, los frascos suben y la noche termina en fuegos artificiales.

## Lo que dice
1. Si 2026 cupiera en un frasco,
2. olería a ti.
3. A esa primera cita, a esa noche de fiesta y a ese abrazo largo.
4. Gracias por llevarnos contigo a todos lados.
5. ¿A qué va a oler tu 2027?
6. ¡Feliz Año Nuevo! Que huela a puras cosas buenas.

La primera frase se mete al frasco con la estrella y "olería a ti" sale del frasco como si fuera el aroma. Cada frasco que se prende en la tercera frase es un recuerdo.

## La canción
No se guarda aquí porque este repositorio es público y la canción tiene derechos de autor. Por eso `gracias-anio-nuevo.mp4` trae solo los sonidos. El video usa la canción a partir del segundo 93.06 (1:33) y todo cae en sus golpes, que van a 62.34 por minuto.

Para sacar la versión con canción se corre `./exportar.sh cancion.mp3`.

## Cambiar una frase
1. En `letras.cjs` busca `FRASES`. Cada renglón trae el texto, su color, su tamaño y el golpe en que entra.
2. Corre `node letras.cjs` y después `./exportar.sh cancion.mp3`.

No hay que volver a calcular el 3D, porque las letras se ponen encima al final.

## Cambiar la escena
- `guion.py`: tiempos, cámara, lugar de cada frasco, luces de la bahía y fuegos artificiales. Lo usan todos los demás archivos.
- `noche.py`: la escena en 3D con Blender (mar, cerros y frascos).
- `arma.py`: pone las luces, la estrella, el polvo de oro, los fuegos, las letras y el logo.
- `sonido.py`: las olas, las campanitas y los truenos. Ninguno está grabado, todos se fabrican. Las campanitas siguen los acordes de la canción.

Si cambias `noche.py`, o la cámara y los frascos de `guion.py`, borra la carpeta `r/` y vuelve a correr `exportar.sh`. Con una RTX 5060 de laptop cada cuadro tarda unos 2 o 3 segundos (`TARJETA=1 ./exportar.sh cancion.mp3`). La laptop no debe dormirse mientras calcula. Si se corta, al correrlo otra vez sigue donde se quedó.

## Qué se necesita
Python con `bpy==5.2.6 numpy scipy opencv-python-headless OpenEXR soundfile`, además de `ffmpeg` y Node con Playwright.

Letra: Libre Caslon Text, con licencia SIL Open Font License 1.1. La licencia está en `letras/LICENCIA-OFL.txt`.
