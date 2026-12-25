# Ocho frascos inventados, uno por cada familia de aromas de la página y con su color. Todos se paran en (0, 0) y crecen hacia arriba.
from plantas import *
MET, MET2, MET3 = CREMA, HUMO, '#a8989f'
def tonos(c): return dict(c=c, borde=mez(c, CREMA, .42), claro=mez(c, CREMA, .62), agua=c, som=mez(c, NOCHE, .24), hondo=mez(c, NOCHE, .42), noche=mez(c, NOCHE, .62))
def brillo(d, a=12): return raya(d, CREMA, a, opacity='.92')
def tapa_cil(w, y0, y1, r=10, rayas=0, c=MET, s=MET2):
    """Tapa cilíndrica entre las alturas y0 (abajo) y y1 (arriba)."""
    o = f(rec(-w/2, y1, w/2, y0, r), s)+recorta(rec(-w/2, y1, w/2, y0, r), f(rec(-w/2, y1, w*.20, y0), c)+f(rec(-w*.36, y1, -w*.20, y0), mez(c, s, .35)))
    if rayas: o += raya(''.join(f'M{n(-w/2+w*(i+.5)/rayas)} {n(y1+r)}V{n(y0-r)}' for i in range(rayas)), mez(s, MET3, .6), w*.012, opacity='.8')
    return o
def cuello(w, y0, y1): return f(rec(-w/2, y1, w/2, y0, 3), MET3)+f(rec(-w/2, y1, w*.12, y0, 3), mez(MET2, MET3, .3))
def cuerpo(fuera, dentro, t, luz=(-.55, -.15, .30), nivel=None, extra=''):
    """Vidrio grueso, perfume, banda de luz en diagonal y sombra de abajo. luz = (x arriba, x abajo, ancho) en fracciones de 200."""
    a, b, w = [200*q for q in luz]; ag = f(dentro, t['agua'])
    ag += f(poli([(a, -900), (a+w, -900), (b+w, 40), (b, 40)]), t['borde'], opacity='.75', data_s=0)+f(poli([(a+w*1.25, -900), (a+w*1.50, -900), (b+w*1.50, 40), (b+w*1.25, 40)]), t['borde'], opacity='.55', data_s=0)
    if nivel: ag += f(rec(-400, -900, 400, nivel), t['claro'], data_s=0)+raya(f'M-400 {n(nivel)}H400', CREMA, 5)
    return f(fuera, t['borde'])+recorta(fuera, f(f'M400 -900V40H-400V{-26}C-60 -10 {260} -30 {400} -420Z', t['som'], opacity='.55', data_s=0))+recorta(dentro, ag+extra)
def fresco():
    t = tonos(FAM['frescos']); fu, de = rec(-140, -345, 140, 0, 30), rec(-112, -316, 112, -62, 14)
    ex = f(f'M112 -330V-62H-112C20 -92 88 -180 112 -330Z', t['som'], opacity='.85', data_s=0)
    b = f(poli([(-140, 0), (-112, -62), (112, -62), (140, 0)]), t['claro'], opacity='.75')+raya('M-112 -62L-132 -12M112 -62L132 -12', t['som'], 4, opacity='.6')
    return tapa_cil(138, -372, -486, 14, 11)+cuello(92, -343, -374)+cuerpo(fu, de, t, (-.62, -.30, .34), -286, ex)+recorta(fu, b)+brillo('M-126 -300V-150', 9)
