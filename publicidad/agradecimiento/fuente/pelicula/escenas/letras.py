# Letras animadas: cada letra es una pieza suelta que entra como se mueve su escena (cae como nieve, se abre como libro, cuelga, florece...).
import math, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
W, H, SS = 1080, 1920, 2
AQUI = os.path.dirname(os.path.abspath(__file__)); LETRA = f'{AQUI}/letra.ttf'; PI = math.pi
CREMA, VERDE, ROJO = np.float32([251, 246, 242]), np.float32([13, 50, 38]), np.float32([200, 16, 28])
_f, _g = {}, {}
def fuente(px):
    k = round(px*SS)
    if k not in _f: _f[k] = ImageFont.truetype(LETRA, k, layout_engine=ImageFont.Layout.RAQM)
    return _f[k]
def ancho(txt, px): return fuente(px).getlength(txt, features=['-liga'])/SS
def glifo(c, px):
    """Dibujo de una letra al doble de tamaño y dónde queda su origen (izquierda, línea base)."""
    k = (c, round(px*SS))
    if k not in _g:
        f = fuente(px); x0, y0, x1, y1 = f.getbbox(c, anchor='ls'); m = 6; im = Image.new('L', (max(1, x1-x0)+2*m, max(1, y1-y0)+2*m), 0)
        ImageDraw.Draw(im).text((m-x0, m-y0), c, font=f, fill=255, anchor='ls'); _g[k] = (cv2.GaussianBlur(np.asarray(im, np.float32)/255, (0, 0), .45), m-x0, m-y0)
    return _g[k]
def lim(x, a=0.0, b=1.0): return min(b, max(a, x))
def suave(x): x = lim(x); return x*x*(3-2*x)
def res(t, f, z):
    """Resorte: va de 0 a 1 en el tiempo t (s) con f vueltas por segundo y amortiguación z."""
    if t <= 0: return 0.0
    w = 2*PI*f; d = w*math.sqrt(1-z*z); return 1-math.exp(-z*w*t)*(math.cos(d*t)+z*w/d*math.sin(d*t))
AZAR = np.random.default_rng(5).random((97, 4))
# cada modo da (dx, dy, giro en grados, escala x, escala y, opacidad, pivote y, brillo); u = segundos desde el golpe, medidas en tamaño de letra
def nieve(u, j, a):
    v = u+.10; s = 1 if j % 2 else -1
    if v <= -.40: return None
    if v < 0: q = -v/.40; return (.22*s*math.sin(2.6*q+a[0]*2)*q, -.56*q**1.6, 22*s*math.sin(2.2*q)*q, 1, 1, suave((1-q)/.50), .35, 1)
    b = math.exp(-9*v)*math.sin(15*v); return (0, .035*b, 0, 1+.07*b, 1-.10*b, 1, 0, 1)
def libro(u, j, a):
    e = res(u+.09, 2.3, .42)
    if u <= -.09: return None
    return (0, 0, 0, 1, max(.02, e), suave((u+.09)/.04), 0, .62+.38*lim(e))
def cuelga(u, j, a):
    t = u+.11
    if t <= 0: return None
    e = res(t, 1.9, .55); g = (12+3*a[0])*math.exp(-2.6*t)*math.cos(2*PI*1.15*t); return (0, -(1-e)*.72, g, 1, 1, suave(t/.12), 1.02, 1)
def florece(u, j, a):
    t = u+.12
    if t <= 0: return None
    e = res(t, 1.7, .50); return (0, .16*(1-e), -46*(1-e), max(.02, e), max(.02, e), suave(t/.09), .34, 1)
def liston(u, j, a):
    t = u+.12
    if t <= 0: return None
    e = 1-math.exp(-7*t); o = math.exp(-3.4*t)*math.sin(2*PI*1.55*t); return (-.55*(1-e), -.34*o, 10*math.exp(-3.4*t)*math.cos(2*PI*1.55*t)-10*math.exp(-14*t), 1, 1, suave(t/.14), .3, 1)
