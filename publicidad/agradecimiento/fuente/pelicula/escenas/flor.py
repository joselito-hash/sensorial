# Escena 11: en el jardín nevado, una rosa se abre capa por capa con los tambores; en el centro está el perfume.
# "Y a veces, después de tanto pensar en los demás, el regalo es para ustedes."
from rosa import *
A = argumentos(); K0, K1 = -2, 106                                                            # cuadro 0 = 36.36 s
GOLPE = (1.6, 26.8, 51.6, 76.4)                                                               # 36.43, 37.44, 38.43 y 39.42
R0 = Rosa(); F = R0.F; GRUPO = np.where(F > .72, 0, np.where(F > .46, 1, np.where(F > .22, 2, 3))); FASE = (R0.TH % TAU)/TAU*4.5+R0.R[0]*.8
def abre(k):
    o = np.zeros(R0.N)
    for j, g in enumerate(GOLPE): m = GRUPO == j; o[m] = curva((k-g-1.0-FASE[m])/30)
    v = np.array([o[GRUPO == j].mean() for j in range(4)]); emp = np.array([0, *v[:-1]])[GRUPO]; return np.clip(o+.13*emp*(1-o), 0, 1.25)      # al abrirse los de afuera, los de adentro se aflojan
ROJA = petalo_mat('p_roja', '#3d0208', '#a30a19', '#d8182c', '#e0202a')
ob = R0.objeto(0, ROJA); anima_malla(ob, lambda k: R0.puntos(abre(k), k/FPS).reshape(-1, 3), K0-1, K1+1)
torno([(0, .125), (.10, .125), (.155, .105), (.185, .05), (.33, -.23), (.29, -.31), (0, -.35)], mat('corazon', '#4a040c', .7), seg=48)      # el corazón de la rosa, para que no se vea hueca
cg, fg = R0.gotas(); go = objeto('gotas', fg(R0.puntos(0)), cg, hielo_mat(), True); anima_malla(go, lambda k: fg(R0.puntos(abre(k), k/FPS)), K0-1, K1+1)
# ---- el perfume: vidrio acanalado, primo del atomizador, con tapón de cristal y un moñito ----
def flacon():
    e = vacio(name='flacon'); gaj = lambda t, z: 1-.045*abs(math.sin(t*9)); P = [(.02, 0), (.20, 0), (.30, .035), (.40, .13), (.455, .27), (.455, .42), (.40, .56), (.29, .67), (.17, .74), (.125, .79), (.125, .86), (0, .86)]
    def fino(P, n=7): P = np.array(P); t = np.linspace(0, len(P)-1, (len(P)-1)*n+1); i = np.clip(t.astype(int), 0, len(P)-2); u = (t-i)[:, None]; q = np.pad(P, ((1, 1), (0, 0)), 'edge'); a, b, c, d = q[i], q[i+1], q[i+2], q[i+3]; r = .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3); r[:, 0] = np.maximum(r[:, 0], 0); return [tuple(v) for v in r]
    torno(fino(P), 'vidrio', seg=18*12, mod=gaj, padre=e); torno(fino([(0, .05), (.19, .05), (.285, .085), (.375, .17), (.420, .29), (.418, .40), (.405, .455)])+[(0, .455)], mat('nectar', (1, .52, .48, 1), 0, trans=1, ior=1.33, emis='#ff2430', fuerza=.09), seg=96, padre=e)
    torno([(.10, .80), (.165, .80), (.180, .815), (.180, .835), (.165, .85), (.165, .865), (.185, .88), (.185, .915), (.16, .93), (0, .93)], 'cromo', seg=64, padre=e); [esfera((.183*math.cos(a), .183*math.sin(a), .8575), .0125, 'cromo', seg=8, padre=e) for a in np.linspace(0, TAU, 40, endpoint=False)]
    torno([(0, .92), (.055, .92), (.06, .955), (.13, 1.03), (.165, 1.13), (.13, 1.23), (.06, 1.29), (0, 1.30)], 'vidrio', seg=10, suave=False, padre=e); return e
