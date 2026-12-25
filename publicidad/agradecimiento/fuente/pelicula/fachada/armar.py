# Arma el video: la fachada-calendario, los testimonios, la puerta 24, los dos sprays, el agradecimiento y el regreso.
# uso: python armar.py cartel <salida.png>   |   python armar.py cuadros <carpeta> <desde> <hasta> [paso]
#      echo "0 20" | python armar.py bloques <carpeta>      (un tramo por renglón: desde hasta [paso])
# SIN_DERIVA=1 deja la cámara totalmente quieta en las pausas (se usa para el GIF)
# FALTANTES=1 se salta los cuadros que ya existen en la carpeta
import sys, os, math, numpy as np, cv2
import bruma as B, perilla_tiempo as K
cv2.setNumThreads(1)
from reloj import vid, QUITA
AQUI = os.path.dirname(os.path.abspath(__file__)); FIN = os.environ.get('RENDERS', f'{AQUI}/fin'); OLA = os.environ.get('OLA', f'{AQUI}/../../calendario/ola')
W, H, FPS, T = 1080, 1920, 25, 72.0; N = round(T*FPS)
ROJO = B.ROJO[::1].astype(np.float32); BLANCO = B.BLANCO
def suave(x): x = min(1.0, max(0.0, x)); return x*x*(3-2*x)
def num(s): return math.floor(s*FPS+.5+1e-4)                                                  # segundos a número de cuadro; el pequeño extra evita que un tiempo a medio cuadro repita unos y se salte otros
def lee(p, alfa=False):
    if not os.path.exists(p): p = p[:-4]+'.webp'                                              # en el repositorio los renders van comprimidos
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a is None: raise FileNotFoundError(p)
    return cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA) if a.ndim == 3 and a.shape[2] == 4 else cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
def hay(p): return os.path.exists(p) or os.path.exists(p[:-4]+'.webp')

# ---------- guion (segundos de la canción; reloj.py dice cuáles se salta el video) ----------
ABRE = {4: .37, 7: .70, 9: 1.04, 12: 1.37, 15: 1.70, 18: 2.04, 21: 2.37, 22: 4.37, 23: 12.37, 24: 14.34}   # cada hoja arranca un pelito antes del golpe de la canción
CIERRA = {24: 65.46, **{n: g-.18 for n, g in zip((23, 22, 21, 18, 15, 12, 9, 7, 4), (66.40, 66.75, 66.93, 67.07, 67.24, 67.40, 67.74, 67.93, 68.39))}}   # el portazo y cada cierre caen en un golpe
SPRAY = 16.72                                                                                 # primer disparo; el segundo va B.GAP después
LINEAS = [18.70, 19.04, 19.37]; LOGO = 19.70                                                  # entra el agradecimiento
NIEVA = 22.0                                                                                  # empieza a nevar (sigue nevada.py)
DESHACE = 22.43                                                                               # las letras empiezan a volverse nieve
SALE = 64.42                                                                                  # la cámara empieza a regresar
PX = (386.6, 1247.3, .2841)                                                                   # dónde cae el cartel rojo dentro de la puerta (px de la fachada)
def c2f(X, Y, z): return (PX[0]+PX[2]*X, PX[1]+PX[2]*Y, z/PX[2])
def fondo(s, antes):
    """Dónde se ve el cartel dentro de la puerta: de lejos se nota un poco más grande que el marco, como pasa con lo que está más atrás."""
    q = 1+(.13 if antes else .03)*(1-suave((s-2)/1.45)); return (540+(PX[0]-540)*q, 1520+(PX[1]-1520)*q, PX[2]*q)
def f2c(x, y, s): return ((x-PX[0])/PX[2], (y-PX[1])/PX[2], s*PX[2])
TODO, V21, V22, V23 = (540, 960, 1.0), (205, 204.5, 4.72), (875, 538, 4.72), (540, 872, 4.72)
PUERTA, CERCA, CARTEL = (540, 1440, 2.0), c2f(470, 702, 1.38), c2f(540, 960, 1.0)
# (hasta, 'fija', deriva por segundo)  o  (hasta, 'va', destino, salto); aquí en segundos del video
ENTRA = 14.88                                                                                 # empieza a pasar por la puerta
LEJOS = (540, 978, 1.055)
RUTA = [(1.75, 'fija', .010), (2.53, 'va', V21, 0), (3.85, 'fija', .012), (4.51, 'va', V22, .55), (5.85, 'fija', .012), (6.51, 'va', V23, .55), (7.64, 'fija', .012), (vid(14.40), 'va', PUERTA, 0),
        (vid(ENTRA), 'fija', .02), (vid(ENTRA+1.22), 'va', CERCA, 0), (vid(SPRAY+.28), 'fija', .012), (vid(SPRAY+2.20), 'va', CARTEL, 0), (vid(SALE), 'fija', 0), (vid(SALE+1.50), 'va', LEJOS, 0), (vid(71.7), 'va', TODO, 0), (vid(T), 'fija', 0)]
