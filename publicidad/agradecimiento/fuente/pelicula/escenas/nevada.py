# "Gracias" y sus renglones se vuelven nieve mientras anochece: el rojo se apaga poco a poco hasta la noche verde, la cámara baja despacio y los copos se quedan como estrellas.
import sys, math, os, numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{AQUI}/../fachada')
import armar as A, bruma as B, cielo as C
from lona import *
T0, T1 = 21.98, 24.42; I0, I1 = 550, 622                                                       # empieza a deshacerse, llega al pueblo (golpe fuerte de 24.43); primer y último cuadro
CP, D0 = 1750.0, 1150.0                                                                        # cuánto sube el cartel y cuánto falta para ver el pueblo (px)
def sv(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def s5(x): x = np.clip(x, 0, 1); return x*x*x*(x*(6*x-15)+10)
def curva(t):
    """Avance de la cámara de 0 a 1: arranca y llega muy despacio."""
    u = np.clip((t-T0-.10)/(T1-T0-.10), 0, 1); return .45*sv(u)+.55*s5(u)
def sube_cartel(t): return CP*curva(t)
def falta(t): k = t*FPS-585; return D0*(1-curva(t))+9.0*np.maximum(0, -k)*sv((t-T0)/.6)       # lo que todavía le falta bajar al cielo; antes del cuadro 585 sigue la velocidad que ya trae esa cámara
r = np.random.default_rng(31)
RU = C.ruido(H, W, 9, ((150, 1), (60, .8), (22, .6), (7, .45), (2.5, .35)), 1.0); RU = (RU-RU.mean())/RU.std()
NU = C.ruido(H*2, W, 14, ((420, 1), (190, .55), (90, .30)), 1.6); NU = ((NU-NU.mean())/NU.std()).astype(np.float32)
def cuando(x, y):
    """En qué instante se suelta cada punto: de izquierda a derecha, con orilla quebrada; primero la palabra y luego los renglones."""
    n = RU[np.clip(y.astype(int), 0, H-1), np.clip(x.astype(int), 0, W-1)]; g = y < 640
    return np.where(g, T0+.03+.62*np.clip(.16+.62*x/W+.13*n, 0, 1), T0+.20+.58*np.clip(.16+.50*x/W+.16*(y-1180)/600+.13*n, 0, 1))
CAP = [A.capa(f'{A.AQUI}/capa_{n}.png') for n in ('r1', 'r2', 'r3', 'logo')]; REN = np.zeros((H, W, 4), np.float32)
for c in CAP: c2 = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA); REN = REN*(1-c2[..., 3:]/255)+c2
MR = np.maximum.reduce([c[..., 3] for c in CAP])/255; ys, xs = np.nonzero(MR > .5); q = r.choice(len(xs), 46000, replace=False)
a_ = r.random(700)*6.283; rr = B.R_PUNTO*np.sqrt(r.random(700)); PG = np.r_[B.TG, B.PUNTO+np.c_[np.cos(a_), np.sin(a_)]*rr[:, None], np.c_[xs[q]/2, ys[q]/2]]; RG = np.r_[B.r, np.full(700, 1.1), np.clip(r.lognormal(-.08, .28, 46000), .5, 1.7)]
NP = len(PG); TA = cuando(PG[:, 0], PG[:, 1])+r.uniform(-.03, .03, NP); TPIX = cuando(*np.meshgrid(np.arange(W), np.arange(H)))
PP = np.clip(r.normal(.10, .24, NP), -.45, .70); VI = r.uniform(70, 250, NP); AX = r.normal(18, 215, NP); JI = r.normal(0, 1, (NP, 2)); CRE = .85+2.6*r.random(NP)**7; FIN = 22.50+1.95*r.random(NP)**1.35; SW = r.uniform(.6, 1.5, NP)*6.283; SF = r.random(NP)*6.283
CB = np.linspace(21.5, 25.5, 4001); SC = sube_cartel(CB); bj = lambda x: np.interp(x, CB, SC)
def cam_k(t): return max(0.0, t*FPS-585)
def libre(ix, t):
    """Posición en pantalla de los copos sueltos."""
    a = np.maximum(t-TA[ix], 0); p = PG[ix]; e = 1-np.exp(-a/.62); f = VI[ix]*(a-.30*(1-np.exp(-a/.30))); s0 = bj(TA[ix])
    y = p[:, 1]-s0+f-PP[ix]*(sube_cartel(t)-s0); x = p[:, 0]+AX[ix]*e+22*np.sin(SW[ix]*a+SF[ix])*np.minimum(1, a/.6)
    q = (1-np.exp(-a/.42))[:, None]; d = B.remolino(p*.8, t, B.F1)*92+B.remolino(p*.8, t, B.F2)*34; return x+d[:, 0]*q[:, 0]+JI[ix, 0]*16*q[:, 0], y+d[:, 1]*q[:, 0]+JI[ix, 1]*16*q[:, 0]
