# Sonidos de movimiento de la película. No hay nada grabado: cada soplido, campanita, golpe de madera y crujido se fabrica aquí con números.
# Uso: python sonidos.py cancion.wav salida/   (escribe efectos.wav, mezcla.wav y eventos.json)
import sys, os, json, math, numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{AQUI}/../fachada')
from reloj import vid, musica, CORTES, OTRA, DURA                                            # los tiempos de abajo van en segundos del guion; vid() los pasa al video y musica() dice qué parte de la canción suena ahí
MAS = 0.0                                                                                    # el árbol y el regreso están escritos con el reloj de la canción: a esos se les suman las dos frases repetidas
SR = 44100; T = DURA; N = int(SR*T); COLA = 3*SR; R = np.random.default_rng(2026); PI = np.pi

# ---------- medir volumen (norma BS.1770, con ventanas cortas) ----------
def _pondera():
    f0, G, Q = 1681.974450955533, 3.999843853973347, .7071752369554196; K = math.tan(PI*f0/SR); Vh = 10**(G/20); Vb = Vh**.4996667741545416; a0 = 1+K/Q+K*K
    b1 = np.array([(Vh+Vb*K/Q+K*K)/a0, 2*(K*K-Vh)/a0, (Vh-Vb*K/Q+K*K)/a0]); a1 = np.array([1, 2*(K*K-1)/a0, (1-K/Q+K*K)/a0]); f0, Q = 38.13547087602444, .5003270373238773; K = math.tan(PI*f0/SR); a0 = 1+K/Q+K*K
    return np.array([np.r_[b1, a1], np.r_[1, -2, 1, 1, 2*(K*K-1)/a0, (1-K/Q+K*K)/a0]])
