# Foto de perfil (1080x1080): el frasco rojo de la casa descansando en la luna del logo. Las dos apps la recortan en círculo.
from jardin import *
def creciente(cx, cy, R, r2, d, ang, color, **k):
    """Luna creciente: círculo de radio R menos otro de radio r2 corrido d hacia el ángulo ang (0 = derecha, 90 = arriba)."""
    a = math.radians(ang); x = (d*d+R*R-r2*r2)/(2*d); h = math.sqrt(max(0, R*R-x*x)); ux, uy = math.cos(a), -math.sin(a); vx, vy = -uy, ux
    p, q = (cx+ux*x+vx*h, cy+uy*x+vy*h), (cx+ux*x-vx*h, cy+uy*x-vy*h)
    return f(f'M{n(p[0])} {n(p[1])}A{n(R)} {n(R)} 0 1 1 {n(q[0])} {n(q[1])}A{n(r2)} {n(r2)} 0 {1 if x > d else 0} 0 {n(p[0])} {n(p[1])}Z', color, **k)
def foto():
    Rb, R, d, ang, cx, cy = 296, 346, 92, 34, 494, 600; a = math.radians(ang)
    return hoja(1080, 1080, f(rec(0, 0, 1080, 1080), NOCHE2, data_s='n')+rayos(540, 560, 1500, '#3a2f36', 28)+creciente(cx-d*math.cos(a), cy+d*math.sin(a), R, Rb+20, d, ang, CREMA)+pon(cx, cy+.935*Rb, casa(Rb, costillas=.28)))
