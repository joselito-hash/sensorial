# Escena 9: las cartas y el libro que se despliega. "A veces nos escriben buscando un perfume y terminan contándonos una historia."
from piezas import *
A = argumentos(); g = np.random.default_rng(9)
# cuadro 0 = 28.40 s. Golpes: 28.43 (1), 28.76 (9), 30.43 (51), 32.43 (101)
K0, K1 = -2, 106
for n, c in (('pap_blanco', '#f6f0ea'), ('pap_rojo', '#cf1420'), ('pap_rojo2', '#9c0f19'), ('pap_verde', '#1f5f49'), ('pap_verde2', '#2f7a5f'), ('pap_verde3', '#123c2e'), ('pap_rosa', '#f0a9b0'), ('pap_noche', '#0f3a2f'), ('pap_gris', '#dfe6e3')): mat(n, c, .85)
luz_mat('pap_luz', '#ffcf8f', 1.7); luz_mat('pap_luna', '#fff3dc', 1.25)
def recorte(pts, m, padre, y=0.0, z=0.0, x=0.0, esp=.022, bis=0): return placa(pts, esp, m, bis, padre, (x, y, z))
def circulo(r, n=40, a0=0, a1=TAU): return [(r*math.cos(a), r*math.sin(a)) for a in np.linspace(a0, a1, n, endpoint=abs(a1-a0) < TAU-.01)]
W, H = 2.9, 3.35                                                                              # medio libro: ancho y alto de la hoja
mesa = 'mesa'; mat(mesa, '#7d0b14', .55, grano=(6, .12, .02)); objeto('mesa', [(-14, -9, 0), (14, -9, 0), (14, 9, 0), (-14, 9, 0)], [(0, 1, 2, 3)], mesa)
# libro: tapa de abajo, hojas, y la tapa de atrás que se levanta sobre la bisagra (y=0)
libro = vacio((0, .55, .0)); caja(-W/2-.09, W/2+.09, -H-.09, .02, .0, .05, 'pap_verde3', .012, libro)
for i in range(6): caja(-W/2+.004*i, W/2-.004*i, -H+.01*i, 0, .05+.017*i, .064+.017*i, 'pap_blanco', .002, libro)
z0 = .155; bis = vacio((0, 0, z0), libro, 'bisagra')
def hoja(nombre, color, tapa=None):
    """Hoja rígida que gira sobre la bisagra; con ángulo 0 está acostada al frente y con 90 parada."""
    e = vacio((0, 0, 0), bis, nombre); caja(-W/2, W/2, -H, 0, -.012, .012, color, .003, e)
    if tapa: caja(-W/2-.09, W/2+.09, -H-.09, .02, .018, .062, tapa, .012, e)
    return e
atras = hoja('atras', 'pap_verde', 'pap_verde3'); medio = hoja('medio', 'pap_noche'); caja(-W/2, W/2, -H, 0, .013, .022, 'pap_blanco', .002, medio)
def gira(e, a, k): llave(e, k, rot=(-a, 0, 0))                                                # a=0 acostada hacia el frente (-y), a=pi/2 parada (+z)
def capa(d, grupo): e = vacio(padre=bis, name='capa'); grupo.append((e, d)); return e
A1, A2 = [], []
# estampado de las hojas
for e, cara, col, sem in ((atras, -.013, 'pap_verde2', 1), (medio, -.013, 'pap_gris', 2)):     # estrellas y copos en la cara que mira al frente al levantarse
    r = np.random.default_rng(sem)
    for i in range(26 if sem == 2 else 0): x, y, q = r.uniform(-W/2+.15, W/2-.15), r.uniform(-H+.15, -1.0), r.choice([.014, .02, .03]); objeto('punto', [(x+q*math.cos(a), y+q*math.sin(a), cara-.002) for a in np.linspace(0, TAU, 12, endpoint=False)][::-1], [tuple(range(12))], 'pap_luna', padre=e)
