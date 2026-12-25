# La bruma del atomizador forma "Gracias" con dos disparos: el primero escribe "Gra" y el segundo "cias", con el punto de la i
# como última gota. Todo es determinista: cada cuadro depende solo de t (segundos desde el primer disparo) y de la cámara.
import numpy as np, math, os
from PIL import Image
import cv2
from scipy import ndimage as ndi

W, H = 1080, 1920
ROJO = np.array([0xd7, 0x14, 0x1f], np.float32); BLANCO = np.array([0xfb, 0xf6, 0xf2], np.float32)
AQUI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(12)

# ---------- composición del cartel rojo ----------
AT_W, AT_X, AT_Y = 690, 193, 491                      # cuadro del atomizador
NOZ = np.array([AT_X+.41865*AT_W, AT_Y+.05501*AT_W])  # punta de la boquilla
DIR = math.atan2(.05501+.19904, .24101-.41865)        # hacia dónde apunta (radianes, y hacia arriba)
ROT_G, G_L, G_T, G_W = -8.0, 60, 149, 960             # palabra: rotación y caja
GAP = 1.2                                             # segundos entre los dos disparos
P1, P2 = 0.0, GAP

def svg2px(u, v):
    k = G_W/631.9; x = G_L+(u+4)*k; y = G_T+(v-357)*k; cx, cy = G_L+G_W/2, G_T+177*k/2
    a = math.radians(ROT_G); dx, dy = x-cx, y-cy
    return cx+dx*math.cos(a)-dy*math.sin(a), cy+dx*math.sin(a)+dy*math.cos(a)
PUNTO = np.array(svg2px(426.1, 397.6)); R_PUNTO = 11*G_W/631.9*1.12

# ---------- gotas que terminan en las letras ----------
mask = np.asarray(Image.open(f'{AQUI}/capa_palabra.png').getchannel('A'), np.float32)/255      # al doble
yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
MASCARA = (mask*(((xx/2-PUNTO[0])**2+(yy/2-PUNTO[1])**2) > (R_PUNTO+5)**2)).astype(np.float32) # el punto de la i va aparte
dist_in = ndi.distance_transform_edt(MASCARA > .5)/2                                          # px hacia adentro del trazo
def muestrea(n):
    ys, xs = np.nonzero(MASCARA > .5); p = 1/(.8+np.minimum(dist_in[ys, xs], 6))              # más gotas en el borde
    k = rng.choice(len(xs), n, p=p/p.sum()); return np.c_[(xs[k]+rng.random(n))/2, (ys[k]+rng.random(n))/2], dist_in[ys[k], xs[k]]
NL = 70000
TG, prof = muestrea(NL)
r = np.exp(rng.normal(math.log(.96), .32, NL)); r = np.clip(r, .5, np.maximum(.5, np.minimum(2.4, prof+.30)))
sp = rng.random(NL) < .11                                                                     # rocío alrededor de la letra
off = rng.exponential(8.0, NL)*(1+2.4*(rng.random(NL) < .22)); an = rng.random(NL)*2*math.pi
TG[sp] += np.c_[np.cos(an), np.sin(an)][sp]*off[sp, None]; r[sp] = np.clip(np.exp(rng.normal(math.log(.62), .30, sp.sum())), .36, 1.35)
eje = np.array([math.cos(math.radians(ROT_G)), math.sin(math.radians(ROT_G))])
cen = np.array([G_L+G_W/2, G_T+177*G_W/631.9/2]); S = ((TG-cen)@eje)/G_W+.5                    # 0 = G, 1 = s
puff = np.where(S < .5016, 0, 1)

def senos(n, lam, amp):
    k = 2*math.pi/(lam*np.exp(rng.normal(0, .28, n))); a = rng.random(n)*2*math.pi
    return k*np.cos(a), k*np.sin(a), rng.random(n)*2*math.pi, 2*math.pi/6*rng.choice([-2, -1, 1, 2], n), amp/math.sqrt(n)*1.41
F1, F2 = senos(9, 470, 1.0), senos(12, 135, 1.0)
def remolino(P, t, F):
    kx, ky, ph, om, a = F; c = np.cos(P[:, :1]*kx+P[:, 1:]*ky+ph+om*t)*a; kk = np.hypot(kx, ky)
    return np.c_[(c*ky/kk).sum(1), -(c*kx/kk).sum(1)]

