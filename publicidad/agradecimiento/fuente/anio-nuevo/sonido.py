"""Sonidos del video de Año Nuevo: olas, campanitas afinadas con la canción, brincos de luz, letras y fuegos artificiales.
No hay nada grabado: todo se fabrica con las herramientas de la película de Navidad (../pelicula/sonido/sonidos.py).
Uso: python sonido.py tramo.wav salida/     tramo.wav es la canción a partir del segundo 93.06 (44100 Hz); no se guarda en el repositorio.
Escribe efectos.wav, mezcla.wav (con la canción) y solo_efectos.wav (para ponerle la canción desde la app)."""
import os, sys, json, math, numpy as np, soundfile as sf
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, '../pelicula/sonido')]
import guion as G, sonidos as S
from sonidos import aire, granos, campana, junta, pop, bajo, petalos, orilla, nivel, potencia, limita, lufs, pico_real, SR, PI
NEG = G.NEGRA; N = int(round(SR*G.N/G.FPS)); COLA = 4*SR; AFINA = 2**(-13/1200)                                # AFINA: qué tan arriba o abajo de 440 está grabada la canción
SECO, CUARTO, LEJOS = [np.zeros((N+COLA, 2)) for _ in range(3)]; EVENTOS = []; VOL = None

# ---------- notas: los acordes de la canción duran dos negras y dan la vuelta cada dieciséis ----------
SEMI = dict(zip('C C# D D# E F F# G G# A A# B'.split(), range(12))); ACORDES = ('D F# A E', 'A E F# B', 'D F# A E', 'A E F# B', 'B D E A', 'A D E B', 'B D E A', 'A D E B')
def notas(b, lo, hi): c = {SEMI[q] for q in ACORDES[int((b+.02)//2) % 8].split()}; return [q for q in (AFINA*440*2**((m-69)/12) for m in range(40, 125) if m % 12 in c) if lo <= q <= hi]
def cerca(b, f): return min(notas(b, 100, 8000), key=lambda q: abs(math.log(q/f)))                        # la nota del acorde más cercana a f
def lluvia(b, cuantos, dur, lo, hi, sube=True, pan=((0, -.5), (1, .5)), largo=.9, tipo='celesta'):
    """Campanitas finas que suben o bajan por el acorde."""
    F = notas(b, lo, hi); y = np.zeros((int((dur+largo*1.7+.1)*SR), 2)); P = S.ruta(pan, max(2, cuantos))
    for i in range(cuantos): u = i/max(1, cuantos-1); j = int(round((u if sube else 1-u)*(len(F)-1)))+int(S.R.integers(-1, 2)); z = campana(F[int(np.clip(j, 0, len(F)-1))], largo*S.R.uniform(.7, 1.1), tipo, P[i], .8, .04)*(.5+.5*S.R.random())*(.6+.4*math.sin(PI*u)); k = int((dur*u**.9+S.R.uniform(0, .012))*SR); y[k:k+len(z)] += z[:len(y)-k]
    return y
def acorde(b, F, dur, tipo='celesta', abre=.4, rasgueo=.03): return junta(*[(campana(cerca(b, f), dur*(1-.06*i), tipo, abre*(-1)**i*(.35+.65*i/max(1, len(F)-1)), .8, .05), 1-.10*i, rasgueo*i) for i, f in enumerate(F)])
def alreves(x, dur): return orilla(x[:int(dur*SR)][::-1], .35*dur, .006)

# ---------- poner cada sonido en su golpe ----------
def pon(b, x, db, eco=.3, lejos=0.0, antes=0.0, nombre=''):
    """b: negra en que suena; antes: segundos que se adelanta; db: volumen contra el de la canción en ese momento; eco: cuarto suave; lejos: rebote de la bahía."""
    t = b*NEG; y = x*10**((VOL(t)+db-nivel(x))/20); i = int(round((t-antes)*SR)); EVENTOS.append(dict(b=round(b, 2), t=round(t, 2), db=db, dur=round(len(x)/SR, 2), nombre=nombre))
    if i < 0: y = y[-i:]; i = 0
    m = min(len(y), len(SECO)-i); SECO[i:i+m] += y[:m]; CUARTO[i:i+m] += y[:m]*eco; LEJOS[i:i+m] += y[:m]*lejos
def lado(P, b): return float(np.clip((G.proyecta(np.asarray(P, float)[None], G.K(b))[0][0]/G.W*2-1)*.62, -.8, .8))
def pluma(b, db=-24.5, a=.42): pon(b, junta((aire(1.0, ((0, 2300), (.35, 4700), (1, 3300)), .75, .35, 1.7, ((0, -a), (1, a))), 1, 0), (granos(1.0, 240, (5200, 12500), (.35, 1.3), .4, 1.3, ((0, -a), (1, a)), .10), .55, .02)), db, .35, nombre='se escribe un renglón')
def polvo(b, db=-20.5): pon(b, junta((granos(1.5, 1500, (3000, 10500), (.4, 1.7), .34, 1.5, ((0, -.5), (1, .5)), .35), 1, 0), (aire(1.4, ((0, 1300), (.4, 2800), (1, 1700)), .9, .4, 1.8, ((0, -.4), (1, .4))), .55, 0)), db, .35, antes=.45, nombre='la frase se vuelve polvo')

def mar():
    for i in range(12): p = .5*(-1)**i; pon(3.9*i-.8, junta((aire(5.4, ((0, 300), (.42, 640), (1, 280)), 1.1, .42, 1.3, ((0, p), (1, -p*.6))), 1, 0), (aire(4.2, ((0, 1700), (.4, 3000), (1, 1500)), .9, .42, 1.9, ((0, p), (1, -p*.6))), .20, .7)), -25.5, .12, nombre='olita')
def estrella():
    pon(.02, acorde(0, (1175, 1760, 2349), 1.5, 'celesta', .4, .05), -18.5, .6, nombre='la estrella')
    pon(0, granos(3.75, 520, (5200, 13000), (.4, 2.0), .72, 1.0, ((0, -.6), (1, .72)), .14), -24.5, .4, nombre='la estrella va por los hilos')
    for i, (b, f) in enumerate(((1.0, 1480), (1.66, 1760), (2.33, 2217), (3.0, 2637), (3.66, 2960))): pon(b, campana(cerca(b, f), .9, 'celesta', -.4+.28*i, .8, .03), -22.5, .7, nombre='campanita')
    pluma(.66)
    pon(6, aire(2.15, ((0, 4200), (.55, 2100), (1, 620)), .85, .74, 1.9, ((0, .70), (.55, .74), (1, .05))), -15.5, .3, antes=2.02, nombre='la estrella baja')
    pon(6, junta((granos(1.65, 1900, (2400, 9800), (.4, 1.7), .74, .8, ((0, 0), (1, 0)), .42), 1, 0), (aire(1.6, ((0, 700), (.75, 1900), (1, 2600)), .95, .76, 1.8), .55, 0)), -16.5, .25, antes=1.52, nombre='las letras se meten al frasco')
    pon(6, alreves(acorde(6, (659, 880, 1319), 1.6), 1.15), -18.5, .35, antes=1.15, nombre='toma vuelo')
def frasco():
    pon(6, junta((acorde(6, (440, 659, 880, 1319, 1760), 2.4, 'celesta', .45, .028), 1, 0), (campana(cerca(6, 2637), 1.6, 'cristal', .1, .7), .30, .04)), -11.5, .6, nombre='se enciende el frasco'); pon(6, junta((bajo(98, 52, .42), 1, 0), (aire(1.5, ((0, 260), (.16, 700), (1, 300)), 1.0, .16, 1.5), .7, 0)), -15, .3, nombre='cuerpo de la luz')
    pon(6.15, petalos(2.0, ((0, 0), (.3, .22), (.6, -.35), (1, .4)), .40, 13, 900), -18.5, .35, nombre='sube el aroma'); pon(6.72, lluvia(6.72, 13, 1.15, 1300, 4400, True, ((0, -.45), (1, .45)), 1.1), -19, .65, nombre='olería a ti')
    polvo(11.55)
def brincos():
    """Cada luz que llega a otro frasco es un recuerdo: aire en el brinco y una campanita al prender."""
    F = {1: 988, 2: 1175, 3: 1319, 4: 880, 5: 1175, 6: 1760, 7: 1319, 8: 1480, 9: 2349, 10: 1175, 11: 1760, 12: 2349, 13: 1760, 14: 2960}; juntos = {}
    for j in range(1, 15):
        f = G.FRASCOS[j]; b = f['enciende']; i = juntos.get(b, 0); juntos[b] = i+1; k = G.K(b); p, q = lado(G.interior(f['de'], k), b), lado(G.interior(j, k), b); fuerte = {12.0: -14, 13.0: -14.5}.get(b, -16.5-1.2*i-(1.5 if f['y'] > 12 else 0))
        pon(b, aire(1.02, ((0, 800), (.6, 2500), (1, 1700)), .85, .62, 2.2, ((0, p), (1, q))), -20.5-1.5*i, .3, antes=.80, nombre=f'brinca la luz al {j}')
        pon(b+.055*i, junta((campana(cerca(b, F[j]), 1.5, 'cristal' if j % 2 else 'celesta', q, .8), 1, 0), (campana(cerca(b, F[j]*1.5), 1.0, 'celesta', q*.6, .8), .38, .045)), fuerte, .55, nombre=f'se enciende el {j}')
    for j in range(15, len(G.FRASCOS)): b = G.FRASCOS[j]['enciende']; pon(b+S.R.uniform(0, .09), campana(S.R.choice(notas(b, 1700, 5000)), .7, 'celesta', S.R.uniform(-.5, .5), .7, .02), -25.5, .8, nombre='los de atrás')
    for b in (12, 13, 14): pluma(b)
    polvo(17.55)
def suben():
    pon(19.2, aire(5.2, ((0, 240), (.5, 560), (1, 420)), 1.0, .45, 1.4, ((0, -.3), (1, .3))), -21, .3, antes=2.2, nombre='suben los frascos')
    for j in (0, 1, 2, 3, 5, 6):                                                                                  # gotitas que caen cuando cada frasco sale del agua
        f = G.FRASCOS[j]; b = f['b0']+2.5+.33*(j % 4); p = lado(G.frasco(j, G.K(b))[0], b)
        pon(b, junta(*[(pop(S.R.uniform(520, 760), S.R.uniform(1150, 1900), .07, p+S.R.uniform(-.1, .1)), .9*.62**i, .21*i+S.R.uniform(0, .10)) for i in range(3)]), -24, .22, nombre='gotitas')
    for b in (18, 18.66, 19.66): pluma(b)
    pon(18.0, acorde(18, (440, 659, 880, 1319), 2.0, 'celesta', .4, .05), -18, .6, nombre='gracias'); polvo(23.55)
def pregunta():
    pon(24.0, junta((granos(7.0, 2600, (4200, 12500), (.5, 2.4), .80, 1.1, ((0, -.3), (.5, .35), (1, 0)), .5), 1, 0), (aire(7.0, ((0, 900), (.8, 3200), (1, 4200)), .7, .82, 1.5), .5, 0)), -22, .4, nombre='el polvo de oro sube a los hilos'); pluma(24); pluma(25, -23.5)
    for i, (b, f) in enumerate(((24, 587), (24.66, 740), (25, 988), (25.66, 1175), (26.33, 1319), (27, 1480), (27.66, 1760), (28.33, 1976), (29, 2349), (29.66, 2637))): pon(b, campana(cerca(b, f), 1.2, 'celesta', .45*math.sin(i*1.7), .8, .03), -21 if i in (0, 2) else -22.5, .7, nombre='campanita que sube')
    polvo(31.1); pon(32, alreves(acorde(32, (587, 880, 1175, 1760), 2.0), 1.7), -17, .4, antes=1.7, nombre='toma vuelo')
def fuegos():
    for i, c in enumerate(G.COHETES):
        b = c['b']; d = (1.55 if b < 36.5 else 1.2)*NEG; p = lado(c['p'], b); grande = c['tipo'] == 'sauce'; dura = G._T[c['tipo']][2]; v = {32.0: -11, 36.0: -10.5}.get(b, -14)
        pon(b, aire(d, ((0, 620), (.75, 2100), (1, 3000)), .45, .72, 1.6, ((0, p*.6), (1, p)), .10), -20.5, .2, .5, antes=d, nombre='sube un cohete')
        pon(b, junta((bajo(165, 70, .42, p), 1, 0), (aire(.55, ((0, 520), (.10, 300), (1, 150)), 1.0, .06, 1.5, ((0, p),)), .70, 0), (granos(.16, 420, (700, 4200), (.4, 1.6), .06, 1.8, ((0, p),), .15), .34, 0)), v, .1, .42, nombre='truena lejos')
        pon(b, granos(dura*1.1, int(620*dura), (2300, 9500), (.35, 1.8), .05, 1.7, ((0, p),), .34), -17.5 if grande else -19, .15, .35, nombre='chispas')
        if c['tipo'] == 'esfera': pon(b+1.35, granos(1.1, 420, (3200, 11000), (.3, 1.1), .45, 1.2, ((0, p),), .30), -21, .1, .5, antes=.3, nombre='chisporrotea')
        if grande: pon(b+.25, lluvia(b, 16, 2.3, 1500, 5200, False, ((0, p-.3), (1, p+.3)), 1.1), -20.5, .5, .4, nombre='cae la lluvia de oro')
def feliz():
    pon(32, junta((acorde(32, (294, 587, 880, 1175, 1480), 2.8, 'celesta', .5, .022), 1, 0), (campana(cerca(32, 587), 2.4, 'bronce', -.2, .7), .22, 0)), -12, .6, nombre='feliz año nuevo'); pon(32.05, lluvia(32, 13, .55, 1200, 4800, True, ((0, -.55), (1, .55)), 1.2), -16.5, .6, nombre='feliz año nuevo'); pluma(34.66, -23.5)
    pon(35.6, lluvia(36, 15, 1.6, 1300, 4700, True, ((0, 0), (.4, -.4), (1, .45)), 1.1), -19, .65, nombre='se dibuja el logo'); pon(36, acorde(36, (294, 440, 659, 880, 1480), 3.0, 'celesta', .45, .035), -13.5, .65, nombre='el logo')
    pon(40.5, acorde(40.5, (1175, 1760, 2349), 1.8, 'celesta', .4, .16), -19, .8, nombre='último brillo')

def resuena(dur, bandas, espera, rebotes=()):
    n = int(dur*SR); t = np.arange(n)/SR; y = np.zeros((n, 2))
    for lo, hi, rt, g in bandas: x = signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), np.random.default_rng(int(lo+hi)).standard_normal((n, 2)), axis=0); y += g*x/np.sqrt((x**2).mean())*np.exp(-6.9*t/rt)[:, None]
    y *= np.minimum(1, t/.03)[:, None]; y = np.r_[np.zeros((int(espera*SR), 2)), y]; z = y.copy()
    for s, a in rebotes: i = int(s*SR); z[i:] += a*y[:len(y)-i, ::-1]
    return z/np.sqrt((z**2).sum(0).mean())
def arma():
    for A in (SECO, CUARTO, LEJOS): A[:] = 0
    EVENTOS.clear(); S.R = np.random.default_rng(2027)
    for f in (mar, estrella, frasco, brincos, suben, pregunta, fuegos, feliz): f()
    c = signal.fftconvolve(CUARTO, resuena(2.8, ((250, 700, 1.7, .55), (700, 2000, 2.1, 1), (2000, 5000, 1.6, .8), (5000, 11000, .9, .4)), .022), axes=0)[:len(SECO)]
    l = signal.fftconvolve(LEJOS, resuena(2.6, ((110, 260, .9, .45), (260, 700, 1.5, 1), (700, 1800, 1.3, .7), (1800, 5000, .7, .3)), .06, ((.33, .45), (.62, .22))), axes=0)[:len(SECO)]
    x = signal.sosfilt(signal.butter(2, 42, 'high', fs=SR, output='sos'), SECO+.9*c+.9*l, axis=0)[:N]; x = signal.sosfilt(signal.butter(1, 9000, 'low', fs=SR, output='sos'), x, axis=0); k = int(.45*SR); x[-k:] *= (.5+.5*np.cos(PI*np.arange(k)/k))[:, None]; return x

if __name__ == '__main__':
    c, sr = sf.read(sys.argv[1], always_2d=True); assert sr == SR and len(c) >= N, (sr, len(c)); sal = sys.argv[2].rstrip('/'); os.makedirs(sal, exist_ok=True)
    c = c[:N]*10**(float(os.environ.get('CANCION_DB', '0'))/20); k = int(.008*SR); c[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.8*SR); c[-k:] *= (.5+.5*np.cos(PI*np.arange(k)/k))[:, None]
    L = 10*np.log10(potencia(c, 1600)+1e-12)-.691; L = np.maximum(L, np.percentile(L, 20)); VOL = lambda t: float(L[int(np.clip(t*SR, 0, N-1))])
    fx = arma(); q = 10**((-14.3-lufs(c+fx))/20); mz, red = limita((c+fx)*q); sf.write(f'{sal}/cancion.wav', c, SR, subtype='PCM_24'); sf.write(f'{sal}/efectos.wav', fx, SR, subtype='PCM_24'); sf.write(f'{sal}/mezcla.wav', mz, SR, subtype='PCM_24'); json.dump(EVENTOS, open(f'{sal}/eventos.json', 'w'), ensure_ascii=False, indent=0)
    m = float(np.median(L)); VOL = lambda t: m+.35*(float(L[int(np.clip(t*SR, 0, N-1))])-m)+2; so = arma(); so, _ = limita(so*10**((-23-lufs(so))/20), -2.0); sf.write(f'{sal}/solo_efectos.wav', so, SR, subtype='PCM_24')
    print(f'canción {lufs(c):.1f} LUFS pico {pico_real(c):.1f} | efectos {lufs(fx):.1f} pico {pico_real(fx):.1f} | mezcla {lufs(mz):.1f} LUFS pico {pico_real(mz):.1f}, freno {red:.1f} dB | {len(EVENTOS)} sonidos | solos {lufs(so):.1f} LUFS pico {pico_real(so):.1f}')