# los que terminan como estrellas: cada estrella visible al llegar recibe un copo que ya viene cerca
def _dentro(k): x, y, z = C.pantalla(C.SD, k); return (z > 0) & (x > -4) & (x < W+4) & (y > -4) & (y < H+4)
VE = np.nonzero(_dentro(8) | _dentro(18) | _dentro(26))[0]; NE = len(VE); LLEGA = 23.42+.95*r.random(NE)**.9
def _estrella(t): x, y, z = C.pantalla(C.SD, cam_k(t)); return x[VE], y[VE]+falta(t)
def _reparte():
    base = np.nonzero(np.arange(NP) % 9 == 0)[0]; X, Y = libre(base, 23.7); sx, sy = _estrella(23.7); usa = np.zeros(len(base)); out = np.zeros(NE, int)
    for e in range(NE): d = (X-sx[e])**2+.5*(Y-sy[e])**2+1e9*usa; j = int(d.argmin()); usa[j] = 1; out[e] = base[j]
    return out
IE = _reparte(); LIB = np.ones(NP, bool); LIB[IE] = False
def vis_estrellas(t): v = np.ones(C.NE, np.float32); v[VE] = (t >= LLEGA); return v
def polvo(t):
    """Cobertura de los copos sueltos en el instante t."""
    ix = np.nonzero(LIB & (TA < t) & (t < FIN+.55))[0]; m = np.zeros((H, W), np.float32)
    if len(ix): x, y = libre(ix, t); a = t-TA[ix]; rad = RG[ix]*(1+(CRE[ix]-1)*np.minimum(1, a/.6))*(1-sv((t-FIN[ix])/.55)); m = 1-np.exp(-1.2*B.pinta(np.c_[x, y], rad))
    return m
def semillas(t):
    """Los copos elegidos viajan a su lugar en el cielo y se vuelven estrellas."""
    ok = (t > TA[IE]) & (t < LLEGA)
    if not ok.any(): return np.zeros((H, W), np.float32)
    x, y = libre(IE, t); sx, sy = _estrella(t); e = s5((t-TA[IE]-.15)/(LLEGA-TA[IE]-.15)); X = x*(1-e)+sx*e; Y = y*(1-e)+sy*e; tw = .66+.34*np.sin(6.283*C.SW[VE]*t+C.SF[VE])
    return copia_puntos(X[ok], Y[ok], (RG[IE]*1.5*(1-e)+C.SR[VE]*e)[ok], (1-e+C.SB[VE]*tw*e)[ok])
