# Escena 12: el listón envuelve la caja, se vuelve moño y termina en una sonrisa.
# "Mientras atamos el último nudo, imaginamos la sonrisa de quien va a abrir el paquete."
from piezas import *
A = argumentos(); K0, K1 = -2, 106                                                            # cuadro 0 = 40.40 s; golpes en 0.8, 25.8, 50.8, 75.8 y 100.8
W, D, H = 2.5, 1.9, 1.55; g = random.Random(12)
def papel_img(n, rep=1.0):
    k = f'pat_{n}_{rep}'
    if k in MATS: return MATS[k]
    m = mat(k, (1, 1, 1, 1), .7); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{AQUI}/pat_{n}.png'); c = nt.nodes.new('ShaderNodeTexCoord'); p = nt.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = (rep,)*3; nt.links.new(c.outputs['UV'], p.inputs[0]); nt.links.new(p.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); return m
# taller: mesa y pared rosas con luz de ventana, repisas con carretes y rollos de papel
mat('pared_r', '#e4929d', .8); mat('mesa_r', '#f0aab2', .40, coat=.12); mat('repisa', '#f4e6e2', .5); mat('sat_v', '#1f5a45', .36, sheen=.3); mat('sat_b', '#f6ece8', .36, sheen=.3); mat('sat_p', '#efa6ae', .36, sheen=.3); mat('acero', (.80, .80, .82, 1), .25, metal=1)
objeto('mesa', [(-12, -7, 0), (12, -7, 0), (12, 4.6, 0), (-12, 4.6, 0)], [(0, 1, 2, 3)], 'mesa_r'); objeto('pared', [(-12, 4.6, -.2), (12, 4.6, -.2), (12, 4.6, 11), (-12, 4.6, 11)], [(0, 1, 2, 3)], 'pared_r')
def carrete(padre, x, y, z, r, a, m, cuelga_=0.0):
    e = vacio((x, y, z), padre, 'carrete', (0, PI/2, 0)); [cil(0, 0, s*a/2-(.02 if s < 0 else 0), r, .02, 'repisa', .004, 32, e) for s in (-1, 1)]; torno([(.05, -a/2), (r*.84, -a/2+.012), (r*.86, 0), (r*.84, a/2-.012), (.05, a/2)], m, seg=36, padre=e)
    if cuelga_: t = np.linspace(0, 1, 18); cinta(np.c_[x+.03*np.sin(t*7+x), y-r*.86-.02*np.sin(t*5), z-cuelga_*t], a*.86, m, padre, W=(1, 0, 0), k=5)
fo = vacio((0, 4.15, 0))
for j, z in enumerate((1.80, 2.72)):
    caja(-4.6, 4.6, -.30, .42, z-.42, z-.36, 'repisa', .015, fo); x = -4.3+.2*j   # el muro de arriba queda libre para el texto
    while x < 4.3: a = g.choice((.22, .30, .38)); r = g.uniform(.26, .36); carrete(fo, x+a/2, 0, z-.36+r, r, a, g.choice(('saten', 'sat_v', 'sat_b', 'saten', 'sat_p', 'lacav')), g.uniform(.5, 1.0) if g.random() < .30 else 0); x += a+g.uniform(.05, .16)
