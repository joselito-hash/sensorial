# Escena 8: el pueblo nevado con su carrusel de frascos. "Este ha sido un año extraordinario, y se lo debemos a ustedes."
from piezas import *
A = argumentos()
g = np.random.default_rng(3)
def alto(x, y):
    """Relieve: plaza plana y una loma que sube hacia atrás."""
    r = np.hypot(x, y); return 2.1*np.clip((y-2.2)/9, 0, 1.4)**1.25+.32*np.clip((np.abs(x)-2.4)/4, 0, 1.5)**1.5-.55*np.clip((-y-3.0)/5, 0, 2)**1.4+.035*np.sin(x*1.7+1)*np.cos(y*1.3)*np.clip((r-1.9)/2, 0, 1)
u = np.linspace(-11, 11, 150); v = np.linspace(-11, 15, 170); X, Y = np.meshgrid(u, v, indexing='ij'); rejilla(X, Y, alto(X, Y), 'nieve', name='suelo')
VENT = []
def pon(x, y, w, d, h, t, m, rot=0, **k): e, v = casa(w, d, h, t, m, loc=(x, y, float(alto(x, y))-.05), rot=rot, **k); VENT.append((x, y, v)); return e
# anillo alrededor de la plaza y tres filas que suben la loma
pon(-2.75, .4, 1.5, 1.3, 1.65, .95, 'verde', .62, seed=1, tienda=True, chimenea=False); pon(2.80, .7, 1.45, 1.3, 1.9, .9, 'rojo', -.60, seed=2, tienda=True, chimenea=False)
pon(-1.75, 2.7, 1.35, 1.2, 1.75, 1.0, 'blanco', .22, seed=3); pon(.05, 3.3, 1.75, 1.3, 2.05, 1.15, 'verde2', 0, seed=4, tienda=True); pon(1.85, 2.9, 1.25, 1.2, 1.6, .95, 'rosa', -.2, seed=5)
pon(-3.9, 3.1, 1.4, 1.2, 1.8, .9, 'rojo', .4, seed=6); pon(3.9, 3.3, 1.5, 1.2, 1.7, 1.0, 'blanco', -.42, seed=7)
pon(-2.7, 5.4, 1.4, 1.2, 1.7, 1.0, 'verde', .2, seed=8); pon(-.9, 5.8, 1.3, 1.2, 1.9, 1.05, 'rosa', .05, seed=9); pon(.95, 5.9, 1.4, 1.2, 1.6, 1.0, 'rojo', -.05, seed=10); pon(2.75, 5.6, 1.35, 1.2, 1.85, .95, 'verde2', -.22, seed=11)
pon(-4.7, 5.9, 1.4, 1.2, 1.6, .9, 'blanco', .35, seed=12); pon(4.7, 6.0, 1.4, 1.2, 1.7, .9, 'verde', -.35, seed=13)
pon(-1.9, 8.2, 1.4, 1.2, 1.8, 1.0, 'rojo', .1, seed=14); pon(.1, 8.5, 1.3, 1.2, 2.2, 1.3, 'blanco', 0, seed=15); pon(2.0, 8.3, 1.4, 1.2, 1.7, 1.0, 'verde', -.1, seed=16); pon(-3.9, 8.3, 1.3, 1.2, 1.6, .9, 'rosa', .2, seed=17); pon(4.0, 8.4, 1.3, 1.2, 1.7, .9, 'rojo', -.2, seed=18)
ARB = [cepillo(1.9, .60, 20+i, 9000, escarcha=.42) for i in range(3)]
for i in range(120):
    for _ in range(40):
        x, y = g.uniform(-9, 9), g.uniform(-5.0, 12.5); s = g.uniform(.45, 1.10)
        if math.hypot(x, y) < 2.35 or any(math.hypot(x-a, (y-b)*(1.0 if y > b else .75)) < .98 for a, b, _ in VENT) or (y < 0 and abs(x) < 1.75+.25*(-y)): continue
        break
    else: continue
    copia(ARB[i % 3], (x, y, float(alto(x, y))+.03), (0, 0, g.random()*6), s)
