# Flores, frutas y especias del jardín de noche: todo dibujado con curvas, con dos o tres tonos por pieza y la luz desde arriba a la izquierda.
import random
from trazos import *
TAU = 2*PI
VERDE, VERDE2, VERDE3 = '#6f9b85', '#47695b', '#33493f'
def suave(P, cierra=True):
    m = len(P); d = f'M{n(P[0][0])} {n(P[0][1])}'
    for i in range(m if cierra else m-1):
        p1, p2 = P[i], P[(i+1) % m]; p0 = P[i-1] if (cierra or i > 0) else p1; p3 = P[(i+2) % m] if (cierra or i+2 < m) else p2
        d += f'C{n(p1[0]+(p2[0]-p0[0])/6)} {n(p1[1]+(p2[1]-p0[1])/6)} {n(p2[0]-(p3[0]-p1[0])/6)} {n(p2[1]-(p3[1]-p1[1])/6)} {n(p2[0])} {n(p2[1])}'
    return d+('Z' if cierra else '')
def poli(P): return 'M'+'L'.join(f'{n(x)} {n(y)}' for x, y in P)+'Z'
def _lomo(L, curva, m=48):
    C = [(L*i/m, -curva*L*4*(i/m)*(1-i/m)) for i in range(m+1)]; N = []
    for i in range(m+1):
        a, b = C[max(0, i-1)], C[min(m, i+1)]; dx, dy = b[0]-a[0], b[1]-a[1]; q = math.hypot(dx, dy); N.append((dy/q, -dx/q))
    return C, N
def hoja_(L, W, c=VERDE, curva=.10, p=.80, venas=6, dos=None, vena=None):
    """Hoja que nace en (0, 0) y crece hacia la derecha: mitad clara, mitad oscura y nervaduras."""
    osc = dos or mez(c, NOCHE, .34); vena = vena or mez(c, CREMA, .38); C, N = _lomo(L, curva); m = len(C)-1; w = [W*math.sin(PI*(i/m)**p)**.92 for i in range(m+1)]
    A = [(C[i][0]+N[i][0]*w[i], C[i][1]+N[i][1]*w[i]) for i in range(m+1)]; B = [(C[i][0]-N[i][0]*w[i], C[i][1]-N[i][1]*w[i]) for i in range(m+1)]
    o = f(poli(A+C[::-1]), c)+f(poli(B+C[::-1]), osc); v = ''
    for j in range(1, venas+1):
        i = int(m*(.06+.80*j/(venas+1))); k = min(m, i+int(m*.17))
        for E in (A, B): x, y = C[k][0]+(E[k][0]-C[k][0])*.80, C[k][1]+(E[k][1]-C[k][1])*.80; q = min(m, i+int(m*.10)); v += f'M{n(C[i][0])} {n(C[i][1])}Q{n(C[q][0]+(E[q][0]-C[q][0])*.30)} {n(C[q][1]+(E[q][1]-C[q][1])*.30)} {n(x)} {n(y)}'
    return o+raya(v, vena, max(1.2, W*.028), opacity='.55')+raya('M'+'L'.join(f'{n(x)} {n(y)}' for x, y in C[:int(m*.95)]), vena, max(1.6, W*.055))
def rama(L, hojas=7, tam=.34, c=VERDE, curva=.14, ancho=.30, seed=1, tallo=None, punta=True):
    """Rama con hojas alternadas; nace en (0, 0) y crece hacia la derecha."""
    g = random.Random(seed); C, N = _lomo(L, curva); m = len(C)-1; tallo = tallo or mez(c, NOCHE, .45); o = ''; T = raya('M'+'L'.join(f'{n(x)} {n(y)}' for x, y in C), tallo, L*.014)
    for j in range(hojas):
        s = .14+.80*j/max(1, hojas-1); i = int(m*s); a = math.degrees(math.atan2(C[min(m, i+1)][1]-C[i][1], C[min(m, i+1)][0]-C[i][0])); q = L*tam*(1-.42*s)*g.uniform(.92, 1.08); lado = 1 if j % 2 else -1
        o += pon(C[i][0], C[i][1], hoja_(q, q*ancho, mez(c, NOCHE, .16*(j % 3)), .10*lado*-1, venas=5), giro=a+lado*g.uniform(40, 56))
    if punta: o += pon(C[m][0], C[m][1], hoja_(L*tam*.62, L*tam*.62*ancho, c, .04, venas=4), giro=math.degrees(math.atan2(C[m][1]-C[m-1][1], C[m][0]-C[m-1][0])))
    return T+o