for i in range(9):                                                                            # rayos de papel detrás del frasco
    a = PI*(i+.5)/9; p = [(.0, 0), (3.6*math.cos(a-.085), 3.6*math.sin(a-.085)), (3.6*math.cos(a+.085), 3.6*math.sin(a+.085))]; q = [(max(-W/2+.04, min(W/2-.04, x)), min(H-.05, max(.03, .15+y))) for x, y in p]; objeto('rayo', [(x, -y, -.0145) for x, y in q], [(0, 1, 2)], 'pap_verde2', padre=atras)
# primera doble página: el frasco que buscaban
c = capa(1.15, A1); recorte([(-.62, 0), (.62, 0), (.74, .12), (.74, 1.02), (.60, 1.20), (.24, 1.27), (.24, 1.40), (-.24, 1.40), (-.24, 1.27), (-.60, 1.20), (-.74, 1.02), (-.74, .12)], 'pap_rosa', c); recorte([(-.20, 1.40), (.20, 1.40), (.20, 1.50), (-.20, 1.50)], 'pap_blanco', c, -.012); recorte([(-.31, 1.50), (.31, 1.50), (.31, 1.98), (.22, 2.07), (-.22, 2.07), (-.31, 1.98)], 'pap_rojo', c, -.004)
c = capa(1.30, A1); recorte([(-.56, .10), (.56, .10), (.62, .20), (.62, .72), (.3, .78), (0, .70), (-.3, .64), (-.62, .74), (-.62, .20)], 'pap_rojo', c); recorte([(-.36, .30), (.36, .30), (.36, .98), (-.36, .98)], 'pap_blanco', c, -.03); recorte(circulo(.19), 'pap_rojo', c, -.05, .64); recorte(circulo(.17), 'pap_blanco', c, -.062, .68, .07)
def flor(padre, x, z, r, col, y=0.0, n=6):
    pts = [((r*(.62+.38*abs(math.cos(a*n/2))))*math.cos(a), (r*(.62+.38*abs(math.cos(a*n/2))))*math.sin(a)) for a in np.linspace(0, TAU, 72, endpoint=False)]; recorte(pts, col, padre, y, z, x); recorte([(p*.55, q*.55) for p, q in pts], 'pap_blanco' if col != 'pap_blanco' else 'pap_rosa', padre, y-.025, z, x); recorte(circulo(r*.17, 20), 'pap_rojo2', padre, y-.045, z, x)
def rama(padre, x0, z0_, a, L, n, col='pap_verde2', y=0.0):
    P = [(x0+L*t*math.cos(a)+.12*L*math.sin(t*2.4)*math.sin(a), z0_+L*t*math.sin(a)) for t in np.linspace(0, 1, 12)]; recorte([(x-.018, z) for x, z in P]+[(x+.018, z) for x, z in P[::-1]], col, padre, y)
    for i in range(1, n+1):
        t = i/(n+.3); x, z = P[int(t*11)]
        for s in (-1, 1): b = a+s*.85; l = .30*L*(1-.45*t); pts = [(x+l*u*math.cos(b)+s2*l*.19*math.sin(PI*u)*math.cos(b+PI/2), z+l*u*math.sin(b)+s2*l*.19*math.sin(PI*u)*math.sin(b+PI/2)) for s2, us in ((1, np.linspace(0, 1, 8)), (-1, np.linspace(1, 0, 8)[1:-1])) for u in us]; recorte(pts, col, padre, y-.008*i)