d0 = TG-NOZ; dl = np.hypot(d0[:, 0], d0[:, 1]); th = np.arctan2(-d0[:, 1], d0[:, 0])
cono = math.radians(34)
th0 = DIR+cono*np.tanh((th-DIR)/cono*.80)*np.where(puff == 1, .74, 1)+rng.normal(0, 1, NL)*np.where(puff == 1, .19, .12)
lanza = np.where(puff == 0, P1, P2)+.03+.36*rng.beta(1.2, 2.2, NL)
vuelo = .52+.30*rng.random(NL)+.30*dl/700
C1 = NOZ+np.c_[np.cos(th0), -np.sin(th0)]*(.52*dl+50)[:, None]
C2 = TG+(C1-TG)*.22+rng.normal(0, 16, (NL, 2))
jit = rng.normal(0, 1, (NL, 2))

# ---------- gotas sueltas: la nube que no llega a las letras ----------
NF = 78000
fp = rng.choice(2, NF); ft = np.array([P1, P2])[fp]+.01+.42*rng.beta(1.1, 1.8, NF)
fa = DIR+rng.normal(0, .215, NF)+np.array([.06, -.24])[fp]
fD = np.minimum(90+rng.gamma(2.5, 92, NF), 560+60*rng.random(NF)); fv = .55+1.0*rng.random(NF); fr = np.clip(np.exp(rng.normal(math.log(.66), .34, NF)), .36, 1.9)
fj = rng.normal(0, 1, (NF, 2)); fsop = np.array([30, 140])[fp]

RADIOS = np.array([.38, .52, .7, .95, 1.3, 1.75, 2.4, 3.2, 4.2])
def disco(rad):
    n = int(math.ceil(rad+1.5)); g = np.arange(-n, n+1)
    s = sum(np.clip(rad+.5-np.hypot(*np.meshgrid(g+a, g+b)), 0, 1) for a in (-.25, .25) for b in (-.25, .25))/4
    return (s*(math.pi*rad*rad)/s.sum()).astype(np.float32)
KER = [disco(x) for x in RADIOS]
def pinta(P, R, A=None, w=W, h=H):
    """Suma de cobertura de todas las gotas (posición subpíxel) en una imagen de w x h."""
    out = np.zeros((h, w), np.float32); A = np.ones(len(P)) if A is None else A
    ok = (R > .12) & (A > .01) & (P[:, 0] > 2) & (P[:, 0] < w-3) & (P[:, 1] > 2) & (P[:, 1] < h-3); P, R, A = P[ok], R[ok], A[ok]
    if not len(P): return out
    idx = np.abs(np.log(np.maximum(R, .2))[:, None]-np.log(RADIOS)).argmin(1)
    for k, rad in enumerate(RADIOS):
        m = idx == k
        if not m.any(): continue
        x, y, a = P[m, 0]-.5, P[m, 1]-.5, A[m]*np.minimum(1.6, (R[m]/rad)**2); x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x-x0, y-y0
        g = np.zeros(h*w)
        for dx, dy, w_ in ((0, 0, (1-fx)*(1-fy)), (1, 0, fx*(1-fy)), (0, 1, (1-fx)*fy), (1, 1, fx*fy)):
            g += np.bincount((y0+dy)*w+x0+dx, w_*a, minlength=h*w)
        out += cv2.filter2D(g.reshape(h, w).astype(np.float32), -1, KER[k], borderType=cv2.BORDER_CONSTANT)
    return out
def suave(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)

def estado(t):
    """Posición y radio de las gotas de letra en el instante t."""
    P, R = TG.copy(), r.copy(); asent = np.ones(NL); antes = t < lanza; R[antes] = 0; asent[antes] = 0
    tau = (t-lanza)/vuelo; fl = (tau > 0) & (tau < 1)
    if fl.any():
        u = (1-(1-tau[fl])**2.7)[:, None]; b = (1-u)**3*NOZ+3*(1-u)**2*u*C1[fl]+3*(1-u)*u*u*C2[fl]+u**3*TG[fl]
        e = np.minimum(1, u*2.4)*(1-u)**.8
        P[fl] = b+e*(remolino(b, t, F1)*62+remolino(b, t, F2)*34+jit[fl]*(6+34*u))
        R[fl] = r[fl]*(.72+.28*u[:, 0]); asent[fl] = 0
    return P, R, asent