QUIETA = bool(os.environ.get('SIN_DERIVA'))
CORTES = f'{round((ENTRA+.76)*FPS)},{round((SALE+.10)*FPS)}'                                        # cambios de escena para las paletas del GIF: entra y sale del cuarto rojo
def ease(u, a=.82):
    u = min(1.0, max(0.0, u))**a; return u*u*u*(u*(6*u-15)+10)
def respira(t):
    """Dentro del cuarto rojo la cámara nunca se detiene: se acerca un poquito mientras llega el disparo y después se va alejando despacio hasta que empieza a nevar."""
    if QUIETA or not 15.5 < t < NIEVA: return 1.0
    q = (NIEVA-t)/3.7; return 1+.045*suave((t-15.5)/1.5)*(1-suave((t-17)/.6))+(.0185*q+.0265*q*q)*suave((t-17.55)/.95)
def camara(t):
    t %= T; x, y, s = _ruta(t); return x, y, s*respira(t)
def _ruta(t):
    est = TODO; t0 = 0.0; t = vid(t)
    for seg in RUTA:
        fin = seg[0]; q = min(t, fin)
        if seg[1] == 'fija':
            d = 0 if QUIETA else q-t0; g = math.exp(seg[2]*(d-.35*(1-math.exp(-d/.35)))); x, y, s = est
            act = (x, y, s*g)
        else:
            a, b = est, seg[2]; e = ease((q-t0)/(fin-t0), .70 if fin == vid(SALE+1.50) else .82); s = math.exp(math.log(a[2])*(1-e)+math.log(b[2])*e)
            if abs(math.log(a[2]/b[2])) > .15: w = (1/s-1/b[2])/(1/a[2]-1/b[2])                  # acercamiento: el centro sigue al zoom
            else: w = 1-e
            act = (b[0]+(a[0]-b[0])*w, b[1]+(a[1]-b[1])*w, s*math.exp(-seg[3]*math.sin(math.pi*e)**2))
        if t <= fin: return act
        est, t0 = act, fin
    return est

# ---------- fachada ----------
CX = [205, 540, 875]                                                                          # centros de ventana, en px del cartel
FILAS = ((0, 380, (21, 7, 15)), (380, 730, (9, 12, 22)), (730, 1040, (18, 23, 4)))             # y0, y1 y sus tres ventanas; se corta donde ya no llegan las sombras de arriba
CORTE = (0, 372, 707, W)                                                                       # donde terminan las hojas de una columna y empiezan las de la otra
TOMAS = (('base', ()), ('mixta_a', (4, 7, 9, 12, 15, 18)), ('mixta_b', (7, 9)), ('abierta', (4, 7, 9, 12, 15, 18, 21, 22, 23)))   # renders fijos y qué ventanas están abiertas en cada uno
APERTURA = (0, .143, .401, .678, .906, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1)
ZONA = {21: (85, 0, 325, 416), 22: (755, 330, 995, 746), 23: (420, 664, 660, 1080)}
P_CHICA, P_GRANDE = (290, 1050, 790, 1920), (300, 1100, 780, 1920)
def orilla_puerta(w, h, n, zona):
    """Máscara de la puerta: orillas suaves y, en los cuadros en movimiento, solo del marco hacia abajo (el letrero se queda con el render fijo)."""
    o = orilla(w, h, n, abajo=False)
    if zona is P_CHICA: y = zona[1]+(np.arange(h)+.5)*(zona[3]-zona[1])/h; o *= np.clip((y-1222)/18, 0, 1).astype(np.float32)[:, None]
    return o
KF = 14; NC = 12                                                                              # cuadros que tardan en abrir las hojas y en cerrar la puerta
def cuadro_hoja(n, t):
    """Qué cuadro de apertura toca: 0 cerrada, 14 abierta, ('c', q) puerta cerrándose."""
    t %= T; k = num(vid(t)-vid(ABRE[n])); q = num(vid(t)-vid(CIERRA[n]))
    if q >= 0:
        if n == 24: return ('c', q) if q < NC else 0
        return [4, 3, 3, 2, 1][q] if q < 5 else 0
    return 0 if k <= 0 else KF if k > 10 else k                                             # del 11 al 13 ya casi no se mueven
