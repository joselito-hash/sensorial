# El logo con su detalle de Navidad: una rama con moño abajo y una baya roja en lugar del punto de la "i". Las demás piezas del logo no se tocan.
from adornos import *
from trazos import _logo
from acabado import acaba, saca
import cv2, numpy as np
S = 1080; EJE, K, X0, Y0 = 513, 1.18, 532, 448                                                 # en el logo, el rayo, la luna y BOUTIQUE están centrados en x = 513
X = lambda x, y: (X0+(x-EJE)*K, Y0+(y-385)*K)
def navidad(rojo=False, sombras=True):
    """Logo y rama, sin fondo."""
    som = sombras and ('#3a0a10' if rojo else '#1a1518'); bay = CREMA if rojo else ROJO; o = f'<g transform="translate({X0} {Y0}) scale({K}) translate({-EJE} -385)">'+''.join(f'<path d="{" ".join(d.split())}" fill="{CREMA}" data-s="n"/>' for i, d in enumerate(_logo) if rojo or i != 19)+'</g>'
    if not rojo: o += pon(*X(725.5, 398), baya(12.4*K))                                        # la pieza 19 es el punto de la "i"
    lado = pon(34, 24, pino(392, 3, .27, -.15), giro=-27)+pon(18, 8, pino(292, 6, .30, -.12), giro=-15)+pon(174, -34, ramito(92, 17, bay, som))+con_sombra(pon(286, -92, bayas(13, bay)), 2, 5, som)
    for e in (1, -1): o += f'<g transform="translate({X0} 868) scale({e} 1)">{lado}</g>'
    return o+pon(X0, 868, con_sombra(mono(234, MONO_BLANCO if rojo else MONO_ROJO), 0, 10, som))
def foto(rojo=False):
    a, b = ('#a50f1b', '#b41521') if rojo else (NOCHE2, '#332a30'); return hoja(S, S, f(rec(0, 0, S, S), a, data_s='n')+rayos(*X(516, 316), 1500, b, 36, r0=88)+navidad(rojo))
def sin_fondo():
    """El logo recortado, al doble de tamaño y con su eje justo en medio. Las sombras solo caen sobre la rama, no en la parte transparente."""
    q = lambda s: hoja(1032, 868, f'<g transform="translate({516-X0} -166)">{navidad(sombras=s)}</g>'); im = acaba('suelto', q(True), esc=2); open('corte.svg', 'w').write(q(False)); saca([('corte.png', 'corte.svg')], 2)
    return np.dstack([im, cv2.imread('corte.png', cv2.IMREAD_UNCHANGED)[..., 3]])
def tiktok():
    """Fondo del perfil de TikTok. El centro lo tapa la cámara del celular, así que el logo va en la foto y los moños a los lados."""
    W, H = 1920, 1080; o = f(rec(0, 0, W, H), NOCHE2, data_s='n')+rayos(960, 460, 1900, '#31282e', 40, r0=94)+raya('M946 370L946 408', '#d9cdd3', 3, data_s=0)+luna_logo(960, 460, 114, extra='data-s="n"'); som = '#1a1518'
    curva = lambda x: 338+92*math.sin(PI*min(1, x/1010)); punto = lambda x: (x, curva(x)-338)
    for e in (1, -1):
        lado = ''
        for x, r, largo, luna in ((176, 26, 74, 0), (430, 35, 76, 1), (800, 28, 96, 0)):
            px, py = punto(x); lado += raya(f'M{n(px)} {n(py)}L{n(px)} {n(py+largo)}', '#d9cdd3', 3, data_s=0)+(pon(px+e*r*.3, py+largo+r*1.17, luna_logo(0, 0, r*2.5), espejo=e < 0) if luna else pon(px, py+largo+r*1.22, esfera(r)))          # la luna cuelga de su punta y siempre mira igual que en el logo
        for i, x in enumerate((760, 640, 520, 400, 280, 160, 40, -70)):
            (x0, y0), (x1, y1) = punto(x), punto(x+250); lado += pon(x0, y0, pino(330, 3+i, .27, .03), giro=math.degrees(math.atan2(y1-y0, x1-x0)))
        for x, L, r in ((330, 92, 17), (890, 84, 15)): px, py = punto(x); lado += pon(px, py+6, ramito(L, r, ROJO, som))
        px, py = punto(610); lado += pon(px, py-14, con_sombra(mono(236), 0, 9, som))
        o += f'<g transform="translate(960 338) scale({e} 1)">{lado}</g>'
    return hoja(W, H, o+pon(960, 350, ramito(104, 20, ROJO, som)))