def sueltas(t):
    a = t-ft; v = a/fv; ok = (a > 0) & (v < 1); v = v[ok]
    if not ok.any(): return np.zeros((0, 2)), np.zeros(0)
    q = 1-np.exp(-3.4*v); c, s_ = np.cos(fa[ok]), -np.sin(fa[ok]); D = fD[ok]*q
    b = NOZ+np.c_[c, s_]*D[:, None]; b[:, 1] -= 34*v*v; b[:, 0] += fsop[ok]*v**1.7*np.minimum(1, D/200)
    P = b+(remolino(b, t, F1)*58+remolino(b, t, F2)*30)*(q*np.minimum(1, D/160))[:, None]+fj[ok]*(2+20*q*np.minimum(1, D/190))[:, None]
    lejos = np.clip((np.hypot(*(P-NOZ).T)-330)/260, 0, 1)
    return P, np.minimum(fr[ok], 1.9-1.2*lejos)*(1-v**2.2)*(1-.62*lejos)
def dot(t):
    """El punto de la i es la última gota del segundo disparo: sale de la boquilla y cae en su lugar."""
    s0, dur = P2+.34, .46; tau = (t-s0)/dur
    if tau <= 0: return PUNTO, 0, 0, 0
    if tau < 1:
        u = 1-(1-tau)**1.7; c = NOZ+np.array([math.cos(DIR-.62), -math.sin(DIR-.62)])*430
        p = (1-u)**2*NOZ+2*(1-u)*u*c+u*u*PUNTO; vel = 2*(1-u)*(c-NOZ)+2*u*(PUNTO-c)
        return p, R_PUNTO*(.34+.62*u), math.atan2(vel[1], vel[0]), .42*(1-tau)
    k = (t-s0-dur)/.5; return PUNTO, R_PUNTO*(1+.20*math.exp(-5*k)*math.cos(2*math.pi*1.5*k)*(k < 1)), 0, 0

def bruma(t, cx=W/2, cy=H/2, z=1.0, w=W, h=H):
    """Cobertura blanca 0..1 (letras, nube y punto) vista por una cámara centrada en (cx, cy) con acercamiento z."""
    if t <= 0: return np.zeros((h, w), np.float32)
    def cam(P): return (P-[cx, cy])*z+[w/2, h/2]
    P, R, fijo = estado(t); m = fijo > 0
    letras = pinta(cam(P[m]), R[m]*z, w=w, h=h); vivas = pinta(cam(P[~m]), R[~m]*z, w=w, h=h)
    Pf, Rf = sueltas(t); nube = pinta(cam(Pf), Rf*z, w=w, h=h); vivas += nube
    M = np.float32([[z/2, 0, w/2-cx*z], [0, z/2, h/2-cy*z]]); src = MASCARA if z > .8 else cv2.GaussianBlur(MASCARA, (0, 0), .5/z)
    solido = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_AREA if z < .8 else cv2.INTER_LINEAR)
    G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s*z)
    dens = np.clip(G(letras, 2.4)/1.5, 0, 1); cub = np.maximum(1-np.exp(-1.25*letras), solido*suave((dens-.25)/.6)*.985)
    cerca = 1-.72*np.clip(G(cub, 15)*1.9, 0, 1)
    aire = 1-np.exp(-1.15*(vivas-nube+nube*cerca)); niebla = np.clip(G(nube, 9)*.24, 0, .16)*cerca
    out = 1-(1-cub)*(1-aire)*(1-niebla)
    p, rad, a, est = dot(t)
    if rad > .4:
        p = cam(p); rad *= z; n = int(rad*2+6); x0, x1 = max(0, int(p[0])-n), min(w, int(p[0])+n); y0, y1 = max(0, int(p[1])-n), min(h, int(p[1])+n)
        if x1 > x0 and y1 > y0:                                                               # puede quedar fuera del cuadro
            YG, XG = np.mgrid[y0:y1, x0:x1]
            dx, dy = XG+.5-p[0], YG+.5-p[1]; ca, sa = math.cos(a), math.sin(a); q = np.hypot((dx*ca+dy*sa)/(1+est), (-dx*sa+dy*ca)*(1+est*.6))
            s = np.s_[y0:y1, x0:x1]; out[s] = np.maximum(out[s], np.clip(rad+.5-q, 0, 1))
    return out.astype(np.float32)
