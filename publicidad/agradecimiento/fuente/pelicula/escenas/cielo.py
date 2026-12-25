# Cielo de noche para el pueblo: degradado verde, nubes suaves, luna y estrellas (varias nacen de los copos en que se deshace "Gracias").
import json, math, numpy as np, cv2, os
W, H = 1080, 1920; AQUI = os.path.dirname(os.path.abspath(__file__)); F = 38/24*W
def lin(h): c = np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255; return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype(np.float32)
CAM = {int(k): np.array(v['m']) for k, v in json.load(open(f'{AQUI}/cam/pueblo.json')).items()}
K1 = max(CAM)
def matriz(k):
    """Cámara en un cuadro cualquiera (entre cuadros se mezcla)."""
    k = min(K1, max(0, k)); a = int(k); b = min(K1, a+1); f = k-a; m = CAM[a]*(1-f)+CAM[b]*f; u, _, v = np.linalg.svd(m[:3, :3]); return u@v, m[:3, 3]
def dirs(az, el): az, el = np.radians(az), np.radians(el); return np.stack([np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)], -1)
def pantalla(P, k, punto=False):
    """Pasa direcciones (o puntos del mundo) a la pantalla: x, y, distancia hacia el frente."""
    R, c = matriz(k); q = (P-c if punto else P)@R; z = np.maximum(-q[..., 2], 1e-4); return W/2+F*q[..., 0]/z, H/2-F*q[..., 1]/z, -q[..., 2]
# panorama (azimut -46..46, elevación -14..60), 14 px por grado
AZ0, AZ1, EL0, EL1, DG = -46, 46, -14, 60, 14
def ruido(h, w, sem, oct_=((90, 1), (44, .55), (21, .30), (10, .16)), est=3.2):
    r = np.random.default_rng(sem); o = np.zeros((h, w), np.float32)
    for s, a in oct_: n = r.normal(size=(int(h/s*2)+4, int(w/s/est*2)+4)).astype(np.float32); o += a*cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    return (o-o.min())/(o.max()-o.min())
def _pano():
    w, h = (AZ1-AZ0)*DG, (EL1-EL0)*DG; el = EL1-(np.arange(h)+.5)/DG; az = AZ0+(np.arange(w)+.5)/DG
    P = [(-14, '#3a7a68'), (-2, '#2f6a59'), (4, '#215243'), (11, '#143a2f'), (20, '#0d2a22'), (34, '#081c17'), (60, '#05130f')]
    C = np.stack([np.interp(el, [p[0] for p in P], [lin(p[1])[i] for p in P]) for i in range(3)], -1).astype(np.float32)[:, None].repeat(w, 1)
    E, A = np.meshgrid(el, az, indexing='ij'); C += np.float32([.070, .030, .022])*(np.exp(-((E+1)/5.0)**2-(A/15)**2))[..., None].astype(np.float32)      # resplandor tibio del pueblo
    return C, E.astype(np.float32), A.astype(np.float32)
PANO, _E, _A = _pano()
def _nubes():
    h, w = PANO.shape[:2]; n = ruido(h, w*2, 4); banda = np.exp(-((_E-9)/7.5)**2)*.9+np.exp(-((_E-27)/11)**2)*.55
    return n, banda.astype(np.float32)