for i in range(11): x = -3.9+i*.33; r = g.uniform(.10, .15); h = g.uniform(1.0, 1.5); e = vacio((x, -.55+g.uniform(-.2, .2), 0), fo, rot=(g.uniform(-.10, .0), g.uniform(-.10, .10), 0)); n = g.choice(('rayas', 'puntos', 'estrellas', 'pinitos')); q = 24; objeto('rollo', [(r*math.cos(TAU*k/q), r*math.sin(TAU*k/q), z_) for k in range(q+1) for z_ in (0, h)], [(2*k, 2*k+2, 2*k+3, 2*k+1) for k in range(q)], papel_img(n), True, e, uv=[(k/q*r*6, z_) for k in range(q+1) for z_ in (0, h)]); torno([(r*.99, 0), (r*.5, h*.98), (r*1.0, h)], 'papel', seg=20, padre=e)
funde(fo)
def tijeras(loc, rot):
    e = vacio(loc, rot=rot)
    for s in (-1, 1): q = vacio((0, 0, .018*(s+1)), e, rot=(0, 0, s*.17)); placa([(-.035, 0), (.035, 0), (.045, .30), (.0, 1.0), (-.03, .30)], .014, 'acero', .003, vacio((0, 0, 0), q, rot=(-PI/2, 0, 0))); tubo([(s*.05+.15*math.cos(a), -.42+.21*math.sin(a), .0) for a in np.linspace(0, TAU, 30, endpoint=False)], .035, 'lacar', 10, q, True); tubo([(0, 0, 0), (s*.02, -.12, 0), (s*.03, -.22, 0)], .032, 'lacar', 10, q)
    cil(0, 0, -.01, .035, .06, 'cromo', .005, 20, e); funde(e)
tijeras((1.95, -1.55, .04), (0, 0, .55)); tijeras((-6, 1, .04), (0, 0, 2.2))
for x, y, r, a, m, rz in ((-2.05, -1.15, .34, .34, 'saten', .5), (-2.55, -.45, .28, .26, 'sat_v', -.3), (2.45, .3, .36, .38, 'sat_v', .2), (2.7, -.75, .25, .24, 'sat_b', 1.1)): e = vacio((x, y, r), rot=(0, 0, rz)); carrete(e, 0, 0, 0, r, a, m); funde(e)
for x, y, w, p, l, rz in ((-2.3, 1.2, .95, 'lacav', 'saten', .3), (2.35, 1.5, 1.05, 'papelr', 'blanco', -.35), (-1.2, 2.2, .7, 'papelr', 'blanco', -.2)): e, _ = regalo(w, w, w*.75, p, l, loc=(x, y, 0), rot=(0, 0, rz)); funde(e)
RP = np.random.default_rng(6)
for x, y, a in ((-1.75, -1.95, .4), (1.45, -2.1, 2.5)):                                       # ramitas de pino
    e = vacio((x, y, .05), rot=(0, 0, a)); V, F = [], []
    for i in range(420): s = RP.random(); w = RP.uniform(-1.3, 1.3); L = .20*(1-.4*s); b = len(V); p = np.array([s*1.0, 0, .02]); d = np.array([.75, math.sin(w), .35*RP.uniform(-.2, 1)]); d /= np.linalg.norm(d); n_ = np.array([-d[1], d[0], 0])*.007; V += [p-n_, p+n_, p+d*L+n_*.4, p+d*L-n_*.4]; F.append((b, b+1, b+2, b+3))
    objeto('pino', V, F, 'pino', padre=e); tubo([(0, 0, .02), (1.0, 0, .02)], .012, 'madera', 6, e); [esfera((.25+.12*i, .05*(-1)**i, .06), .045, 'lacar', seg=14, padre=e) for i in range(3)]; funde(e)
