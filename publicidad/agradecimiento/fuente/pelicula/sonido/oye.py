# ¿Se alcanza a oír cada efecto debajo de la canción? Compara por bandas del oído (Bark) lo que tapa la música.
import json, numpy as np, soundfile as sf; from scipy import signal
fx, sr = sf.read('sal/efectos.wav'); mz, _ = sf.read('sal/mezcla.wav'); E = json.load(open('sal/eventos.json')); mu = mz-fx
B = np.array([20, 100, 200, 300, 400, 510, 630, 770, 920, 1080, 1270, 1480, 1720, 2000, 2320, 2700, 3150, 3700, 4400, 5300, 6400, 7700, 9500, 12000, 15500]); n, h = 2048, 512
def P(x): F, t, Z = signal.stft(x.T, sr, nperseg=n, noverlap=n-h); p = (np.abs(Z)**2).sum(0); return np.array([p[(F >= a) & (F < b)].sum(0) for a, b in zip(B[:-1], B[1:])]), t
Pf, t = P(fx); Pm, _ = P(mu); z = np.arange(24); D = z[:, None]-z[None]; S = 10**(np.where(D >= 0, -10*D, 25*D)/10.); T = (S@Pm)*10**(-(9+.25*z[:, None])/10)                 # umbral: esparcido y 9 a 15 dB abajo
c = .5*(B[1:]+B[:-1])/1000; ATH = 3.64*c**-.8-6.5*np.exp(-.6*(c-3.3)**2)+1e-3*c**4; ref = 10*np.log10(Pm.sum(0).mean()); T = np.maximum(T, 10**((ATH[:, None]-74+ref)/10))   # la canción sonando a unos 74 dB
R = 10*np.log10(Pf/T+1e-9); out = []
for e in E:
    q = (t >= e['t']-.02) & (t < e['t']+min(.30, max(.12, e['dur']))); r = R[:, q].max(1); out.append((e['t'], e['nombre'], e['db'], round(float(np.sort(r)[-3:].mean()), 1), int((r > 0).sum())))
print('difíciles de oír:'); [print(' ', o) for o in out if o[3] < 3]; a = np.array([o[3] for o in out]); print('margen sobre lo que tapa la música, dB: mín', a.min(), 'mediana', np.median(a), 'máx', a.max())
print('los más notorios:', sorted(out, key=lambda o: -o[3])[:14])
# Sonoridad parcial (tipo Zwicker, simplificada): cuánto "llena" el oído cada efecto comparado con la canción.
Q = 10**((ATH[:, None]-74+ref)/10); L = lambda p: ((1+p/Q)**.23-1); Sx = lambda p: S@p; Nm = L(Sx(Pm)); Nt = L(Sx(Pm+Pf)); par = (Nt-Nm).sum(0); mus = Nm.sum(0); mm = np.convolve(mus, np.ones(86)/86, 'same'); rel = []
for e in E:
    q = (t >= e['t']-.02) & (t < e['t']+min(.35, max(.12, e['dur']))); rel.append((round(float(par[q].max()/mm[q].mean()), 2), e['t'], e['nombre'], e['db']))
v = np.array([r[0] for r in rel]); print('sonoridad contra la canción: mediana', np.median(v), 'percentil 90', np.percentile(v, 90)); print('muy presentes:', sorted(rel, reverse=True)[:26]); print('por tramo:', [(a, round(float(par[(t >= a) & (t < a+6)].mean()/mus[(t >= a) & (t < a+6)].mean()), 2)) for a in range(0, 72, 6)])