def floral():
    t = tonos(FAM['florales']); k = lambda s: suave([(-58*s-2, -330*s-8), (-70*s, -290*s-10), (-118*s, -236*s-10), (-160*s, -150*s-10), (-164*s, -70*s-10), (-128*s, -10*s-6), (-60*s, 0), (60*s, 0), (128*s, -10*s-6), (164*s, -70*s-10), (160*s, -150*s-10), (118*s, -236*s-10), (70*s, -290*s-10), (58*s+2, -330*s-8)])
    fu = k(1)
    din = suave([(-44, -300), (-58, -270), (-98, -220), (-134, -146), (-137, -78), (-106, -34), (-50, -26), (50, -26), (106, -34), (137, -78), (134, -146), (98, -220), (58, -270), (44, -300)])
    ner = ''.join(f'M{n(q*34)} -300C{n(q*60)} -240 {n(q*150)} -150 {n(q*78)} -28' for q in (-.85, -.35, .35, .85))
    ex = f('M150 -260V-10H-120C40 -40 120 -120 110 -240Z', t['som'], opacity='.9', data_s=0)+raya(ner, t['claro'], 5, opacity='.55')
    bot = ''
    for a, q, c in ((-34, .92, mez(MET2, MET3, .35)), (34, .92, MET3), (-17, 1.0, MET2), (17, 1.0, mez(MET2, MET3, .5)), (0, 1.06, MET)):
        bot += pon(0, -356, f(f'M0 0C{n(-52*q)} {n(-22*q)} {n(-46*q)} {n(-96*q)} 0 {n(-136*q)}C{n(46*q)} {n(-96*q)} {n(52*q)} {n(-22*q)} 0 0Z', c), giro=a)
    bot += raya('M0 -368V-466', mez(MET2, MET3, .3), 4)
    return bot+cuello(104, -326, -360)+cuerpo(fu, din, t, (-.50, -.62, .30), None, ex)+brillo('M-147 -92C-150 -140 -128 -196 -98 -236')
def dulce():
    t = tonos(FAM['dulces']); A = [(-84, -330), (84, -330), (158, -236), (158, -92), (92, 0), (-92, 0), (-158, -92), (-158, -236)]; B = [(-50, -262), (50, -262), (92, -206), (92, -120), (52, -66), (-52, -66), (-92, -120), (-92, -206)]; o = ''
    T = [.62, .30, -.05, -.38, -.46, -.22, .12, .44]
    for i in range(8): j = (i+1) % 8; v = T[i]; o += f(poli([A[i], A[j], B[j], B[i]]), mez(t['c'], CREMA, v) if v > 0 else mez(t['c'], NOCHE, -v*.75))
    o += f(poli(B), t['c'])+recorta(poli(B), f(poli([(-60, -270), (-8, -270), (-60, -60), (-112, -60)]), t['borde'], opacity='.85', data_s=0)+f(poli([(8, -270), (22, -270), (-30, -60), (-44, -60)]), t['borde'], opacity='.7', data_s=0))
    ar = ''.join(f'M{A[i][0]} {A[i][1]}L{B[i][0]} {B[i][1]}' for i in range(8))+poli(B); o = f(camino(A, 10), t['c'])+recorta(camino(A, 10), o+raya(ar, t['claro'], 4, opacity='.8'))
    c = [(-62, -372), (62, -372), (84, -424), (52, -478), (-52, -478), (-84, -424)]; q = f(camino(c, 6), MET2)+f(poli([(-62, -372), (-84, -424), (-52, -478), (-26, -424)]), MET)+f(poli([(-52, -478), (52, -478), (26, -424), (-26, -424)]), mez(MET, MET2, .4))+f(poli([(62, -372), (84, -424), (52, -478), (26, -424)]), MET3)
    return q+cuello(96, -328, -374)+o+brillo('M-146 -226V-120', 8)
