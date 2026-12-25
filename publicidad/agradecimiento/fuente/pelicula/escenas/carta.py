# El vuelo de la carta: sale del pueblo, pasa de largo frente al lente y sale por la derecha. Nunca se detiene. Lo usan las dos escenas para que el corte no se note.
# Está medido en la pantalla: cuadro global, centro del sobre en px desde el centro (x a la derecha, y hacia arriba), distancia al lente, y giros en grados.
import math, numpy as np
from scipy.interpolate import CubicSpline
F0 = 38/24*1080; CORTE = 711
LL = np.array([  # cuadro     x      y     dist   gira  voltea  inclina
    (677,  -221,  -111, 11.60,  108,   252,   -149),
    (684,  -330,    60,  9.90,   74,   196,   -104),
    (691,  -350,   190,  7.10,   42,   128,    -62),
    (697,  -310,   240,  4.50,   16,    72,    -30),
    (702,  -215,   235,  2.70,   -4,    30,    -10),
    (706,   -80,   175,  1.62,  -14,     4,      3),
    (709,    90,    80,  1.05,  -14,    -9,      7),
    (711,   255,   -20,   .86,  -11,   -14,      7),
    (713,   465,  -140,   .80,   -6,   -18,      5),
    (715,   720,  -260,   .84,    0,   -22,      1),
    (717,  1010,  -400,   .97,    7,   -27,     -4),
    (719,  1330,  -540,  1.18,   14,   -33,    -10),
    (722,  1830,  -740,  1.60,   24,   -42,    -20)], float)
_x, _y, _g, _v, _i = (CubicSpline(LL[:, 0], LL[:, c], bc_type='natural') for c in (1, 2, 4, 5, 6)); _z = CubicSpline(LL[:, 0], np.log(LL[:, 3]), bc_type='natural')
def lugar(f):
    """Posición en el espacio de la cámara (x derecha, y arriba, -z hacia el frente) y giros (inclina, voltea, gira) en radianes."""
    f = min(max(f, LL[0, 0]), LL[-1, 0]); z = math.exp(float(_z(f))); return (float(_x(f))/F0*z, float(_y(f))/F0*z, -z), tuple(math.radians(float(c(f))) for c in (_i, _v, _g))
def distancia(f): return -lugar(f)[0][2]
VMAX = 2.7                                                                                     # grados por cuadro que gira la cámara justo en el corte
def giro_antes(f): u = min(1, max(0, (f-692)/(CORTE-692))); return VMAX*(CORTE-692)/2.6*u**2.6+max(0, f-CORTE)*VMAX
def giro_despues(f): D = 15; u = min(1, max(0, (f-CORTE)/D)); return -VMAX*D/2.6*(1-u)**2.6+min(0, f-CORTE)*VMAX
if __name__ == '__main__':
    for f in range(692, 723): (x, y, z), r = lugar(f); w = 1.3*F0/-z; h = .92*F0/-z; u, v = x/-z*F0, y/-z*F0; print(f, 'centro %5d %5d' % (540+u, 960-v), ' ancho %4d alto %4d' % (w, h), ' orillas x %5d a %5d, y %5d a %5d' % (540+u-w/2, 540+u+w/2, 960-v-h/2, 960-v+h/2), ' cámara %.1f %.1f' % (giro_antes(f), giro_despues(f)))
