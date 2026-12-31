"""Guion del video de Año Nuevo: tiempos, cámara, frascos, bahía y fuegos artificiales.
Lo comparten noche.py (los renders en 3D) y arma.py (luces, letras y montaje).
Los tiempos van en "negras", los golpes de la canción (62.34 por minuto). x a la derecha, y hacia la bahía, z hacia arriba."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
W, H, FPS, NEGRA, FIN = 1080, 1920, 25, 60/62.34, 44
N = int(round(FIN*NEGRA*FPS))                                   # 1059 cuadros, 42.4 segundos
CANCION = 93.06                                                 # segundo de la canción en que empieza el video
K = lambda b: b*NEGRA*FPS                                       # negra -> cuadro
B = lambda k: k/(NEGRA*FPS)                                     # cuadro -> negra
TAU = 2*np.pi
def suave(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def suave5(x): x = np.clip(x, 0, 1); return x*x*x*(x*(6*x-15)+10)
def color(h):
    v = np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)]); return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)

# ---------- cámara: una sola toma ----------
LENTE, FSTOP = 42.0, .62; F = W*LENTE/24                        # F: distancia focal en pixeles
#      negra    x     y     z   arriba giro  foco
CAM = [(-1.0, -.02, -2.5,  .50, 13.5, -.5, 7.5),
       ( 0.0,  .00, -2.3,  .50, 13.5, -.4, 7.3),
       ( 4.0,  .03, -1.8,  .50, 13.5, -.2, 6.8),
       ( 6.0,  .05, -1.5,  .50, 13.5, -.1, 6.5),
       (12.0,  .08,  0.0,  .52, 13.5,  .2, 5.0),
       (18.0, -.22, -2.9,  .92, 13.1,  .3, 8.2),
       (24.0, -.05, -3.7, 2.10, 12.8, -.2, 9.6),
       (32.0,  .10, -4.6, 2.75, 13.6,  .0, 11.5),
       (36.0,  .08, -5.0, 3.55, 14.7,  .1, 14.),
       (45.0,  .00, -5.9, 3.85, 14.9,  .0, 16.)]
_c = np.array(CAM); _k = np.arange(-30, N+30); _b = np.clip(B(_k), _c[0, 0], _c[-1, 0])
_v = np.stack([gaussian_filter1d(PchipInterpolator(_c[:, 0], (1/_c[:, j] if j == 6 else _c[:, j]))(_b), 5 if j == 6 else 11, mode='nearest') for j in range(1, 7)], 1); _v[:, 5] = 1/_v[:, 5]
def camara(k):
    """Posición, ejes (derecha, arriba, adelante) y distancia de enfoque en el cuadro k."""
    v = np.array([np.interp(k, _k, _v[:, j]) for j in range(6)]); b = B(k)
    v[0] += .035*np.sin(TAU*b/11); v[2] += .012*np.sin(TAU*b/7+1)                                    # respira un poco, como en un barco
    a, g = np.radians(v[3]+.10*np.sin(TAU*b/9)), np.radians(v[4]); f = np.array([-np.sin(g)*np.cos(a), np.cos(g)*np.cos(a), np.sin(a)]); r = np.array([np.cos(g), np.sin(g), 0.]); return v[:3], r, np.cross(r, f), f, v[5]
def proyecta(P, k):
    """Puntos del mundo a pixeles: x, y, profundidad."""
    c, r, u, f, _ = camara(k); d = np.asarray(P, float)-c; z = d@f; q = F/np.maximum(z, .05); return W/2+(d@r)*q, H/2-(d@u)*q, z
def desde_pantalla(px, py, z, k):
    """El punto del mundo que se ve en (px, py) a esa profundidad."""
    c, r, u, f, _ = camara(k); px, py, z = [np.asarray(v, float)[..., None] for v in (px, py, z)]; return c+z*(f+r*(px-W/2)/F+u*(H/2-py)/F)
def desenfoque(z, k):
    """Radio en pixeles del círculo de desenfoque a esa profundidad (el mismo lente delgado que usa Blender)."""
    s = camara(k)[4]; z = np.maximum(z, .05); return .5*(LENTE/1000/FSTOP)*np.abs(z-s)/z*F/s

# ---------- frascos ----------
# forma, x, y, altura que alcanza vista en pantalla (negra 27), tamaño, negra en que se enciende, de quién recibe la luz
_F = [('luna',  .00,  5.0, 1262, 1.00,  6.0, -1),
      ('alto', -1.72, 6.0, 1330,  .96, 12.0,  0), ('gema',  1.80,  5.6, 1405,  .92, 13.0,  0), ('gota', -1.05,  9.6, 1205,  .98, 14.0,  1), ('alto',  1.42, 10.4, 1168,  .92, 14.0,  2),
      ('gema', -2.95,  9.2, 1452,  .95, 15.0,  1), ('luna',  3.05, 10.8, 1296,  .92, 15.0,  4), ('gota',  .62, 13.5, 1345,  .95, 15.0,  0), ('luna', -2.55, 14.0, 1262,  .95, 16.0,  3), ('gota',  4.35, 14.6, 1420,  .95, 16.0,  6),
      ('alto', -4.75, 16.5, 1376,  .95, 16.0,  5), ('gema',  2.35, 17.5, 1212,  .95, 16.0,  4), ('alto', -.55, 19.0, 1290,  .95, 17.0,  7),
      ('gota', -1.62,  2.5, 1585, 1.00, 17.33, 1), ('luna',  1.70,  2.0, 1640,  .96, 17.66, 2)]
_r = np.random.default_rng(27)
for _i in range(21):                                                                               # los de atrás, que se van volviendo puntos de luz
    _y = 21+58*((_i+.5)/21)**1.25; _F.append((['gota', 'gema', 'alto', 'luna'][_i % 4], float((((_i*.618+.13) % 1)*2-1)*.235*(_y+7)), float(_y+_r.uniform(-1, 1)), float(_r.uniform(1190, 1400)), .95, 17.0+(_i % 6)/6, 8+(_i % 5)))
FRASCOS = [dict(tipo=t, x=x, y=y, esc=e, enciende=n, de=p, fase=float(_r.uniform(0, TAU)), giro=float(_r.uniform(-.5, .5)) if j else -.16, z0=float(_r.uniform(.60, .74)) if j else .635) for j, (t, x, y, py, e, n, p) in enumerate(_F)]
for _f, _d in zip(FRASCOS, _F):
    _p = desde_pantalla(540, _d[3], 1.0, K(27)); _c0 = camara(K(27))[0]; _u = _p-_c0; _f['zf'] = float(_c0[2]+_u[2]*(_f['y']-_c0[1])/_u[1]); _f['b0'] = 15.4+.10*max(0, _f['y']-5)**.6+(_f['fase']/TAU)*1.4; _f['b1'] = _f['b0']+11.5
def frasco(j, k):
    """Dónde va el frasco j en el cuadro k: posición, inclinación y giro, y cuánta luz trae."""
    f = FRASCOS[j]; b = B(k); u = suave5((b-f['b0'])/(f['b1']-f['b0'])); s = min(1.0, .35+f['y']/30)
    z = f['z0']+(f['zf']-f['z0'])*u+s*.045*np.sin(TAU*b/4+f['fase'])+.018*max(0, b-f['b1']); x = f['x']+s*.05*np.sin(TAU*b/9.5+2*f['fase'])
    rot = (.045*np.sin(TAU*b/6.3+f['fase']), .05*np.sin(TAU*b/7.7+1.7*f['fase']), f['giro']+.30*np.sin(TAU*b/17+f['fase'])); return np.array([x, f['y'], z]), rot, luz(f['enciende'], b)
def luz(e, b):
    """Se enciende con un destello en su golpe, late un poco con la canción y responde a los fuegos artificiales."""
    t = b-e
    if t < -.10: return 0.0
    v = suave((t+.10)/.22)*(1+1.5*np.exp(-2.1*max(0, t)))
    if b > e+1: v += .14*np.exp(-5*(b % 1))
    if b > 31.6: v *= .74+.26*(1-suave((b-31.6)/3)); v += sum(.30*np.exp(-2.2*(b-c['b'])) for c in COHETES if b > c['b'])
    return float(v)

# ---------- la bahía ----------
CERROS = [dict(d=470, alto=30, base='#060d1c'), dict(d=640, alto=62, base='#0a1528'), dict(d=900, alto=78, base='#101f38')]
def cresta(i, th):
    """Altura del cerro i en el ángulo th (radianes desde el centro)."""
    c = CERROS[i]; s = 11+7*i; g = np.zeros_like(np.asarray(th, float))
    forma = [lambda t: .30+.75*np.exp(-((t+.30)/.10)**2)+.95*np.exp(-((t-.33)/.12)**2), lambda t: .26+.95*np.exp(-((t+.20)/.10)**2)+.55*np.exp(-((t-.25)/.09)**2), lambda t: .40+.62*np.exp(-((t-.10)/.13)**2)+.30*np.exp(-((t+.31)/.09)**2)][i]
    for m, a in ((1, .11), (2.3, .055), (5.1, .011), (11, .005), (23, .003)): g = g+a*np.sin(th*s*m*2.1+i*1.9+m*4.2)
    return c['alto']*np.maximum(.05, forma(np.asarray(th, float))+g)
def ciudad():
    """Las luces de la bahía: casas en los cerros, edificios en la costa y el alumbrado de la avenida. Posición, brillo, color, si parpadea."""
    r = np.random.default_rng(12); P, I, C = [], [], []; tonos = np.stack([color('#ffb45e'), color('#ffc988'), color('#ffe3bd'), color('#ff9440'), color('#dfe6ff')]); pesos = [.44, .27, .15, .10, .04]
    def mete(p, i): P.append(p); I.append(i); C.append(tonos[r.choice(5, len(p), p=pesos)])
    for i, (n, brillo) in enumerate(((3000, 1.0), (3400, .70), (1700, .38))):
        th = r.uniform(-.36, .36, n*8); u = r.uniform(0, 1, n*8)**1.15*.92; d = CERROS[i]['d']; calle = .5+.5*np.sin(th*150+u*9+3*np.sin(th*41+i)); barrio = .5+.5*np.sin(th*33+2.2*np.sin(u*7+i)+i*2); q = r.uniform(0, 1, n*8) < (.10+.90*calle**5)*(.12+.88*barrio**1.5)*(1-.50*u)
        th, u = th[q][:n], u[q][:n]; z = 2+u*np.maximum(0, cresta(i, th)-3); dd = d-6-8*(1-u); mete(np.stack([dd*np.sin(th), dd*np.cos(th), z], 1), brillo*np.minimum(9, .30*r.pareto(1.55, len(th))+.16))
    th = np.linspace(-.36, .36, 190); mete(np.stack([452*np.sin(th), 452*np.cos(th), 2.0+.25*np.sin(th*90)], 1), r.uniform(1.6, 3.4, 190))     # el alumbrado de la costera
    for t0 in (-.262, -.228, -.171, -.118, -.094, -.036, .021, .071, .098, .152, .206, .231, .287):                                              # edificios
        pisos, col, ancho = int(r.integers(6, 15)), int(r.integers(3, 6)), r.uniform(1.25, 1.7); a, c = np.meshgrid(np.arange(pisos), np.arange(col)); a, c = a.ravel(), c.ravel(); on = r.uniform(0, 1, len(a)) < .52
        t = t0+(c[on]-col/2)*ancho/455; mete(np.stack([455*np.sin(t), 455*np.cos(t), 3.4+a[on]*1.55], 1), r.uniform(.35, 1.25, on.sum())); mete(np.array([[455*np.sin(t0), 455*np.cos(t0), 5.4+pisos*1.55]]), np.array([2.2]))
    P, I, C = np.concatenate(P), np.concatenate(I), np.concatenate(C); return P, I, C, r.uniform(0, 1, len(P))
def estrellas():
    r = np.random.default_rng(5); n = 1500; az = r.uniform(-.40, .40, n); el = np.radians(3+44*r.uniform(0, 1, n)**.85); P = 4000*np.stack([np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)], 1); I = np.minimum(3.2, .075*r.pareto(1.35, n)+.035)
    tapa = np.max([np.arctan(cresta(i, az)/CERROS[i]['d']) for i in range(3)], 0); ok = el > tapa+.006; C = np.where(r.uniform(0, 1, (n, 1)) < .3, color('#ffe2b8'), color('#dbe6ff')); return P[ok], I[ok], C[ok], r.uniform(0, 1, n)[ok]

# ---------- fuegos artificiales ----------
#            negra   px   py  radio chispas tipo
_C = [(32.00, 250, 372, 17.0, 170, 'palma'), (32.66, 842, 300, 14.0, 150, 'esfera'), (33.66, 560, 214, 15.5, 170, 'palma'), (34.66, 175, 246, 11.5, 130, 'esfera'),
      (36.00, 610, 292, 24.0, 260, 'sauce'), (36.66, 196, 408, 13.0, 140, 'esfera'), (37.33, 905, 402, 14.0, 150, 'palma'), (38.66, 330, 238, 12.0, 130, 'esfera'), (39.86, 800, 236, 17.0, 190, 'sauce')]
COHETES = []
for _i, (_n, _px, _py, _R, _m, _t) in enumerate(_C):
    _q = np.random.default_rng(100+_i); _a = np.arange(_m)+.5; _ph = np.arccos(1-2*_a/_m); _th = np.pi*(1+5**.5)*_a; _dir = np.stack([np.cos(_th)*np.sin(_ph), np.sin(_th)*np.sin(_ph), np.cos(_ph)], 1)+_q.normal(0, .05, (_m, 3))
    COHETES.append(dict(b=_n, p=desde_pantalla(_px, _py, 126., K(_n)), R=_R, v=_dir*_q.normal(1, .05 if _t == 'esfera' else .09, (_m, 1)), tipo=_t, vida=_q.uniform(.75, 1.1, _m), azar=_q.uniform(0, 1, _m), sale=desde_pantalla(_px+(540-_px)*.12, 1392., 126., K(_n))))
_T = dict(palma=(2.3, 5.2, 2.7, 2.3), esfera=(2.7, 4.2, 2.0, 4.6), sauce=(1.9, 6.0, 4.4, 1.35))      # freno, caída, segundos que dura, qué tan rápido se apaga la estela
def chispa(c, s):
    """Posición de cada chispa s segundos después de abrir."""
    fr, g = _T[c['tipo']][:2]; e = (1-np.exp(-fr*s))/fr; P = c['p']+c['v']*c['R']*fr*e; P[:, 2] -= g*(s-e)/fr*2.1; return P
def fuego(k, pasos, paso):
    """Chispas encendidas en el cuadro k, cada una con su estela: posiciones [chispa, paso, xyz] y su color ya con brillo."""
    b = B(k); O = []
    for c in COHETES:
        s = (b-c['b'])*NEGRA; dura, apaga = _T[c['tipo']][2:]
        if s < 0 or s > dura*1.15: continue
        q = paso*(1.7 if c['tipo'] == 'sauce' else 1); j = np.floor(s/q)-np.arange(pasos-1); T = np.maximum(0, np.concatenate([[s], j*q])); P = np.stack([chispa(c, x) for x in T], 1); n = len(c['v']); edad = s-T; J = np.concatenate([[-1], j])
        v = np.clip(T[None]/(dura*c['vida'][:, None]), 0, 1); vivo = np.clip((1-np.clip(s/(dura*c['vida']), 0, 1))*7, 0, 1)[:, None]; az = np.modf(np.abs(np.sin((np.arange(n)[:, None]+1)*12.9898+J[None]*78.233)*43758.5453))[0]                     # el azar queda fijo en el aire
        Q = (1-v)**1.15*(1+3.0*np.exp(-9*T))[None]*np.exp(-edad*apaga)[None]*(.30+1.5*az**2.2)*(np.concatenate([[1], (j >= 0)*1.]))[None]*(.25+.75*vivo)*(.55+.9*c['azar'][:, None]); Q[:, 0] = 1.25*(1-v[:, 0])**1.2*vivo[:, 0]
        if c['tipo'] == 'esfera': Q[:, 0] *= np.where(s/(dura*c['vida']) > .45, .25+1.9*(np.sin(k*2.9+c['azar']*60) > .2), 1)                                                              # al final chisporrotean
        cal = np.clip(1.0-1.15*v-.30*edad[None], 0, 1)[..., None]; O.append((P, (cal*color('#ffc566')+(1-cal)*color('#ff9630'))*Q[..., None]))
    return O
def cohete(k):
    """Los que van subiendo: cabeza y estela."""
    b = B(k); O = []
    for c in COHETES:
        d = 1.55 if c['b'] < 36.5 else 1.2; u = (b-c['b']+d)/d
        if 0 < u < 1: q = np.linspace(max(0, u-.20), u, 26); e = 1-(1-q)**1.9; O.append((c['sale']+(c['p']-c['sale'])*e[:, None]+np.stack([.35*np.sin(q*22+c['b']*3), 0*q, 0*q], 1)*(1-q)[:, None], (np.linspace(0, 1, 26)**2.2)*(1-.55*u)))
    return O

# ---------- la estrella ----------
_E = [(0, 150, 268, 30), (1, 318, 322, 29), (2, 520, 340, 27), (3, 742, 312, 24), (3.8, 930, 318, 20), (4.45, 1034, 500, 15), (5.05, 1036, 850, 10.5), (5.5, 890, 1125, 8.4), (5.85, 668, 1262, 7.2)]
def interior(j, k):
    """Dónde queda la estrella que trae adentro el frasco j."""
    p, r, _ = frasco(j, k); f = FRASCOS[j]; s = np.array(ESTRELLA[f['tipo']])*f['esc']; c, d = np.cos(r[2]), np.sin(r[2]); return p+np.array([c*s[0]-d*s[1], d*s[0]+c*s[1], s[2]])
ESTRELLA = dict(luna=(.092, -.02, .082), alto=(0, 0, -.02), gota=(0, 0, -.03), gema=(0, 0, -.08))
_e = np.array(_E, float); _ex = [PchipInterpolator(_e[:, 0], _e[:, j]) for j in (1, 2)]; _ez = PchipInterpolator(_e[:, 0], np.log(_e[:, 3]))
def estrella(b):
    """La estrella recorre el arco, baja por la orilla y entra al frasco en la negra 6."""
    k = K(b); c = min(b, 5.85); P = desde_pantalla(_ex[0](c), _ex[1](c), np.exp(_ez(c)), k); u = suave((b-5.25)/.75); return P*(1-u)+interior(0, k)*u
def salto(j, u, k):
    """La luz que brinca de un frasco a otro, u de 0 a 1."""
    a, z = interior(FRASCOS[j]['de'], k), interior(j, k); u = np.asarray(u, float)[..., None]; h = .28+.10*np.linalg.norm(z-a); return a+(z-a)*u+np.array([0, 0, 1.])*4*h*u*(1-u)