def oriental():
    t = tonos(FAM['orientales']); m = [(0, -372), (-34, -352), (-44, -322), (-92, -286), (-152, -222), (-168, -146), (-132, -66), (-76, -34), (-88, 0)]; P = m[1:]+[(-x, y) for x, y in m[1:]][::-1]
    fu = f'M-40 -352C-38 -318 -168 -262 -168 -160C-168 -92 -112 -58 -64 -42L-84 0H84L64 -42C112 -58 168 -92 168 -160C168 -262 38 -318 40 -352Z'; de = 'M-26 -316C-40 -282 -140 -242 -140 -162C-140 -108 -92 -78 -40 -66H40C92 -78 140 -108 140 -162C140 -242 40 -282 26 -316Z'
    arc = ''
    for i in range(-3, 4): x = i*44; arc += f'M{x-22} -118C{x-22} -168 {x-8} -180 {x} -204C{x+8} -180 {x+22} -168 {x+22} -118'
    arc += 'M-150 -118H150M-150 -104H150'; ex = f('M150 -260V-50H-90C60 -80 130 -150 96 -270Z', t['som'], opacity='.9', data_s=0)+raya(arc, t['claro'], 6, opacity='.85')
    pie = f('M-64 -42L-84 0H84L64 -42Z', t['som'])+f('M-64 -42L-84 0H10L18 -42Z', t['borde'], opacity='.8')
    ta = f('M0 -596C-7 -566 -8 -552 -11 -540C-20 -516 -58 -502 -58 -458C-58 -424 -36 -404 -28 -388H28C36 -404 58 -424 58 -458C58 -502 20 -516 11 -540C8 -552 7 -566 0 -596Z', MET2)+f('M0 -596C-7 -566 -8 -552 -11 -540C-20 -516 -58 -502 -58 -458C-58 -424 -36 -404 -28 -388H2C24 -430 16 -496 0 -596Z', MET)+raya('M-30 -396C-44 -440 -28 -492 -6 -524M10 -396C20 -440 16 -492 2 -524', MET3, 3.5, opacity='.6')
    return ta+f(rec(-48, -392, 48, -372, 8), MET3)+f(rec(-48, -392, 10, -372, 8), MET2)+cuello(80, -346, -374)+cuerpo(fu, de, t, (-.42, -.80, .30), None, ex)+pie+brillo('M-152 -150C-152 -196 -122 -228 -90 -252')
def amaderado():
    t = tonos(FAM['amaderados']); fu, de = rec(-165, -262, 165, 0, 18), rec(-134, -232, 134, -52, 6); ex = f('M134 -240V-52H-134C30 -80 100 -150 134 -240Z', t['som'], opacity='.85', data_s=0)
    mad, md, mo = '#a9785a', mez('#a9785a', CREMA, .30), mez('#a9785a', NOCHE, .38); w = rec(-92, -404, 92, -290, 10); g = random.Random(4); v = ''
    for i in range(7): x = -84+i*26; v += f'M{x} -404C{x+g.uniform(-12, 12):.0f} -372 {x+g.uniform(-12, 12):.0f} -330 {x+g.uniform(-6, 6):.0f} -290'
    ta = f(w, mo)+recorta(w, f(rec(-92, -404, 44, -290), mad)+f(rec(-70, -404, -42, -290), md)+raya(v, mo, 3.5, opacity='.65')+f'<ellipse cx="-8" cy="-346" rx="9" ry="17" fill="{mo}" opacity=".8"/>'+raya('M-8 -374C-28 -362 -28 -330 -8 -318C12 -330 12 -362 -8 -374Z', mo, 3, opacity='.6'))
    b = f(poli([(-165, 0), (-134, -52), (134, -52), (165, 0)]), t['claro'], opacity='.65')
    return ta+cuello(128, -260, -292)+cuerpo(fu, de, t, (-.70, -.30, .46), -204, ex)+recorta(fu, b)+brillo('M-151 -222V-110', 9)