class Fachada:
    def __init__(s):
        s.cerrada = lee(f'{FIN}/base.png'); s.lienzo = s.cerrada.copy(); s.tomas = []; s.som = {}; s.est = {n: 0 for n in ABRE}; s.mate = np.zeros((H*2, W*2), np.float32); s.mem = {}
        for nom, ab in TOMAS:
            im = s.cerrada[:2080].copy(); x0, y0, x1, y1 = (0, 0, W, 1040) if nom != 'mixta_b' else (205, 0, 875, 715)
            if nom == 'mixta_b':                                                              # este render empieza en el centro de la 9: el resto de esa ventana sale de mixta_a
                for u0, u1, v0, v1 in ((0, x0, *FILAS[1][:2]), (x0, CORTE[1], y1, FILAS[1][1])): im[2*v0:2*v1, 2*u0:2*u1] = s.tomas[1][1][2*v0:2*v1, 2*u0:2*u1]
            if ab: im[2*y0:2*y1, 2*x0:2*x1] = lee(f'{FIN}/{nom}.png')
            s.tomas.append((ab, im))
    def img(s, p):
        if p not in s.mem:
            if len(s.mem) > 40: s.mem.pop(next(iter(s.mem)))
            s.mem[p] = lee(p)
        return s.mem[p]
    def ventana(s, q, k):
        """Acercamiento a un testimonio con las ventanas de arriba y de abajo ya abiertas, como están en ese momento."""
        im = s.img(f'{FIN}/v{q}_{k:02d}.png')
        if k == KF: return im
        p = (q, k)
        if p not in s.mem:
            h, w = im.shape[:2]; b = cv2.resize(s.img(f'{FIN}/v{q}_14.png'), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); im = im.astype(np.float32)
            if q != 21:                                                                       # la sombra de la vecina izquierda, que ya está abierta
                x0, y0, x1, y1 = ZONA[q]; v0, _, f = next(f for f in FILAS if q in f[2]); som = s.sombra(q, -1, 0)[0][:, 2*(x0-CORTE[f.index(q)]):]
                dif = np.zeros((2*(y1-y0), 2*(x1-x0), 3), np.float32); dif[2*(v0-y0):2*(v0-y0)+som.shape[0], :som.shape[1]] = som
                im = np.clip(im+(1-APERTURA[k])*cv2.resize(dif, (w, h), interpolation=cv2.INTER_LINEAR)*pared(im, cv2.resize(s.img(f'{FIN}/v{q}_00.png'), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)), 0, 255)
            y0, y1 = ZONA[q][1], ZONA[q][3]; y = y0+(np.arange(h)+.5)*(y1-y0)/h
            m = (np.clip((y-PROPIA[q][0])/4, 0, 1)*np.clip((PROPIA[q][1]-y)/4, 0, 1))[:, None, None]; s.mem[p] = (b+(im-b)*m).round().astype(np.uint8)
        return s.mem[p]
    def puerta(s, k):
        """Imagen de la puerta, su silueta y la zona que cubren."""
        if k == 14: return s.img(f'{FIN}/puerta_14.png'), s.img(f'{FIN}/mate_14.png')[..., 0], P_GRANDE
        n = f'cierre_{k[1]:02d}' if isinstance(k, tuple) else f'puerta_{k:02d}'; m = n.replace('puerta', 'mate').replace('cierre', 'cmate'); return s.img(f'{FIN}/{n}.png'), s.img(f'{FIN}/{m}.png')[..., 0], P_CHICA
    def actualiza(s, t):
        cambia = set()
        for n in ABRE:
            k = cuadro_hoja(n, t)
            if k == s.est[n]: continue
            s.est[n] = k
            if n == 24:
                x0, y0, x1, y1 = [2*v for v in P_CHICA]; s.lienzo[y0:y1, x0:x1] = s.cerrada[y0:y1, x0:x1]; s.mate[:] = 0
                if k == 0: continue
                im, m, z = s.puerta(k); x0, y0, x1, y1 = [2*v for v in z]; tam = (x1-x0, y1-y0); ip = lambda q: cv2.INTER_AREA if q.shape[1] > tam[0] else cv2.INTER_CUBIC; im = cv2.resize(im, tam, interpolation=ip(im)); m = cv2.resize(m, tam, interpolation=ip(m))
                f = orilla_puerta(tam[0], tam[1], 16, z)[..., None]; d = s.lienzo[y0:y1, x0:x1].astype(np.float32); s.lienzo[y0:y1, x0:x1] = (d+(im-d)*f).round().astype(np.uint8); s.mate[y0:y1, x0:x1] = m/255*f[..., 0]
                continue
            else: cambia.add(next(j for j, f in enumerate(FILAS) if n in f[2]))
        for j in cambia: s.fila(j)
    def toma(s, fila, n, abierta, vecina, v):
        """Render fijo donde la ventana n está como se pide y, si se puede, también la vecina y el resto de la fila."""
        def puntos(ab): return 100*((n in ab) == abierta)+10*(vecina is None or (vecina in ab) == v)+sum((m in ab) == bool(s.est[m]) for m in fila)
        return max(s.tomas, key=lambda q: puntos(q[0]))[1]
    def hoja(s, c, k, xa, xb, y0, y1):
        """Cuadro k de una ventana abriéndose (columna c) con sus vecinas cerradas, recortado a esa zona al doble de tamaño."""
        o = s.img(f"{FIN}/{'olac' if c == 1 else 'ola'}_{k:02d}.png"); ox, oa = (340, 400) if c == 1 else (0, W); g = o.shape[1]/oa
        M = np.float32([[g/2, 0, (xa-ox)*g+g/4-.5], [0, g/2, y0*g+g/4-.5]])
        return cv2.warpAffine(o, M, (2*(xb-xa), 2*(y1-y0)), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    def sombra(s, n, lado, k):
        """Cuánto oscurece la pared de la ventana n su vecina ya abierta (lado -1: la izquierda, 1: la derecha) cuando n va en el cuadro k,
        y esa pared sin sombra. Cubre la media celda de ese lado."""
        k = min(k, 5); clave = (n, lado, k)
        if clave not in s.som:
            y0, y1, f = next(f for f in FILAS if n in f[2]); c = f.index(n); a, b = (CORTE[c], CX[c]) if lado < 0 else (CX[c], CORTE[c+1]); pn = APERTURA[k]
            sin, una, dos = (s.toma(f, n, u, f[c+lado], v)[2*y0:2*y1, 2*a:2*b].astype(np.float32) for u, v in ((False, False), (False, True), (True, True)))
            som = (1-pn)*(una-sin)
            if k:                                                                             # lo que falte se mide en la franja que la hoja abierta nunca tapa y se extiende hacia el marco
                x = (np.arange(2*(b-a))+.5)/2; x = x if lado < 0 else x[::-1]; d = ((1-pn)*sin+pn*dos-s.hoja(c, k if k < 5 else 10, a, b, y0, y1))[:, (x > 2) & (x < 14)].mean(1)
                d = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(d, ((30, 30), (0, 0)), 'edge'), 61, axis=0), axis=-1).astype(np.float32)   # sin la manija
                som = som+cv2.GaussianBlur(d, (1, 0), 3, sigmaY=6).reshape(-1, 1, 3)*(1-np.clip((x-16)/40, 0, 1))[None, :, None].astype(np.float32)
            s.som[clave] = (som, sin)
        return s.som[clave]
    def fila(s, j):
        """Recompone una fila: cada media celda usa el render que corresponde a su ventana y a la de junto, para que las sombras sean las correctas."""
        y0, y1, f = FILAS[j]; Y = slice(2*y0, 2*y1); mueve = lambda n: 0 < s.est[n] < KF
        for c, n in enumerate(f):
            for a, b, m in ((CORTE[c], CX[c], f[c-1] if c else None), (CX[c], CORTE[c+1], f[c+1] if c < 2 else None)):
                X = slice(2*a, 2*b); q = np.zeros((2*(y1-y0), 2*(b-a), 3), np.float32); pn, pm = APERTURA[s.est[n]], APERTURA[s.est[m]] if m else 0
                for ab, u in ((False, 1-pn), (True, pn)):                                     # mientras una hoja se mueve, la pared pasa poco a poco de un render fijo al otro
                    for v, w in ((False, 1-pm), (True, pm)):
                        if u*w > 0: q += u*w*s.toma(f, n, ab, m, v)[Y, X]
                s.lienzo[Y, X] = q.round().astype(np.uint8)
        for c, n in enumerate(f):
            if not mueve(n): continue
            xa = CORTE[c] if c == 0 or s.est[f[c-1]] else CX[c]-196; xb = CORTE[c+1] if c == 2 or s.est[f[c+1]] else CX[c]+196   # junto a una cerrada, la hoja y su sombra caben completas
            im = s.hoja(c, s.est[n], xa, xb, y0, y1); h, w = im.shape[:2]
            for lado in (-1, 1):
                if not 0 <= c+lado < 3 or not s.est[f[c+lado]]: continue                       # estos cuadros se calcularon con las vecinas cerradas: falta su sombra
                som, sin = s.sombra(n, lado, s.est[n]); p = im[:, :som.shape[1]] if lado < 0 else im[:, -som.shape[1]:]; p += APERTURA[s.est[f[c+lado]]]*som*pared(p, sin)
            q = orilla(w, h, 5, izq=xa > 0, arr=y0 > 0, der=xb < W)[..., None]
            d = s.lienzo[Y, 2*xa:2*xb].astype(np.float32); s.lienzo[Y, 2*xa:2*xb] = np.clip(d+(im-d)*q, 0, 255).round().astype(np.uint8)
