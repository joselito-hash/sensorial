# Portadas de las historias destacadas (1080x1920). Instagram las recorta en círculo desde el centro, así que cada dibujo vive en un círculo de 640 alrededor de (540, 960).
from jardin import *
W, H, CX, CY = 1080, 1920, 540, 960
PALABRA = [' '.join(d.split()) for d in re.findall(r'<path[^>]*?\sd="([^"]+)"', open(f'{AQUI}/palabra.svg', encoding='utf-8').read(), flags=re.S)]
def palabra(x, y, ancho, color=CREMA): k = ancho/812; return f'<g transform="translate({n(x)} {n(y)}) scale({k:.4f}) translate(-524 -445)" fill="{color}">'+''.join(f'<path d="{d}" data-s="0"/>' for d in PALABRA)+'</g>'
def base():
    o = f(rec(0, 0, W, H), NOCHE2, data_s='n')+rayos(CX, CY, 1500, '#352b31', 28, r0=0); fo = ''
    for x, y, L, a, s in ((60, 1960, 900, -72, 1), (560, 1980, 760, -96, 2), (1040, 1960, 900, -110, 3), (60, -40, 820, 70, 4), (560, -60, 700, 92, 5), (1030, -40, 820, 112, 6)): fo += pon(x, y, silueta(rama(L, 9, .38, VERDE, .10, .36, s), '#3b3037'), giro=a)
    return o+fo
def h1(x, y, L, a, c=VERDE, w=.32, cu=.12): return pon(x, y, hoja_(L, L*w, c, cu), 1, a)
def catalogo():
    o = h1(420, 1150, 330, -128, VERDE2)+h1(660, 1150, 330, -52, VERDE)+pon(430, 1250, eucalipto(560, 7, .115, '#7fa596', .14, 3), giro=-104)+pon(690, 1250, lavanda(520, seed=2), giro=-74)
    o += sombra(550, 1232, 250, 26)+pon(540, 1230, TODOS['dulces'](), 1.22)
    return o+h1(330, 1262, 230, -20, VERDE2)+h1(640, 1262, 250, -14, VERDE)+pon(372, 1196, flor(118, giro=-80, seed=2))+pon(706, 1192, rosa(112, FAM['florales'], 8))
def pedir():
    osc = '#c9b9c1'; med = '#e6dbe0'; o = sombra(548, 1226, 300, 26)
    o += h1(300, 1010, 300, -118, VERDE)+h1(780, 1010, 300, -62, VERDE2)+pon(748, 1090, lavanda(400, '#d9b4ec', seed=4), giro=-72)+pon(330, 1100, rama(370, 6, .36, VERDE, .12, .32, 6), giro=-111)
    o += f(poli([(262, 872), (540, 690), (818, 872)]), osc)                                    # solapa abierta, por atrás
    o += f(rec(312, 742, 768, 1130, 14), CREMA)+raya('M376 822H704M376 876H660', '#8d7b85', 13, data_s=0)
    o += f(camino([(262, 872), (540, 1062), (818, 872), (818, 1222, 26), (262, 1222, 26)]), med)+f(camino([(262, 872), (262, 1222, 26), (530, 1010)]), CREMA)+f(camino([(818, 872), (818, 1222, 26), (550, 1010)]), osc)+f(camino([(262, 1222, 26), (540, 984, 34), (818, 1222, 26)]), med)+raya('M276 1206L514 1006Q540 984 566 1006L804 1206', osc, 5)
    lac = suave([(540+(101+(7 if i % 2 else -4)+4*math.sin(i*2.1))*math.cos(TAU*i/16), 1052+(101+(7 if i % 2 else -4)+4*math.sin(i*2.1))*math.sin(TAU*i/16)) for i in range(16)])
    return o+pon(6, 9, f(lac, mez(ROJO, NOCHE, .55), opacity='.55', data_s=0))+f(lac, ROJO)+bola(540, 1052, 78, '#b30f1a')+raya('M470 1026A74 74 0 0 1 514 982', '#f59a9c', 9, data_s=0)+letra_s(541, 1053, 104).replace('/>', ' data-s="0"/>')
