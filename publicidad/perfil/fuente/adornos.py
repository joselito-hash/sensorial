# Adornos de Navidad en el mismo estilo de dibujo del perfil: rama de pino, acebo, bayas, moño y esfera. Cada uno nace o queda centrado en (0, 0).
import random
from jardin import *
PINO, PINO2, PINO3 = '#3f8262', '#64a582', '#285643'
MONO_ROJO, MONO_BLANCO = (ROJO, '#b30f1a', '#8a0a14', '#ee4a50'), (CREMA, '#d9cdd3', '#a8979f', '#fbf7f8')            # listón, listón de atrás, hueco y brillo
def escala(d, sx, sy=None): sy = sx if sy is None else sy; return re.sub(r'(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)', lambda m: f'{n(float(m.group(1))*sx)} {n(float(m.group(2))*sy)}', d)
def con_sombra(q, dx, dy, c, op=.45):
    """La figura con su propia sombra debajo. Sin color, va sin sombra."""
    if not c: return q
    s = re.sub(r'data-s="[^"]*"', 'data-s="0"', re.sub(r'<(path|ellipse|circle)(?![^>]*data-s)', r'<\1 data-s="0"', silueta(q, c))); return f'<g transform="translate({n(dx)} {n(dy)})" opacity="{op}">{s}</g>{q}'
def pino(L, seed=1, ancho=.27, curva=.12):
    """Rama de pino hacia la derecha: hojitas oscuras atrás, medianas en medio y claras al frente."""
    g = random.Random(seed); m = int(L/12.5); P = [(L*i/m, -curva*L*math.sin(PI*.9*i/m)) for i in range(m+1)]; capas = ['', '', '']
    for i, (x, y) in enumerate(P):
        j = min(i, m-1); a = math.atan2(P[j+1][1]-P[j][1], P[j+1][0]-P[j][0]); t = i/m; l = L*ancho*(1-.62*t**1.5)*min(1, .55+t*3)
        for lado in (-1, 1):
            for c in range(3):
                b = a+lado*math.radians((62, 44, 26)[c]+g.uniform(-7, 7))*(1-.35*t); q = l*(.94, 1.0, .86)[c]*g.uniform(.86, 1.06); x1, y1 = x+q*math.cos(b), y+q*math.sin(b); w = (2.2+L*.0062)*(1.15, 1.0, .85)[c]; nx, ny = -math.sin(b)*w, math.cos(b)*w
                d = f'M{n(x+nx*.5)} {n(y+ny*.5)}Q{n((x+x1)/2+nx*1.3)} {n((y+y1)/2+ny*1.3)} {n(x1)} {n(y1)}Q{n((x+x1)/2-nx*1.3)} {n((y+y1)/2-ny*1.3)} {n(x-nx*.5)} {n(y-ny*.5)}Z'
                if c < 2 or g.random() < .62: capas[c] += d
    tallo = raya('M'+'L'.join(f'{n(x)} {n(y)}' for x, y in P), PINO3, L*.012, data_s='n'); return f(capas[0], PINO3, data_s='n')+f(capas[1], PINO, data_s='n')+tallo+f(capas[2], PINO2, data_s='n')
def acebo(L, c=PINO):
    P = [(0, 0), (.10, -.10), (.17, -.25), (.30, -.15), (.42, -.32), (.56, -.17), (.70, -.27), (.80, -.10), (1, 0)]
    mitad = lambda s: 'M0 0'+''.join(f'Q{n(L*(p[0]+q[0])/2)} {n(L*s*((p[1]+q[1])/2+.045))} {n(L*q[0])} {n(L*s*q[1])}' for p, q in zip(P, P[1:]))+'L0 0Z'
    return f(mitad(1), mez(c, CREMA, .16))+f(mitad(-1), mez(c, NOCHE, .22))+raya(f'M0 0L{n(L*.93)} 0', mez(c, CREMA, .55), L*.022, data_s=0)
def baya(r, c=ROJO): return bola(0, 0, r, c)+f'<ellipse cx="{n(-r*.36)}" cy="{n(-r*.4)}" rx="{n(r*.27)}" ry="{n(r*.17)}" transform="rotate(-38 {n(-r*.36)} {n(-r*.4)})" fill="#ffd9d8" data-s="0"/>'
def bayas(r, c=ROJO): return pon(r*.02, -r*1.10, baya(r, c))+pon(r*1.04, r*.42, baya(r*.94, c))+pon(-r*.98, r*.5, baya(r, c))
def ramito(L, r, c, som): return pon(0, 0, acebo(L), giro=-128)+pon(0, 0, acebo(L*.96, PINO3), giro=-28)+con_sombra(bayas(r, c), 2, 6, som)
def esfera(r, c=ROJO): return f(rec(-r*.24, -r*1.24, r*.24, -r*.9, r*.07), '#d9cdd3')+pon(0, 0, baya(r, c))
def mono(W, col=MONO_ROJO):
    """Moño de listón: W es el ancho de las dos orejas y el nudo queda en (0, 0)."""
    c, atras, hueco, luz = col; s = W/340; o = ''
    for e, d in ((1, 'M-8 6C-26 66 -62 118 -112 158L-76 160L-62 196C-24 146 6 84 14 14Z'), (-1, 'M-8 6C-24 60 -54 104 -96 138L-62 142L-52 178C-18 132 6 76 14 14Z')): o += f(escala(d, s*e, s), atras)
    for e in (1, -1):
        k = lambda d: escala(d, s*e, s)
        o += f(k('M-12 -10C-52 -70 -128 -104 -158 -74C-182 -48 -178 30 -150 52C-118 72 -52 44 -12 14Z'), c)+f(k('M-34 0C-72 -36 -122 -62 -142 -46C-156 -30 -152 18 -138 28C-114 38 -70 22 -34 0Z'), hueco)
        o += f(k('M-34 0C-72 -36 -122 -62 -142 -46C-120 -40 -92 -18 -86 13C-68 10 -50 6 -34 0Z'), atras, data_s=0)+raya(k('M-60 -56C-86 -76 -118 -88 -140 -78'), luz, 7*s, data_s=0)
    return o+f(rec(-27*s, -27*s, 27*s, 29*s, 15*s), c)+raya(escala('M-10 -18C-4 -4 -4 8 -10 20', s), atras, 5*s, data_s=0)+raya(escala('M10 -18C5 -4 5 8 10 20', s), atras, 5*s, data_s=0)
