# Perfil de Instagram y TikTok

Todas las imágenes son dibujos en 2D con el logo, el frasco rojo y los colores de cada familia de aromas de la página. Los textos para copiar están en `textos.md`.

## Qué es cada imagen
- `foto-de-perfil.jpg`: sirve para las dos apps. Ya está pensada para verse en círculo.
- `instagram/`: el banner. Instagram no tiene un espacio para banner, así que es un solo dibujo cortado en tres publicaciones que se dejan fijas arriba del perfil.
- `instagram/destacadas/`: las portadas de las historias destacadas (Catálogo, Cómo pedir, Pagos, Entregas y Clientes).
- `tiktok/fondo.jpg`: el fondo del perfil de TikTok.
- `portada-del-video.jpg`: la portada del video de Navidad. Tiene el título más abajo que `../agradecimiento/gracias-carta.png` porque las apps recortan la miniatura y esa se cortaba.

## Solo el logo, para Navidad
En `navidad/` está el logo de siempre con una rama, un moño y una baya roja en el punto de la "i".
- `logo-navidad.jpg`: la foto de perfil para las dos apps.
- `logo-navidad-rojo.jpg`: la misma, con fondo rojo.
- `logo-navidad-sin-fondo.png`: para ponerlo encima de historias o publicaciones con fondo oscuro.
- `fondo-tiktok-navidad.jpg`: el fondo de TikTok que combina. Al recortar, deja la rama hasta arriba. No lleva el logo porque la cámara del celular tapa el centro.

## Cómo subir el banner de Instagram
1. Publica `1-derecha.jpg`, luego `2-centro.jpg` y al final `3-izquierda.jpg`. Al subirlas elige el tamaño original (3:4) para que no se recorten.
2. Fíjalas en ese mismo orden: abre cada publicación, toca los tres puntos y elige fijar en el perfil. La última que fijas queda a la izquierda.

## Cómo poner el fondo de TikTok
En "Editar perfil" toca "Añadir fondo" y sube `fondo.jpg`. Al recortar, deja el frasco rojo en medio.

## Antes de publicar
- Los textos dicen "Hasta 5 pagos quincenales". Si no aplica para todos los perfumes, hay que quitarlo.
- No dicen que los perfumes son originales ni que hay envíos a todo México, porque esos datos no están confirmados.

## Cambiar un texto o un dibujo
Los programas están en `fuente/`. Los textos para copiar están en `textos.py` y las frases del banner en la última línea de `banner.py`. El logo navideño está en `navidad.py`. Después se corre `python3 exportar.py` y vuelve a sacar todo en unos segundos.