# la caja, con papel de estrellas
CJ = vacio(name='caja'); mc = papel_img('luna', .56)
def caras(w, d, z0, z1, m, padre, tapa=True, bis=.0):
    p = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; u = [0, w, w+d, 2*w+d, 2*w+2*d]
    for q in range(4): (x0, y0), (x1, y1) = p[q], p[(q+1) % 4]; objeto('cara', [(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], [(0, 1, 2, 3)], m, padre=padre, uv=[(u[q], z0), (u[q+1], z0), (u[q+1], z1), (u[q], z1)])
    if tapa: objeto('arriba', [(-w/2, -d/2, z1), (w/2, -d/2, z1), (w/2, d/2, z1), (-w/2, d/2, z1)], [(0, 1, 2, 3)], m, padre=padre, uv=[(0, 0), (w, 0), (w, d), (0, d)])
caras(W, D, 0, H-.30, mc, CJ); caras(W+.07, D+.07, H-.34, H, mc, CJ); objeto('borde', [(-(W+.07)/2, -(D+.07)/2, H-.34), ((W+.07)/2, -(D+.07)/2, H-.34), ((W+.07)/2, (D+.07)/2, H-.34), (-(W+.07)/2, (D+.07)/2, H-.34)], [(3, 2, 1, 0)], 'papel', padre=CJ)
# ---- listones que llegan volando y se acomodan sobre la caja ----
AN = .40
def suaviza(P, n=2):
    P = np.asarray(P, float)
    for _ in range(n): q = np.empty((2*len(P)-2, 3)); q[0::2] = P[:-1]*.75+P[1:]*.25; q[1::2] = P[:-1]*.25+P[1:]*.75; P = np.r_[P[:1], q, P[-1:]]
    return P
def hermite(C, n=160):
    """Curva suave por los puntos C (Catmull-Rom)."""
    C = np.asarray(C, float); C = np.r_[[2*C[0]-C[1]], C, [2*C[-1]-C[-2]]]; out = []
    for i in range(1, len(C)-2):
        t = np.linspace(0, 1, n//(len(C)-3), endpoint=False)[:, None]; a, b, c, d = C[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.r_[np.concatenate(out), C[-2:-1]]
class Vuelo:
    """Listón de largo fijo que corre por un camino: primero vuela y al final queda pegado a la caja."""
    def __init__(s, vuelo, envuelve, W, giros, n=150):
        a = hermite(vuelo, 240); b = suaviza(envuelve, 3); s.P = np.r_[a[:-1], b]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.d = d; s.Lf = d[len(a)-1]; s.L = d[-1]; s.W = np.array(W, float); s.g = giros; s.n = n; s.ob = objeto('liston', np.zeros((n*7, 3)), tejido(n, 7), 'saten', True)
    def malla(s, h, fase=0.0):
        """h: qué tan adelante va la punta (0 a 1)."""
        cab = s.Lf*.05+(s.L-s.Lf*.05)*h; q = np.linspace(cab-(s.L-s.Lf)-.02, cab, s.n); q = np.clip(q, 0, s.L); P = np.stack([np.interp(q, s.d, s.P[:, i]) for i in range(3)], -1); f = np.clip((s.Lf-q)/1.6, 0, 1); P = P+np.c_[0*q, .10*np.sin(q*2.6+fase), .12*np.sin(q*2.1+fase*1.3)]*(f*f)[:, None]; P = P+np.linspace(0, 1e-3, s.n)[:, None]; return cinta_malla(P, AN, W=s.W, k=7, giro=s.g*f**1.5*np.sin(q*.9+.6), comba=.02*f)
e_ = .016; hx, hy = (W+.07)/2+e_, (D+.07)/2+e_
V1 = Vuelo([(7.5, -3.2, 5.2), (5.6, .8, 3.6), (4.2, -1.2, 1.4), (2.9, -.5, -.05), (hx+.10, 0, .0)], [(hx, 0, .05), (hx, 0, H*.5), (hx, 0, H-.10), (hx, 0, H-.03), (hx, 0, H+e_), (hx-.05, 0, H+e_), (hx-.14, 0, H+e_), (0, 0, H+e_), (-hx+.14, 0, H+e_), (-hx+.05, 0, H+e_), (-hx, 0, H+e_), (-hx, 0, H-.03), (-hx, 0, H-.10), (-hx, 0, H*.5), (-hx, 0, .02)], (0, 1, 0), 2.6)
V2 = Vuelo([(-6.0, -5.5, 5.5), (-3.2, -6.0, 3.0), (-1.0, -4.6, 1.2), (0, -3.0, .10), (0, -hy-.12, .02)], [(0, -hy, .05), (0, -hy, H*.5), (0, -hy, H-.10), (0, -hy, H-.03), (0, -hy, H+2*e_), (0, -hy+.05, H+2*e_), (0, -hy+.14, H+2*e_), (0, 0, H+2*e_), (0, hy-.14, H+2*e_), (0, hy-.05, H+2*e_), (0, hy, H+2*e_), (0, hy, H-.03), (0, hy, H-.10), (0, hy, H*.5), (0, hy, .02)], (1, 0, 0), 2.6)
anima_malla(V1.ob, lambda k: V1.malla(sale((k-1)/24.5, 1.9), k*.35), K0-1, K1+1); anima_malla(V2.ob, lambda k: V2.malla(sale((k-17)/25, 1.9) if k > 17 else 0, k*.33), K0-1, K1+1)
V2.ob.hide_render = True; [(setattr(V2.ob, 'hide_render', v), V2.ob.keyframe_insert('hide_render', frame=k)) for k, v in ((K0-1, True), (16, True), (17, False))]
# ---- moño que se forma y se aprieta ----
MO = vacio((0, 0, H+.17), name='mono', rot=(-.30, 0, 0)); ESC = .92
def forma(k, t0): return rebote((k-t0)/24)
def aprieta(k): return .10*math.exp(-max(0, k-75)/7)*math.sin(max(0, k-75)*.62) if k > 75 else 0
for l in (-1, 1):
    for tipo in (0, 1):
        t0 = 49+3*(l > 0)+2*tipo; ab = lambda k, l=l, t0=t0, tipo=tipo: (max(.02, forma(k, t0)), aprieta(k))
        def fn(k, l=l, tipo=tipo, ab=ab): a, p = ab(k); v = lazo((1.0 if tipo else .80)*a*(1+p), .34*a*(1-p), (.66 if tipo else .52)*min(1, .25+a), (.28 if tipo else .74)+.5*(1-a)+.05*math.sin(k*.13+l), lado=l, seed=5+l+7*tipo); return v+np.array([0, 0 if tipo else .11, 0 if tipo else .02])
        o = objeto('oreja', fn(70), tejido(34, 13), 'saten', True, MO); o.scale = (ESC,)*3; anima_malla(o, fn, K0-1, K1+1); [(setattr(o, 'hide_render', v), o.keyframe_insert('hide_render', frame=k)) for k, v in ((K0-1, True), (t0, True), (t0+1, False))]
th = np.linspace(0, TAU, 25); ph = np.linspace(-1, 1, 13); a_, b_ = np.meshgrid(th, ph, indexing='ij'); r_ = .18*(1-.30*b_**2+.035*np.cos(b_*9)); NU = rejilla(np.cos(a_)*r_*1.05, np.sin(a_)*r_*.95-.03, b_*.19, 'saten', padre=MO, name='nudo')
for k in range(K0-1, K1+2): s = max(.001, forma(k, 47))*(1+1.2*aprieta(k)); llave(NU, k, esc=(s*ESC*(1-.5*aprieta(k)), s*ESC, s*ESC))
co = objeto('cola', cola(1.2, .40, 1, seed=3), tejido(30, 9), 'saten', True, MO); co.location = (0, .05, -.02)
def fcola(k): a = max(.02, sale((k-54)/22)); return cola(1.25*a, .42*min(1, .3+a), 1, seed=3, cae=.62)*np.array([1, 1, 1])+np.array([0, -.10, 0])*a
anima_malla(co, fcola, K0-1, K1+1); [(setattr(co, 'hide_render', v), co.keyframe_insert('hide_render', frame=k)) for k, v in ((K0-1, True), (54, True), (55, False))]
# la otra punta sale hacia la cámara y dibuja la sonrisa en el aire
SY, SZ, SR = -2.55, 1.18, 1.0
arco = [(SR*math.cos(a), SY+.10*math.cos(a), SZ+.62*SR*math.sin(a)) for a in np.linspace(math.radians(188), math.radians(352), 14)]
cam_ = hermite([(-.06, -.15, H+.16), (-.55, -.62, H+.30), (-1.25, -1.25, H+.12), (-1.42, -2.05, SZ+.42)]+arco, 420); dd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cam_, axis=0), axis=1))]; NS = 150; SO = objeto('sonrisa', np.zeros((NS*7, 3)), tejido(NS, 7), 'saten', True)
def fson(k):
    c = suave5((k-56)/38); q = np.linspace(0, dd[-1]*max(.004, c), NS); P = np.stack([np.interp(q, dd, cam_[:, i]) for i in range(3)], -1); u = q/dd[-1]; viva = (1-suave((k-80)/20)); P = P+np.c_[0*q, .05*np.sin(q*2+k*.2)*viva, .06*np.sin(q*3.1-k*.25)*viva]*np.clip(u*4, 0, 1)[:, None]; f = np.clip((u-.42)/.16, 0, 1); f = f*f*(3-2*f); Wd = np.array([.35, -.75, .55])*(1-f)[:, None]+np.array([0, .30, .95])*f[:, None]; an = AN*(.30+.70*np.clip(u*7, 0, 1))*np.clip((c*dd[-1]-q)/.10+.35, 0, 1); return cinta_malla(P, an*.92, W=Wd, k=7, giro=.9*np.sin(q*1.5+k*.08)*viva*(1-f))