c = capa(.80, A1); [rama(c, s*.62, .0, PI/2-s*b, L, 5, m, y) for s in (-1, 1) for b, L, m, y in ((.30, 1.75, 'pap_verde2', 0), (.72, 1.45, 'pap_verde3', .03))]
c = capa(1.75, A1); flor(c, -.88, .36, .34, 'pap_blanco'); flor(c, .92, .30, .30, 'pap_rojo'); rama(c, -.55, 0, PI/2+.75, .75, 3, 'pap_verde2', .02); rama(c, .62, 0, PI/2-.75, .7, 3, 'pap_verde2', .02)
c = capa(2.25, A1); flor(c, -.42, .17, .20, 'pap_rojo'); flor(c, .46, .15, .19, 'pap_blanco'); flor(c, 1.1, .12, .15, 'pap_rosa'); flor(c, -1.12, .13, .16, 'pap_rosa')
# segunda doble página: la historia
def colina(padre, h, amp, sem, col): f = ondas(4, 2.2, sem); xs = np.linspace(-W/2+.03, W/2-.03, 40); recorte([(-W/2+.03, 0), (W/2-.03, 0)]+[(x, h+amp*f(x)) for x in xs[::-1]], col, padre)
def casita(padre, x, w, h, t, col, y=0.0, z=0.0, luces=((-.22, .30), (.22, .30), (-.22, .66), (.22, .66))):
    recorte([(-w/2, 0), (w/2, 0), (w/2, h), (0, h+t), (-w/2, h)], col, padre, y, z, x); recorte([(-w/2-.07, h-.05), (0, h+t+.02), (w/2+.07, h-.05), (w/2+.07, h+.02), (0, h+t+.10), (-w/2-.07, h+.02)], 'pap_blanco', padre, y-.022, z, x)
    for a, b in luces: q = w*.13; objeto('luz', [(x+a*w-q, y-.0125, z+b*h), (x+a*w+q, y-.0125, z+b*h), (x+a*w+q, y-.0125, z+b*h+2.2*q), (x+a*w-q, y-.0125, z+b*h+2.2*q)], [(0, 1, 2, 3)], 'pap_luz', padre=padre)
def pinito(padre, x, h, col, y=0.0, z=0.0):
    pts = [(-.02*h, 0), (.02*h, 0), (.02*h, .1*h)]
    for i in range(4): pts += [(.30*h*(1-i*.22), (.10+.225*i)*h), (.10*h*(1-i*.25), (.325+.225*i)*h)] if i < 3 else [(.30*h*(1-i*.22), (.10+.225*i)*h), (0, h)]
    recorte(pts+[(-a, b) for a, b in pts[3:-1][::-1]]+[(-.02*h, .1*h)], col, padre, y, z, x)
c = capa(.32, A2); recorte(circulo(.46, 48), 'pap_luna', c, 0, 2.42, .62); colina(c, .95, .10, 3, 'pap_verde3'); [pinito(c, x, h, 'pap_verde', .02, .9) for x, h in ((-1.15, .7), (-.75, .95), (-.30, .72), (1.15, .85))]
c = capa(.80, A2); colina(c, .50, .07, 5, 'pap_gris'); casita(c, -.86, .62, .78, .42, 'pap_rosa', .024, .40); casita(c, .02, .72, 1.0, .50, 'pap_verde2', .024, .42); casita(c, .92, .60, .72, .42, 'pap_rojo2', .024, .40)
c = capa(1.40, A2); colina(c, .26, .06, 8, 'pap_blanco'); casita(c, -1.02, .60, .70, .36, 'pap_rojo', .024, .18); pinito(c, .62, 1.05, 'pap_verde', .024, .15); pinito(c, 1.08, .82, 'pap_verde2', .03, .15)
c = capa(1.95, A2)                                                                            # la familia que cuenta la historia
def persona(x, h, abrigo, bufanda, pelo, y=0.0, s=1):
    w = h*.42; recorte([(x-w*.55, 0), (x+w*.55, 0)]+[(x+w*.5*math.cos(a), h*.42+h*.24*math.sin(a)) for a in np.linspace(0, PI, 18)], abrigo, c, y); recorte(circulo(h*.155, 28), 'pap_piel', c, y-.012, h*.80, x)
    recorte([(h*.175*math.cos(a), h*.175*math.sin(a)) for a in np.linspace(-.1, PI+.1, 22)], pelo, c, y-.026, h*.815, x); recorte([(x-w*.40, h*.60), (x+w*.40, h*.60), (x+w*.38, h*.685), (x-w*.38, h*.685)], bufanda, c, y-.03); recorte([(x+s*w*.10, h*.62), (x+s*w*.32, h*.62), (x+s*w*.36, h*.36), (x+s*w*.16, h*.34)], bufanda, c, y-.036)
