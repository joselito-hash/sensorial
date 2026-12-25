# Arma la película completa cuadro por cuadro: fachada y "Gracias" (0 a 549), nevada (550 a 622), la carta (623 a 1810) y el regreso (1811 a 1999).
# Esos números son del guion; el video se salta 150 cuadros en los testimonios (fachada/reloj.py) y queda de 0 a 1849.
# Uso: python pelicula.py salida/ [desde-hasta] [parte/de]   Se puede interrumpir: retoma los cuadros que falten.
import sys, os, time, cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, f'{AQUI}/../fachada'); cv2.setNumThreads(1)
import armar as A, escenas as E
from reloj import guion, N
_M = []
def montaje():
    if not _M: _M.append(A.Montaje(E.arbol))
    return _M[0]
def cuadro(i):
    """i es el número de cuadro del guion."""
    if i < 550 or i > 1810:
        o = montaje().cuadro(i if i < 550 else i-200)            # el regreso va con el reloj de la canción, sin las dos frases repetidas
        if 490 < i < 550: import nevada; o = nevada.encima(o.astype(np.float32), nevada.primeros(i/25))       # los primeros copos caen antes de que se deshaga la palabra
        return o
    if i < 623: import nevada; return nevada.nevada(i)
    return E.cuadro(i)
if __name__ == '__main__':
    sal = sys.argv[1]; a, b = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else f'0-{N-1}').split('-')); p, n = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '1/1').split('/')); os.makedirs(sal, exist_ok=True); t0 = time.time(); h = 0
    for i in range(a, b+1):
        f = f'{sal}/{i:04d}.png'
        if (i-a)//12 % n != p-1 or os.path.exists(f): continue
        o = np.clip(cuadro(guion(i))+.5, 0, 255).astype(np.uint8); cv2.imwrite(f'{f}.tmp.png', o[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(f'{f}.tmp.png', f); h += 1
        if h % 25 == 0: print(f'parte {p}: {h} cuadros, {(time.time()-t0)/h:.2f} s cada uno', flush=True)
    print(f'parte {p} lista: {h} cuadros en {time.time()-t0:.0f} s', flush=True)