NB = 26; BP = np.c_[r.uniform(-40, W+40, NB), r.uniform(500, 3700, NB)]; BR = r.uniform(7, 22, NB); BK = r.uniform(.8, 1.45, NB)
def cercanos(t):
    """Copos muy cerca del lente, desenfocados."""
    f = .30*float(sv((t-22.3)/.5)*(1-sv((t-24.5)/.7))); m = 0
    if f <= 0: return np.zeros((H, W), np.float32)
    for q in t+(np.arange(8)+.5-4)/8*.020: y = BP[:, 1]-sube_cartel(q)*BK+200*(q-T0); m = m+copia_puntos(BP[:, 0]+26*np.sin(1.7*q+BR), y, BR, np.full(NB, f))/8
    return m
r3 = np.random.default_rng(5); NQ = 64; QC = r3.random(NQ)**1.6; QX = r3.uniform(-20, W+20, NQ); QT = 19.75+2.6*r3.random(NQ)**.8; QF = r3.random(NQ)*6.283
def primeros(t):
    """Los primeros copos: caen sueltos frente al agradecimiento y avisan que va a nevar."""
    m = 0
    for q in t+(np.arange(4)+.5-2)/4*.020: y = -14+(150+330*QC)*np.maximum(q-QT, 0)-(.82+.60*QC)*sube_cartel(q); ok = q > QT; m = m+copia_puntos((QX+(14+22*QC)*np.sin(1.5*q+QF))[ok], y[ok], (1.7+4.4*QC)[ok], np.full(ok.sum(), .88))/4
    return m
def noche(t):
    """Cuánto ha anochecido cada punto (0 rojo, 1 noche): un degradado de más de una pantalla de alto que sube despacio, con orilla de nube."""
    u = np.clip((t-T0-.04)/(24.84-T0-.04), 0, 1); u = .72*u+.28*sv(u); a = 1.03-2.72*u; y = (np.arange(H)+.5)/H; n = NU[int(np.clip(sube_cartel(t)*.55, 0, H-1)):][:H]
    return s5((y[:, None]-a+.060*n*np.sin(np.pi*u))/1.55).astype(np.float32)[..., None]