PROPIA = {21: (-9, 376), 22: (379, 718), 23: (719, 1090)}                                     # filas que cambian al abrir cada ventana; lo demás ya muestra a las vecinas abiertas
def pared(a, b):
    """1 donde se ve pared: tiene su verde (con sol o en sombra da más de .38; el canto de las hojas, menos de .34) o sigue igual que en b, con la ventana cerrada."""
    verde = np.clip(((a[..., 1:2]-a[..., :1])/(a[..., 1:2]+4)-.30)/.08, 0, 1); return np.maximum(verde, np.clip(2.5-np.abs(a-b).max(2, keepdims=True)/14, 0, 1))
def orilla(w, h, n, izq=True, arr=True, der=True, abajo=True):
    x = np.arange(w)+.5; y = np.arange(h)+.5; mx = np.ones(w); my = np.ones(h)
    if izq: mx = np.minimum(mx, x/n)
    if der: mx = np.minimum(mx, (w-x)/n)
    if arr: my = np.minimum(my, y/n)
    if abajo: my = np.minimum(my, (h-y)/n)
    return (np.clip(mx, 0, 1)[None, :]*np.clip(my, 0, 1)[:, None]).astype(np.float32)
def proyecta(im, zona, cam, w, h, ss=1, borde=cv2.BORDER_CONSTANT, inter=cv2.INTER_LINEAR):
    """Dibuja una imagen que cubre `zona` (px del cartel) vista por la cámara, en una pantalla de w x h."""
    cx, cy, s = cam; g = im.shape[1]/(zona[2]-zona[0]); e = s*ss/g
    M = np.float32([[e, 0, w/2+(zona[0]-cx)*s*ss+e/2-.5], [0, e, h/2+(zona[1]-cy)*s*ss+e/2-.5]])
    return cv2.warpAffine(im, M, (w, h), flags=inter, borderMode=borde)