mat('pap_piel', '#e2ac8c', .85); mat('pap_pelo', '#3a2018', .85)
persona(-.30, .98, 'pap_verde', 'pap_rojo', 'pap_pelo', 0, -1); persona(.22, .90, 'pap_rojo', 'pap_blanco', 'pap_rojo2', .012, 1); persona(-.02, .52, 'pap_rosa', 'pap_verde3', 'pap_pelo', -.05, 1)
c = capa(2.55, A2); colina(c, .12, .04, 12, 'pap_blanco'); pinito(c, -1.12, .55, 'pap_verde3', .024, .06); pinito(c, 1.12, .44, 'pap_verde', .024, .06)
LZ1 = punto((0, .55-.45, .9), 0, (1, .80, .58), .3); LZ2 = punto((0, .55-1.1, .7), 0, (1, .76, .50), .25); LZ3 = punto((-.2, -2.4, 2.2), 0, (1, .84, .66), .5)
# muro de casilleros con cartas y frascos (desenfocado)
fondo = vacio((0, 5.2, 0)); mat('mueble', '#143f32', .5, coat=.2); cw, ch = 1.25, 1.2; NX, NZ = 8, 8
for i in range(NX+1): caja((i-NX/2)*cw-.04, (i-NX/2)*cw+.04, -.02, .9, 0, NZ*ch, 'mueble', .01, fondo)
for j in range(NZ+1): caja(-NX/2*cw, NX/2*cw, -.02, .9, j*ch-.04, j*ch+.04, 'mueble', .01, fondo)
caja(-NX/2*cw, NX/2*cw, .85, .95, 0, NZ*ch, 'verde3', 0, fondo)
r = random.Random(4)
for i in range(NX):
    for j in range(NZ):
        x = (i-NX/2+.5)*cw; z = j*ch+.04; q = r.random()
        if q < .62:
            for n in range(r.randint(3, 7)): a = r.uniform(-.12, .12); e = vacio((x-.36+.12*n, .3, z+.30), fondo, rot=(0, a, 0)); caja(-.013, .013, -.24, .24, -.30, r.uniform(.12, .30), r.choice(('papel', 'papel', 'pap_rosa', 'papelr', 'pap_gris')), .004, e)
        elif q < .88: frasco(r.randrange(6), fondo, (x, .30, z), .50, (0, 0, r.uniform(-.4, .4)))
        else: e, _ = regalo(.56, .5, .46, r.choice(('papelr', 'papel', 'papelv')), r.choice(('saten', 'blanco')), fondo, loc=(x, .35, z))
r2 = random.Random(40)                                                                        # tres columnas más a la izquierda, para cuando la cámara llega girando
for i in range(-4, 0):
    x = (i-NX/2+.5)*cw; caja((i-NX/2)*cw-.04, (i-NX/2)*cw+.04, -.02, .9, 0, NZ*ch, 'mueble', .01, fondo)
    for j in range(NZ+1): caja((i-NX/2)*cw, (i-NX/2+1)*cw, -.02, .9, j*ch-.04, j*ch+.04, 'mueble', .01, fondo)
    for j in range(NZ):
        z = j*ch+.04
        if r2.random() < .7:
            for n in range(r2.randint(3, 7)): a = r2.uniform(-.12, .12); e = vacio((x-.36+.12*n, .3, z+.30), fondo, rot=(0, a, 0)); caja(-.013, .013, -.24, .24, -.30, r2.uniform(.12, .30), r2.choice(('papel', 'papel', 'pap_rosa', 'papelr', 'pap_gris')), .004, e)
        else: frasco(r2.randrange(6), fondo, (x, .30, z), .50, (0, 0, r2.uniform(-.4, .4)))
caja(-NX/2*cw-4*cw, -NX/2*cw, .85, .95, 0, NZ*ch, 'verde3', 0, fondo)
funde(fondo)
for i in range(60):                                                                           # lucecitas del mueble
    x = -4.6+9.2*i/59; esfera((x, 5.02, 6.6+.45*math.cos(i*.42)), .05, 'foco', seg=8)
