# Las escenas 3D ya calculadas, con su cielo, su nieve y sus textos. Cada función recibe el cuadro i del guion (25 por segundo).
# El sol y el camioncito duran ocho segundos porque su música suena dos veces; el árbol y el regreso siguen contando con el reloj de la canción, 200 cuadros antes (fachada/reloj.py).
import numpy as np, cv2, math, functools, os
import cielo as C, letras as T
from lona import *
from letras import CREMA, VERDE, ROJO, suave
PRUEBA = dict(pueblo='pu', libro='lb', esferas='te', flor='tf', cartas='tt', camion='tc', arbol='am', liston='li')            # mientras no exista el cuadro final se usa la prueba más cercana
R3D = os.environ.get('RENDERS_3D', f'{AQUI}/r')                                                # carpeta con los renders de las escenas
def rend(esc, k):
    p = f'{R3D}/{esc}/{k:04d}.exr'
    if os.path.exists(p) or esc not in PRUEBA or os.environ.get('SOLO_FINAL'): return lee_exr(p)
    import glob; q = {int(f[-7:-4]): f for f in glob.glob(f'{AQUI}/ver/{PRUEBA[esc]}_???.png')}
    if not q: raise FileNotFoundError(f'Falta {p}: hay que correr render_escenas.sh')
    f = q[min(q, key=lambda j: abs(j-k))]; a = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32)/255; al = a[..., 3:]; a = a[..., 2::-1]; a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4).astype(np.float32); return np.concatenate([a*al, al], -1) if al.shape[2] else a
NOCHE = (np.float32([5, 24, 19]), .60, 15, 6)
JARDIN = (np.float32([8, 22, 18]), .74, 18, 6); CLARO = (np.float32([255, 250, 248]), .34, 16, 0); ROSITA = (np.float32([255, 236, 238]), .40, 16, 0); SALA = (np.float32([64, 4, 10]), .60, 17, 6)
AULA = (np.float32([10, 22, 18]), .72, 18, 6)
def B(modo, sale, *r, **k): return T.Bloque(modo, sale, list(r), **k)
TXT = dict(
 pueblo=[B('nieve', 26.12, ("Este ha sido", 104, 318, [24.43, 24.60, 24.75]), ("un año", 104, 440, [24.92, 25.08]), ("extraordinario,", 124, 578, [25.42]), sombra=NOCHE),
         B('nieve', 28.00, ("y se lo debemos", 104, 352, [26.43, 26.58, 26.75, 26.92]), ("a ustedes.", 160, 516, [27.10, 27.42]), sombra=NOCHE)],
 libro=[B('libro', 30.22, ("A veces nos escriben", 88, 300, [28.75, 28.88, 29.0, 29.12]), ("buscando", 104, 418, [29.42]), ("un perfume", 132, 552, [29.75, 29.92]), sombra=AULA),
        B('libro', 31.92, ("y terminan", 104, 300, [30.42, 30.58]), ("contándonos", 104, 418, [30.75]), ("una historia.", 138, 556, [31.08, 31.25]), sombra=AULA)],
 esferas=[B('cuelga', 33.50, ("Nos hablan de", 108, 1340, [32.42, 32.58, 32.75]), ("alguien especial,", 112, 1476, [32.92, 33.08]), sombra=NOCHE),
          B('cuelga', 34.80, ("de sus gustos", 134, 1410, [33.76, 33.92, 34.08]), sombra=NOCHE),
          B('cuelga', 36.02, ("y de lo que", 108, 1340, [35.00, 35.10, 35.20, 35.30]), ("le haría ilusión.", 120, 1480, [35.42, 35.58, 35.75]), sombra=NOCHE)],
 flor=[B('florece', 37.22, ("Y a veces,", 158, 330, [36.43, 36.60, 36.76]), sombra=JARDIN),
       B('florece', 38.86, ("después de", 104, 276, [37.44, 37.60]), ("tanto pensar", 122, 402, [37.76, 38.08]), ("en los demás,", 122, 528, [38.30, 38.40, 38.50]), sombra=JARDIN),
       B('florece', 40.14, ("el regalo es", 116, 318, [39.05, 39.12, 39.24]), ("para ustedes.", 142, 468, [39.42, 39.62]), sombra=JARDIN)],
 liston=[B('liston', 42.16, ("Mientras atamos", 102, 330, [40.52, 40.86]), ("el último nudo,", 122, 464, [41.20, 41.43, 41.76]), color=VERDE, sombra=CLARO),
         B('liston', 44.12, ("imaginamos", 122, 292, [42.43]), ("la sonrisa de quien", 102, 410, [42.76, 42.90, 43.05, 43.16]), ("va a abrir el paquete.", 90, 516, [43.33, 43.42, 43.50, 43.60, 43.74]), color=VERDE, sombra=CLARO)],
 cartas=[B('cuelga', 45.92, ("Y cuando nos", 108, 330, [44.45, 44.60, 44.76]), ("escriben", 126, 466, [45.00]), color=VERDE, sombra=ROSITA),
         B('cuelga', 47.88, ("para contarnos", 108, 330, [46.18, 46.30]), ("que le encantó,", 118, 466, [46.43, 46.55, 46.67]), color=VERDE, sombra=ROSITA),
         B('cuelga', 50.32, ("la sonrisa", 152, 330, [48.14, 48.27], ROJO), ("es nuestra.", 162, 498, [48.43, 48.60], ROJO), color=VERDE, sombra=ROSITA)],
 camion=[B('brinca', 54.76, ("A quienes hicieron", 98, 300, [52.45, 52.55, 52.74]), ("su primer pedido,", 106, 428, [52.92, 53.02, 53.12]), color=VERDE, sombra=CLARO),
         B('brinca', 58.24, ("gracias", 180, 290, [55.07], ROJO), ("por darnos", 100, 408, [55.40, 55.50]), ("la oportunidad", 112, 524, [55.73, 55.84]), ("de sorprenderlos.", 106, 638, [56.07, 56.20]), color=VERDE, sombra=CLARO)],
 arbol=[B('crece', 55.10, ("A quienes volvieron", 94, 300, [52.76, 52.88, 53.02]), ("y nos", 104, 420, [53.43, 53.52]), ("recomendaron,", 124, 550, [53.76]), sombra=SALA),
        B('crece', 58.12, ("gracias", 184, 278, [55.43]), ("por hablar tan bonito", 90, 412, [55.76, 55.87, 56.00, 56.10]), ("de nosotros.", 134, 544, [56.43, 56.52]), sombra=SALA),
        B('brilla', 60.16, ("Gracias por", 104, 276, [58.43, 58.58]), ("ser parte de", 104, 390, [58.76, 58.88, 59.0]), ("nuestra historia.", 114, 506, [59.12, 59.35]), sombra=SALA),
        B('brinca', 62.12, ("¡Feliz", 204, 326, [60.42]), ("Navidad!", 198, 508, [60.76]), sombra=SALA),
        B('brilla', 99.0, ("Con cariño,", 116, 286, [62.40, 62.58]), sombra=SALA)],
)
def veces(v): return max(2, min(7, int(math.ceil(v/5))))
def grad(y0, y1, f, col): return (np.float32(col)[None, None, :], (f*(1-np.clip((np.arange(H)-y0)/(y1-y0), 0, 1)**1.0*1))[:, None, None].astype(np.float32))
def oscurece(out, f, y1, col=(8, 20, 16)):
    """Degradado suave arriba para que el texto se lea."""
    m = (f*(1-T.np.clip(np.arange(H)/y1, 0, 1)**2)**1.5)[:, None, None].astype(np.float32); out += (np.float32(col)-out)*m; return out