KW = _pondera()
def potencia(x, ms):
    p = (signal.sosfilt(KW, x, axis=0)**2).sum(1); n = max(2, int(SR*ms/1000)); c = np.r_[0, np.cumsum(p)]; i = np.arange(len(p)); a, b = np.maximum(i-n//2, 0), np.minimum(i+n-n//2, len(p)); return np.maximum(c[b]-c[a], 0)/n
def nivel(x, ms=90): return 10*np.log10(potencia(np.r_[x, np.zeros((int(SR*.1), 2))], ms).max()+1e-12)-.691

# ---------- herramientas ----------
def orilla(x, a=.003, b=.012):
    x = np.array(x, float); n = len(x); i, j = min(n//2, max(2, int(a*SR))), min(n//2, max(2, int(b*SR))); w = np.ones(n); w[:i] = .5-.5*np.cos(PI*np.arange(i)/i); w[n-j:] *= .5+.5*np.cos(PI*np.arange(1, j+1)/j); return x*(w[:, None] if x.ndim == 2 else w)
def panea(x, p):
    """Lo acomoda entre la izquierda (-1) y la derecha (1); p puede moverse."""
    p = np.clip(np.broadcast_to(np.asarray(p, float), (len(x),)), -1, 1); a = (p+1)*PI/4; x = x if x.ndim == 2 else np.c_[x, x]; return x*np.c_[np.cos(a), np.sin(a)]*math.sqrt(2)
def ruta(P, n):
    """Curva suave que pasa por los puntos (momento de 0 a 1, valor)."""
    P = np.asarray(P, float); u = np.linspace(0, 1, n)
    if len(P) == 1: return np.full(n, P[0, 1])
    i = np.clip(np.searchsorted(P[:, 0], u, 'right')-1, 0, len(P)-2); q = np.clip((u-P[i, 0])/(P[i+1, 0]-P[i, 0]), 0, 1); q = q*q*(3-2*q); return P[i, 1]*(1-q)+P[i+1, 1]*q
def lento(n, hz, k=1.0):
    """Azar lento, para que nada suene a máquina."""
    m = max(4, int(n/SR*hz)+4); return 1+k*np.interp(np.linspace(0, m-3, n), np.arange(m), R.uniform(-1, 1, m))
def aire(dur, f, ancho=.9, sube=.5, forma=2.0, pan=((0, 0),), tibio=.22, aleteo=None, lado=.55):
    """Soplido: ruido por una banda que se mueve. f = puntos (momento, Hz); ancho en octavas; sube = en qué momento llega a su punto más fuerte."""
    n = int(dur*SR); nf, h = 1024, 256; x = R.standard_normal((n+2*nf, 2)); x = np.c_[x[:, 0]+lado*x[:, 1], x[:, 0]-lado*x[:, 1]]; w = signal.get_window('hann', nf); q, _, Z = signal.stft(x, SR, w, nf, nf-h, axis=0); m = Z.shape[2]; u = np.clip((np.arange(m)*h-nf)/n, 0, 1); fc = np.exp(np.interp(u, np.linspace(0, 1, 400), ruta([(a, math.log(b)) for a, b in f], 400)))
    o = np.log2(np.maximum(q, 20))[:, None]-np.log2(fc)[None]; M = np.exp(-.5*(o/ancho)**2)+tibio*np.exp(-.5*((o+.4)/(ancho*2.6))**2); Z = Z*M[:, None, :]; _, y = signal.istft(Z, SR, w, nf, nf-h, time_axis=2, freq_axis=0); y = y.T if y.shape[0] == 2 else y; y = y[nf:nf+n]
    u = np.linspace(0, 1, n); v = np.where(u < sube, .5*u/sube, .5+.5*(u-sube)/(1-sube)); e = np.sin(PI*v)**forma*lento(n, 9, .22)
    if aleteo: a, hz = aleteo; fase = np.cumsum(hz*lento(n, 6, .25))/SR; e = e*(1-a+a*(.5+.5*np.cos(2*PI*fase))**1.5)
    return orilla(panea(y*e[:, None], ruta(pan, n)))
PARCIALES = dict(cristal=((1, 1, 1), (2.32, .42, .55), (4.25, .20, .33), (6.63, .09, .2), (9.38, .04, .13)), celesta=((1, 1, 1), (2.0, .10, .7), (2.756, .22, .35), (5.404, .09, .16), (8.93, .03, .09)), bronce=((1, 1, 1), (1.19, .35, .8), (2.0, .55, .6), (2.74, .30, .45), (3.0, .22, .4), (4.07, .15, .28), (5.43, .08, .2)))
def campana(f, dur=1.2, tipo='celesta', pan=0.0, brillo=1.0, golpe=.12):
    n = int((dur*1.6+.05)*SR); t = np.arange(n)/SR; y = np.zeros((n, 2))
    for r, a, d in PARCIALES[tipo]:
        if f*r > 17500: continue
        for c in (0, 1): y[:, c] += a*(brillo if r > 1.5 else 1)*np.exp(-t*4.2/(dur*d))*np.sin(2*PI*(f*r*(1+.0007*(c-.5)))*t+R.uniform(0, 6.28)*.15)
    k = int(.004*SR); y[:k] *= (.5-.5*np.cos(PI*np.arange(k)/k))[:, None]; g = int(.006*SR); y[:g] += golpe*R.standard_normal((g, 2))*np.hanning(g)[:, None]; return orilla(panea(y, pan), .001, .05)
def modos(M, dur, golpe=.3, lp=3500, pan=0.0):
    """Cuerpo que resuena al pegarle: M = (Hz, fuerza, duración en ms)."""
    n = int(dur*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for f, a, d in M: y += a*np.exp(-t*1000/d)*np.sin(2*PI*f*(1+.012*np.exp(-t*60))*t)
    g = int(.012*SR); c = R.standard_normal(g)*np.exp(-np.arange(g)/(.0022*SR)); c = signal.sosfilt(signal.butter(2, lp, 'low', fs=SR, output='sos'), c); y[:g] += golpe*c*2.2; return orilla(panea(y, pan), .0008, .02)
def madera(esc=1.0, pan=0.0, peso=1.0): return modos([(176*esc, .9*peso, 62), (322*esc, 1, 44), (604*esc, .62, 27), (978*esc, .36, 17), (1510*esc, .24, 11), (2360*esc, .15, 8)], .30, .42, 5200, pan)
def portazo(pan=0.0): return modos([(64, 1.0, 170), (109, .9, 130), (188, .75, 88), (331, .5, 56), (562, .32, 36), (905, .2, 22), (1480, .12, 14)], .60, .40, 3600, pan)
def cerrojo(pan=0.0): a = modos([(2140, .7, 13), (3480, .55, 9), (5230, .3, 6), (890, .5, 16)], .09, .5, 9000, pan); b = np.zeros((int(.14*SR), 2)); b[:len(a)] += a*.55; j = int(.052*SR); b[j:j+len(a)] += a[:len(b)-j]; return b
def granos(dur, cuantos, f=(3500, 11500), tau=(.5, 2.2), sube=.25, caida=1.6, pan=((0, 0),), regado=.5, dens=None):
    """Miles de granitos (nieve, sal, papel, agujas de pino): cada uno es un chasquido afinado de uno o dos milisegundos."""
    n = int(dur*SR); y = np.zeros((n+1200, 2)); u = np.linspace(0, 1, 800); d = dens(u) if dens else np.where(u < sube, (u/sube)**1.2, ((1-u)/(1-sube))**caida); c = np.cumsum(d); tt = np.interp(R.random(cuantos)*c[-1], c, u)*dur; pp = np.interp(tt/dur, np.linspace(0, 1, 200), ruta(pan, 200))+R.normal(0, regado, cuantos)
    ff = np.exp(R.uniform(math.log(f[0]), math.log(f[1]), cuantos)); ta = R.uniform(*tau, cuantos)/1000; am = R.lognormal(-.5, .75, cuantos)
    for t0, p, q, s, a in zip(tt, pp, ff, ta, am):
        m = min(1100, int(s*7*SR)); v = np.arange(m)/SR; z = a*np.sin(2*PI*q*v+R.random()*6.28)*np.exp(-v/s)*np.minimum(1, v/.0002); i = int(t0*SR); an = (np.clip(p, -1, 1)+1)*PI/4; y[i:i+m, 0] += z*math.cos(an); y[i:i+m, 1] += z*math.sin(an)
    return orilla(y, .001, .01)
def cascabel(cuantos=13, dur=.09, pan=0.0, ff=(5200, 11800), largo=95):
    """Un sacudido de cascabeles."""
    n = int((dur+.42)*SR); y = np.zeros((n, 2)); base = np.exp(R.uniform(math.log(ff[0]), math.log(ff[1]), 16)); v = np.arange(int(.34*SR))/SR
    for i in range(cuantos):
        t0 = int(min(R.exponential(dur*.4), dur)*SR); q = base[R.integers(16, size=3)]; s = largo*R.uniform(.5, 1.2)/1000; z = sum(np.sin(2*PI*a*v+R.random()*6.28) for a in q)*np.exp(-v/s)*np.minimum(1, v/.0006)*R.uniform(.4, 1)*(1 if i < 3 else .6); p = np.clip(pan+R.normal(0, .3), -1, 1); an = (p+1)*PI/4; m = min(len(z), n-t0); y[t0:t0+m, 0] += z[:m]*math.cos(an); y[t0:t0+m, 1] += z[:m]*math.sin(an)
    return orilla(y, .001, .03)
def junta(*L):
    """Suma varias capas: (sonido, volumen, retraso en segundos)."""
    n = max(int(d*SR)+len(x) for x, _, d in L); y = np.zeros((n, 2))
    for x, g, d in L: i = int(d*SR); y[i:i+len(x)] += x/(np.abs(x).max()+1e-9)*g
    return y
def disparo(pan=0.0):
    """Atomizador: la perilla que se aprieta, el siseo y la bruma que queda."""
    n = int(.62*SR); t = np.arange(n)/SR; x = R.standard_normal((n, 2)); x = np.c_[x[:, 0]+.5*x[:, 1], x[:, 0]-.5*x[:, 1]]; x = signal.sosfilt(signal.butter(2, [2600, 12500], 'band', fs=SR, output='sos'), x, axis=0); e = np.minimum(1, t/.010)*np.where(t < .13, 1, np.exp(-(t-.13)/.085))+.10*np.minimum(1, t/.05)*np.exp(-t/.26); s = x*(e*lento(n, 40, .18))[:, None]
    return junta((panea(s, pan), 1.0, .012), (aire(.13, ((0, 520), (1, 260)), .8, .25, 1.4, ((0, pan),)), .34, 0), (modos([(410, .6, 16), (690, .4, 10)], .08, .25, 1800, pan), .16, 0))
def pop(f0=360, f1=880, dur=.11, pan=0.0): n = int(dur*SR); t = np.arange(n)/SR; f = f1+(f0-f1)*np.exp(-t/.016); return orilla(panea(np.sin(2*PI*np.cumsum(f)/SR)*np.exp(-t/.026)*np.minimum(1, t/.0015), pan), .0008, .02)
def bajo(f0=104, f1=52, dur=.32, pan=0.0): n = int(dur*SR); t = np.arange(n)/SR; f = f1+(f0-f1)*np.exp(-t/.035); return orilla(panea(np.sin(2*PI*np.cumsum(f)/SR)*np.exp(-t/.085)*np.minimum(1, t/.004), pan), .001, .04)
def hoja_papel(dur=.16, pan=0.0, f=2300): return junta((aire(dur, ((0, f*.7), (.4, f*1.25), (1, f*.8)), .75, .3, 1.5, ((0, pan),), aleteo=(.7, 26)), 1.0, 0), (granos(dur*.9, int(150*dur/.16), (1500, 6500), (.3, 1.2), .15, 1.4, ((0, pan),), .15), .55, 0))
def aleteo_papel(dur, pan, hz=15, f=((0, 1500), (.8, 2900), (1, 1800)), sube=.8, forma=2.2): return junta((aire(dur, f, .8, sube, forma, pan, aleteo=(.85, hz)), 1.0, 0), (granos(dur, int(420*dur), (1600, 6200), (.3, 1.1), sube, 1.5, pan, .2), .5, 0))
def seda(dur, pan, f=((0, 1700), (.55, 4300), (1, 2300)), sube=.55, forma=1.9): return junta((aire(dur, f, .75, sube, forma, pan, aleteo=(.38, 21)), 1.0, 0), (aire(dur, ((0, 420), (sube, 900), (1, 450)), .8, sube, forma, pan), .42, 0))
def petalos(dur, pan=((0, 0),), sube=.3, hz=17, cuantos=None): return junta((aire(dur, ((0, 650), (sube, 1500), (1, 700)), .95, sube, 1.7, pan, aleteo=(.6, hz)), 1.0, 0), (granos(dur, cuantos or int(520*dur), (900, 4200), (.5, 1.9), sube, 1.7, pan, .45), .42, 0))
def motor(dur, vol, hz, pan):
    """Camioncito de cuerda: golpecitos parejos con tic de latón."""
    n = int(dur*SR); y = np.zeros(n+4000); fase = np.cumsum(ruta(hz, n)*lento(n, 5, .05))/SR; ii = np.nonzero(np.diff(np.floor(fase)))[0]; v = np.arange(3600)/SR
    for j, i in enumerate(ii): a = R.uniform(.75, 1.05)*(1 if j % 2 else .78); z = a*(.8*np.sin(2*PI*131*v)*np.exp(-v/.020)+.6*np.sin(2*PI*287*v)*np.exp(-v/.012)+.28*np.sin(2*PI*(2150+120*(j % 2))*v)*np.exp(-v/.0022)+.16*np.sin(2*PI*3900*v)*np.exp(-v/.0013))*np.minimum(1, v/.0006); y[i:i+3600] += z
    return orilla(panea(y[:n]*ruta(vol, n), ruta(pan, n)), .05, .08)
def viento(dur, vol=((0, 0), (.15, 1), (.85, 1), (1, 0))): n = int(dur*SR); y = aire(dur, tuple((i/8, R.uniform(330, 760)) for i in range(9)), .85, .5, .001, ((0, -.2), (.5, .25), (1, -.1)), .16, lado=.9); y = signal.sosfilt(signal.butter(2, 1000, 'low', fs=SR, output='sos'), y, axis=0); return orilla(y*(ruta(vol, n)*lento(n, .9, .35))[:, None], .02, .02)

# ---------- notas: las campanitas siguen los acordes de la canción (cambian cada dos segundos y dan la vuelta cada doce) ----------
SEMI = dict(zip('C C# D D# E F F# G G# A A# B'.split(), range(12))); ACORDES = ('A C E G B', 'B F# G# C#', 'E B D# F#', 'E B D# F#', 'D B F# A', 'B D# E F#')
def notas(t, lo, hi):
    c = {SEMI[q] for q in ACORDES[int((musica(t+MAS)+.03-.43)//2) % 6].split()}; return [440*2**((m-69)/12) for m in range(40, 125) if m % 12 in c and lo <= 440*2**((m-69)/12) <= hi]
def brillo(t, cuantos=8, dur=.55, lo=1500, hi=4400, sube=True, pan=((0, -.5), (1, .5)), largo=.7, tipo='celesta'):
    """Lluvia de campanitas finas."""
    F = notas(t, lo, hi); y = np.zeros((int((dur+largo*1.7+.1)*SR), 2)); P = ruta(pan, max(2, cuantos))
    for i in range(cuantos):
        u = i/max(1, cuantos-1); j = int(round((u if sube else 1-u)*(len(F)-1)))+int(R.integers(-1, 2)); z = campana(F[int(np.clip(j, 0, len(F)-1))], largo*R.uniform(.7, 1.1), tipo, P[i], .8, .05)*(.5+.5*R.random())*(.65+.35*math.sin(PI*u)); k = int((dur*u**.85+R.uniform(0, .012))*SR); y[k:k+len(z)] += z[:len(y)-k]
    return y

# ---------- la mezcla ----------
AJUSTE = np.array([(0, -1.5), (14, -1), (17.2, -1.5), (17.8, -3), (18.5, -1.5), (22.4, -2), (24, -1), (33, -1.5), (36, 0), (43.9, 0), (44.6, -5.5), (47.8, -5.5), (48.3, -1), (50, 1.5), (52.4, 2), (57, 3), (62, 3.5), (69.9, 3), (70.6, -1.5), (72, -1.5)]).T    # donde la canción trae más agudos los efectos suben, y donde está calladita bajan
SECO = np.zeros((N+COLA, 2)); ECO = np.zeros((N+COLA, 2)); EVENTOS = []; CANCION = None
def pon(t, x, db, eco=.22, nombre='', ancla=0.0):
    """Coloca un sonido en el instante t (ancla = cuánto antes empieza). db = volumen contra el de la canción en ese momento."""
    t = t+MAS; v = vid(t); a = nivel(x); L = CANCION(v); g = 10**((L+db+float(np.interp(musica(t), *AJUSTE))-a)/20); i = int(round((v-ancla)*SR)); y = x*g
    if i < 0: y = y[-i:]; i = 0
    m = min(len(y), len(SECO)-i); SECO[i:i+m] += y[:m]; ECO[i:i+m] += y[:m]*eco; EVENTOS.append(dict(t=round(v, 3), dur=round(len(x)/SR, 2), db=db, nombre=nombre))
X = lambda x: (x/1080*2-1)*.62                                                                # lugar en pantalla -> lugar en el estéreo
VEN = {21: (205, 306), 7: (540, 306), 15: (875, 306), 9: (205, 640), 12: (540, 640), 22: (875, 640), 18: (205, 978), 23: (540, 978), 4: (875, 978)}

def fachada():
    pon(1.0, viento(9.4, ((0, .9), (.08, 1), (.78, 1), (1, 0))), -28, .1, 'viento', 1.0)
    for j, n in enumerate((4, 7, 9, 12, 15, 18)):                                             # seis ventanas, una por pulso, cada una un poco más aguda
        t = (.43, .76, 1.10, 1.43, 1.76, 2.10)[j]; p = X(VEN[n][0]); F = notas(t, 1000, 2700); pon(t, junta((madera(1.0+.07*j, p), 1, 0), (cerrojo(p), .30, 0), (aire(.26, ((0, 900), (.4, 2100), (1, 1200)), .8, .3, 1.6, ((0, p),)), .22, 0), (granos(.42, 90, sube=.2, pan=((0, p),), regado=.12), .16, .10)), -13.5, .24, f'ventana {n}'); pon(t, campana(F[min(j+(j > 2), len(F)-1)], .9, 'celesta', p*.8), -20, .5, 'campanita')
    pon(2.12, aire(.90, ((0, 420), (.5, 1500), (1, 600)), .9, .48, 2.0, ((0, .1), (1, -.45))), -16, .2, 'acercamiento', .44)
    for t, n in ((2.43, 21), (4.43, 22), (12.43, 23)): p = X(540+.35*(VEN[n][0]-540)); pon(t, junta((madera(.86, p, 1.2), 1, 0), (cerrojo(p), .36, 0), (aire(.34, ((0, 700), (.4, 1700), (1, 900)), .9, .3, 1.6, ((0, p),)), .26, 0), (granos(.6, 170, sube=.15, pan=((0, p),), regado=.2), .2, .12)), -12.5, .24, f'ventana {n}'); pon(t+.02, junta(*[(campana(f, 1.3, 'celesta', p), .8, .055*i) for i, f in enumerate(notas(t, 1150, 2700)[:3])]), -20, .5, 'campanita')
    pon(4.17, aire(.80, ((0, 480), (.5, 2100), (1, 620)), .9, .5, 2.0, ((0, -.6), (1, .6))), -15, .2, 'paneo', .39); pon(12.17, aire(.80, ((0, 480), (.5, 2000), (1, 620)), .9, .5, 2.0, ((0, .6), (1, -.1))), -15, .2, 'paneo', .39)
    pon(13.98, aire(1.05, ((0, 1500), (.5, 900), (1, 420)), 1.0, .45, 1.9, ((0, 0),)), -17, .2, 'se aleja', .48)
    pon(14.42, junta((cerrojo(0), .55, 0), (madera(.62, 0, 1.5), 1, .04), (aire(.9, ((0, 260), (.5, 700), (1, 380)), 1.0, .4, 1.6), .35, .03), (cascabel(9, .10), .20, .06)), -12.5, .3, 'puerta 24 se abre'); pon(14.50, brillo(14.5, 6, .45, 1200, 3000, largo=.9), -21, .55, 'luz de adentro')
    pon(15.45, aire(1.35, ((0, 380), (.5, 1350), (1, 420)), 1.05, .5, 2.2), -16, .3, 'entra', .66)
def gracias():
    for t, d in ((16.74, -11.5), (17.74, -11.5)): pon(t, disparo(.12), d, .30, 'spray'); pon(t+.10, granos(.8, 260, (5500, 13500), (.3, 1.0), .15, 2.0, ((0, .1), (1, -.35)), .4), -25, .3, 'gotitas'); pon(t+.05, junta(*[(pop(R.uniform(260, 380), R.uniform(420, 640), .09, .1), .7, .07*i+R.uniform(0, .03)) for i in range(4)]), -24, .1, 'líquido')
    pon(18.10, aire(1.7, ((0, 3200), (.5, 6400), (1, 4200)), .7, .5, 1.6, ((0, .4), (1, -.4)), .1), -24, .4, 'bruma forma Gracias', .75); pon(18.42, brillo(18.42, 9, .55, 1200, 4200, pan=((0, -.6), (1, .6)), largo=1.0), -19, .6, 'Gracias', .28)
    for t in (18.74, 19.07, 19.40): pon(t, aire(.34, ((0, 2600), (.4, 5200), (1, 3000)), .8, .3, 1.8, ((0, -.45), (1, .45))), -22, .3, 'renglón')
    pon(19.76, junta(*[(campana(f, 1.6, 'celesta', q), .8, .02*i) for i, (f, q) in enumerate(zip(notas(19.76, 620, 1700), (-.3, .3, 0, .2)))]), -18, .6, 'logo')
def nieve():
    pon(22.00, granos(2.9, 5000, (3200, 12500), (.35, 1.9), .32, 1.7, ((0, -.75), (.24, .6), (1, 0)), .42), -17, .28, 'las letras se vuelven nieve'); pon(22.04, granos(1.6, 900, (1100, 3600), (.7, 2.4), .36, 1.6, ((0, -.6), (.4, .5), (1, 0)), .4), -22.5, .2, 'nieve gruesa')
    pon(23.12, aire(2.75, ((0, 1500), (.42, 980), (1, 330)), 1.05, .42, 1.7), -17.5, .35, 'baja la cámara', 1.15); pon(23.43, brillo(23.43, 16, 1.0, 1500, 5000, False, ((0, -.7), (.5, .6), (1, -.2)), 1.0), -19, .65, 'copos se vuelven estrellas', .02)
def pueblo():
    pon(24.4, viento(6.4, ((0, 0), (.18, 1), (.8, 1), (1, 0))), -26, .1, 'viento', 1.6)
    for t in (24.43, 25.43, 26.43, 27.43): pon(t, cascabel(10, .08, R.uniform(-.4, .4)), -23, .5, 'cascabeles lejos'); pon(t+.333, cascabel(6, .06, R.uniform(-.4, .4)), -27, .5, 'cascabeles lejos')
    for t in (24.43, 24.92, 25.42, 26.43, 27.10): pon(t, granos(.55, 260, (4200, 12000), (.35, 1.4), .3, 1.6, ((0, -.4), (1, .4)), .25), -25, .4, 'letras como nieve')
    pon(26.43, brillo(26.43, 9, .5, 1000, 3600, largo=1.1), -19, .6, 'se prende el carrusel', .10); [pon(t, campana(notas(t, 1300, 3000)[i % 3+1], .8, 'celesta', .25), -24, .6, 'caja de música') for i, t in enumerate((26.76, 27.10, 27.43, 27.76))]
    pon(28.45, aleteo_papel(1.75, ((0, -.35), (.55, -.5), (.80, .05), (1, .85)), 12), -14, .2, 'la carta viene volando', 1.38); pon(28.47, aire(.98, ((0, 420), (.5, 1550), (1, 600)), .95, .5, 2.0, ((0, -.5), (.45, -.1), (1, .9))), -15, .22, 'la carta pasa frente al lente', .48)
def libro():
    pon(30.00, hoja_papel(.13, -.4, 1500), -21, .2, 'una carta cae en la mesa'); pon(30.88, hoja_papel(.13, .4, 1600), -22, .2, 'otra carta cae en la mesa')
    pon(28.78, junta((aire(.62, ((0, 500), (.5, 1500), (1, 700)), 1.0, .5, 1.7), .8, 0), (granos(.6, 420, (1300, 5600), (.35, 1.5), .5, 1.4, regado=.5), .6, 0), (madera(.70, 0, 1.2), .55, .33), (hoja_papel(.12, 0, 1700), .55, .33)), -13.5, .25, 'se abre el libro', .24)
    pon(28.78, brillo(28.78, 6, .4, 1200, 3200, largo=.9), -22, .55, 'aparece el frasco')
    pon(30.43, junta((aire(.66, ((0, 600), (.45, 2000), (1, 800)), .95, .45, 1.7, ((0, .2), (1, -.2))), .8, 0), (granos(.62, 460, (1300, 6000), (.35, 1.5), .45, 1.4, regado=.5), .65, 0), (madera(.82, 0, 1.1), .5, .30), (hoja_papel(.12, 0, 2000), .55, .30)), -13.5, .25, 'pasa la hoja', .20); [pon(t, hoja_papel(.08, p, 2700), -21, .25, 'casitas de papel') for t, p in ((30.76, -.4), (30.90, .1), (31.08, .4), (31.25, -.1))]
    pon(32.36, aire(1.0, ((0, 420), (.75, 1900), (1, 1300)), .95, .74, 2.0), -16, .3, 'entra a la luna', .72)
    for t in (29.42, 29.75, 30.75, 31.08): pon(t, hoja_papel(.07, R.uniform(-.3, .3), 3100), -26, .2, 'letras de papel')
def esferas():
    for i, (t, p) in enumerate(((32.43, 0), (33.76, 0), (34.76, 0), (35.76, 0))): F = notas(t, 1150, 3100); pon(t, junta((campana(F[(1, 2, 0, 3)[i] % len(F)], 1.7, 'cristal', p-.1), 1, 0), (campana(F[(3, 4, 2, 5)[i] % len(F)], 1.2, 'cristal', p+.25), .45, .085)), -16.5, .55, 'cristal')
    for t in (33.44, 34.44, 35.44): pon(t, aire(.92, ((0, 450), (.5, 1700), (1, 520)), .95, .5, 2.1, ((0, .65), (1, -.65))), -16.5, .25, 'paneo entre esferas', .46); pon(t, junta((cascabel(5, .08, .5), .5, 0), (granos(.6, 120, (3500, 9000), (.5, 1.6), .3, 1.5, ((0, .6), (1, -.6)), .2), .5, .05)), -25, .4, 'ramas')
    for t in (32.42, 32.92, 33.76, 35.0, 35.42): pon(t, campana(notas(t, 2300, 4300)[int(R.integers(2))], .5, 'cristal', R.uniform(-.4, .4)), -26, .5, 'letras que cuelgan')
    pon(36.30, aire(.85, ((0, 1500), (.7, 800), (1, 300)), 1.0, .72, 2.0), -14.5, .25, 'entra a la rosa', .60)
def flor():
    for i, t in enumerate((36.43, 37.44, 38.43, 39.42)): F = notas(t, 560, 1700); pon(t, petalos(1.0+.1*i, ((0, -.35), (1, .35)) if i % 2 else ((0, .35), (1, -.35)), .24), -15, .3, 'se abren pétalos', .10); pon(t, bajo(92, 50, .34), -17, .1, 'cuerpo'); pon(t, junta(*[(campana(f, 1.4, 'celesta', q*.4), .75, .062*j) for j, (f, q) in enumerate(zip(F[i % 2:i % 2+3], (-1, 0, 1)))]), -20, .6, 'florece')
    pon(39.50, brillo(39.50, 8, .5, 900, 3800, largo=1.2, tipo='cristal'), -17.5, .6, 'sale el perfume'); pon(39.92, campana(notas(39.92, 2300, 3300)[0], 1.1, 'cristal', .1), -20, .6, 'tapón de cristal')
    pon(40.33, seda(.80, ((0, .9), (.6, .1), (1, -.8))), -12.5, .25, 'el listón cruza', .55)
def liston():
    pon(41.08, seda(1.05, ((0, .9), (.55, .5), (1, -.1)), sube=.62), -14, .25, 'primer listón', .66); pon(41.42, granos(.16, 90, (2200, 7200), (.4, 1.2), .2, 1.4, regado=.2), -20, .2, 'se ajusta'); pon(41.76, seda(1.05, ((0, -.9), (.55, -.4), (1, 0)), sube=.62), -14, .25, 'segundo listón', .66); pon(42.10, granos(.16, 90, (2200, 7200), (.4, 1.2), .2, 1.4, regado=.2), -20, .2, 'se ajusta')
    for t, p in ((42.43, -.25), (42.60, .25)): pon(t, junta((seda(.30, ((0, p*.3), (1, p)), sube=.35), 1, 0), (pop(240, 420, .08, p), .32, .05)), -15.5, .25, 'oreja del moño', .05)
    pon(43.43, junta((aire(.16, ((0, 1200), (.7, 3300), (1, 2600)), .5, .7, 1.4, aleteo=(.5, 46)), .7, 0), (pop(210, 330, .10), .8, .12), (campana(notas(43.43, 1400, 2400)[0], 1.1, 'celesta'), .5, .13)), -15, .35, 'se aprieta el moño', .10)
    pon(43.72, seda(1.55, ((0, 0), (.35, -.75), (1, .7)), ((0, 1300), (.5, 3200), (1, 1900)), .55, 1.6), -15.5, .3, 'dibuja la sonrisa', .85)
def cartas():
    pon(47.0, aleteo_papel(5.4, ((0, -.6), (.25, .6), (.5, -.5), (.75, .4), (1, -.2)), 11, ((0, 1500), (.5, 2300), (1, 1600)), .3, 1.0), -24, .4, 'vuelan cartas', 2.5)
    for j, t in enumerate((44.76, 45.10, 45.43, 45.76, 46.10, 46.43)): p = (0, -.35, .35, -.6, .6, .1)[j]; F = notas(t, 900, 2500); pon(t, junta((hoja_papel(.15, p, 1900+120*j), 1, 0), (pop(300, 520, .07, p), .3, .01)), -14.5, .3, 'carta que llega'); pon(t, campana(F[j % len(F)], .8, 'celesta', p), -21, .55, 'campanita')
    for m in (0, 1):
        for j in range(12): p = .7*math.sin(2*PI/12*j); pon(46.86+.062*j+.74*m, hoja_papel(.055, p, 2500+90*j), -29, .3, 'una solapa platica')
    for t, q in ((47.43, -.15), (47.76, .15)): F = notas(t, 900, 1900); pon(t, campana(F[int(q > 0)+1], 1.0, 'celesta', q), -22, .6, 'se va dibujando la sonrisa')
    pon(48.43, junta((aire(.7, ((0, 500), (.35, 1300), (1, 700)), 1.0, .3, 1.6), .5, 0), *[(campana(f, 1.4, 'celesta', q), .8, .07*i) for i, (f, q) in enumerate(zip(notas(48.43, 900, 2500)[:4], (-.3, .1, .3, 0)))]), -16, .55, 'sonríe')
    pon(48.45, pop(290, 770, .10, -.1), -17.5, .35, 'despierta')
    for j in range(12): p = .75*math.sin(2.4*j); pon(48.46+.024*j, junta((hoja_papel(.075, p, 2300+95*j), 1, 0), (pop(380+26*j, 690+40*j, .06, p), .30, 0)), -24.5, .3, 'se abre una solapa')
    pon(50.36, aire(.95, ((0, 420), (.6, 1150), (1, 640)), 1.1, .6, 2.0), -21, .3, 'se acerca la cámara', .57)
    F = notas(50.77, 1300, 3300); pon(50.77, junta((campana(F[-1], 1.2, 'cristal', .24), 1, 0), (campana(F[-3], 1.0, 'celesta', .12), .55, .045), (pop(620, 1020, .06, .2), .5, 0)), -13.5, .6, 'guiño'); pon(51.62, pop(540, 760, .05, .2), -25, .35, 'abre el ojo')
    pon(52.24, aire(1.25, ((0, 380), (.7, 1500), (1, 2600)), 1.15, .74, 2.0), -15, .35, 'entra a la nube', .92)
def camion():
    pon(52.6, viento(8.2, ((0, 0), (.12, 1), (.88, 1), (1, 0))), -28, .1, 'viento', .2); pon(53.6, motor(6.2, ((0, 0), (.12, .7), (.28, 1), (.84, .9), (.92, .45), (.965, 0), (1, 0)), ((0, 9.5), (.25, 13), (.84, 12.5), (.92, 9.5), (1, 5)), ((0, -.45), (.25, 0), (1, .05))), -17.5, .12, 'camioncito', 1.2)
    for t, d, f in ((52.43, -18, 7), (53.43, -17, 10), (53.76, -20, 6), (54.42, -14.5, 15), (55.08, -20, 6), (55.76, -18.5, 8), (56.42, -15, 14), (57.10, -20, 6)): pon(t, cascabel(f, .08, .1), d, .35, 'cascabeles del camión')
    for t, d in ((52.79, -20), (53.79, -18), (54.05, -21), (54.82, -15), (55.33, -21), (56.10, -18.5), (56.83, -15.5), (57.35, -21)): pon(t, junta((bajo(120, 64, .2), .8, 0), (madera(.9, .05, .8), .5, 0), (granos(.3, 160, (1800, 7000), (.4, 1.6), .1, 1.8, regado=.3), .45, .01), (cascabel(7, .07, .1), .35, .01)), d, .2, 'cae en la nieve')
    pon(58.02, junta((aire(.72, ((0, 2600), (.35, 1900), (1, 700)), 1.0, .3, 1.5, ((0, -.1), (1, .3))), .7, 0), (granos(.72, 1100, (1400, 7800), (.4, 1.9), .25, 1.4, ((0, -.1), (1, .3)), .35), .8, 0)), -15, .2, 'frena en la nieve', .28)
    pon(58.45, junta((pop(230, 640, .13), 1, 0), (madera(1.15, -.15, .8), .55, .005), (cascabel(12, .09, -.1), .30, .02)), -12.5, .3, 'se abre la tapa'); pon(58.49, brillo(58.49, 12, .6, 900, 4200, largo=1.1), -15.5, .55, 'sorpresa'); pon(58.52, petalos(1.2, ((0, 0), (.4, -.3), (1, .35)), .12, 15, 700), -18, .3, 'primeros pétalos', .06)
    for i, t in enumerate((58.75, 58.83, 58.91)): pon(t, campana(notas(t, 1300, 2700)[i], .9, 'cristal', (-.3, 0, .3)[i]), -18, .55, 'frasquito')
    pon(60.36, petalos(1.15, ((0, -.1), (.6, .3), (1, 0)), .78, 19, 900), -11.5, .25, 'pétalos hacia el lente', .90)
def arbol():
    pon(52.52, petalos(.95, ((0, 0), (1, .5)), .12, 15, 700), -13, .3, 'se van los pétalos', .10)
    for i in range(6):
        t = 52.43+i; p = (-.2, .2, -.15, .15, -.1, 0)[i]; pon(t, junta((granos(.62, 620, (2300, 9500), (.4, 1.7), .16, 1.9, ((0, -p*2), (1, p*2)), .4), 1, 0), (aire(.5, ((0, 700), (.3, 2300), (1, 1100)), 1.0, .25, 1.7, ((0, -p), (1, p))), .6, 0), (cascabel(7, .07, p), .22, .03)), -13.5, .25, f'crece un nivel {i+1}', .03); pon(t, bajo(100+6*i, 54+3*i, .30), -15, .1, 'cuerpo'); F = notas(t, 700, 3200); pon(t, campana(F[min(i, len(F)-1)], 1.5, 'celesta', p), -17.5, .55, 'nota que sube')
        for d, q in ((.333, -.4), (.667, .4)): G = notas(t+d, 1500, 3700); pon(t+d, campana(G[(i+int(d > .5)) % len(G)], .8, 'cristal', q), -21.5, .5, 'adorno')
    pon(57.55, seda(1.95, ((0, -.7), (.25, .7), (.5, -.6), (.75, .6), (1, 0)), ((0, 1500), (.6, 3600), (1, 2600)), .62, 1.4), -17, .3, 'guirnalda', 1.1); pon(59.5, motor(8.6, ((0, 0), (.1, .7), (.5, 1), (.9, .7), (1, 0)), ((0, 9), (1, 9)), ((0, .5), (.14, -.5), (.3, .5), (.46, -.5), (.62, .5), (.78, -.5), (1, .4))), -28, .15, 'camioncito de cuerda', 4.0)
    pon(58.43, junta((brillo(58.43, 14, .42, 1200, 5200, largo=1.3), 1, 0), *[(campana(f, 2.2, 'bronce', q), .34, 0) for f, q in zip(notas(58.43, 480, 1300), (-.4, .4, -.2, .2))]), -14, .65, 'se prende la estrella'); pon(58.43, cascabel(12, .10), -18, .4, 'cascabeles')
    pon(60.42, junta((bajo(130, 58, .28), .5, 0), (pop(260, 520, .10), .35, 0), (petalos(1.5, ((0, 0), (.4, -.4), (1, .4)), .10, 16, 1100), 1, 0)), -12.5, .3, 'lluvia de pétalos'); pon(60.42, cascabel(16, .11), -15.5, .4, 'cascabeles'); pon(60.44, brillo(60.44, 11, .45, 900, 4300, largo=1.2), -16.5, .6, 'Feliz Navidad'); pon(60.76, cascabel(9, .08, .2), -19, .4, 'cascabeles')
    pon(62.40, cascabel(12, .10), -17, .4, 'cascabeles'); pon(62.42, junta(*[(campana(f, 1.8, 'celesta', q), .8, .06*i) for i, (f, q) in enumerate(zip(notas(62.42, 900, 2300), (-.4, 0, .4, .2)))]), -18, .6, 'Con cariño'); pon(62.76, junta(*[(campana(f, 2.0, 'celesta', q), .8, .02*i) for i, (f, q) in enumerate(zip(notas(62.76, 620, 1700), (-.3, .3, 0, .2)))]), -17, .6, 'logo')
def regreso():
    pon(65.10, aire(1.6, ((0, 420), (.45, 1400), (1, 460)), 1.05, .48, 2.0), -14.5, .3, 'sale por la puerta', .74); pon(69.0, viento(7.0, ((0, 0), (.12, .9), (.9, .9), (1, .9))), -28, .1, 'viento', 4.0)
    pon(65.92, junta((portazo(0), 1, 0), (cerrojo(0), .28, .012), (cascabel(14, .10), .22, .015), (granos(.9, 620, (1800, 9000), (.4, 1.9), .12, 1.9, regado=.45), .30, .05)), -11.5, .28, 'portazo')
    for j, (n, t) in enumerate(zip((23, 22, 21, 18, 15, 12, 9, 7, 4), (66.40, 66.75, 66.93, 67.07, 67.24, 67.40, 67.74, 67.93, 68.39))): p = X(VEN[n][0]); pon(t, junta((madera(1.25-.05*j, p, 1.1), 1, 0), (cerrojo(p), .32, .004), (granos(.4, 110, sube=.15, pan=((0, p),), regado=.15), .16, .04)), -12.5, .24, f'cierra {n}')
    for t, x, d in ((68.39, 540, -14), (69.08, 205, -16), (69.38, 875, -16), (69.72, 540, -16), (69.90, 540, -15), (70.76, 875, -15)): p = X(x); pon(t, junta((bajo(110, 58, .24, p), .55, 0), (granos(.75, 520, (2300, 9800), (.4, 1.9), .12, 1.9, ((0, p),), .3), 1, .01), (aire(.4, ((0, 1500), (.3, 1000), (1, 500)), 1.0, .2, 1.7, ((0, p),)), .5, 0)), d, .25, 'cae nieve')

def sala_ir():
    """Eco de un cuarto con madera y telas: los agudos se apagan antes."""
    n = int(1.5*SR); t = np.arange(n)/SR; y = np.zeros((n, 2))
    for lo, hi, rt, g in ((250, 700, 1.15, .8), (700, 2000, 1.25, 1), (2000, 5000, .95, .85), (5000, 11000, .55, .6)): x = signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), np.random.default_rng(int(lo)).standard_normal((n, 2)), axis=0); y += g*x/np.sqrt((x**2).mean())*np.exp(-6.9*t/rt)[:, None]
    y *= np.minimum(1, t/.012)[:, None]; y = np.r_[np.zeros((int(.016*SR), 2)), y]; return y/np.sqrt((y**2).sum(0).mean())
def pico_real(x): return 20*np.log10(max(np.abs(signal.resample_poly(x[:, c], 4, 1)).max() for c in (0, 1))+1e-9)
def limita(x, techo=-1.0, antes=.004, suelta=.09):
    """Freno suave para que nada truene."""
    p = np.abs(signal.resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); lim = 10**(techo/20); g = np.minimum(1, lim/np.maximum(p, 1e-9)); n = int(antes*SR); g = minimum_filter1d(g, 2*n+1, mode='nearest'); a = math.exp(-1/(suelta*SR)); s = np.empty_like(g); v = 1.0
    if g.min() >= 1: return x, 0.0
    for i, q in enumerate(g): v = q if q < v else q+(v-q)*a; s[i] = v
    w = np.hanning(2*n+1); s = signal.fftconvolve(np.pad(s, n, mode='edge'), w/w.sum(), 'valid'); return x*np.minimum(s, 1)[:, None], 20*math.log10(s.min())
def lufs(x):
    p = potencia(x, 400)[int(.2*SR):-int(.2*SR):int(.1*SR)]; L = 10*np.log10(p+1e-12)-.691; q = p[L > -70]; r = 10*np.log10(q.mean())-.691-10; q = p[(L > -70) & (L > r)]; return 10*np.log10(q.mean())-.691

def une(c):
    """Corta y pega la canción donde dice reloj.CORTES: se salta seis segundos en los testimonios y repite una frase en el sol y otra en el camioncito."""
    o, i = [], 0
    for sale, entra, cruza in CORTES: a, b, n = int(round(sale*SR)), int(round(entra*SR)), int(cruza*SR); u = np.linspace(0, 1, n)[:, None]; o += [c[i:a], c[a:a+n]*np.sqrt(1-u)+c[b:b+n]*np.sqrt(u)]; i = b+n
    return np.concatenate(o+[c[i:]])

if __name__ == '__main__':
    c, sr = sf.read(sys.argv[1], always_2d=True); assert sr == SR; c = une(c)[:N]*10**(-1.9/20); k = int(.03*SR); c[-k:] *= np.linspace(1, 0, k)[:, None]                   # la canción baja 1.9 dB para dar lugar a los efectos
    P = potencia(c, 1600); LC = 10*np.log10(P+1e-12)-.691; LC = np.maximum(LC, np.percentile(LC, 20)); CANCION = lambda t: float(LC[int(np.clip(t*SR, 0, N-1))])
    sal = sys.argv[2].rstrip('/'); PARTES = (fachada, gracias, nieve, pueblo, libro, esferas, flor, liston, cartas, camion, arbol, regreso)
    def arma():
        global MAS; SECO[:] = 0; ECO[:] = 0; EVENTOS.clear()
        for f in PARTES: MAS = 2*OTRA if f in (arbol, regreso) else 0.0; f()
        e = signal.fftconvolve(ECO, sala_ir(), axes=0)[:len(SECO)]; fx = signal.sosfilt(signal.butter(2, 45, 'high', fs=SR, output='sos'), SECO+e*.9, axis=0); fx[:COLA] += fx[N:N+COLA]; return fx[:N]                # lo que resuena al final entra al principio: el loop no se corta
    fx = arma(); mz, red = limita(c+fx); sf.write(f'{sal}/efectos.wav', fx, SR, subtype='PCM_24'); sf.write(f'{sal}/mezcla.wav', mz, SR, subtype='PCM_24'); json.dump(EVENTOS, open(f'{sal}/eventos.json', 'w'), ensure_ascii=False, indent=0)
    R = np.random.default_rng(2026); AJUSTE[1] *= .5; m = float(np.median(LC)); CANCION = lambda t: m+.35*(float(LC[int(np.clip(t*SR, 0, N-1))])-m)+2; so, _ = limita(arma(), -2.0); sf.write(f'{sal}/solo_efectos.wav', so, SR, subtype='PCM_24')      # para ponerle la canción desde Instagram: mismos efectos, volumen parejo
    print(f'canción {lufs(c):.1f} LUFS pico {pico_real(c):.1f} | efectos {lufs(fx):.1f} LUFS pico {pico_real(fx):.1f} | mezcla {lufs(mz):.1f} LUFS pico {pico_real(mz):.1f} dBTP, freno máx {red:.1f} dB | {len(EVENTOS)} sonidos | solos {lufs(so):.1f} LUFS pico {pico_real(so):.1f}')