def acuatico():
    t = tonos(FAM['acuaticos']); fu, de = rec(-104, -412, 104, 0, 40), rec(-78, -386, 78, -40, 26); ex = ''
    for i in range(6): y = -372+i*66; ex += f(f'M-110 {y}C-60 {y-40} -20 {y+44} 30 {y+6}S90 {y-26} 116 {y+4}V{y+30}C80 {y+6} 60 {y+22} 30 {y+38}S-60 {y+2} -110 {y+36}Z', [t['borde'], t['som']][i % 2], opacity=['.65', '.6'][i % 2], data_s=0)
    ex += f('M78 -400V-40H-78C20 -70 60 -200 78 -400Z', t['som'], opacity='.75', data_s=0)
    return tapa_cil(116, -438, -528, 40)+cuello(84, -410, -440)+cuerpo(fu, de, t, (-.45, -.40, .16), None, ex)+brillo('M-91 -360V-190', 9)
def frutal():
    t = tonos(FAM['frutales']); fu = 'M-30 -372C-34 -330 -150 -248 -150 -142C-150 -54 -92 -3 -48 0H48C92 -3 150 -54 150 -142C150 -248 34 -330 30 -372Z'; de = 'M-16 -334C-28 -296 -122 -226 -122 -142C-122 -74 -78 -30 -40 -28H40C78 -30 122 -74 122 -142C122 -226 28 -296 16 -334Z'
    ex = f('M130 -280V-20H-90C50 -44 120 -130 74 -290Z', t['som'], opacity='.9', data_s=0)+bola(-34, -92, 11, t['claro'])+bola(6, -138, 7, t['claro'])+bola(-10, -196, 5, t['claro'])
    ta = f'<circle cx="0" cy="-452" r="54" fill="{MET2}"/>'+recorta('M-54 -452a54 54 0 1 1 108 0a54 54 0 1 1 -108 0Z', bola(-14, -462, 50, MET)+bola(-22, -472, 22, mez(MET, MET2, .30)))
    return ta+f(rec(-40, -404, 40, -386, 7), MET3)+cuello(66, -368, -392)+cuerpo(fu, de, t, (-.30, -.75, .26), None, ex)+brillo('M-136 -140C-134 -186 -108 -226 -82 -258')
def aromatico():
    t = tonos(FAM['aromaticos']); fu = 'M-52 -352V-332C-52 -306 -138 -304 -138 -232V-28A28 28 0 0 0 -110 0H110A28 28 0 0 0 138 -28V-232C138 -304 52 -306 52 -332V-352Z'; de = fu; o = ''
    for i in range(9): x = -138+i*(276/9); o += f(rec(x, -330, x+276/9, 10), [t['borde'], t['c'], t['som']][(0 if i in (1, 3) else 2 if i in (6, 8) else 1)], opacity='.9')+raya(f'M{n(x)} -330V10', t['som'], 3.5, opacity='.7')
    o += f('M138 -300V0H-60C70 -40 120 -160 138 -300Z', t['hondo'], opacity='.35', data_s=0)+f(rec(-140, -40, 140, 4), t['som'], opacity='.55', data_s=0)
    et = f(rec(-86, -224, 86, -92, 8), CREMA)+f(rec(-86, -224, 86, -92, 8), MET2, opacity='.25')+raya('M-54 -190H54M-54 -126H54', t['noche'], 4)+pon(-44, -158, hoja_(88, 15, t['som'], 0, venas=4, dos=t['hondo'], vena=CREMA))
    return tapa_cil(122, -372, -470, 12)+raya('M-61 -400H61M-61 -444H61', MET3, 4)+cuello(112, -350, -374)+f(fu, t['borde'])+recorta(fu, o)+et+brillo('M-122 -224V-150', 9)
TODOS = dict(frescos=fresco, florales=floral, dulces=dulce, orientales=oriental, amaderados=amaderado, acuaticos=acuatico, frutales=frutal, aromaticos=aromatico)
if __name__ == '__main__':
    o = f(rec(0, 1130, 2400, 1400), CIRUELA)+f(rec(0, 620, 2400, 640), CIRUELA)
    for i, k in enumerate(TODOS): o += pon(330+(i % 4)*580, 620 if i < 4 else 1300, TODOS[k](), .95)
    open('frascos.svg', 'w').write(hoja(2400, 1400, o, NOCHE2))