# ---------- cartel rojo: atomizador, bruma, texto ----------
N0 = 1300
def capa(p): a = lee(p).astype(np.float32); a[..., :3] *= a[..., 3:]/255; return a
class Cartel:
    F_PER = (np.clip((np.arange(N0)/N0-.645)/.012, 0, 1)[None, :]*np.clip((np.arange(N0)/N0-.362)/.010, 0, 1)[:, None])[..., None].astype(np.float32)
    F_FRA = (np.clip((np.arange(N0)/N0-.137)/.006, 0, 1)*np.clip((.659-np.arange(N0)/N0)/.004, 0, 1))[None, :]*(np.clip((np.arange(N0)/N0-.366)/.020, 0, 1)*np.clip((.864-np.arange(N0)/N0)/.004, 0, 1))[:, None]
    PIV = (.545*N0, .23*N0)
    def __init__(s):
        s.base = capa(f'{AQUI}/../../atomizador.png'); s.F_FRA = s.F_FRA[..., None].astype(np.float32)
        if hay(f'{OLA}/frasco.png'): s.base = s.base*(1-s.F_FRA)+capa(f'{OLA}/frasco.png')*s.F_FRA
        s.txt = []
        for n in ('r1', 'r2', 'r3', 'logo'):
            a = capa(f'{AQUI}/capa_{n}.png'); ys, xs = np.nonzero(a[..., 3] > 0); y0, y1, x0, x1 = ys.min()//2*2-4, ys.max()//2*2+6, xs.min()//2*2-4, xs.max()//2*2+6; s.txt.append((a[y0:y1, x0:x1].copy(), (x0/2, y0/2, x1/2, y1/2)))
        s.mem = {}
    def ola(s, m):
        """El frasco con el perfume en el cuadro m del oleaje, puesto en un cuadro de 1300 px."""
        p = lambda k: f'{OLA}/o{k:03d}.png'
        if m <= 0 or m > 108: return None
        if m in s.mem: return s.mem[m]
        if hay(p(m)):
            c = capa(p(m)); px = round(c.shape[1]/.525/20)*20; g = N0/px; x0, y0 = int(.135*px+1e-6), px-int(.64*px+1e-6); a = cv2.warpAffine(c, np.float32([[g, 0, (x0+.5)*g-.5], [0, g, (y0+.5)*g-.5]]), (N0, N0), flags=cv2.INTER_CUBIC)
        elif hay(p(m-1)) and hay(p(m+1)): a = (s.ola(m-1)+s.ola(m+1))/2
        else: return None
        if len(s.mem) > 4: s.mem.pop(next(iter(s.mem)))
        s.mem[m] = a; return a
    def atomizador(s, t):
        """Atomizador completo (1300 px) en el instante t: perilla, líquido y retroceso."""
        a = s.base; q = t+.08; m = num(q*1.2/B.GAP if q < B.GAP else 1.2+q-B.GAP); o = s.ola(m)      # entre los dos sprays el oleaje va un poco más rápido, al paso de la canción
        if o is not None: f = s.F_FRA*suave(m/4)*(1-suave((m-98)/10)); a = a*(1-f)+o*f
        for p in (0.0, B.GAP):
            k = num(t+.08-p)
            if 0 < k < 24:
                a = a*(1-s.F_PER)+capa(f'{AQUI}/../../perilla/p{k:02d}.webp')*s.F_PER
                a = cv2.warpAffine(a, cv2.getRotationMatrix2D(s.PIV, -K.golpe(k/FPS), 1), (N0, N0), flags=cv2.INTER_CUBIC)
        return np.clip(s.borla(a, t), 0, 255)
    PB, LB = (1058., 936.), 300.                                                              # de dónde cuelga la borla y cuánto mide (px del atomizador)
    def borla(s, a, t):
        """La borla se mece al compás de la canción después de cada disparo; la punta va un poquito atrasada."""
        if t <= .02: return a
        x0, y0 = 880, 936; X, Y = np.meshgrid(np.arange(x0, 1236, dtype=np.float32), np.arange(y0, N0, dtype=np.float32)); dx, dy = X-s.PB[0], Y-s.PB[1]; u = t-.13*np.hypot(dx, dy)/s.LB; g = 0
        for p in (0.0, B.GAP): q = np.maximum(u-p-.02, 0); g = g+.125*(.26+.74*np.exp(-q/1.3))*np.sin(2*np.pi*q)
        g = g*np.clip(dy/46, 0, 1)**1.5; c, n = np.cos(g), np.sin(g); a = a.copy(); a[y0:, x0:1236] = cv2.remap(a, (s.PB[0]+dx*c+dy*n).astype(np.float32), (s.PB[1]-dx*n+dy*c).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); return np.clip(a, 0, 255)
    def ver(s, t, cam, texto=True, quieto=None, fondo=None, polvo=True, barrido=0):
        """El cartel en el instante t (desde el primer disparo) visto por la cámara (cx, cy, z) en px del cartel."""
        cx, cy, z = cam; out = np.empty((H, W, 3), np.float32); out[:] = ROJO if fondo is None else fondo
        a = s.atomizador(t) if quieto is None else quieto; lado = B.AT_W*z; n = max(8, int(round(lado))); im = cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA)
        M = np.float32([[lado/n, 0, W/2+(B.AT_X-cx)*z+lado/n/2-.5], [0, lado/n, H/2+(B.AT_Y-cy)*z+lado/n/2-.5]]); lay = np.clip(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC), 0, 255); lay = cv2.blur(lay, (1, int(barrido)|1), borderType=cv2.BORDER_CONSTANT) if barrido > 2 else lay
        q = 690/866*z; som = cv2.warpAffine(lay[..., 3], np.float32([[1, 0, 22*q], [0, 1, 36*q]]), (W, H)); som = cv2.GaussianBlur(som, (0, 0), max(.6, 30*q))*(.42/255)
        out += (np.float32([90, 0, 6])-out)*som[..., None]; out = out*(1-lay[..., 3:]/255)+lay[..., :3]
        if t > 0 and polvo:
            m = B.bruma(t, cx, cy, z)[..., None]; out = out*(1-m)+BLANCO*m
        if texto:
            for (im, zona), t0 in zip(s.txt, [v-SPRAY for v in LINEAS]+[LOGO-SPRAY]):
                u = (t-t0)/.80
                if u <= 0: continue
                p = 1-2**(-9*min(1, u)) if u < 1 else 1.0; es_logo = im is s.txt[3][0]; dy = (1-p)*(26 if es_logo else 150)
                g = im.shape[1]/(zona[2]-zona[0]); e = z/g; src = im if z > .9 else cv2.GaussianBlur(im, (0, 0), .45*g/z/2)
                M = np.float32([[e, 0, W/2+(zona[0]-cx)*z+e/2-.5], [0, e, H/2+(zona[1]+dy-cy)*z+e/2-.5]]); l = np.clip(cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC), 0, 255)
                if es_logo: l *= min(1, u*2.2)
                else:                                                                         # el renglón sube desde una orilla invisible
                    y1 = int(round(H/2+(zona[3]+6-cy)*z)); l[max(0, y1):] = 0
                out = out*(1-l[..., 3:]/255)+l[..., :3]
        return out