for i in range(34): esfera((g.uniform(-4.4, 4.4), 5.0, g.uniform(.6, 8.6)), .038, 'foco', seg=8)
# sobres sobre la mesa y sobres que llegan volando
for x, y, a, p, s in ((-2.05, -2.5, .5, 'papel', 'lacar'), (1.95, -2.9, -.35, 'pap_rosa', 'lacar'), (2.35, -1.2, .8, 'papel', 'lacav'), (-2.4, -.4, -.5, 'papel', 'lacar'), (-1.1, -3.75, -.2, 'papel', 'lacav')): e, _ = sobre(1.15, .80, loc=(x, y, .02+g.uniform(0, .02)), rot=(0, 0, a), papel=p, sello=s); funde(e)
e, _ = regalo(.8, .8, .62, 'papelr', 'blanco', loc=(-2.15, .9, 0), rot=(0, 0, .3)); funde(e); frasco(1, None, (2.25, .7, 0), .85, (0, 0, .2)); frasco(5, None, (2.75, .1, 0), .70, (0, 0, .2))
cielo('#1a0608', '#3a0a10', 1.0, luz=(.34, .27, .24, 1), fuerza_luz=.55); area((-4.5, -5, 7), (0, 0, .8), 3, 3, 430, (1, .93, .86)); area((5, -3.5, 4), (0, 0, 1), 2.2, 3, 120, (1, .80, .66)); area((0, 2.6, 6.5), (0, 5.6, 2.2), 6, 1.5, 120, (1, .82, .62))
cam = Camara(38, .16)
for k in range(K0-1, K1+2):
    t = k/FPS; u = suave5((k+8)/34); v = (k+2)/104; ang = -.20+.44*suave(v); d = 8.0-1.35*suave(v*1.1)+1.3*(1-u); el = .34-.05*v; pos = (d*math.sin(ang)*math.cos(el), -d*math.cos(ang)*math.cos(el), 1.15+d*math.sin(el)+.5*(1-u)); mi = (0, -.30, 2.28); fo = d-.62; z = min(1, max(0, (k-86)/16))**2.6; luna = Vector((.62, .55-.32-.10, .155+2.40)); D1 = 1.76; lente = Vector((luna.x, luna.y-D1, luna.z-.235)); fin_mira = Vector((luna.x, luna.y, luna.z-.275))   # al final la cámara se va hacia la luna de papel, que se vuelve la primera esfera
    e = 1-(1-z) if z <= 0 else z; lg = math.exp(math.log(d)*(1-e)+math.log(D1)*e); q = (lg-D1)/(d-D1); pos = tuple(lente.lerp(Vector(pos), q)); mi = tuple(fin_mira.lerp(Vector(mi), q)); cam.en(k, pos, mi, foco=fo*q+(D1)*(1-q))
    b = rebote((k-1)/19)*math.radians(97)+.0; a = suave5((k-47)/13)*.5+rebote((k-50)/22)*.5; a = max(a, 0)*math.radians(96); b = max(b, .002); gira(atras, b if a < b-.03 else a+.03, k); gira(medio, a, k)
    bb = b if a < b-.03 else a+.03
    for grupo, base, dirr, act in ((A1, a, bb, True), (A2, 0.0, a, True)):
        for e, d_ in grupo: llave(e, k, loc=(0, -d_*math.cos(base), d_*math.sin(base)+(.013 if grupo is A2 else .024)), rot=(PI/2-dirr if False else -(dirr-PI/2), 0, 0))
    vis2 = a > .004; vis1 = a < math.radians(93)
    for grupo, vv in ((A1, vis1), (A2, vis2)):
        for e, _ in grupo:
            for h in e.children: h.hide_render = not vv; h.keyframe_insert('hide_render', frame=k)
    LZ1.data.energy = 26*suave((k-4)/12)*(1-suave((k-47)/8))+20*suave((k-58)/12); LZ1.data.keyframe_insert('energy', frame=k); LZ2.data.energy = 16*suave((k-60)/14); LZ2.data.keyframe_insert('energy', frame=k); LZ3.data.energy = 60*suave(k/14); LZ3.data.keyframe_insert('energy', frame=k)