anima_malla(SO, fson, K0-1, K1+1); [(setattr(SO, 'hide_render', v), SO.keyframe_insert('hide_render', frame=k)) for k, v in ((K0-1, True), (56, True), (57, False))]
# luz de ventana sobre la pared
cielo('#e7a4ab', '#e7a4ab', 1.0, luz=(1.0, .86, .85, 1), fuerza_luz=.33); area((-4.9, -4.8, 5.2), (0, 0, .8), 1.7, 1.7, 760, (1, .96, .92)); area((5.5, -3.0, 4.0), (0, 0, 1), 2.0, 3.0, 150, (1, .90, .86)); area((1.6, 3.2, 5.4), (0, 0, 1.6), 2.6, 1.0, 130, (1, .93, .90))
S = bpy.data.lights.new('sol', 'SPOT'); S.energy = 5200; S.color = (1, .86, .70); S.spot_size = .62; S.spot_blend = .1; S.shadow_soft_size = .10; so = bpy.data.objects.new('sol', S); raiz.objects.link(so); so.location = (-11, -5.2, 9.5); so.rotation_euler = (Vector((.8, 4.6, 5.4))-so.location).to_track_quat('-Z', 'Y').to_euler(); ma = vacio(so.location, rot=so.rotation_euler); mat('mascara', '#0a0a0a', 1)
ab_ = [(-1.05+.72*i, -1.45+1.0*j) for i in range(3) for j in range(3)]
xs = [-4]+[v for i in range(3) for v in (-1.05+.72*i, -1.05+.72*i+.62)]+[4]; ys = [-4]+[v for j in range(3) for v in (-1.45+1.0*j, -1.45+1.0*j+.88)]+[4]
for i in range(len(xs)-1):
    for j in range(len(ys)-1):
        if i % 2 == 1 and j % 2 == 1: continue
        o = objeto('marco', [(xs[i], ys[j], -5.2), (xs[i+1], ys[j], -5.2), (xs[i+1], ys[j+1], -5.2), (xs[i], ys[j+1], -5.2)], [(0, 1, 2, 3)], 'mascara', padre=ma); o.visible_camera = False; o.visible_glossy = False; o.visible_diffuse = False
# cámara: gira alrededor de la caja y termina frente a la sonrisa
cam = Camara(40, .16)
for k in range(K0-1, K1+2):
    v = (k+2)/104; ang = .42-.52*suave(v*1.15); d = 7.6-.8*suave(v); el = .52-.12*suave(v); p = Vector((d*math.sin(ang)*math.cos(el), -d*math.cos(ang)*math.cos(el), .9+d*math.sin(el))); m = Vector((0, 0, 1.92)); fo_ = d-.55; w = suave5((k-80)/23)
    p1 = Vector((0, SY-3.55, SZ+.62)); m1 = Vector((0, SY, SZ+.42)); cam.en(k, tuple(p.lerp(p1, w)), tuple(m.lerp(m1, w)), foco=fo_*(1-w)+3.5*w, giro=.03*math.sin(k*.05)*(1-w))
cruza_liston(cam, lambda k: -1.5*min(1, max(0, (k-0)/9.0))**1.25, K0-1, K1+1)
rinde(A)