def pagos():
    az = FAM['frescos']; o = sombra(548, 1262, 290, 26)+h1(300, 1220, 180, -158, VERDE2)+h1(790, 1220, 200, -34, VERDE)+pon(796, 1180, rama(320, 5, .40, VERDE, .12, .34, 4), giro=-66)+pon(286, 1180, eucalipto(330, 5, .15, '#7fa596', .14, 5), giro=-113)
    o += f(rec(276, 736, 804, 1256, 40), mez(az, NOCHE, .38))+f(rec(276, 722, 804, 1232, 40), CREMA)+f(camino([(276, 722, 40), (804, 722, 40), (804, 868), (276, 868)]), ROJO)+f(rec(276, 868, 804, 880), '#b30f1a', data_s=0)
    for x in (390, 540, 690): o += bola(x, 776, 25, '#8a0a14', data_s=0)+f(rec(x-13, 676, x+13, 784, 13), MET2)+f(rec(x-13, 676, x+2, 784, 7), MET, data_s=0)
    for i in range(30):                                                                        # treinta días en seis columnas: van marcados el 15 y el 30, las dos quincenas del mes
        x, y = 334+82.4*(i % 6), 926+65*(i//6); m = i in (14, 29); o += bola(x, y, 35 if m else 14, ROJO if m else mez(az, CREMA, .10 if (i//6+i) % 2 else .30))+(raya(f'M{n(x-14)} {n(y+1)}l10 11l19 -22', CREMA, 9, data_s=0) if m else '')
    return o+pon(296, 1228, rosa(98, FAM['dulces'], 3))
def clientes():
    am, am2, nar = FAM['orientales'], '#f1cf9f', '#e08f55'; caf = '#6a3b2c'
    largo = f(suave([(196, -37), (270, -37), (338, 0), (270, 37), (196, 37)]), am); corto = f(suave([(190, -40), (258, -34), (296, 0), (258, 34), (190, 40)]), nar)
    o = ''.join(pon(CX, CY, corto, giro=15*i) for i in range(1, 24, 2))+''.join(pon(CX, CY, largo, giro=15*i) for i in range(0, 24, 2))
    o += bola(CX, CY, 224, '#d98a4c')+bola(CX, CY, 212, am2)+bola(CX-120, CY+38, 34, '#f0a08c', data_s=0)+bola(CX+120, CY+38, 34, '#f0a08c', data_s=0)
    return o+raya(f'M{CX-122} {CY-22}Q{CX-82} {CY-74} {CX-42} {CY-22}M{CX+42} {CY-22}Q{CX+82} {CY-74} {CX+122} {CY-22}', caf, 19, data_s=0)+raya(f'M{CX-84} {CY+52}Q{CX} {CY+140} {CX+84} {CY+52}', caf, 19, data_s=0)
def entregas():
    o = sombra(540, 1190, 340, 26); ll = '#4a3b44'
    # carga: regalos y un frasco que van en la caja
    o += pon(372, 930, TODOS['frescos'](), .44)+f(rec(438, 760, 560, 930, 8), FAM['dulces'])+f(rec(488, 760, 512, 930), CREMA, data_s=0)+raya('M500 762C460 706 430 742 500 762C570 706 570 742 500 762', CREMA, 12, data_s=0)+f(rec(300, 850, 344, 930, 6), FAM['amaderados'])
    o += f(rec(252, 912, 600, 1130, 22), ROJO)+f(rec(252, 912, 600, 940, 10), '#ee4a50', data_s=0)+f(rec(252, 1092, 600, 1130), '#b30f1a', data_s=0)+palabra(426, 1018, 268)
    o += f('M600 1130V850Q600 806 644 806H706Q736 806 752 834L792 930Q834 938 834 984V1130Z', ROJO)+f('M634 924V862Q634 842 654 842H700Q716 842 724 858L752 924Z', '#bfe0f1')+f('M650 924L684 842H700L666 924Z', CREMA, opacity='.7', data_s=0)+f(rec(600, 1092, 834, 1130), '#b30f1a', data_s=0)+raya('M622 966V1078M622 966H770', '#b30f1a', 6, data_s=0)+f(rec(640, 984, 676, 996, 6), CREMA, data_s=0)+bola(818, 1010, 18, '#f6d79a')
    o += f(rec(238, 1118, 850, 1142, 12), MET2)
    for x in (366, 716): o += bola(x, 1138, 72, NOCHE)+bola(x, 1138, 60, ll)+bola(x, 1138, 34, MET2)+bola(x-4, 1134, 27, MET)+bola(x, 1138, 9, MET3, data_s=0)
    return o+raya('M206 960H150M222 1016H126M206 1072H166', '#8d7b85', 13, data_s=0)
TODAS = dict(catalogo=catalogo, **{'como-pedir': pedir}, pagos=pagos, clientes=clientes, entregas=entregas)
TAM = dict(catalogo=1.18, **{'como-pedir': 1.12}, pagos=1.13, clientes=1.12, entregas=1.16); CENTRO = dict(catalogo=972, **{'como-pedir': 956}, pagos=966, clientes=960, entregas=976)
def portada(k): return hoja(W, H, base()+pon(CX, CY, f'<g transform="translate({-CX} {-CENTRO[k]})">{TODAS[k]()}</g>', TAM[k]))