fl = flacon(); mo = mono(fl, .20, 'laca', (0, -.17, .80), (-.12, 0, 0), colas=(.85, .8), seed=8, vuelo=-.86); LF = punto((0, .10, .55), 0, (1, .72, .58), .16); LF.visible_glossy = False; LF.visible_transmission = False
HEROE = list(raiz.all_objects)
# ---- el jardín: rosas blancas y rosadas, hojas, ramas de pino con nieve y lucecitas ----
g = random.Random(4); BL = petalo_mat('p_blanca', '#e8b7b4', '#f6e4e0', '#fbf4f1', '#ffd9cf', .5, '#ffffff', .30, '#ffffff'); RS = petalo_mat('p_rosada', '#c4616c', '#e99fa8', '#f6cdd0', '#ff9a9a', .5, '#ffffff', .30, '#fbe6e6')
R1 = Rosa(26, 5, 17, 19); f1 = R1.F; mo_ = [R1.objeto(np.clip(a+b*f1, 0, 1.1), m, name=f'otra{i}') for i, (a, b, m) in enumerate(((.18, .85, BL), (.10, .60, RS), (.0, .35, BL), (.45, .65, RS)))]
for i, x, y, z, e, az, inc in ((0, -1.95, 2.35, .35, .78, .2, .55), (1, 2.05, 2.75, .55, .74, -.4, .60), (2, .35, 3.35, 1.30, .62, 0, .65), (3, -3.0, 4.1, 1.55, .85, .5, .62), (0, 3.1, 4.6, 1.90, .85, -.5, .62), (1, -.95, 4.7, 2.35, .72, .1, .70), (0, 1.35, 5.5, 2.95, .80, 0, .72), (2, -2.35, .55, -.35, .58, .8, .45), (1, 2.45, .35, -.30, .60, -.9, .45), (3, -2.6, 6.0, 3.2, .8, 0, .7), (0, -1.15, -1.55, -1.50, .50, .4, .75), (3, 1.30, -1.45, -1.55, .52, -.5, .80), (2, .15, -1.95, -1.85, .46, 0, .9), (1, -2.0, -.9, -1.2, .5, .9, .6), (0, 2.05, -.7, -1.15, .5, -.9, .6)): copia(mo_[i], (x, y, z), (inc, 0, az+g.uniform(-.3, .3)), e)
[esconde(o) for o in mo_]
HO = [hoja_rosal(1.0, i) for i in range(3)]
for i in range(0): a = i*2.39996+.5; r = .55+.2*g.random(); copia(HO[i % 3], (r*math.cos(a), r*math.sin(a), -.35-.10*g.random()), (g.uniform(-.25, .25), g.uniform(-.10, .28), a), g.uniform(1.5, 2.1))
for i in range(46):
    x = g.uniform(-3.8, 3.8); y = g.uniform(1.5, 6.2); copia(HO[i % 3], (x, y, .30*y-.55+g.uniform(-.25, .25)), (g.uniform(-.5, .5), g.uniform(-.7, .2), g.uniform(0, 6.3)), g.uniform(.7, 1.2))
[esconde(o) for o in HO]; RA = [rama_pino(1.7, 3), rama_pino(1.5, 4), rama_pino(1.3, 5)]
for i in range(120):
    x = g.uniform(-4.6, 4.6); y = g.uniform(1.3, 7.2); z = .36*y-.80+g.uniform(-.15, .35); copia(RA[i % 3], (x, y, z), (g.uniform(-.4, .4), g.uniform(-.75, .05), g.uniform(-2.9, -.3) if g.random() < .7 else g.uniform(0, 6.3)), g.uniform(.8, 1.35))
for i in range(64): a = g.uniform(PI*.9, TAU*1.05); r = g.uniform(.9, 2.7); copia(RA[i % 3], (r*math.cos(a), r*math.sin(a)*.9, -.62-.20*r+g.uniform(-.1, .15)), (g.uniform(-.4, .4), g.uniform(-.2, .15), a+g.uniform(-.6, .6)), g.uniform(.8, 1.2))
g2 = random.Random(9)                                                                          # abajo, para que la esquina no quede vacía
for i, x, y, z, e, az, inc in ((2, -1.50, -.80, -1.10, .46, .5, .55), (1, 1.42, -.72, -1.16, .42, -.6, .60), (0, -.72, -.62, -1.26, .40, .3, .70), (3, .52, -.58, -1.32, .40, -.3, .70)): copia(mo_[i], (x, y, z), (inc, 0, az), e).hide_render = False
for i in range(34): x = g2.uniform(-2.6, 2.6); y = g2.uniform(-1.05, .1); copia(RA[i % 3], (x, y, -1.02-.72*(y+1.05)+g2.uniform(-.14, .06)), (g2.uniform(-.4, .4), g2.uniform(-.3, .2), g2.uniform(-2.6, -.5)), g2.uniform(.6, .9))
[esconde(a) for a in RA]; q = vacio()
for i in range(120): x = g.uniform(-4.4, 4.4); y = g.uniform(1.8, 7.0); esfera((x, y, .36*y-.42+g.uniform(-.1, .45)), g.uniform(.022, .036), 'foco', seg=8, padre=q)
for i in range(60): x = g.uniform(-3.4, 3.4); y = g.uniform(1.4, 5.5); c = Vector((x, y, .36*y-.50+g.uniform(0, .3))); [esfera(c+Vector((g.uniform(-.09, .09), g.uniform(-.06, .06), g.uniform(-.06, .06))), .055, 'lacar', seg=12, padre=q) for _ in range(3)]
funde(q); fondo_luces(26, 11.5, 0, 6.2, .55)
# ---- nieve que cae ----
rg = np.random.default_rng(12); n = 420; p0 = np.c_[rg.uniform(-3, 3, n), rg.uniform(-3.2, 4.5, n), rg.uniform(-.6, 5.5, n)]; ph = rg.random((n, 3))*TAU; rad = rg.uniform(.006, .017, n); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); ic = np.array([v.co[:] for v in bm.verts]); fi_ = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); nv = len(ic)
def polvo(k):
    t = k/FPS; q = p0+np.c_[.16*np.sin(t*.9+ph[:, 0]), .14*np.cos(t*.8+ph[:, 1]), -.34*t*(.7+.6*ph[:, 2]/TAU)]
    for g_ in GOLPE: q = q+np.c_[p0[:, 0], p0[:, 1], .8+0*p0[:, 2]]*(.09*sale((k-g_)/16, 3))
    q[:, 2] = (q[:, 2]+.6) % 6.1-.6; return (q[:, None]+ic[None]*rad[:, None, None]).reshape(-1, 3)