def eucalipto(L, pares=7, r=.105, c='#8fb8a8', curva=.16, seed=1):
    """Rama de hojas redondas."""
    g = random.Random(seed); C, N = _lomo(L, curva); m = len(C)-1; o = raya('M'+'L'.join(f'{n(x)} {n(y)}' for x, y in C), mez(c, NOCHE, .5), L*.012)
    for j in range(pares):
        s = .10+.88*j/(pares-1); i = int(m*s); q = L*r*(1-.50*s)
        for lado in (-1, 1):
            k = 1.0 if lado > 0 else .92; x, y = C[i][0]+N[i][0]*lado*q*.92, C[i][1]+N[i][1]*lado*q*.92; t = mez(c, NOCHE, g.uniform(.0, .30)); a = g.uniform(-20, 20); rr = q*k*g.uniform(.94, 1.06)
            o += pon(x, y, f'<ellipse rx="{n(rr)}" ry="{n(rr*.90)}" fill="{t}"/>'+f(f'M{n(-rr)} 0A{n(rr)} {n(rr*.90)} 0 0 0 {n(rr)} 0Z', mez(t, NOCHE, .24))+raya(f'M{n(-rr*.9)} 0H{n(rr*.7)}', mez(t, CREMA, .4), rr*.055), giro=a+math.degrees(math.atan2(N[i][1]*lado, N[i][0]*lado)))
    return o
def _petalo(a, w, r, punta=.05, onda=.018, fase=0.0, m=30):
    P = []
    for i in range(m+1): u = -1+2*i/m; q = r*(1-.20*abs(u)**3+punta*math.exp(-(u/.26)**2)+onda*math.sin(u*5.2+fase)); P.append((q*math.cos(a+w*u), q*math.sin(a+w*u)))
    return P
def rosa(R, c, seed=1, luz=(-.6, -.8)):
    """Rosa abierta vista de frente: capas de pétalos con el labio claro y la sombra de la capa de arriba."""
    g = random.Random(seed); claro, medio, osc, hondo = mez(c, CREMA, .42), c, mez(c, NOCHE, .30), mez(c, NOCHE, .56); o = ''; a0 = g.uniform(0, TAU)
    capas = [(5, 1.0, .74, 0), (5, .80, .72, .63), (5, .61, .74, 1.24), (4, .44, .92, 1.9), (3, .30, 1.20, 2.6)]
    for q, (m, r, w, fa) in enumerate(capas):
        r *= R; P = []
        for i in range(m): P.append((a0+fa+TAU*i/m+g.uniform(-.07, .07), w*g.uniform(.95, 1.06), r*g.uniform(.95, 1.05), g.uniform(.02, .08), g.uniform(0, 6)))
        if q:                                                                                   # sombra de esta capa sobre la de abajo
            s = ''
            for a, w_, r_, pu, fs in P: E = _petalo(a, w_*1.03, r_*1.05, pu, .018, fs); s += poli([(x-luz[0]*R*.045, y-luz[1]*R*.045) for x, y in E]+[(0, 0)])
            o += f(s, hondo, opacity='.62')
        for j, (a, w_, r_, pu, fs) in enumerate(P):
            E = _petalo(a, w_, r_, pu, .018, fs); k = (math.cos(a)*luz[0]+math.sin(a)*luz[1]+1)/2; base = mez(mez(osc, medio, .25+.75*k), hondo, .10*q); labio = mez(mez(medio, claro, .30+.70*k), osc, .07*q); t = .17+.05*math.sin(fs)
            m_ = len(E)-1; I = [(x*(1-t*math.cos((-1+2*i/m_)*PI/2)**.62), y*(1-t*math.cos((-1+2*i/m_)*PI/2)**.62)) for i, (x, y) in enumerate(E)]
            lado = poli([(0, 0), E[0]]+E[:int(m_*.24)][1:]+[(E[int(m_*.24)][0]*.30, E[int(m_*.24)][1]*.30)])
            o += f(poli(E+[(0, 0)]), base)+f(poli(I+[(0, 0)]), mez(base, hondo, .16))+f(lado, mez(base, hondo, .34), opacity='.75')+f(poli(E+I[::-1]), labio)
    r = .205*R; x = y = 0.0
    for q in range(5):                                                                          # botón del centro, en espiral
        t = [osc, medio, mez(osc, hondo, .5), mez(medio, claro, .35), hondo][q]; o += bola(x, y, r, t); a = a0+q*2.35; x, y = x+math.cos(a)*r*.20, y+math.sin(a)*r*.20; r *= .70
    return o
