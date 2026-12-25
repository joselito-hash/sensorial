# Oleaje del perfume dentro del frasco. Tiempo t en segundos desde el primer apretón; los dos apretones van separados por GAP.
import math
import numpy as np
from scipy.special import j0, j1, jn
GAP, F, LAM, FIN = 1.2, 1/.6, 1.02, 4.4            # segundos, vaivenes por segundo, amortiguación, fin del movimiento
R = .83                                            # radio de la cavidad
def suave(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def modo(t, a, f, lam, fase=0.0):
    s = 0.0
    for t0, g in ((.05, 1.0), (.05+GAP, 1.15)):    # el líquido responde un instante después del apretón
        u = t-t0
        if u > 0: s += g*a*math.exp(-lam*u)*math.sin(2*math.pi*f*u+fase)*suave(u/.10)
    return s*(1-suave((t-(FIN-1.1))/1.1))
def altura(x, y, t):
    """Desnivel de la superficie en el punto (x, y): vaivén lateral, vaivén hacia la cámara, comba y ondas chicas."""
    r = np.hypot(x, y)+1e-9; k = 1.841/R; m1 = 2*j1(k*r)/(k*r)
    sx, sy = modo(t, -.33, F, LAM), modo(t, .20, F*1.07, LAM*1.1, .9)
    h = (sx*x+sy*y)*m1
    h += modo(t, .045, F*1.44, 1.7)*j0(3.83*r/R)
    h += modo(t, .060, F*1.29, 1.6, .5)*jn(2, 3.05*r/R)*(x*x-y*y)/(r*r)
    h += modo(t, .013, F*2.3, 2.6)*np.cos(15*r/R-1.0)*np.exp(-1.2*r)
    return h
if __name__ == '__main__':
    for i in range(0, 111, 3):
        t = i/25; a = math.degrees(math.atan(modo(t, -.33, F, LAM))); print(f'{t:.2f}s {a:6.1f} grados', '#'*int(abs(a)*2))
