# Banner de Instagram: un solo dibujo de 3240x1440 que se corta en tres publicaciones de 1080x1440.
from jardin import *
W, H, Y = 3240, 1440, 1318
def banner():
    luna = (1620, 258); o = f(rec(0, 0, W, H), NOCHE2, data_s='n')+rayos(*luna, 2600, '#31282e', 36, r0=150)
    fo = ''                                                                                    # follaje de fondo, tono sobre tono
    for x, y, L, a, s in ((-60, 1300, 980, -60, 1), (400, 1330, 860, -98, 2), (1000, 1330, 900, -76, 3), (1330, 1320, 760, -120, 4), (1920, 1320, 760, -62, 5), (2270, 1330, 900, -102, 6), (2800, 1330, 860, -84, 7), (3310, 1300, 980, -119, 8)): fo += pon(x, y, silueta(rama(L, 9, .38, VERDE, .10, .36, s), '#3b3037'), giro=a)
    for x, y, L, a, s in ((1040, -60, 560, 118, 11), (900, -80, 420, 78, 12), (3270, -40, 620, 132, 13), (3080, -80, 460, 92, 14), (2200, -90, 420, 104, 15)): fo += pon(x, y, silueta(rama(L, 7, .36, VERDE, .12, .34, s), '#372c33'), giro=a)
    o += fo+f(rec(0, 1212, W, H), MESA, data_s='n')+f(rec(0, 1212, W, 1219), MESA2, data_s='n')
    fr, at, de, so = '', '', '', ''
    def fras(x, k, e, y=Y):
        nonlocal fr, so; fr += pon(x, y, TODOS[k](), e); so += sombra(x+16, y+2, 176*e)
    TIPO = {'e': lambda L, s: eucalipto(L, 7, .115, '#7fa596', .14, s), 'l': lambda L, s: lavanda(L, seed=s), 'r': lambda L, s: rama(L, 8, .32, VERDE, .12, .32, s)}
    for x, y, L, a, s, k in ((20, 1290, 600, -80, 1, 'e'), (640, 1300, 760, -80, 2, 'l'), (600, 1300, 640, -94, 5, 'l'), (712, 1300, 640, -66, 7, 'l'), (1130, 1300, 660, -110, 4, 'e'), (1190, 1300, 600, -64, 3, 'r'), (2070, 1300, 640, -114, 6, 'r'), (2130, 1300, 610, -82, 8, 'e'), (2566, 1300, 560, -84, 9, 'r'), (2890, 1300, 560, -78, 12, 'r'), (3205, 1300, 600, -101, 10, 'e')): at += pon(x, y, TIPO[k](L, s), giro=a)
    fras(538, 'acuaticos', 1.04, Y-24); fras(236, 'frescos', 1.24); fras(846, 'florales', 1.24)
    fras(2742, 'orientales', 1.04, Y-16); fras(2392, 'dulces', 1.26); fras(3024, 'amaderados', 1.07)
    cx = 1548; so += sombra(cx+20, Y+4, 262, 30); fr += pon(cx, Y, casa(275))
    def pone(x, y, q, e=1.0, g=0.0):
        nonlocal de; de += pon(x, y, q, e, g)
    H1 = lambda x, y, L, a, c=VERDE, w=.30, cu=.12: pone(x, y, hoja_(L, L*w, c, cu), 1, a)
    # izquierda: cítricos y flores blancas
    H1(330, 1392, 250, -158, VERDE2); H1(440, 1392, 270, -16, VERDE2); pone(392, 1302, rodaja(132, giro=.2, seed=2), 1, -8); pone(566, 1356, naranja(94, seed=3)); H1(584, 1270, 138, -36)
    pone(66, 1338, flor(158, giro=-80, seed=2)); H1(130, 1412, 230, 6, VERDE); pone(704, 1340, flor(128, petalos=6, giro=-50, ancho=.32, seed=5)); H1(770, 1408, 230, -8, VERDE)
    # unión con el centro
    H1(1010, 1396, 300, -162, VERDE2); H1(1210, 1392, 300, -12, VERDE); pone(1092, 1262, rosa(176, FAM['dulces'], 3)); pone(1286, 1346, flor(120, giro=-70, seed=7)); H1(956, 1428, 230, -12, VERDE)
    # unión con la derecha
    H1(1960, 1408, 230, -172, VERDE2); H1(2240, 1392, 260, -16, VERDE); pone(2138, 1268, rosa(180, FAM['florales'], 8)); pone(1972, 1372, flor(92, petalos=6, giro=-40, ancho=.32, seed=9))
    # derecha: cerezas y especias
    pone(2512, 1142, cereza(60), 1, 7); H1(2640, 1412, 230, -6, VERDE2); pone(2622, 1404, canela(286, 28, seed=2), 1, -5); pone(2650, 1356, canela(256, 26, seed=4), 1, 5); pone(2350, 1398, anis(66, seed=5), 1, 20)
    pone(3180, 1302, madera(100, seed=2)); H1(3030, 1418, 240, -8, VERDE); pone(2962, 1366, anis(92, seed=2)); pone(3190, 1420, rosa(120, '#d5404c', 5))
    o += at+so+fr+de
    return hoja(W, H, o), hoja(W, H, logo(1620-405, 88, 810)+texto(84, 232, ('¿A qué', 'quieres', 'oler?'), 171, 1.0)+texto(2160+84, 232, ('Dinos', 'y te damos', 'opciones.'), 171, 1.0))