def flor(R, c=CREMA, petalos=5, centro='#eac28f', giro=0.0, ancho=.40, seed=1, punta=.62):
    """Flor blanca (azahar, jazmín): pétalos de dos tonos con sus pliegues y estambres."""
    g = random.Random(seed); o = ''; som = mez(c, '#8d6f80', .42); lin = mez(c, '#8d6f80', .62); S = ''
    for i in range(petalos):
        a = giro+360*i/petalos+g.uniform(-4, 4); L = R*g.uniform(.96, 1.04); W = R*ancho; m = 40; C, N = _lomo(L, .03*g.choice((-1, 1)), m); w = [W*math.sin(PI*(j/m)**punta)**.80 if 0 < j < m else 0 for j in range(m+1)]
        A = [(C[j][0]+N[j][0]*w[j], C[j][1]+N[j][1]*w[j]) for j in range(m+1)]; B = [(C[j][0]-N[j][0]*w[j], C[j][1]-N[j][1]*w[j]) for j in range(m+1)]; k = (math.cos(math.radians(a))*-.6+math.sin(math.radians(a))*-.8+1)/2; t = mez(mez(c, som, .55), c, .35+.65*k)
        S += pon(R*.035, R*.05, f(poli(A+B[::-1]), mez(NOCHE, '#5b4350', .35), opacity='.55'), giro=a) if i else ''
        q = f(poli(A+C[::-1]), t)+f(poli(B+C[::-1]), mez(t, som, .55)); v = ''.join(f'M{n(L*.16)} {n(W*u*.25)}Q{n(L*.45)} {n(W*u*.80)} {n(L*.74)} {n(W*u*.62)}' for u in (-.62, .62)); o += pon(0, 0, q+raya(v, lin, R*.012, opacity='.55')+raya(f'M{n(L*.12)} 0Q{n(L*.45)} {n(C[m//2][1])} {n(L*.80)} {n(C[int(m*.8)][1])}', lin, R*.016, opacity='.7'), giro=a)
    e = ''
    for i in range(11): a = TAU*i/11+g.uniform(-.1, .1); r = R*g.uniform(.20, .29); e += raya(f'M0 0L{n(r*math.cos(a))} {n(r*math.sin(a))}', mez(centro, CREMA, .35), R*.020)+bola(r*math.cos(a), r*math.sin(a), R*.038, centro)
    return S+o+bola(0, 0, R*.12, mez(centro, NOCHE, .30), opacity='.55')+e+bola(-R*.01, -R*.01, R*.075, mez(centro, CREMA, .30))
NAR = ('#e9824d', '#f6b394', '#c25a35', '#fbd9c2')
def rodaja(R, c=NAR, gajos=10, grosor=.10, giro=0.0, seed=1):
    """Rodaja de cítrico con su canto y sus gajos."""
    m, cl, osc, piel = c; g = random.Random(seed); o = bola(R*grosor*.65, R*grosor, R, osc)+bola(0, 0, R, m)+bola(0, 0, R*.925, piel); s = p = ''
    for i in range(gajos):
        a0, a1 = TAU*i/gajos+.055+giro, TAU*(i+1)/gajos-.055+giro; am = (a0+a1)/2; q = [(R*.105*math.cos(am), R*.105*math.sin(am), R*.02), (R*.84*math.cos(a0+.02), R*.84*math.sin(a0+.02), R*.07), (R*.885*math.cos(am), R*.885*math.sin(am), R*.5), (R*.84*math.cos(a1-.02), R*.84*math.sin(a1-.02), R*.07)]
        s += camino(q)
        for k in range(5): a = am+g.uniform(-.17, .17); r0 = R*g.uniform(.36, .60); r1 = r0+R*g.uniform(.10, .18); w = .035; p += f'M{n(r0*math.cos(a))} {n(r0*math.sin(a))}Q{n((r0+r1)/2*math.cos(a+w*1.4))} {n((r0+r1)/2*math.sin(a+w*1.4))} {n(r1*math.cos(a))} {n(r1*math.sin(a))}Q{n((r0+r1)/2*math.cos(a-w*1.4))} {n((r0+r1)/2*math.sin(a-w*1.4))} {n(r0*math.cos(a))} {n(r0*math.sin(a))}Z'
    return o+f(s, mez(m, cl, .42))+f(p, mez(cl, CREMA, .45))+raya(f'M{n(-R*.93)} {n(-R*.25)}A{n(R*.963)} {n(R*.963)} 0 0 1 {n(-R*.18)} {n(-R*.945)}', mez(cl, CREMA, .4), R*.026)