# el sobre del corte se aleja de la cámara y cae a la mesa; otros llegan girando
def vuela(e, k0, k1, a, b, c, fin, giros, rf):
    e.rotation_mode = 'QUATERNION'; qa = None
    for k in range(K0-1, K1+2):
        w = min(1, max(0, (k-k0)/(k1-k0))); s = 1-(1-w)**1.7; p = Vector(a)*(1-s)**3+Vector(b)*3*s*(1-s)**2+Vector(c)*3*s*s*(1-s)+Vector(fin)*s**3; m = (1-s)**1.25; q = Euler(rf).to_quaternion() @ Euler([m*x for x in giros]).to_quaternion()
        if qa is not None and qa.dot(q) < 0: q.negate()
        qa = q.copy(); e.location = p; e.rotation_quaternion = q; e.keyframe_insert('location', frame=k); e.keyframe_insert('rotation_quaternion', frame=k)
import carta as CA
# la cámara llega girando: viene siguiendo a la carta que salió del pueblo
for k in range(K0-1, 17):
    q = Quaternion((0, 0, 1), -math.radians(CA.giro_despues(710+k))); scn.frame_set(k); cam.o.rotation_quaternion = q @ cam.o.rotation_quaternion; cam.o.keyframe_insert('rotation_quaternion', frame=k)
s1, _ = sobre(); s1.rotation_mode = 'QUATERNION'; pa = None
for k in range(K0-1, K1+2):
    if k <= 12: scn.frame_set(k); m = Matrix.LocRotScale(cam.o.location, cam.o.rotation_quaternion, None); p, gi = CA.lugar(710+k); q = m.to_quaternion() @ Euler(gi).to_quaternion(); p = m @ Vector(p)
    else: p = Vector((1.55, -3.9, .06)); q = Euler((0, 0, .42)).to_quaternion()
    if pa is not None and pa.dot(q) < 0: q.negate()
    pa = q.copy(); s1.location = p; s1.rotation_quaternion = q; s1.keyframe_insert('location', frame=k); s1.keyframe_insert('rotation_quaternion', frame=k)
for i, (k0, k1, a, b, c, fin, gi, rf, p, s) in enumerate(((4, 40, (-4.5, -4.5, 5.5), (-3.2, -3, 5.8), (-2.4, -2.6, 2.6), (-1.62, -3.35, .09), (3.8, 1.2, 5.0), (0, 0, -.5), 'pap_rosa', 'lacar'), (22, 62, (5.0, -3, 6.2), (3.4, -2.6, 5.6), (2.9, -2.2, 2.0), (2.15, -2.15, .10), (-3.6, 2.0, -5.0), (0, 0, .35), 'papel', 'lacar'), (52, 100, (-5.0, -2.0, 5.6), (-3.8, -2, 5.4), (-2.9, -1.4, 2.4), (-2.3, -1.45, .06), (4.2, -1.6, 4.0), (0, 0, .9), 'papel', 'lacav'))):
    e, _ = sobre(1.1, .78, papel=p, sello=s); vuela(e, k0, k1, a, b, c, fin, gi, rf)
lc = area((0, 0, 0), (0, 0, -1), .6, .6, 0, (1, .93, .86), cam.o); lc.location = (-.35, .55, .25); lc.rotation_euler = (-.60, -.30, 0)
for k in range(K0-1, K1+2): lc.data.energy = 15*CA.distancia(710+max(0, k))**2*(1-suave((k-4)/8)); lc.data.keyframe_insert('energy', frame=k)
# el foco pasa de la carta al libro conforme ella se va
for k in range(K0-1, 17):
    scn.frame_set(k); w = suave((k-2)/10); cam.c.dof.focus_distance = 1/((1-w)/1.0+w/cam.c.dof.focus_distance); cam.c.dof.keyframe_insert('focus_distance', frame=k); cam.c.dof.aperture_fstop = math.exp(math.log(2.2)*(1-w)+math.log(.16)*w); cam.c.dof.keyframe_insert('aperture_fstop', frame=k)
rinde(A)