# ---------- nieve ----------
rn = np.random.default_rng(7); NN = 210
nd = np.sort(rn.random(NN)); nx = rn.random(NN)*(W+160); ny = rn.random(NN)*(H+160); nv = np.where(nd < .5, 3, np.where(nd < .86, 5, 8))
nr = 1.3+4.6*nd**3+.7*rn.random(NN); na = .55+.40*rn.random(NN); nf = rn.random(NN)*6.283; nq = rn.integers(5, 15, NN); nm = 10+26*rn.random(NN)
RN = np.array([1.2, 1.8, 2.6, 3.6, 5.0, 7.0, 9.5])
def sprite(rad):
    n = int(math.ceil(rad*1.35+1)); g = np.arange(-n, n+1); d = np.hypot(*np.meshgrid(g, g)); return np.clip((rad*1.25-d)/(rad*.55+.5), 0, 1).astype(np.float32)
SN = [sprite(x) for x in RN]
def nieve(ts, cams):
    """Copos vistos por la cámara; promedia los subinstantes para que el barrido se vea natural."""
    D = T-QUITA; ts = [vid(t) for t in ts]                                                    # la nevada da la vuelta completa en lo que dura el video
    out = np.zeros((H, W), np.float32); acu = [np.zeros(H*W) for _ in RN]
    for t, (cx, cy, s) in zip(ts, cams):
        f = s**.33; k = (.55+1.15*nd)*1.25; x = nx+nm*np.sin(2*math.pi*nq*t/D+nf)-(cx-540)*k; y = ny+nv*(H+160)*t/D-(cy-960)*k*.8
        x = np.mod(x, W+160)-80; y = np.mod(y, H+160)-80; x = (x-W/2)*f+W/2; y = (y-H/2)*f+H/2; r = nr*s**.30
        idx = np.abs(np.log(r)[:, None]-np.log(RN)).argmin(1); ok = (x > 1) & (x < W-2) & (y > 1) & (y < H-2)
        for q in range(len(RN)):
            m = ok & (idx == q)
            if not m.any(): continue
            a = na[m]*np.minimum(1.1, (r[m]/RN[q])**2)/len(ts); x0 = np.floor(x[m]).astype(int); y0 = np.floor(y[m]).astype(int); fx = x[m]-x0; fy = y[m]-y0
            for dx, dy, w_ in ((0, 0, (1-fx)*(1-fy)), (1, 0, fx*(1-fy)), (0, 1, (1-fx)*fy), (1, 1, fx*fy)): np.add.at(acu[q], (y0+dy)*W+x0+dx, w_*a)
    for q in range(len(RN)):
        if acu[q].any(): out += cv2.filter2D(acu[q].reshape(H, W).astype(np.float32), -1, SN[q], borderType=cv2.BORDER_CONSTANT)
    return np.clip(out, 0, 1)