def naranja(R, c=NAR, seed=1):
    m, cl, osc, _ = c; g = random.Random(seed); d = f'M{n(-R)} 0A{n(R)} {n(R)} 0 1 1 {n(R)} 0A{n(R)} {n(R)} 0 1 1 {n(-R)} 0Z'; pts = ''
    for i in range(44): a, r = g.uniform(0, TAU), R*g.uniform(0, .90)**.7; pts += bola(r*math.cos(a), r*math.sin(a), R*.016, osc, opacity='.55')
    return f(d, osc)+recorta(d, bola(-R*.16, -R*.18, R*.98, m)+bola(-R*.30, -R*.34, R*.62, mez(m, cl, .45))+pts)+raya(f'M{n(-R*.78)} {n(-R*.28)}A{n(R*.84)} {n(R*.84)} 0 0 1 {n(-R*.36)} {n(-R*.74)}', mez(cl, CREMA, .5), R*.06)
def cereza(R, c='#d7141f'):
    """Dos cerezas con su rabito y una hoja; el (0, 0) es la punta del rabito."""
    osc, cl = mez(c, NOCHE, .42), mez(c, CREMA, .40); o = ''
    for x, y, r in ((-.95*R, 3.0*R, R), (1.05*R, 3.35*R, .96*R)):
        o += raya(f'M0 0Q{n(x*.25)} {n(y*.55)} {n(x)} {n(y-r*.72)}', '#8a7a4e', R*.10); d = f'M{n(x)} {n(y-r*.74)}C{n(x+r*.42)} {n(y-r*1.12)} {n(x+r*1.06)} {n(y-r*.72)} {n(x+r)} {n(y+r*.08)}C{n(x+r*.96)} {n(y+r*.72)} {n(x+r*.42)} {n(y+r)} {n(x)} {n(y+r)}C{n(x-r*.42)} {n(y+r)} {n(x-r*.96)} {n(y+r*.72)} {n(x-r)} {n(y+r*.08)}C{n(x-r*1.06)} {n(y-r*.72)} {n(x-r*.42)} {n(y-r*1.12)} {n(x)} {n(y-r*.74)}Z'
        o += f(d, osc)+recorta(d, bola(x-r*.20, y-r*.14, r*.98, c)+bola(x-r*.30, y-r*.30, r*.56, mez(c, cl, .30)))+raya(f'M{n(x-r*.70)} {n(y-r*.10)}Q{n(x-r*.66)} {n(y-r*.52)} {n(x-r*.34)} {n(y-r*.62)}', CREMA, r*.12, opacity='.9')
    return o+pon(0, 0, hoja_(R*2.5, R*.62, VERDE, .12, venas=5), giro=18)
def lavanda(L, c='#d9b4ec', curva=.08, seed=1):
    """Espiga de lavanda; nace en (0, 0) y crece hacia la derecha."""
    g = random.Random(seed); C, N = _lomo(L, curva); m = len(C)-1; o = raya('M'+'L'.join(f'{n(x)} {n(y)}' for x, y in C[:int(m*.93)]), VERDE2, L*.013)
    for j in range(11):
        s = .44+.055*j; i = min(m, int(m*s)); q = L*.034*(1.12-.055*j); a = math.degrees(math.atan2(C[min(m, i+1)][1]-C[i-1][1], C[min(m, i+1)][0]-C[i-1][0]))
        for k in (2, -2, 1, -1, 0):
            if j == 10 and abs(k) == 2: continue
            t = mez(mez(c, NOCHE, .42), c, .30+.35*((k+2)/4)+g.uniform(0, .35)); o += pon(C[i][0]+N[i][0]*k*q*.55, C[i][1]+N[i][1]*k*q*.55, f'<ellipse cx="{n(q*.7)}" rx="{n(q*1.02)}" ry="{n(q*.52)}" fill="{t}"/>', giro=a-k*24)
    return o