for a in ARB: esconde(a)
for x, y, e in ((-3.3, -3.9, 1.0), (3.5, -4.4, .9), (-2.75, -5.7, .62), (3.0, -6.2, .55), (-4.1, -2.0, 1.15), (4.2, -1.9, 1.1), (-3.6, -.9, .7), (3.75, -.8, .75)): esconde(copia(ARB[int(e*10) % 3], (x, y, float(alto(x, y))+.03), (0, 0, x), e), False)
for x, y, w, m, l, r in ((-1.65, -2.25, .42, 'papelv', 'saten', .3), (-1.98, -2.0, .30, 'papel', 'saten', -.4), (1.72, -2.1, .46, 'papel', 'saten', -.25), (2.1, -2.35, .30, 'papelr', 'blanco', .5), (1.5, -4.35, .36, 'papelv', 'saten', .7), (-1.2, -5.0, .34, 'papelr', 'blanco', .2)): e, _ = regalo(w, w, w*.8, m, l, loc=(x, y, float(alto(x, y))-.02), rot=(0, 0, r)); funde(e)
# camino de listón rojo que sale del frente y llega al carrusel
t = np.linspace(0, 1, 140); py = -9.5+8.1*t; px = 1.15*np.sin((py+1.4)*.72)*np.clip((-py-1.2)/2.5, 0, 1); P = np.c_[px, py, alto(px, py)+.055+.018*np.sin(t*55)]; cinta(P, .80, W=(1, 0, 0), comba=.02, k=9)
for x, y in ((-1.95, -1.25), (1.95, -1.25), (-2.1, -3.0), (2.0, -3.0)): farol(loc=(x, y, float(alto(x, y))), alto=1.15, luz=9)
# carrusel
car = vacio((0, 0, .06)); fijo = vacio(padre=car); cil(0, 0, -.1, 1.62, .16, 'blanco', .03, 72, fijo); cil(0, 0, .05, 1.52, .08, 'rojo', .02, 72, fijo); gira = vacio((0, 0, .13), car, 'gira'); q = vacio(padre=gira)
cil(0, 0, 0, .30, 2.0, 'blanco', .02, 32, q); torno([(.31, .1), (.33, .13), (.33, .22), (.31, .25)], 'cromo', seg=32, padre=q); torno([(.31, 1.7), (.34, 1.74), (.34, 1.86), (.31, 1.9)], 'cromo', seg=32, padre=q)
NG = 16
for i in range(NG):                                                                            # toldo a gajos
    a0, a1 = TAU*i/NG, TAU*(i+1)/NG; vs = []; m = 'rojo' if i % 2 else 'blanco'
    for r, z in ((0, 2.98), (.25, 2.84), (.70, 2.62), (1.20, 2.42), (1.66, 2.26)):
        for k in range(5): a = a0+(a1-a0)*k/4; c = 1+.012*math.sin(PI*k/4); vs.append((r*c*math.cos(a), r*c*math.sin(a), z+.03*math.sin(PI*k/4)*r))
    objeto('gajo', vs, [(j*5+k, j*5+k+1, (j+1)*5+k+1, (j+1)*5+k) for j in range(4) for k in range(4)], m, True, q)
    vs = [(1.665*math.cos(a0+(a1-a0)*k/10), 1.665*math.sin(a0+(a1-a0)*k/10), z) for k in range(11) for z in (2.27, 2.10-.11*math.sin(PI*k/10))]; objeto('faldon', vs, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(10)], 'blanco' if i % 2 else 'rojo', True, q)
torno([(1.64, 2.25), (1.70, 2.27), (1.70, 2.33), (1.64, 2.35)], 'cromo', seg=72, padre=q); esfera((0, 0, 3.06), .10, 'cromo', seg=24, padre=q); objeto('pt', [((.17 if k % 2 == 0 else .07)*math.sin(k*PI/5), 0, 3.30+(.17 if k % 2 == 0 else .07)*math.cos(k*PI/5)) for k in range(10)]+[(0, -.06, 3.30), (0, .06, 3.30)], [(k, (k+1) % 10, 10) for k in range(10)]+[((k+1) % 10, k, 11) for k in range(10)], 'foco', padre=q); funde(q)
bs = vacio(padre=gira)
for i in range(32): a = TAU*i/32; esfera((1.72*math.cos(a), 1.72*math.sin(a), 2.30), .034, brillo('bombilla', '#ffd9a0', 7), seg=8, padre=bs)
for i in range(16): a = TAU*i/16; esfera((.34*math.cos(a), .34*math.sin(a), 1.1), .026, 'foco', seg=8, padre=bs)
BOMB = funde(bs); FR = []
for i in range(8):
    a = TAU*i/8; e = vacio((1.12*math.cos(a), 1.12*math.sin(a), 0), gira, rot=(0, 0, a+PI/2)); cil(0, 0, 0, .017, 2.3, 'cromo', .002, 10, e); f = frasco((0, 2, 5, 1, 3, 4, 0, 2)[i], e, (0, 0, .42), .58); funde(f); FR.append((f, i))