NUB, BANDA = _nubes()
rs = np.random.default_rng(21); NE = 430
SAZ = rs.uniform(-34, 38, NE); SEL = np.degrees(np.arcsin(np.sin(np.radians(3))+rs.random(NE)*(np.sin(np.radians(66))-np.sin(np.radians(3))))); SD = dirs(SAZ, SEL)
SR = np.clip(.62*(1-rs.random(NE))**-.44, .62, 3.4); SF = rs.random(NE)*6.283; SW = rs.uniform(.5, 1.5, NE); SB = np.clip(.22+.34*SR, 0, 1.0)
LUNA = dirs(np.array(-7.8), np.array(21.6))
def disco(im, x, y, r, a, borde=.8, col=1.0):
    """Suma un punto redondo de orillas suaves."""
    n = int(r+borde+2); x0, y0 = int(math.floor(x))-n, int(math.floor(y))-n; x1, y1 = x0+2*n+2, y0+2*n+2
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: return
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1); d = np.hypot(np.arange(X0, X1)+.5-x, (np.arange(Y0, Y1)+.5-y)[:, None]); m = np.clip((r+borde/2-d)/borde, 0, 1)*a; im[Y0:Y1, X0:X1] = np.maximum(im[Y0:Y1, X0:X1], m)
_u, _v = np.meshgrid((np.arange(0, W, 4)+2-W/2)/F, -(np.arange(0, H, 4)+2-H/2)/F)
def cielo(k, t):
    """Cielo lineal (H x W x 3) para el cuadro k del pueblo, sin estrellas."""
    R, _ = matriz(k); d = np.stack([_u, _v, -np.ones_like(_u)], -1)@R.T; d /= np.linalg.norm(d, axis=-1, keepdims=True); el = np.degrees(np.arcsin(d[..., 2])); az = np.degrees(np.arctan2(d[..., 0], d[..., 1]))
    mx, my = ((az-AZ0)*DG-.5).astype(np.float32), ((EL1-el)*DG-.5).astype(np.float32); c = cv2.remap(PANO, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    n = cv2.remap(NUB, mx+330+t*9, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)*.6+cv2.remap(NUB, mx*1.7+120+t*15, my*1.6+40, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)*.4; b = cv2.remap(BANDA, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    c = c+np.float32([.034, .078, .066])*(np.clip((n-.42)/.30, 0, 1)**1.5*b)[..., None]
    x, y, z = pantalla(LUNA, k); D = np.hypot((np.arange(0, W, 4)+2)-x, ((np.arange(0, H, 4)+2)-y)[:, None]).astype(np.float32); c = c+np.float32([.085, .105, .085])*(np.exp(-(D/120)**1.1)*.9+.45*np.exp(-(D/330)**1.3))[..., None]
    return cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)
def estrellas(k, t, vis=1.0, tapa=None):
    """Brillo 0-1 de las estrellas (y la luna menguante aparte)."""
    m = np.zeros((H, W), np.float32); x, y, z = pantalla(SD, k); tw = .66+.34*np.sin(6.283*SW*t+SF)
    for i in np.nonzero((z > 0) & (x > -6) & (x < W+6) & (y > -6) & (y < H+6))[0]:
        a = SB[i]*tw[i]*(vis if np.isscalar(vis) else vis[i])
        if a < .02: continue
        disco(m, x[i], y[i], SR[i], a)
        if SR[i] > 2.7: l = SR[i]*(4.0+1.6*tw[i]); dest(m, x[i], y[i], l, a*.75)
    if tapa is not None: m *= 1-tapa
    return m
def dest(im, x, y, l, a):
    """Destello de cuatro puntas muy fino."""
    n = int(l)+2; X0, Y0, X1, Y1 = max(0, int(x)-n), max(0, int(y)-n), min(W, int(x)+n+1), min(H, int(y)+n+1)
    if X1 <= X0 or Y1 <= Y0: return
    dx = np.abs(np.arange(X0, X1)+.5-x); dy = np.abs(np.arange(Y0, Y1)+.5-y)[:, None]; m = np.maximum(np.clip(1-dx/l, 0, 1)**2.2*np.clip(1.15-dy/(.25+.95*np.clip(1-dx/l, 0, 1)), 0, 1), np.clip(1-dy/l, 0, 1)**2.2*np.clip(1.15-dx/(.25+.95*np.clip(1-dy/l, 0, 1)), 0, 1))*a; im[Y0:Y1, X0:X1] = np.maximum(im[Y0:Y1, X0:X1], m)
def luna(k, r=58):
    x, y, z = pantalla(LUNA, k); m = np.zeros((H, W), np.float32)
    if -100 < x < W+100 and -100 < y < H+100:
        n = r+4; X0, Y0, X1, Y1 = max(0, int(x)-n), max(0, int(y)-n), min(W, int(x)+n+1), min(H, int(y)+n+1)
        if X1 > X0 and Y1 > Y0: dx = np.arange(X0, X1)+.5-x; dy = (np.arange(Y0, Y1)+.5-y)[:, None]; m[Y0:Y1, X0:X1] = np.clip(r+.5-np.hypot(dx, dy), 0, 1)*np.clip(np.hypot(dx+r*.44, dy+r*.20)-r*.86+.5, 0, 1)
    return m
# nieve en el aire del pueblo, en 3D para que obedezca a la cámara
rn = np.random.default_rng(8); NC = 1700; NP = np.c_[rn.uniform(-6.5, 6.5, NC), rn.uniform(-10.4, 7, NC), rn.random(NC)*15]; NR = rn.uniform(.011, .026, NC); NV = rn.uniform(.75, 1.35, NC); NF = rn.random((NC, 2))*6.283
def copos(k, t):
    P = NP.copy(); P[:, 2] = (P[:, 2]-NV*t)%15-1.0; P[:, 0] += .22*np.sin(1.1*t+NF[:, 0])+.10*t%.01; P[:, 1] += .16*np.cos(.9*t+NF[:, 1]); x, y, z = pantalla(P, k, True); ok = z > .7; return x, y, np.where(ok, F*NR/np.maximum(z, .7), 0), np.where(ok, z, 0)