VINO = np.float32([-4, -4, 5])                                                               # a media luz el rojo pasa por vino, no por café
_car = None
def nevada(i):
    """Cuadros 550 a 622 (22.00 a 24.88 s)."""
    global _car
    if _car is None: _car = A.Cartel()
    from escenas import rend
    t = i/FPS; k = cam_k(t); kk = int(round(k)); c = float(sube_cartel(t)); v = float(sube_cartel(t+.5/FPS)-sube_cartel(t-.5/FPS)); d = float(falta(t)); w = noche(t)
    # ---- la noche: cielo, luna, estrellas que ya llegaron y pueblo, todavía corridos hacia abajo
    baja = np.float32([[1, 0, 0], [0, 1, d]]); mov = lambda a, borde: cv2.warpAffine(a, baja, (W, H), flags=cv2.INTER_LINEAR, borderMode=borde)
    cie = mov(C.cielo(kk, t).astype(np.float32), cv2.BORDER_REPLICATE); lu = mov(C.luna(kk), cv2.BORDER_CONSTANT)[..., None]; es = np.zeros((H, W), np.float32)
    if t > 23.3: es = mov(C.estrellas(kk, t, vis_estrellas(t)), cv2.BORDER_CONSTANT)
    L = cie+np.float32([.95, .93, .84])*es[..., None]*.95; L = L*(1-lu)+np.float32([.93, .90, .80])*lu
    if d < 700:
        a = sube(rend('pueblo', kk)); a = mov(a, cv2.BORDER_CONSTANT); al = np.clip(a[..., 3:], 0, 1); L = np.clip(a[..., :3], 0, None)+(1-al)*L; L = L+halo(L, 1.0)
    out = pantalla8(L, .35*float(sv((t-23.4)/.8)))
    # ---- el cartel rojo se va hacia arriba y se apaga con la luz
    if float(w.min()) < .999:
        rojo = _car.ver(t-A.SPRAY, (540, 960+c, 1.0), texto=False, quieto=_car.borla(_car.base, t-A.SPRAY), polvo=False, barrido=v*.5) if c < 1300 else np.broadcast_to(A.ROJO, (H, W, 3)); out = rojo*(1-w)+out*w+VINO*(4*w*(1-w))
    m = 0; ix = np.nonzero(TA >= t)[0]                                                       # lo que falta por soltarse sigue pegado al cartel
    if len(ix):
        fijo = ix[ix < len(B.TG)]; l = B.pinta(PG[fijo]-[0, c], RG[fijo]); sol = cv2.warpAffine(B.MASCARA, np.float32([[.5, 0, 0], [0, .5, -c]]), (W, H), flags=cv2.INTER_AREA); dens = np.clip(cv2.GaussianBlur(l, (0, 0), 2.4)/1.5, 0, 1); m = np.maximum(1-np.exp(-1.25*l), sol*sv((dens-.25)/.6)*.985)
        pu = np.hypot(np.arange(W)+.5-B.PUNTO[0], (np.arange(H)+.5+c-B.PUNTO[1])[:, None]); m = np.maximum(m, np.clip(B.R_PUNTO+.5-pu, 0, 1)*(TA[len(B.TG)+350] > t)).astype(np.float32)
        if v > 5: m = cv2.blur(m, (1, int(v*.5)|1), borderType=cv2.BORDER_CONSTANT)
    if np.any(m): encima(out, m)
    vivo = np.clip((TPIX-t)/.05+.5, 0, 1).astype(np.float32); l = REN*vivo[..., None]
    if l[..., 3].any():
        if c > 0: l = cv2.warpAffine(l, np.float32([[1, 0, 0], [0, 1, -c]]), (W, H), flags=cv2.INTER_LINEAR); l = cv2.blur(l, (1, int(v*.5)|1), borderType=cv2.BORDER_CONSTANT) if v > 5 else l
        out = out*(1-l[..., 3:]/255)+l[..., :3]
    # ---- la nieve del pueblo entra poco a poco; los copos de las letras flotan encima
    f = float(sv((t-23.1)/1.1))
    if f > 0:
        lejos = cerca = 0; qs = (-.375, -.125, .125, .375)
        for q in qs:
            tq = t+q/FPS*.5; x, y, rd, z = C.copos(cam_k(tq), tq); y = y+falta(tq)*np.clip(4.5/np.maximum(z, .7), .35, 1.5); o1 = z > 4.5; o2 = (z > .7) & (z <= 4.5)
            lejos = lejos+copia_puntos(x[o1], y[o1], rd[o1], np.full(o1.sum(), .78*f))/4; cerca = cerca+copia_puntos(x[o2], y[o2], rd[o2], np.full(o2.sum(), .78*.62*f))/4
        encima(out, lejos); encima(out, cerca)
    encima(out, semillas(t)); encima(out, polvo(t)); encima(out, cercanos(t)); encima(out, primeros(t))
    if t > 24.4:
        from escenas import TXT
        for b in TXT['pueblo']: b.pon(out, t)
    return out
def resto(t):
    """Los copos que todavía flotan cuando ya se ve el pueblo."""
    if t > 25.2: return None
    return 1-(1-polvo(t))*(1-cercanos(t))
if __name__ == '__main__':
    import time
    from PIL import Image
    import escenas as E
    ks = [int(x) for x in sys.argv[1].split(',')]; ims = []
    for i in ks: t0 = time.time(); o = nevada(i) if i <= I1 else E.cuadro(i); print(i, round(time.time()-t0, 1), end=' | ', flush=True); ims.append(Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)))
    s = float(sys.argv[2]) if len(sys.argv) > 2 else .25
    if len(ims) == 1: ims[0].save('ver/m.png')
    else: w, h = int(W*s), int(H*s); n = min(len(ims), 8); o = Image.new('RGB', (w*n, h*math.ceil(len(ims)/n))); [o.paste(a.resize((w, h), Image.LANCZOS), ((j % n)*w, j//n*h)) for j, a in enumerate(ims)]; o.save('ver/m.png')