def pueblo(i):
    k = i-585; t = i/FPS; a = sube(rend('pueblo', max(0, k))); al = np.clip(a[..., 3:], 0, 1); cie = C.cielo(k, t); es = C.estrellas(k, t); lu = C.luna(k)
    fon = cie+np.float32([.95, .93, .84])*np.maximum(es, 0)[..., None]*.95; fon = fon*(1-lu[..., None])+np.float32([.93, .90, .80])*lu[..., None]
    if k > 108: fon = cv2.blur(fon, (int(abs(C.pantalla(C.LUNA, k+.25)[0]-C.pantalla(C.LUNA, k-.25)[0]))|1, 1))       # la cámara gira siguiendo a la carta
    L = np.clip(a[..., :3], 0, None)+(1-al)*fon; L = L+halo(L, 1.0); out = pantalla8(L)
    ap = 1-suave((k-112)/10); vel = math.hypot(*(C.pantalla(C.LUNA, k+.5)[q]-C.pantalla(C.LUNA, k-.5)[q] for q in (0, 1)))*.5 if k > 0 else 4; n = veces(vel); qs = [((q+.5)/n-.5)*.5 for q in range(n)]
    def nie(z0, z1, f=1.0):
        m = 0
        for q in qs: x, y, r, z = C.copos(k+q, t+q/FPS); ok = (z > z0) & (z <= z1); m = m+copia_puntos(x[ok], y[ok], r[ok], np.full(ok.sum(), .78*f*ap))/len(qs)
        return m
    encima(out, nie(4.5, 30))
    if t < 25.2:
        import nevada; m = nevada.resto(t); encima(out, m)
    f = f'{R3D}/carta/{k:04d}.png'; tapa = cv2.resize(cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., 3], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255 if k >= 104 and os.path.exists(f) else None      # la carta pasa por delante del texto
    for b in TXT['pueblo']: b.pon(out, t, tapa)
    return encima(out, nie(.7, 4.5, .62)) if ap > 0 else out
