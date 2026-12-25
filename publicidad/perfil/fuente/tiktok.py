# Fondo del perfil de TikTok (1920x1080). La app solo enseña una tira del centro (entre 1920x442 y 1920x800), así que ahí caben completos todos los frascos y no lleva letras.
from jardin import *
W, H, Y, K, DY = 1920, 1080, 712, .93, -4                                                  # a esta altura la S queda debajo de la cámara del iPhone y arriba del nombre de la cuenta
def fondo():
    luna = (960, 196); o = f(rec(0, 0, W, H), NOCHE2, data_s='n')+rayos(*luna, 1800, '#31282e', 36, r0=96); fo = ''
    for x, y, L, a, s in ((-40, 780, 640, -62, 1), (250, 790, 560, -98, 2), (560, 790, 600, -78, 3), (800, 780, 520, -112, 4), (1130, 780, 520, -66, 5), (1370, 790, 600, -101, 6), (1690, 790, 560, -84, 7), (1960, 780, 640, -117, 8)): fo += pon(x, y, silueta(rama(L, 9, .38, VERDE, .10, .36, s), '#3b3037'), giro=a)
    for x, y, L, a, s in ((120, -40, 420, 78, 11), (520, -60, 380, 104, 12), (1420, -60, 380, 76, 13), (1840, -40, 420, 106, 14)): fo += pon(x, y, silueta(rama(L, 7, .36, VERDE, .12, .34, s), '#372c33'), giro=a)
    o += fo+luna_logo(*luna, 118)+f(rec(0, 652, W, H), MESA, data_s='n')+f(rec(0, 652, W, 656), MESA2, data_s='n'); at = fr = so = de = ''
    TIPO = {'e': lambda L, s: eucalipto(L, 7, .115, '#7fa596', .14, s), 'l': lambda L, s: lavanda(L, seed=s), 'r': lambda L, s: rama(L, 8, .32, VERDE, .12, .32, s)}
    for x, y, L, a, s, k in ((10, 700, 330, -70, 1, 'e'), (212, 706, 360, -84, 2, 'l'), (232, 706, 320, -72, 5, 'l'), (398, 706, 330, -100, 4, 'r'), (585, 706, 330, -82, 3, 'e'), (770, 706, 320, -108, 6, 'r'), (1160, 706, 320, -74, 8, 'r'), (1330, 706, 330, -98, 9, 'e'), (1528, 706, 330, -82, 7, 'r'), (1712, 706, 340, -96, 10, 'e'), (1916, 700, 330, -108, 12, 'r')): at += pon(x, y+DY, TIPO[k](L*K, s), giro=a)
    for x, k, e in ((112, 'frescos', .62), (306, 'acuaticos', .60), (492, 'florales', .62), (682, 'frutales', .62), (1240, 'dulces', .62), (1428, 'orientales', .55), (1614, 'amaderados', .60), (1806, 'aromaticos', .64)): fr += pon(x, Y, TODOS[k](), e*K); so += sombra(x+8, Y+2, 172*e*K)
    so += sombra(928, Y+3, 116, 14); fr += pon(916, Y, casa(117))
    def pone(x, y, q, e=1.0, g=0.0):
        nonlocal de; de += pon(x, y+DY, q, e*K, g)
    H1 = lambda x, y, L, a, c=VERDE, w=.30, cu=.12: pone(x, y, hoja_(L, L*w, c, cu), 1, a)
    H1(196, 752, 120, -160, VERDE2); pone(212, 712, rodaja(52, giro=.2, seed=2), 1, -8); H1(244, 752, 116, -12, VERDE2); H1(10, 772, 130, -10, VERDE); pone(16, 742, flor(62, giro=-80, seed=2)); pone(288, 740, naranja(33, seed=3))
    H1(406, 762, 130, -164, VERDE2); H1(420, 764, 130, -8, VERDE); pone(402, 722, flor(58, petalos=6, giro=-50, ancho=.32, seed=5)); H1(570, 766, 120, -166, VERDE2); H1(610, 766, 130, -10, VERDE2); pone(588, 714, rosa(64, FAM['dulces'], 3)); H1(596, 776, 100, -14, VERDE)
    H1(770, 766, 120, -165, VERDE2); H1(782, 768, 120, -10, VERDE); pone(772, 728, flor(54, giro=-70, seed=7)); H1(1130, 768, 120, -168, VERDE); H1(1150, 768, 120, -10, VERDE2); pone(1138, 716, rosa(62, FAM['florales'], 8))
    pone(1336, 646, cereza(24), 1, 4); H1(1352, 766, 100, -8, VERDE2); pone(1476, 752, canela(120, 12, seed=2), 1, -5); pone(1488, 732, canela(108, 11, seed=4), 1, 5); pone(1530, 738, anis(40, seed=2)); H1(1690, 768, 120, -166, VERDE2); H1(1716, 768, 120, -8, VERDE); pone(1706, 718, rosa(60, '#d5404c', 5)); pone(1908, 742, madera(44, seed=2))
    # la mesa refleja los frascos; el reflejo se pierde hacia abajo
    refl = f'<defs><linearGradient id="vela" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MESA}" stop-opacity="0"/><stop offset="1" stop-color="{MESA}"/></linearGradient></defs><g opacity=".21" transform="translate(0 {2*Y+6}) scale(1 -1)"><use href="#fr"/></g><rect x="0" y="{Y}" width="{W}" height="300" fill="url(#vela)" data-s="0"/><rect x="0" y="{Y+299}" width="{W}" height="{H-Y-299}" fill="{MESA}" data-s="n"/>'
    return hoja(W, H, o+at+refl+so+f'<g id="fr">{fr}</g>'+de)
