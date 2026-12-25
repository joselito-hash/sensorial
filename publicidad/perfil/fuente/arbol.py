# Saca el cuadro del árbol sin letras, corrido 120 hacia abajo. Arriba se completa la pared con su reflejo, sin los copos (si no, se verían repetidos en espejo).
# Solo hace falta si cambia la escena: necesita los renders de la película. Uso: python arbol.py carpeta_de_las_escenas carpeta_de_la_fachada
import sys, numpy as np, cv2
sys.path[:0] = sys.argv[1:3]
import escenas as E
from reloj import guion
B = 120; o = E.arbol(guion(1580)-200, texto=False); o = cv2.warpAffine(o, np.float32([[1, 0, 0], [0, 1, B]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT_101)
z = np.clip(o[:B+40]+.5, 0, 255).astype(np.uint8); g = z[..., 1].astype(np.int16)-cv2.medianBlur(z[..., 1], 41).astype(np.int16)
m = cv2.dilate((g > 14).astype(np.uint8), np.ones((9, 9), np.uint8)); m[B-2:] = 0; o[:B+40] = np.where(m[..., None] > 0, cv2.inpaint(z, m, 5, cv2.INPAINT_TELEA), o[:B+40]); print('puntos borrados', int(m.sum()))
cv2.imwrite('arbol-sin-letras.jpg', np.clip(o+.5, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
