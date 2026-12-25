# Portada del video (1080x1920): el árbol del final con "¡Feliz Navidad!" más abajo, para que no se corte cuando la app recorta la miniatura a 3:4 (renglones 240 a 1680) ni la tape la etiqueta "Fijado" de TikTok.
import sys, os, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__))
def portada():
    """Usa arbol-sin-letras.jpg y las letras animadas de la película, detenidas en el segundo 61.5."""
    sys.path.append(f'{AQUI}/../../agradecimiento/fuente/pelicula/escenas'); import letras as T
    o = cv2.imread(f'{AQUI}/arbol-sin-letras.jpg')[..., ::-1].astype(np.float32)
    T.Bloque('brinca', 62.12, [("¡Feliz", 174, 502, [60.42]), ("Navidad!", 168, 656, [60.76])], sombra=(np.float32([64, 4, 10]), .60, 17, 6)).pon(o, 61.5)
    return np.clip(o+.5, 0, 255).astype(np.uint8)[..., ::-1]