def anis(R, c='#9a6a4c', seed=1):
    g = random.Random(seed); cl, osc = mez(c, CREMA, .28), mez(c, NOCHE, .50); o = ''
    for i in range(8):
        a = 45*i+g.uniform(-5, 5); L = R*g.uniform(.86, 1.05); W = R*.185; m = 24; w = [W*math.sin(PI*(j/m)**.62)**.8 if 0 < j < m else 0 for j in range(m+1)]; A = [(L*j/m, -w[j]) for j in range(m+1)]; B = [(L*j/m, w[j]) for j in range(m+1)]
        o += pon(0, 0, f(poli(A+B[::-1]), c)+f(poli(A+[(L*j/m, -w[j]*.35) for j in range(m, -1, -1)]), cl)+f(poli([(L*(.22+.66*j/m), -w[int(m*(.22+.66*j/m))]*.42*math.sin(PI*j/m)**.5) for j in range(m+1)]+[(L*(.22+.66*j/m), w[int(m*(.22+.66*j/m))]*.42*math.sin(PI*j/m)**.5) for j in range(m, -1, -1)]), osc)+f'<ellipse cx="{n(L*.52)}" rx="{n(L*.13)}" ry="{n(W*.30)}" fill="{mez(ROJO, NOCHE, .42)}"/><ellipse cx="{n(L*.49)}" cy="{n(-W*.07)}" rx="{n(L*.05)}" ry="{n(W*.07)}" fill="{mez(c, CREMA, .7)}"/>', giro=a)
    return o+bola(0, 0, R*.12, osc)+bola(-R*.02, -R*.02, R*.07, cl)
def canela(L, r, c='#b9744c', seed=1):
    """Raja de canela acostada, de (0, 0) hacia la derecha."""
    g = random.Random(seed); cl, osc, h = mez(c, CREMA, .32), mez(c, NOCHE, .34), mez(c, NOCHE, .62); o = f(rec(0, -r, L, r, r*.35), c)+f(rec(0, r*.18, L, r, r*.30), osc)+f(rec(L*.02, -r*.90, L*.97, -r*.52, r*.18), cl); v = ''
    for i in range(9): x = L*g.uniform(.05, .72); y = r*g.uniform(-.45, .85); v += f'M{n(x)} {n(y)}h{n(L*g.uniform(.08, .20))}'
    o += raya(v, h, r*.06, opacity='.5'); e = f'<ellipse cx="{n(L)}" rx="{n(r*.52)}" ry="{n(r)}" fill="{cl}"/><ellipse cx="{n(L)}" rx="{n(r*.42)}" ry="{n(r*.86)}" fill="{osc}"/>'
    for s in (-1, 1): e += raya(f'M{n(L)} {n(s*r*.86)}C{n(L+r*.46)} {n(s*r*.80)} {n(L+r*.36)} {n(s*r*.10)} {n(L)} {n(s*r*.16)}C{n(L-r*.24)} {n(s*r*.20)} {n(L-r*.22)} {n(s*r*.55)} {n(L)} {n(s*r*.52)}', cl, r*.13)
    return o+e
def madera(R, c='#c99a72', seed=1):
    """Rodaja de tronco con sus anillos."""
    g = random.Random(seed); cor, cl, osc = '#7c5544', mez(c, CREMA, .28), mez(c, NOCHE, .30)
    def an(r, k): return suave([(r*(1+k*math.sin(3*a+1)+k*.6*math.sin(5*a+seed))*math.cos(a), r*(1+k*math.sin(3*a+1)+k*.6*math.sin(5*a+seed))*math.sin(a)) for a in [TAU*i/26 for i in range(26)]])
    o = pon(R*.07, R*.11, f(an(R, .02), mez(cor, NOCHE, .45)))+f(an(R, .02), cor)+f(an(R*.91, .02), cl)+f(an(R*.80, .024), c)
    for i, q in enumerate((.70, .58, .47, .36, .25, .15)): o += pon(-R*.02*i, -R*.015*i, raya(an(R*q, .03), osc, R*.018*(1+.5*(i % 2)), opacity='.75'))
    return o+pon(-R*.10, -R*.08, bola(0, 0, R*.055, osc))+f(poli([(R*.12, R*.06), (R*.86, R*.30), (R*.88, R*.24)]), mez(c, NOCHE, .45))