def brinca(u, j, a):
    t = u+.14
    if t <= 0: return None
    d = .26
    if t < d: q = t/d; y = 1.15*(1-q)-1.45*q*(1-q); return (0, y, 11*(1-q)*(1 if j % 2 else -1), .94, 1.08, suave(t/.07), 0, 1)
    b = math.exp(-8*(t-d))*math.cos(17*(t-d)); return (0, 0, 0, 1+.11*b, 1-.17*b, 1, 0, 1)
def crece(u, j, a):
    t = u+.12
    if t <= 0: return None
    e = res(t, 1.9, .40); return (0, 0, 0, .70+.30*res(t, 1.9, .7), max(.02, e), suave(t/.06), -.02, 1)
def brilla(u, j, a):
    t = u+.10
    if t <= 0: return None
    e = res(t, 1.6, .62); return (0, .10*(1-e), 0, 1.35-.35*e, 1.35-.35*e, suave(t/.26), .35, 1)
MODOS = dict(nieve=nieve, libro=libro, cuelga=cuelga, florece=florece, liston=liston, brinca=brinca, crece=crece, brilla=brilla)
PASO = dict(nieve=.022, libro=.016, cuelga=.022, florece=.022, liston=.024, brinca=.020, crece=.014, brilla=.026)
class Bloque:
    """Renglones centrados que entran palabra por palabra en los golpes de la música y se van juntos en `sale`."""
    def __init__(s, modo, sale, renglones, color=CREMA, sombra=(np.float32([6, 26, 21]), .62, 16, 7), dur=.26, giro=0.0, hacia=-1):
        s.modo, s.sale, s.dur, s.sombra, s.hacia = modo, sale, dur, sombra, hacia; s.L = []; s.ren = [tuple(r[:4])+(r[4] if len(r) > 4 else color,) for r in renglones]; s.y0 = 1e9; s.y1 = 0; s.t0 = 1e9
        for nr, r in enumerate(renglones):
            txt, px, y, golpes = r[:4]; col = r[4] if len(r) > 4 else color; an = ancho(txt, px); x0 = W/2-an/2; f = fuente(px); w = 0; j = 0
            if an > W-116: print('OJO, renglón ancho:', txt, round(an))
            for i, c in enumerate(txt):
                if c == ' ': w += 1; j = 0; continue
                x = x0+(f.getlength(txt[:i+1], features=['-liga'])-f.getlength(c))/SS; t = golpes[min(w, len(golpes)-1)] if isinstance(golpes, (list, tuple)) else golpes+w*.0
                s.L.append((c, px, x, y, t+j*PASO[modo], len(s.L), col, nr)); j += 1; s.t0 = min(s.t0, t)
            s.y0 = min(s.y0, y-1.25*px); s.y1 = max(s.y1, y+.55*px)
        s.n = len(s.L)
    def activo(s, t): return s.t0-.8 < t < s.sale+s.dur+.25
    def capa(s, ts):
        """Color premultiplicado y opacidad, promediando los subinstantes `ts`."""
        C = np.zeros((H, W, 4), np.float32); f = MODOS[s.modo]
        for t in ts:
            for c, px, x, y, t0, n, col, nr in s.L:
                p = f(t-t0, n, AZAR[n % 97])
                if p is None: continue
                dx, dy, g, sx, sy, op, pv, br = p; dy *= .34 if nr and s.modo == 'cuelga' else 1          # los renglones de abajo caen de más cerca para no encimarse con el de arriba
                e = (t-s.sale-.006*(n % 9))/s.dur
                if e > 0: op *= 1-suave(e); dy += s.hacia*.55*e*e*(1 if e < 1 else 1); 
                if op <= .003: continue
                im, ox, oy = glifo(c, px); an = im.shape[1]/SS; cx = x-ox/SS+an/2; cy = y-pv*px
                a = math.radians(g); ca, sa = math.cos(a), math.sin(a); k = 1/SS                 # del dibujo a la pantalla: escala alrededor del pivote, giro y traslado
                A = np.array([[ca*sx, -sa*sy], [sa*sx, ca*sy]])*k; q = np.array([(cx-x)*SS+ox, (cy-y)*SS+oy]); b = np.array([cx+dx*px, cy+dy*px])-A@q
                h_, w_ = im.shape; es = np.array([[0, 0], [w_, 0], [0, h_], [w_, h_]])@A.T+b; X0, Y0 = np.floor(es.min(0)).astype(int)-2; X1, Y1 = np.ceil(es.max(0)).astype(int)+2
                X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
                if X1-X0 < 2 or Y1-Y0 < 2: continue
                M = np.float32([[A[0, 0], A[0, 1], b[0]-X0+(A[0, 0]+A[0, 1])/2-.5], [A[1, 0], A[1, 1], b[1]-Y0+(A[1, 0]+A[1, 1])/2-.5]])
                m = cv2.warpAffine(im, M, (X1-X0, Y1-Y0), flags=cv2.INTER_LINEAR)[..., None]*(op/len(ts)); r = C[Y0:Y1, X0:X1]
                if len(ts) == 1: r *= 1-m
                r[..., :3] += m*(col*br); r[..., 3:] += m
        if len(ts) > 1: C[..., 3] = np.minimum(C[..., 3], 1)
        return C
    def quieto(s, t): return all(t-l[4] > 1.6 for l in s.L) and t < s.sale-.03
    def pon(s, out, t, quita=None):
        """Dibuja el texto sobre `out` (RGB 0-255). `quita`: máscara 0-1 de lo que pasa por delante."""
        if not s.activo(t): return out
        if s.quieto(t):
            if getattr(s, 'fijo', None) is None: s.fijo = s.capa([t])
            C = s.fijo
        else: C = s.capa([t-.008, t, t+.008])
        if quita is not None: C = C*(1-quita[..., None])
        a0, a1 = max(0, int(s.y0-3.0*110)), min(H, int(s.y1+90)); R = np.s_[a0:a1]; c = C[R]; o = out[R]
        if s.sombra is not None and s.sombra[1] > 0:
            col, fu, sg, dy = s.sombra; m = cv2.GaussianBlur(np.roll(c[..., 3], dy, 0), (0, 0), sg)+.55*cv2.GaussianBlur(np.roll(c[..., 3], dy//2, 0), (0, 0), sg*.32); m = np.clip(m*fu*1.25, 0, fu)[..., None]; o += (col-o)*m
        o *= 1-c[..., 3:]; o += c[..., :3]; return out
if __name__ == '__main__':
    for t in ("Este ha sido un año", "extraordinario,", "y se lo debemos", "a ustedes.", "A veces nos escriben", "buscando un perfume", "y terminan contándonos", "una historia.", "Nos hablan de", "alguien especial,", "de sus gustos", "y de lo que", "le haría ilusión.", "Y a veces,", "después de", "tanto pensar", "en los demás,", "el regalo es", "para ustedes.", "Mientras atamos", "el último nudo,", "imaginamos la sonrisa", "de quien va a abrir", "el paquete.", "Y cuando nos escriben", "para contarnos", "que le encantó,", "la sonrisa", "es nuestra.", "A quienes hicieron", "su primer pedido,", "gracias por darnos", "la oportunidad", "de sorprenderlos.", "A quienes volvieron", "y nos recomendaron,", "gracias por hacer", "crecer a Sensorial.", "Gracias por ser parte", "de nuestra historia.", "¡Feliz Navidad!", "Con cariño,", "por tu preferencia", "y por confiar en", "nosotros este año."): print(f'{ancho(t, 100)/100:5.2f}  tope {936/ancho(t, 100)*100:4.0f} px  {t}')