def libro(i):
    """La carta pasa de largo frente al lente (28.0 a 28.8 s) y detrás de ella el pueblo se cambia por la biblioteca."""
    k = i-710; t = i/FPS
    if k < 0: return pueblo(i)
    L = sube(rend('libro', k)[..., :3]); out = pantalla8(L+halo(L, .8))
    if k < 3: out = mezcla(pueblo(i), out, (.15, .50, .85)[k])
    out = oscurece(out, .62*suave((k-8)/8)*(1-suave((k-84)/9)), 760)
    for b in TXT['libro']: b.pon(out, t)
    return out
def base(esc, k, h=.8, nit=.35): L = np.clip(sube(rend(esc, k)[..., :3]), 0, None); return pantalla8(L+halo(L, h) if h else L, nit)
def mezcla(a, b, m):
    """Disolvencia en luz lineal, sin que se apague a la mitad."""
    if m <= 0: return a
    if m >= 1: return b
    return np.sqrt(a*a*(1-m)+b*b*m)
def textos(esc, out, t):
    for b in TXT[esc]: b.pon(out, t)
    return out
def aclara(out, f, y1, col=(250, 238, 238)):
    """Neblina clara arriba, como nube, para textos oscuros."""
    m = (f*(1-np.clip(np.arange(H)/y1, 0, 1)**2.2)**1.4)[:, None, None].astype(np.float32); out += (np.float32(col)-out)*m; return out