LUZC = punto((0, 0, 1.75), 0, (1, .78, .52), .35, car); LUZC2 = punto((0, -1.9, 2.0), 0, (1, .80, .56), .5, car)
# luz: luna fría y ventanas tibias
cielo('#0c2a23', '#071b18', 1.0, luz=(.020, .043, .044, 1), fuerza_luz=2.0); area((-9, -9, 14), (0, 2, 0), 5, 5, 1250, (.66, .92, 1.0)); area((9, 10, 9), (0, 3, 1), 6, 4, 420, (.75, .95, 1.0))
for x, y, z, p in ((-2.2, -.6, .8, 22), (2.2, -.4, .8, 22), (-.9, 2.0, .9, 18), (1.0, 2.1, .9, 18), (-2.8, 4.3, 1.7, 18), (2.8, 4.4, 1.7, 18), (0, 7.2, 2.6, 18), (-3.4, 7.3, 2.6, 14), (3.4, 7.3, 2.6, 14)): punto((x, y, z), p, radio=.35)
cam = Camara(38, 2.2)
K0, K1 = 0, 134                                                                               # cuadro 0 = 23.40 s de la película; el golpe de 24.75 cae en 34 y el de 26.43 en 76
for k in range(K0-1, K1+2):
    t = k/FPS; llave(gira, k, rot=(0, 0, .35+t*TAU/8.0))
    for f, i in FR: llave(f, k, loc=(0, 0, .52+.20*math.sin(TAU*(t-1.03)/2+i*PI/2)))
    b = .25+.75*suave((k-70)/8); prende(BOMB, k, b); LUZC.data.energy = 60*b; LUZC.data.keyframe_insert('energy', frame=k); LUZC2.data.energy = 55*b; LUZC2.data.keyframe_insert('energy', frame=k)
    u = suave5((k+6)/62); v = k/134; ang = -.20+.34*v; dist = 11.4-2.5*suave(v*1.05); pos = (dist*math.sin(ang), -dist*math.cos(ang), 3.4+1.9*(1-u)-.35*v); mz = 10.8*(1-u)+2.30*u+.18*v; cam.en(k, pos, (0, 1.2, mz), foco=dist-.9)
# una carta sale volando del pueblo, crece y pasa de largo frente al lente (carta.py); la cámara gira para seguirla y el libro aparece detrás
import carta as CA
S0, S1 = 92, 129
for k in range(S0+15, K1+2):
    q = Quaternion((0, 0, 1), -math.radians(CA.giro_antes(585+k))); scn.frame_set(k); cam.o.rotation_quaternion = q @ cam.o.rotation_quaternion; cam.o.keyframe_insert('rotation_quaternion', frame=k)
sob, _ = sobre(); sob.rotation_mode = 'QUATERNION'; qa = None
for k in range(S0-1, K1+2):
    scn.frame_set(k); m = Matrix.LocRotScale(cam.o.location, cam.o.rotation_quaternion, None); p, gi = CA.lugar(585+k); q = m.to_quaternion() @ Euler(gi).to_quaternion()
    if qa is not None and qa.dot(q) < 0: q.negate()
    qa = q.copy(); sob.location = m @ Vector(p); sob.rotation_quaternion = q; s_ = .34+.66*suave((k-S0)/22); sob.scale = (s_,)*3; [sob.keyframe_insert(d, frame=k) for d in ('location', 'rotation_quaternion', 'scale')]
for k, v in ((K0-1, True), (S0-1, True), (S0, False)): sob.hide_render = v; sob.keyframe_insert('hide_render', frame=k); [(setattr(h, 'hide_render', v), h.keyframe_insert('hide_render', frame=k)) for h in sob.children_recursive]
for k in range(S0-2, K1+2): d0 = 11.4-2.5*suave(k/134*1.05)-.9; w = suave((k-102)/18); cam.c.dof.focus_distance = 1/((1-w)/d0+w/1.0); cam.c.dof.keyframe_insert('focus_distance', frame=k)
lc = area((0, 0, 0), (0, 0, -1), .6, .6, 0, (1, .93, .86), cam.o); lc.location = (-.35, .55, .25); lc.rotation_euler = (-.60, -.30, 0)      # luz junto al lente que aclara la carta cuando llega
for k in range(K0-1, K1+2): lc.data.energy = min(42, 12.5*CA.distancia(585+k)**2)*suave((k-98)/12); lc.data.keyframe_insert('energy', frame=k)
orden = sorted(VENT, key=lambda q: math.hypot(q[0], q[1]+3)+g.uniform(-.8, .8))
for j, (x, y, v) in enumerate(orden):
    k0 = 28+j*3.2
    for k, b in ((K0-1, .10), (k0, .10), (k0+2, 1.25), (k0+6, 1.0)): prende(v, k, b)
if os.environ.get('SOLO_CARTA'):                                                               # silueta de la carta, para que pase por delante del texto
    for o in list(scn.objects): 
        if o.type == 'MESH' and o not in sob.children_recursive: o.hide_render = True; o.animation_data_clear()
rinde(A, sinfondo=True)
