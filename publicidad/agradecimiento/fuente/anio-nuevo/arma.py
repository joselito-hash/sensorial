"""Junta los renders de noche.py con las luces chiquitas, la estrella, los fuegos artificiales, las letras y la firma, y saca el video.
   python arma.py "r/%04d.exr" --mp4 mudo.mp4 --proc 12            todo el video (sin sonido)
   python arma.py "r/%04d.exr" --png vistas/%04d.png --k 0,300     cuadros sueltos"""
import os, sys, json, argparse, subprocess; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')
import numpy as np, cv2, OpenEXR
from functools import lru_cache
import guion as G
from guion import color, suave, suave5, TAU, W, H
cv2.setNumThreads(1)
f32 = np.float32; ORO, ORO2, MARFIL, CALIDA = color('#ffe2a4'), color('#e0a040'), color('#fbf2e2'), color('#ffd48a')
def pulso(x, a, b, c, d): return suave((x-a)/(b-a))*(1-suave((x-c)/(d-c)))

# ---------- puntos de luz ----------
def salpica(A, x, y, C):
    """Suma puntos de luz con posición exacta (repartidos entre los cuatro pixeles vecinos)."""
    x, y = np.asarray(x, float).ravel(), np.asarray(y, float).ravel(); C = np.broadcast_to(C, (len(x), 3)); ok = (x > 1) & (x < W-2) & (y > 1) & (y < H-2) & (C.max(1) > 1e-5)
    if not ok.any(): return
    x, y, C = x[ok], y[ok], C[ok]; xi, yi = x.astype(np.int64), y.astype(np.int64); fx, fy = x-xi, y-yi; y0, y1 = yi.min(), yi.max()+2; n = (y1-y0)*W; I = [(yi-y0+dy)*W+xi+dx for dy in (0, 1) for dx in (0, 1)]; P = [(1-fx)*(1-fy), fx*(1-fy), (1-fx)*fy, fx*fy]; I, P = np.concatenate(I), np.concatenate(P)
    for c in range(3): A[y0:y1, :, c] += np.bincount(I, P*np.tile(C[:, c], 4), n).reshape(-1, W).astype(f32)
@lru_cache(256)
def disco(q):
    """El círculo de una luz desenfocada, con la orilla un poco más clara, como en un lente de verdad. q: radio en octavos de pixel."""
    r = max(.55, q/8); n = int(np.ceil(r))+3; y, x = np.mgrid[-n:n+1, -n:n+1]; d = np.hypot(x, y); k = np.clip(r+.5-d, 0, 1)*(1+.5*np.clip((d-r+2)/2, 0, 1)*min(1, r/5)); k = cv2.GaussianBlur(k, (0, 0), .60); return (k/k.sum()).astype(f32)
def desenfoca(A, r): return cv2.filter2D(A, -1, disco(int(round(r*8))), borderType=cv2.BORDER_CONSTANT)
def linea(A, x, y, C, b=1.0):
    """Hilo de luz que pasa por los puntos (x, y) con color C por punto; b es el brillo del trazo."""
    d = np.hypot(np.diff(x), np.diff(y)); m = int(min(40, max(1, np.ceil(d.max()/1.1)))) if len(d) else 1; t = (np.arange(m)+.5)/m; X = (x[:-1, None]*(1-t)+x[1:, None]*t).ravel(); Y = (y[:-1, None]*(1-t)+y[1:, None]*t).ravel(); Q = (C[:-1, None]*(1-t)[None, :, None]+C[1:, None]*t[None, :, None]).reshape(-1, 3); salpica(A, X, Y, Q*np.repeat(np.maximum(d, .3)/m, m)[:, None]*b)
def estrella4(L, x, y, r, b, largo=1.0):
    """La estrella de cuatro picos del logo, con sus rayos finos."""
    R = int(r*5*largo)+8; x0, x1, y0, y1 = max(0, int(x)-R), min(W, int(x)+R+1), max(0, int(y)-R), min(H, int(y)+R+1)
    if x0 >= x1 or y0 >= y1: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(f32); X, Y = np.abs(X-x), np.abs(Y-y); s = (np.sqrt(X/r)+np.sqrt(Y/r))**2; cuerpo = np.clip((1-s)*r*.55+.5, 0, 1); rayo = np.exp(-(X/.9)**2)*np.exp(-Y/(r*1.15*largo))+np.exp(-(Y/.9)**2)*np.exp(-X/(r*.80*largo)); halo = np.exp(-(X*X+Y*Y)/(2*(r*.34)**2))
    L[y0:y1, x0:x1] += (b*(cuerpo[..., None]*color('#fff3d6')*4.5+rayo[..., None]*CALIDA*1.1+halo[..., None]*color('#fff6e2')*4)).astype(f32)