# nieve que se suelta de las repisas cuando una hoja se abre o se cierra, y del alero con los últimos golpes de la canción
REPISA = {n: (CX[c], y) for y, f in ((306, (21, 7, 15)), (640, (9, 12, 22)), (978, (18, 23, 4))) for c, n in enumerate(f)}
def _pufs():
    r = np.random.default_rng(17); L = []
    def puf(t0, x, y, an, n, f=1.0, caida=520): L.append((t0+r.random(n)**1.6*.16, x+r.uniform(-an, an, n), y+r.uniform(-4, 6, n), r.normal(0, 26, n), r.uniform(-60, 30, n)*f, np.clip(r.lognormal(.72, .55, n), .8, 6.5)*f, r.uniform(.55, 1.1, n)*caida/520))
    for n, t0 in ABRE.items():
        if n in REPISA: puf(vid(t0)+.12, *REPISA[n], 112, 46)
    for n, t0 in CIERRA.items():
        if n in REPISA: puf(vid(t0)+.18, *REPISA[n], 112, 64)
    puf(vid(CIERRA[24])+.46, 540, 1222, 230, 150)                                                  # portazo: cae nieve de la marquesina
    for t0, x, y, an, n in ((68.39, 540, 1012, 520, 170), (69.08, 205, 978, 112, 90), (69.38, 875, 640, 112, 100), (69.72, 540, 306, 112, 100), (69.90, 540, 1222, 230, 130), (70.76, 875, 978, 112, 80)): puf(vid(t0)-.02, x, y, an, n, 1.12)
    return [np.concatenate(q) for q in zip(*L)]
PF = _pufs(); from collections import OrderedDict
def cae(t, cam):
    """Cobertura de la nieve que cae de las repisas, vista por la cámara."""
    out = np.zeros((H, W), np.float32); t0, x, y, vx, vy, r, vi = PF
    for q in (-.012, 0, .012):
        u = vid(t)+q-t0; ok = (u > 0) & (u < vi); u = u[ok]
        if not len(u): continue
        g = 900; vt = 380+40*r[ok]; Y = y[ok]+vt*(u-(1-np.exp(-g/vt*u))*vt/g)+vy[ok]*u*np.exp(-3*u); X = x[ok]+vx[ok]*u+5*np.sin(7*u+x[ok]); R = r[ok]*(1-(u/vi[ok])**3); sx, sy, z = (X-cam[0])*cam[2]+W/2, (Y-cam[1])*cam[2]+H/2, cam[2]
        rr = np.maximum(R*z**.8, .3); idx = np.abs(np.log(rr)[:, None]-np.log(RN)).argmin(1)
        for k in np.unique(idx):
            m = (idx == k) & (sx > 1) & (sx < W-2) & (sy > 1) & (sy < H-2)
            if not m.any(): continue
            acu = np.zeros(H*W); a = .92*np.minimum(1.1, (rr[m]/RN[k])**2)/3; x0, y0 = np.floor(sx[m]).astype(int), np.floor(sy[m]).astype(int); fx, fy = sx[m]-x0, sy[m]-y0
            for dx, dy, w_ in ((0, 0, (1-fx)*(1-fy)), (1, 0, fx*(1-fy)), (0, 1, (1-fx)*fy), (1, 1, fx*fy)): np.add.at(acu, (y0+dy)*W+x0+dx, w_*a)
            out += cv2.filter2D(acu.reshape(H, W).astype(np.float32), -1, SN[k], borderType=cv2.BORDER_CONSTANT)
    return np.clip(out, 0, 1)