def zoom(a, z, cx=540, cy=960): return cv2.warpAffine(a, np.float32([[z, 0, cx*(1-z)], [0, z, cy*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def esferas(i):
    k = i-810; t = i/FPS
    if k < 0: out = base('libro', i-710)
    else:
        out = base('esferas', min(104, k))
        if k < 5 and i-710 <= 104: out = mezcla(base('libro', i-710), out, suave((k+1)/5))     # la luna de papel se vuelve esfera
    m = (.55*suave((k-2)/10)*(1-suave((k-86)/9))*suave((np.arange(H)-1060)/240) if False else .50*suave((k-2)/10)*(1-suave((k-86)/9))); g = np.clip((np.arange(H)-1080)/260, 0, 1); g = (m*g*g*(3-2*g))[:, None, None].astype(np.float32); out += (np.float32([7, 24, 19])-out)*g
    return textos('esferas', out, t)
def alisa(o, cx, cy, rx, ry):
    """Borra una rayita oscura del botón: la rellena con el color que tiene a los lados."""
    y0, y1, x0, x1 = cy-ry-20, cy+ry+20, cx-150, cx+150; z = o[y0:y1, x0:x1].astype(np.float32); c = cv2.GaussianBlur(cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((1, 39), np.uint8)), (0, 0), 2.2)
    Y, X = np.mgrid[y0:y1, x0:x1]; m = np.clip((1.25-np.hypot((X-cx)/rx, (Y-cy)/ry))/.35, 0, 1); f = np.clip((c-z)[..., 0]/max(1e-6, float(z[..., 0].max()))/.030, 0, 1); f = cv2.GaussianBlur(cv2.dilate(f.astype(np.float32), np.ones((5, 5))), (0, 0), 1.6)
    o = o.copy(); o[y0:y1, x0:x1] = z+(c-z)*(m*f)[..., None]; return o
def flor(i):
    k = i-909; t = i/FPS; out = base('flor', max(0, min(101, k)))
    if 9 < k < 31: out = alisa(out, int(np.interp(k, [11, 13, 15, 17, 19], [303, 286, 274, 265, 260])), 1308, 27, 62)
    if k < 2: out = mezcla(base('esferas', min(104, i-810)), out, suave((k+1.5)/3.5))
    return textos('flor', oscurece(out, .66*suave((k-6)/16)*(1-suave((k-90)/8)), 800), t)
def liston_(i):
    k = i-1010; t = i/FPS; out = base('liston', max(0, min(102, k)), .5)
    if k < 1: out = mezcla(base('flor', 101), out, suave((k+1.0)/2.0))
    if k < 6: textos('flor', out, t)                # el texto anterior termina de irse encima del cambio
    return textos('liston', out, t)
def cartas(i):
    k = i-1110; t = i/FPS; out = base('cartas', max(0, min(199, k)), 0)
    if k < 4: out = mezcla(base('liston', min(102, i-1010), .5), out, suave((k+4)/8))
    if k < 6: textos('liston', out, t)
    return textos('cartas', out, t)
def camion(i):
    k = i-1310; t = i/FPS; out = base('camion', max(0, min(199, k)), 0); bl = np.float32([250, 240, 239])
    if k < 0: out = mezcla(base('cartas', min(199, i-1110), 0), np.broadcast_to(bl, (H, W, 3)).astype(np.float32), suave((k+7)/6))
    else: out += (bl-out)*(1-suave((k+.5)/8))
    q = suave((k-14)/26); out = aclara(out, .92*(1-q)+.58*q*(1-suave((k-146)/12)), 900)
    return textos('camion', out, t)
_logo = {}
def logo():
    if not _logo: a = cv2.cvtColor(cv2.imread(f'{AQUI}/../fachada/capa_logo.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32); ys, xs = np.nonzero(a[..., 3] > 0); _logo[0] = a[ys.min()-4:ys.max()+5, xs.min()-4:xs.max()+5]
    return _logo[0]
def arbol(i, texto=True):
    """Aquí i va con el reloj de la canción: el cuadro del guion menos 200."""
    k = i-1310; t = i/FPS; f = k if k < 292 else 292+24*(1-math.exp(-(k-292)/24.)); a = int(f); out = base('arbol', max(0, min(316, a)), .9)
    if f-a > .02 and a < 316: out = mezcla(out, base('arbol', a+1, .9), f-a)
    if k < 4: out = mezcla(cv2.warpAffine(base('camion', 198, 0), np.float32([[1, 0, 0], [0, 1, 42*(k+2)]]), (W, H), borderMode=cv2.BORDER_REFLECT_101), out, suave((k+2)/6))      # el 198 es el último sin el pétalo blanco pegado al lente; sigue cayendo mientras se funde
    if k > 98: z = 1-.042*suave((k-98)/34); out = cv2.warpAffine(out, np.float32([[1, 0, 0], [0, z, H*(1-z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)      # la toma baja un poco (4 % solo a lo alto, no se nota) para que el arco no toque los textos ni el logotipo; arriba se completa con más tapiz
    out = oscurece(out, (.64-.20*suave((k-140)/30))*suave((k-6)/14), 880, (70, 5, 12) if k > 60 else (30, 10, 12))
    if 92 < k < 136: m = (.62*suave((k-94)/9)*(1-suave((k-120)/14))*np.exp(-((np.arange(H)-505)/120.)**2))[:, None, None].astype(np.float32); out += (np.float32([84, 8, 15])-out)*m      # el arco blanco pasa justo detrás del último renglón
    if texto: textos('arbol', out, t); firma(out, t)
    return out
def firma(out, t):
    """El logotipo grande aparece bajo "Con cariño,"."""
    u = t-62.66
    if u <= 0: return
    l = logo(); e = T.res(u, 1.5, .62); an = 470*(1.22-.22*e); z = an/l.shape[1]; op = suave(u/.3); cx, cy = 540, 440
    M = np.float32([[z, 0, cx-an/2], [0, z, cy-l.shape[0]*z/2]]); q = np.clip(cv2.warpAffine(cv2.GaussianBlur(l, (0, 0), max(.01, .32/z)), M, (W, H), flags=cv2.INTER_LINEAR), 0, 255)*op; s = cv2.GaussianBlur(q[..., 3], (0, 0), 14)[..., None]/255*.75; out += (np.float32([64, 4, 10])-out)*np.minimum(s, .6); out *= 1-q[..., 3:]/255; out += q[..., :3]
ESC = dict(pueblo=pueblo, libro=libro, esferas=esferas, flor=flor, liston=liston_, cartas=cartas, camion=camion, arbol=lambda i: arbol(i-200))
def cuadro(i):
    """Cuadros 585 a 1810 del guion."""
    for ini, nom in ((1509, 'arbol'), (1303, 'camion'), (1106, 'cartas'), (1009, 'liston'), (908, 'flor'), (809, 'esferas'), (710, 'libro'), (585, 'pueblo')):
        if i >= ini: return ESC[nom](i)
if __name__ == '__main__':
    import sys, time
    from PIL import Image
    ks = [int(x) for x in sys.argv[1].split(',')]; ims = []; t0 = time.time()
    for i in ks: ims.append(Image.fromarray(np.clip(cuadro(i), 0, 255).astype(np.uint8)))
    print(round((time.time()-t0)/len(ks), 2), 's por cuadro'); sal = sys.argv[3] if len(sys.argv) > 3 else 'ver/m.png'
    if len(ims) == 1: ims[0].save(sal)
    else: s = float(sys.argv[2]) if len(sys.argv) > 2 else .25; w, h = int(W*s), int(H*s); n = min(len(ims), 10); o = Image.new('RGB', (w*n, h*math.ceil(len(ims)/n))); [o.paste(a.resize((w, h), Image.LANCZOS), ((j % n)*w, j//n*h)) for j, a in enumerate(ims)]; o.save(sal)