# ---------- cosas que no cambian ----------
CIUDAD, ESTRELLAS = G.ciudad(), G.estrellas()
_r = np.random.default_rng(3); HILO = [dict(y=(258, 276, 291)[i], a=(26, 31, 24)[i], f=(.62, .58, .66)[i], v=(.085, .070, .100)[i], p=(.4, .9, 1.9)[i], w=(1.0, .55, .38)[i]) for i in range(3)]; POLVO = _r.uniform(0, 1, (150, 5)); LENTO = _r.uniform(0, 1, (46, 6)); SUBE = _r.uniform(0, 1, (760, 6)); CHISPA = _r.uniform(0, 1, (520, 5))
LETRAS = json.load(open(os.path.join(AQUI, 'letras', 'letras.json'), encoding='utf-8'))
def capa(o):
    a = cv2.imread(os.path.join(AQUI, 'letras', o['archivo']), -1)[..., 3].astype(f32)/255; A = np.zeros((H*2, W*2), f32); y0 = int(round((o['y']-130-o['tam']/2)*2)); A[y0:y0+a.shape[0]] = a[:H*2-y0]; A = cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA); f = np.where(A.max(1) > 0)[0]; c = np.where(A.max(0) > 0)[0]
    y0, y1, x0, x1 = f[0]-3, f[-1]+4, max(0, c[0]-3), min(W, c[-1]+4); A = A[y0:y1, x0:x1]; r = np.random.default_rng(len(o['texto'])*7+int(o['entra']*3)); h, w = A.shape; ru = sum(cv2.resize(r.uniform(0, 1, (max(2, h//q), max(2, w//q))).astype(f32), (w, h), interpolation=cv2.INTER_CUBIC)*p for q, p in ((26, .55), (9, .3), (3, .15)))
    n = min(1500, int(A.sum()/11)); i = r.choice(h*w, n, p=(A.ravel()/A.sum()).astype(float)/(A.ravel()/A.sum()).astype(float).sum()); g = np.linspace(0, 1, h)[:, None, None]; oro = o['estilo'] == 'oro'; C = (ORO*(1-g)+ORO2*g) if oro else np.broadcast_to(MARFIL, (h, 1, 3))
    return dict(o, A=A, y0=y0, x0=x0, w=w, h=h, ruido=np.clip((ru-.28)/.44, 0, 1), C=C.astype(f32), oro=oro, px=x0+i % w, py=y0+i//w, pr=np.clip((ru.ravel()[i]-.28)/.44, 0, 1), pa=r.uniform(0, 1, (n, 4)))
LETRAS = [capa(o) for o in LETRAS]; LOGO = cv2.imread(os.path.join(AQUI, 'letras', 'logo.png'), -1)[..., 3].astype(f32)/255

# ---------- lo que se dibuja en cada cuadro ----------
def cielo(L, M, k):
    """Estrellas y luces de la bahía, con el mismo desenfoque que la cámara."""
    b = G.B(k); A = np.zeros((H, W, 3), f32); P, I, C, a = ESTRELLAS; B_ = np.zeros((H, W, 3), f32); x, y, z = G.proyecta(P, k); r = G.desenfoque(4000, k)*.36; q = (I*(.66+.34*np.sin(TAU*(b*(.25+.5*a)+a*9))))**1.1; salpica(B_, x, y, C*(q*1.7*(1+np.pi*r*r)**.22)[:, None]); L += desenfoca(B_, r)*(1-M[..., None])
    P, I, C, a = CIUDAD; x, y, z = G.proyecta(P, k); r = G.desenfoque(560, k); g = (1+np.pi*r*r)**.31; t = np.where(a < .16, .70+.30*np.sin(TAU*(b*(.5+3*a)+a*40)), 1); salpica(A, x, y, C*(I**1.12*2.7*g*t)[:, None]); L += desenfoca(A, r)*(1-M[..., None])
def hilos(L, k):
    """Los hilos dorados que ondean arriba, como en el storyboard, con polvo que corre por ellos."""
    b = G.B(k); f = suave((b+1.2)/1.6)*(1-suave((b-31.1)/1.1))*(.55+.45*pulso(b, -2, -1, 5, 9)+.55*pulso(b, 25, 30, 31, 33))
    if f < .01: return
    x = np.linspace(-20, W+20, 700); u = (x+20)/(W+40); orilla = np.sin(np.pi*np.clip(u, 0, 1))**.75
    for h in HILO:
        y = h['y']+h['a']*np.sin(TAU*(h['f']*u-h['v']*b*.5)+h['p'])+38*(2*u-1)**2-14*np.sin(TAU*(1.7*u+h['v']*b*.35)+2*h['p']); onda = .45+.55*(.5+.5*np.sin(TAU*(u*1.3-b*.17)+h['p']*3))**2+2.0*np.exp(-((u-((b*.25+.62-.05*h['p']) % 1.5-.2))/.085)**2); linea(L, x, y, CALIDA*(orilla*onda)[:, None], .55*h['w']*f)
    for a in POLVO:
        h = HILO[int(a[0]*3)]; u = (a[1]+b*(.018+.03*a[2])) % 1; y = h['y']+h['a']*np.sin(TAU*(h['f']*u-h['v']*b*.5)+h['p'])+38*(2*u-1)**2-14*np.sin(TAU*(1.7*u+h['v']*b*.35)+2*h['p'])+(a[3]-.5)*46*(.3+a[4]); q = np.sin(np.pi*u)*(.5+.5*np.sin(TAU*(b*(.3+a[2])+a[4]*7)))**2; salpica(L, [u*(W+40)-20], [y], CALIDA*q*f*2.2)
def lento(L, k):
    """Polvo dorado que flota cerca de la cámara, fuera de foco."""
    b = G.B(k); c, r, u, f, s = G.camara(k)
    for a in LENTO:
        p = np.array([(a[0]-.5)*7, 1.2+a[1]*7, .5+a[2]*3.4])+np.array([.25*np.sin(TAU*(b*.03+a[3])), .2*np.sin(TAU*(b*.021+a[4])), .16*((b*.09+a[5]*4) % 4)-.32]); x, y, z = G.proyecta(p[None], k)
        if not (.6 < z[0] < 30 and -30 < x[0] < W+30 and 0 < y[0] < H): continue
        R = min(17, G.desenfoque(z[0], k)*.8); q = np.sin(np.pi*((b*.09+a[5]*4) % 4)/4)*(.4+.6*a[3])*(.5+.5*np.sin(TAU*(b*.11+a[4]))); D = disco(int(R*8)); n = D.shape[0]//2; xi, yi = int(x[0]), int(y[0]); x0, x1, y0, y1 = max(0, xi-n), min(W, xi+n+1), max(0, yi-n), min(H, yi+n+1)
        if x1 > x0 and y1 > y0: L[y0:y1, x0:x1] += (D[y0-yi+n:y1-yi+n, x0-xi+n:x1-xi+n, None]*CALIDA*q*3.2*(1+np.pi*R*R)**.55).astype(f32)
def la_estrella(L, k):
    b = G.B(k)
    if b < 6.02:
        t = np.linspace(max(-.9, b-2.3), b, 90); P = np.stack([G.estrella(max(0, v))+(np.array([min(0, v)*7., 0, min(0, v)*-.9]) if v < 0 else 0) for v in t]); x, y, z = G.proyecta(P, k); e = np.linspace(0, 1, 90)
        for j in range(3): d = (1-e)*(5+5*j); fa = TAU*(e*2.2+j/3-b*.5); linea(L, x+d*np.sin(fa), y+d*np.cos(fa), CALIDA*(e**2.6)[:, None], (1.9, .8, .6)[j])
        for a in CHISPA[:210]:                                                                  # el polvo que va soltando
            n = a[0]*6.6-.6; s = (b-n)*G.NEGRA
            if not 0 < s < 2.2: continue
            X, Y, _ = G.proyecta(G.estrella(max(0, n))[None], k); q = (1-s/2.2)**1.6*(.6+.4*np.sin(TAU*(s*3+a[4]))); salpica(L, X+(a[1]-.5)*70*(1-np.exp(-1.6*s))+(min(0, n)*230), Y+(a[2]-.5)*46*(1-np.exp(-1.6*s))+24*s*s, CALIDA*q*3.0)
        r = np.interp(b, [0, 3.8, 5.2, 6], [30, 27, 20, G.F*.075/6.4]); estrella4(L, x[-1], y[-1], r*(1+.05*np.sin(TAU*b/1.0)), (1+.18*np.sin(TAU*b/2))*(1-suave((b-5.9)/.12)), np.interp(b, [0, 4, 6], [1.5, 1.2, .8]))
    s = (b-6)*G.NEGRA
    if 0 <= s < 1.9:                                                                            # al entrar al frasco, un respiro de chispas
        P0 = G.interior(0, G.K(6))
        for a in CHISPA[210:290]: v = np.array([np.cos(TAU*a[0])*(.25+.75*a[1]), -.35, np.sin(TAU*a[0])*(.25+.75*a[1])+.35]); e = (1-np.exp(-2.6*s))/2.6; x, y, z = G.proyecta((P0+v*2.1*e-np.array([0, 0, .55])*s*s*.5)[None], k); salpica(L, x, y, CALIDA*3.4*(1-s/1.9)**2*(.5+.5*a[3]))
def brincos(L, M, k):
    """La luz que pasa de un frasco a otro."""
    b = G.B(k); A = None
    for j, f in enumerate(G.FRASCOS):
        if f['de'] < 0: continue
        d = 1.05; u = (b-f['enciende']+d)/d
        if not 0 < u < 1.25: continue
        t = np.linspace(max(0, u-.42), min(1, u), 40); e = suave(t)*.6+t*.4; P = G.salto(j, e, k); x, y, z = G.proyecta(P, k); c = np.linspace(0, 1, 40)**2*(1-suave((u-1)/.25)); q = np.clip(8/z, .35, 1.2); A = np.zeros((H, W, 3), f32) if A is None else A; linea(A, x, y, CALIDA*(c*q)[:, None], 6.5)
        if u < 1: estrella4(L, x[-1], y[-1], 5+9*q[-1], .9, .7); [salpica(L, x[-1:]+(a[1]-.5)*26*q[-1], y[-1:]+(a[2]-.5)*26*q[-1]+8*a[3], CALIDA*2.5*a[4]) for a in CHISPA[(j*7) % 400:(j*7) % 400+7]]
    if A is not None: L += cv2.GaussianBlur(A, (0, 0), 1.05)
def sube(L, k):
    """En "¿a qué va a oler tu 2027?" la luz de los frascos sube como polvo hasta los hilos de arriba."""
    b = G.B(k)
    if not 23.6 < b < 33: return
    O = {j: [float(v[0]) for v in G.proyecta(G.interior(j, k)[None], k)[:2]] for j in range(13)}
    XX, YY, QQ = [], [], []
    for a in SUBE:
        n = 23.8+5.6*a[0]; d = 3.0+1.6*a[1]; u = (b-n)/d
        if not 0 < u < 1: continue
        x0, y0 = O[int(a[2]*13)]; x1, y1 = 40+1000*a[3], 230+110*a[4]; e = u**1.25; m = np.sin(np.pi*u); w = 46*(.4+a[5]); X = x0+(x1-x0)*suave(e)+w*m*np.sin(TAU*(u*1.6+a[5])); Y = y0+(y1-y0)*e+.35*w*m*np.cos(TAU*(u*1.6+a[5])); q = m**.6*(.55+.45*np.sin(TAU*(b*1.4+a[4]*5))); XX.append(X); YY.append(Y); QQ.append(q*9.5*(.35+a[1]**2*1.6)); XX.append(X); YY.append(Y+3.2); QQ.append(q*4.0*(.35+a[1]**2*1.6))
    if XX: A = np.zeros((H, W, 3), f32); salpica(A, XX, YY, CALIDA*np.array(QQ)[:, None]); L += cv2.GaussianBlur(A, (0, 0), .85)
def fuegos(L, M, V, k):
    """Los fuegos artificiales, con su estela y el resplandor que dejan en el cielo. V baja su brillo detrás de las letras."""
    b = G.B(k); A = np.zeros((H, W, 3), f32); hay = False
    for P, C in G.fuego(k, 26, .021):
        hay = True; n, m, _ = P.shape; x, y, z = G.proyecta(P.reshape(-1, 3), k); x, y = x.reshape(n, m), y.reshape(n, m); d = np.hypot(np.diff(x), np.diff(y)); s = int(min(24, max(1, np.ceil(np.percentile(d, 98)/1.2)))); t = (np.arange(s)+.5)/s
        X = x[:, :-1, None]*(1-t)+x[:, 1:, None]*t; Y = y[:, :-1, None]*(1-t)+y[:, 1:, None]*t; Q = C[:, :-1, None]*(1-t)[None, None, :, None]+C[:, 1:, None]*t[None, None, :, None]; salpica(A, X, Y, (Q*(np.maximum(d, .10)/s)[:, :, None, None]*3.3).reshape(-1, 3)); salpica(A, x[:, 0], y[:, 0], C[:, 0]*15)
    for P, q in G.cohete(k): hay = True; x, y, z = G.proyecta(P, k); linea(A, x, y, CALIDA*q[:, None], 1.9); salpica(A, x[-1:], y[-1:], color('#fff0cf')*14*q[-1])
    if hay: A = desenfoca(A, max(.6, .35*G.desenfoque(126, k))); L += A*(1-M[..., None])*V[..., None]
    for c in G.COHETES:
        s = (b-c['b'])*G.NEGRA
        if 0 <= s < 2.6: x, y, _ = G.proyecta(c['p'][None], k); Y, X = np.mgrid[4:H:8, 4:W:8].astype(f32); g = np.exp(-((X-x[0])**2+(Y-y[0])**2)/(2*(c['R']*16)**2))*(np.exp(-3.4*s)*.030+np.exp(-1.1*s)*.006)*c['R']/17+np.exp(-((X-x[0])**2+(Y-y[0])**2)/(2*36**2))*np.exp(-13*s)*.9; L += cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]*color('#ffb055').astype(f32)*(1-.7*M[..., None])
def camino(p, c, e, a, giro):
    """Curva de p a c con un poco de remolino; e de 0 a 1."""
    d = c-p; m = (p+c)/2+np.stack([-d[:, 1], d[:, 0]], 1)*((a-.5)*giro)[:, None]; e = e[:, None]; return p*(1-e)**2+2*m*e*(1-e)+c*e**2
def renglon(o, b):
    """Cuánto se ve de cada letra: se escribe de izquierda a derecha y se deshace en polvo."""
    dura = .80+.30*o['w']/W; u = (b-o['entra'])/dura; s = (b-(o['sale']-.62))/.62
    if u <= 0 or s >= 1.9: return None
    x = np.linspace(0, 1, o['w'], dtype=f32)[None]; fr = suave(min(1, max(0, u)))*1.0*.35+min(1, max(0, u))*.65; fil = np.clip((fr*1.16-x)/.16, 0, 1); fil = fil*fil*(3-2*fil); luz = np.exp(-((fr*1.16-.05-x)/.055)**2)*(1-suave((u-.9)/.25)); A = o['A']*fil
    if s > 0: t = s*1.45-.45*x; A = A*np.clip((o['ruido']-t*1.2+.2)/.2, 0, 1)
    return A, o['A']*fil*luz, u, s, fr
def letras(k):
    """Devuelve la capa de letras (alfa y color), y suma el polvo que sueltan."""
    b = G.B(k); A = np.zeros((H, W), f32); C = np.zeros((H, W, 3), f32); P = []; E = np.zeros((H, W), f32)
    for o in LETRAS:
        r = renglon(o, b)
        if r is None: continue
        a, l, u, s, fr = r; Y, X = slice(o['y0'], o['y0']+o['h']), slice(o['x0'], o['x0']+o['w']); sub = o['C']+0
        if o['oro']: xx = np.linspace(0, 1, o['w'], dtype=f32)[None, :, None]; br = np.exp(-(((b*.21+o['frase']*.37) % 1.9-.45-xx)/.10)**2); sub = sub+br*.42*(color('#fff6e0')-sub)
        sub = np.broadcast_to(sub, a.shape+(3,)); A[Y, X] = np.maximum(A[Y, X], a); C[Y, X] = np.where(a[..., None] > 0, sub, C[Y, X]); E[Y, X] += l
        if 0 < u < 1.7: q = o['pa']; xr = (o['px']-o['x0'])/o['w']; n = xr/1.0; v = (u-n)*(.80+.30*o['w']/W)*G.NEGRA; j = (v > 0) & (v < .9) & (q[:, 0] < .16); P.append((o['px'][j]+(q[j, 1]-.35)*46*v[j], o['py'][j]+(q[j, 2]-.6)*26*v[j]+60*v[j]**2, CALIDA*((1-v[j]/.9)**1.5*2.6)[:, None]))
        F = np.array([v[0] for v in G.proyecta(G.interior(0, k)[None], k)[:2]]); p0 = np.stack([o['px'], o['py']], 1).astype(float); q = o['pa']; xr = (o['px']-o['x0'])/o['w']
        if o['frase'] == 0 and s > 0:                                                           # "Si 2026 cupiera en un frasco": las letras se meten al frasco con la estrella
            v = (b-(o['sale']-.62+.62*(o['pr']/1.2+.45*xr)/1.45))/(.62+.42*q[:, 1]); j = (v > 0) & (v < 1)
            for h in (0, .035, .07, .105): w_ = np.clip(v[j]-h, 0, 1); z = camino(p0[j], F, w_**2.1, q[j, 2], .62); P.append((z[:, 0], z[:, 1], CALIDA*((.55+.9*w_)*suave(v[j]/.06)*(1-h*6.5)*1.5)[:, None]))
            continue
        if o['frase'] == 1 and b < o['entra']+2.4:                                              # "olería a ti": el aroma sube del frasco y escribe
            U = np.linspace(0, 1, 160); llega = o['entra']+(.80+.30*o['w']/W)*np.interp(xr+.05, (suave(U)*.35+U*.65)*1.16, U); sale = np.maximum(6.02+.25*q[:, 3], llega-.75-.5*q[:, 1]); v = (b-sale)/(llega-sale); j = (v > 0) & (v < 1.45)
            for h in (0, .035, .07): w_ = np.clip(v[j]-h, 0, 1); z = camino(p0[j], F, (1-w_)**1.9, q[j, 2], .72); P.append((z[:, 0], z[:, 1], CALIDA*((1-suave((v[j]-1)/.45))*suave(v[j]/.10)*(1-h*8)*1.25)[:, None]))
        if s > 0: q = o['pa']; xr = (o['px']-o['x0'])/o['w']; t0 = (o['pr']/1.2+.45*xr)/1.45; v = (s-t0)*.62*G.NEGRA; j = (v > 0) & (v < 1.15); w_ = v[j]; P.append((o['px'][j]+(30+70*q[j, 1])*w_+16*np.sin(TAU*(w_*.9+q[j, 3])), o['py'][j]-(34+110*q[j, 2])*w_**1.25+10*np.cos(TAU*(w_*.8+q[j, 3])), CALIDA*((1-w_/1.15)**1.4*suave(w_/.08)*1.9)[:, None]))
    return A, C, E, P
def firma(k):
    """El logo: chico bajo las frases y grande al final."""
    b = G.B(k); O = []
    a = suave((b+.9)/1.0)*(1-suave((b-31.0)/.7))
    if a > 0: O.append((256, 978, a*.94, None))
    if b > 35.55: O.append((590+10*suave((b-36)/8), 1128, 1.0, (b-35.6)/1.9))
    A = np.zeros((H, W), f32); E = np.zeros((H, W), f32)
    for w, y, a, u in O:
        h = w*439/827; x0, y0 = W/2-w/2*1.0-0, y-h/2; s = w/LOGO.shape[1]; q = cv2.warpAffine(cv2.GaussianBlur(LOGO, (0, 0), .36/s), np.array([[s, 0, x0+(413.5-401)*w/827], [0, s, y0]], f32), (W, H), flags=cv2.INTER_LINEAR)
        if u is not None: xx = (np.arange(W, dtype=f32)-x0)/w; yy = (np.arange(H, dtype=f32)-y0)/h; d = np.clip(np.abs(xx-.485)*1.0, 0, 1)[None]*.9+.35*yy[:, None]; fr = min(1.6, max(0, u)*1.35); fil = suave((fr-d)/.20).astype(f32); E += q*np.exp(-((fr-.07-d)/.07)**2)*(1-suave((u-1)/.3)); q = q*fil
        A = np.maximum(A, q*a)
    return A, E
def tono(L): L = np.maximum(L, 0); return np.clip(L*(1+L/36)/(1+L*.72), 0, 1)
def srgb(a): return np.where(a <= .0031308, a*12.92, 1.055*np.maximum(a, 1e-9)**(1/2.4)-.055)
def brillo(L):
    """El resplandor suave que deja la luz en el lente."""
    m = np.minimum(L, 14); c = cv2.resize(m, (W//4, H//4), interpolation=cv2.INTER_AREA); d = cv2.resize(c, (W//16, H//16), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(c, (0, 0), 1.6)*.055+cv2.GaussianBlur(c, (0, 0), 5.5)*.032; g = g+cv2.resize(cv2.GaussianBlur(d, (0, 0), 5.0), (W//4, H//4), interpolation=cv2.INTER_CUBIC)*.022; return L+cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
def guiado(g, m, r=4, e=6e-5):
    """Limpia el grano de la máscara siguiendo los bordes de la imagen (filtro guiado)."""
    q = lambda a: cv2.blur(a, (2*r+1, 2*r+1)); mg, mm = q(g), q(m); a = (q(g*m)-mg*mm)/(q(g*g)-mg*mg+e); return np.clip(q(a)*g+q(mm-a*mg), 0, 1)
VI = None
def cuadro(k, ruta):
    global VI
    with OpenEXR.File(ruta % k) as f: o = {n: np.asarray(c.pixels) for p in f.parts for n, c in p.channels.items()}
    L = next(v for n, v in o.items() if n.endswith('Combined'))[..., :3].astype(f32); M = next(v for n, v in o.items() if 'mascara' in n).astype(f32)
    if L.shape[:2] != (H, W): L, M = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC), cv2.resize(M, (W, H), interpolation=cv2.INTER_CUBIC)
    L = np.maximum(L, 0).copy(); g = tono(L).mean(-1); M = guiado(g, np.clip(M, 0, 1)); A, C, E, P = letras(k); F, EF = firma(k); T = np.maximum(A, F); velo = cv2.resize(cv2.GaussianBlur(cv2.resize(T, (W//4, H//4), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR); velo = np.clip(velo*1.9, 0, 1)
    cielo(L, M, k); hilos(L, k); lento(L, k); sube(L, k); brincos(L, M, k); fuegos(L, M, 1-.72*velo, k); L *= (1-.34*velo)[..., None]; la_estrella(L, k); X = np.zeros((H, W, 3), f32)
    for x, y, c in P: salpica(X, x, y, c)
    L += cv2.GaussianBlur(X, (0, 0), .7)*1.5; L += (E+EF)[..., None]*color('#ffdf9c').astype(f32)*3.4; D = tono(brillo(L))
    if VI is None: y, x = np.mgrid[0:H, 0:W].astype(f32); VI = (1-.26*np.clip(np.hypot((x-W/2)/(W*.80), (y-H*.52)/(H*.66))-.55, 0, 1)**1.6)[..., None].astype(f32)
    D = D*VI; D = D*(1-A[..., None])+C*A[..., None]; D = D*(1-F[..., None])+(MARFIL*.97).astype(f32)*F[..., None]; D = np.clip(D+(E+EF)[..., None]*color('#fff1cf').astype(f32)*.5, 0, 1); S = srgb(D); r = np.random.default_rng(k); S = S+r.normal(0, .0062, (H, W, 1)).astype(f32)+r.uniform(-.5, .5, (H, W, 3)).astype(f32)/255
    return np.clip(S*255+.5, 0, 255).astype(np.uint8)[..., ::-1]
def _uno(a): return cuadro(*a).tobytes()
if __name__ == '__main__':
    if sys.platform == 'win32': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # mientras calcula, le pide a Windows que no se duerma
    p = argparse.ArgumentParser(); p.add_argument('ruta'); p.add_argument('--mp4'); p.add_argument('--png'); p.add_argument('--k', default=f'0-{G.N-1}'); p.add_argument('--proc', type=int, default=4); p.add_argument('--crf', default='15'); p.add_argument('--fps', default=str(G.FPS)); a = p.parse_args(); ks = []
    for t in a.k.split(','): v, s = (t.split(':')+['1'])[:2]; ks += list(range(int(v.split('-')[0]), int(v.split('-')[1])+1, int(s))) if '-' in v else [int(v)]
    if a.png: [cv2.imwrite(a.png % k, cuadro(k, a.ruta)) for k in ks]; sys.exit()
    import multiprocessing as mp; ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', a.fps, '-i', '-', '-an', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-x264-params', 'aq-mode=3:aq-strength=0.9', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', a.mp4], stdin=subprocess.PIPE)
    with mp.get_context('spawn').Pool(a.proc) as q:
        for i, d in enumerate(q.imap(_uno, [(k, a.ruta) for k in ks], 2)):
            ff.stdin.write(d)
            if i % 100 == 99: print('cuadros', i+1, flush=True)
    ff.stdin.close(); sys.exit(ff.wait())