pv = objeto('polvo', polvo(0), [tuple(a+i*nv for a in f) for i in range(n) for f in fi_], 'nievelisa', True); anima_malla(pv, polvo, K0-1, K1+1)
# ---- luz ----
cielo('#0c2a23', '#071b18', 1.0, luz=(.10, .15, .145, 1), fuerza_luz=1.0); LH = [area((-3.6, -1.6, 5.4), (0, 0, .5), 2.4, 2.4, 430, (1, .94, .90)), area((3.8, 3.4, 4.6), (0, .3, .5), 1.8, 2.6, 380, (.95, .97, 1)), area((2.2, -5.0, 1.6), (0, 0, .5), 2.2, 2.2, 60, (1, .86, .82)), area((-1.6, 3.2, 1.7), (0, 0, .9), 1.0, 1.6, 95, (1, .88, .80))]; area((0, 1.2, 8.5), (0, 4.0, 1.0), 5, 3, 105, (.72, .95, 1))
gh = bpy.data.collections.new('heroe'); scn.collection.children.link(gh); [gh.objects.link(o) for o in HEROE if o.name not in gh.objects]; LJ = area((.6, -5.2, 2.6), (0, -1.2, -1.2), 2.6, 1.6, 85, (.95, .97, 1)); gj = bpy.data.collections.new('jardin'); scn.collection.children.link(gj); [gj.objects.link(o) for o in raiz.objects if o.type == 'MESH' and o.name not in gh.objects]; LJ.light_linking.receiver_collection = gj; LJ2 = area((-3.4, -2.2, 6.2), (.2, 4.2, 1.3), 3.0, 3.0, float(os.environ.get('LJ2', 340)), (1, .90, .85)); LJ2.light_linking.receiver_collection = gj      # las rosas de atrás, tibias y no grises
for l in LH: l.light_linking.receiver_collection = gh
for x, y, z, p in ((-2.6, 3.0, 1.6, 34), (2.4, 3.6, 1.9, 34), (.2, 5.2, 2.9, 40), (-3.6, 5.6, 3.0, 30), (3.8, 6.0, 3.2, 30)): punto((x, y, z), p, radio=.3)
cam = Camara(46, .34)
for k in range(K0-1, K1+2):
    s = rebote((k-GOLPE[3]+1)/30); a = sum(curva((k-g)/30)/4 for g in GOLPE); v = (k+2)/106; llave(fl, k, loc=(0, 0, -.50+1.0*s), rot=(.05*math.sin(k*.09), .04*math.cos(k*.08), -.5+.9*v), esc=.001 if k < GOLPE[3]-3 else .30+.96*s)
    LF.data.energy = 20*suave((k-GOLPE[3]+4)/14)+5*suave((k-GOLPE[2])/14); LF.data.keyframe_insert('energy', frame=k); LF.location.z = .45+.60*s; LF.keyframe_insert('location', frame=k)
    el = math.radians(60-36*suave(v*1.06)); az = -.50+.68*suave(v); d = 2.25+2.55*a**.9; z = 1.02+.32*a; po = (d*math.sin(az)*math.cos(el), -d*math.cos(az)*math.cos(el), z+d*math.sin(el)); cam.en(k, po, (0, 0, z), foco=d-.42*(1-a)-.30*a, giro=.08*(1-suave(v)))
cruza_liston(cam, lambda k: 1.5*(1-min(1, max(0, (k-92)/9.0))), K0-1, K1+1)
rinde(A, rebotes=(8, 2, 2, 7))