# ---------- montaje ----------
class Montaje:
    def __init__(s, sala=None): s.fa = None; s.ca = Cartel(); s.fijo = {}; s.sala = sala          # sala(i): lo que se ve dentro de la puerta al regresar
    def interior(s, cual):
        """Cartel ya compuesto (antes de los sprays o terminado) para verlo desde afuera: niveles de 1.42 a .18 veces."""
        if cual not in s.fijo:
            t = -1.0 if cual == 'antes' else SALE-SPRAY; z = 1.42; im = np.empty((round(H*z), round(W*z), 3), np.float32); niv = []
            # se compone en cuatro pantallas para tenerlo más grande que el cuadro
            for ix in (0, 1):
                for iy in (0, 1):
                    x0, y0 = ix*(im.shape[1]-W), iy*(im.shape[0]-H); im[y0:y0+H, x0:x0+W] = s.ca.ver(t, ((x0+W/2)/z, (y0+H/2)/z, z), quieto=s.ca.base)
            niv.append(im)
            while niv[-1].shape[1] > 230: niv.append(cv2.resize(niv[-1], (round(niv[-1].shape[1]/1.5), round(niv[-1].shape[0]/1.5)), interpolation=cv2.INTER_AREA))
            s.fijo[cual] = niv
        return s.fijo[cual]
    def niveles(s, im):
        niv = [im.astype(np.float32)]
        while niv[-1].shape[1] > 230: niv.append(cv2.resize(niv[-1], (round(niv[-1].shape[1]/1.5), round(niv[-1].shape[0]/1.5)), interpolation=cv2.INTER_AREA))
        return niv
    def cuadro(s, i):
        t = (i % N)/FPS; cam = camara(t); X, Y, z = f2c(*cam); tol = .8                       # adentro: la pantalla completa cae dentro del cartel rojo
        if t > ENTRA and X-W/2/z > -tol and X+W/2/z < W+tol and Y-H/2/z > -tol and Y+H/2/z < H+tol: return s.ca.ver(t-SPRAY, (X, Y, z)) if t < SALE else proyecta(s.sala(i), (0, 0, W, H), (X, Y, z), W, H, 1, cv2.BORDER_REPLICATE).astype(np.float32)
        if s.fa is None: s.fa = Fachada()
        s.fa.actualiza(t); vis = s.fa.est
        # barrido de cámara
        c1 = camara(t-.25/FPS) if t > 0 else cam; c2 = camara(min(T-1e-6, t+.25/FPS)); v = max(abs(c2[0]-c1[0]), abs(c2[1]-c1[1]))*cam[2]+960*abs(math.log(c2[2]/c1[2])); n, ss = (1, 2) if v < 1.2 else (math.ceil(v/1.8)+1, 1) if v < 16 else (min(60, math.ceil(v/2.2)), .5)      # quieta: el doble de fino; rápida: más subcuadros a media resolución
        ts = [t+((q+.5)/n-.5)*.5/FPS if n > 1 else t for q in range(n)]; cams = [camara(max(0, min(T-1e-6, x))) for x in ts]; w, h = int(W*ss), int(H*ss); suma = np.zeros((h, w, 3), np.float32)
        niv = (s.interior('antes') if t < SPRAY else s.niveles(s.sala(i))) if vis[24] else None
        for c in cams:
            f = proyecta(s.fa.lienzo, (0, 0, W, H), c, w, h, ss, cv2.BORDER_REPLICATE).astype(np.float32)
            x0, x1, y0, y1 = c[0]-W/2/c[2], c[0]+W/2/c[2], c[1]-H/2/c[2], c[1]+H/2/c[2]
            if c[2] > 2.05:
                for q, zo in ZONA.items():                                                    # ventanas de los testimonios en alta resolución
                    if zo[0] > x1 or zo[2] < x0 or zo[1] > y1 or zo[3] < y0: continue
                    im = s.fa.ventana(q, vis[q]); m = orilla(im.shape[1], im.shape[0], 14*im.shape[1]/1152, arr=q != 21)
                    a = proyecta(m, zo, c, w, h, ss)[..., None]*min(1, (c[2]-2.05)/.5); f += (proyecta(im, zo, c, w, h, ss, cv2.BORDER_REPLICATE).astype(np.float32)-f)*a
            if vis[24] or (c[2] > 2.05 and y1 > 1100):
                if c[2] > 2.05 or vis[24] == 0: im, m, zo = s.fa.puerta(vis[24]) if vis[24] else (s.fa.img(f'{FIN}/puerta_00.png'), None, P_GRANDE); a = proyecta(orilla_puerta(im.shape[1], im.shape[0], 14, zo), zo, c, w, h, ss)[..., None]; f += (proyecta(im, zo, c, w, h, ss, cv2.BORDER_REPLICATE).astype(np.float32)-f)*a
                if vis[24]:
                    m = proyecta(m.astype(np.float32)/255, zo, c, w, h, ss) if c[2] > 2.05 else proyecta(s.fa.mate, (0, 0, W, H), c, w, h, ss)
                    fx, fy, fe = fondo(c[2], t < SPRAY); z = c[2]*fe*ss; im = next(l for l in reversed(niv) if l.shape[1] >= W*z*.98 or l is niv[0]); p = proyecta(im, (fx, fy, fx+W*fe, fy+H*fe), c, w, h, ss, cv2.BORDER_REPLICATE)
                    f += (p-ROJO)*m[..., None]
            f = np.clip(f, 0, 255); suma += f*f/n
        out = np.sqrt(suma)
        if ss != 1: out = cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA if ss > 1 else cv2.INTER_CUBIC)
        ap = min(1-.35*suave((cam[2]-1.5)/2), 1-suave((cam[2]-2.2)/1.0) if t > ABRE[24] else 1)
        if ap > 0: m = nieve(ts, cams); m = (1-(1-m)*(1-cae(t, cam)))[..., None]*ap*.94; out = out*(1-m)+BLANCO*m
        return out
def guarda(p, a, comp=1): cv2.imwrite(p, cv2.cvtColor(np.clip(a, 0, 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, comp])
if __name__ == '__main__':
    if sys.argv[1] == 'cartel': guarda(sys.argv[2], Cartel().ver(8.0, (540, 960, 1.0)), 9)
    elif sys.argv[1] in ('cuadros', 'bloques'):
        d = sys.argv[2]; os.makedirs(d, exist_ok=True); m = Montaje()
        for r in ([sys.argv[3:]] if sys.argv[1] == 'cuadros' else [l.split() for l in sys.stdin if l.strip()]):
            for i in range(int(r[0]), int(r[1]), int(r[2]) if len(r) > 2 else 1):
                p = f'{d}/f{i:04d}.png'
                if not (os.environ.get('FALTANTES') and os.path.exists(p)): guarda(p, m.cuadro(i))
