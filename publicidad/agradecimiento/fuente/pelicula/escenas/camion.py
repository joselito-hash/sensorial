# Escena 14 (8 segundos): el camioncito reparte por un camino nevado, brinca con la música, frena y se abre la sorpresa.
# "A quienes hicieron su primer pedido, gracias por darnos la oportunidad de sorprenderlos."
from vehiculo import *
from rosa import *
A = argumentos(); K0, K1 = -1, 201; G = random.Random(21); g = np.random.default_rng(21); G2 = random.Random(22); g2 = np.random.default_rng(22)       # cuadro 0 = 48.40 s; aquí la canción toca dos veces la misma frase de 4 s
VEL = 3.4/FPS; KF0, KF1, KB = 134, 149, 151.2                                              # frena, se detiene y se abre la caja
def X(k):
    if k <= KF0: return VEL*k
    u = min(1, (k-KF0)/(KF1-KF0)); return VEL*KF0+VEL*(KF1-KF0)*(u-u*u/2)
# ---- camino, lomas y bosque ----
O1, O2 = ondas(5, 7.0, 3), ondas(6, 2.2, 5)
def alto(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); b = np.abs(y); z = .20*np.exp(-((b-1.55)/.34)**2)*(1+.35*O2(x*1.0+y*0)); z = z+np.clip(y-2.0, 0, None)**1.22*.115+.55*np.clip((y-3)/6, 0, 1)*O1(x+0*y)+.16*np.clip((b-1.9)/1.5, 0, 1)*O2(x+y*.7); z = z+np.clip(y-14, 0, None)**1.3*.10
    for s in (-.63, .63): z = z-.050*np.exp(-((y-s)/.115)**2)*(1+.25*np.sign(np.sin(x*26)))
    return z
x_ = np.r_[np.linspace(-46, -9, 190), np.linspace(-8.94, 13, 560), np.arange(13.04, 24.6, .0392), np.linspace(24.7, 44, 80)]; y_ = np.r_[np.linspace(-12, -2, 40), np.linspace(-1.95, 2.0, 100), np.linspace(2.1, 12, 90), np.linspace(12.3, 44, 60)]; XX, YY = np.meshgrid(x_, y_, indexing='ij'); rejilla(XX, YY, alto(XX, YY), 'nieve', name='suelo')
AR = [cepillo(1.9, .60, 40+i, 9000, escarcha=.62) for i in range(4)]; CASAS = []
for i, (x, y, w, h, t, m, tj, r) in enumerate(((-7.2, 4.6, 1.7, 1.9, 1.0, 'rosa', 'verde3', -.18), (-2.2, 5.4, 1.6, 2.1, 1.1, 'blanco', 'rojo2', .10), (2.9, 4.7, 1.75, 1.8, 1.0, 'verde', 'rojo2', .16), (8.2, 5.2, 1.6, 2.0, 1.05, 'rojo', 'verde3', .22), (-12.6, 5.6, 1.7, 2.0, 1.1, 'blanco', 'verde3', -.2), (-18, 6.0, 1.8, 2.1, 1.1, 'verde', 'rojo2', -.2), (-5.0, 9.2, 1.7, 2.0, 1.1, 'rojo', 'verde3', 0), (.6, 9.6, 1.7, 2.2, 1.2, 'rosa', 'verde3', 0), (5.8, 9.0, 1.6, 2.0, 1.1, 'blanco', 'rojo2', .1), (-10.5, 9.8, 1.8, 2.1, 1.1, 'verde', 'rojo2', 0))):
    casa(w, 1.4, h, t, m, tj, seed=i, loc=(x, y, float(alto(x, y))-.08), rot=r, tienda=i % 3 == 0, chimenea=i % 2 == 0); CASAS.append((x, y))
for i, (x, y, w, h, t, m, tj, r) in enumerate(((12.9, 4.8, 1.7, 1.9, 1.05, 'blanco', 'verde3', .14), (10.6, 9.6, 1.7, 2.2, 1.2, 'rosa', 'verde3', 0), (15.6, 9.1, 1.6, 2.0, 1.1, 'rojo', 'verde3', .1), (18.3, 5.0, 1.7, 2.0, 1.05, 'verde', 'rojo2', .20))):
    casa(w, 1.4, h, t, m, tj, seed=20+i, loc=(x, y, float(alto(x, y))-.08), rot=r, tienda=i % 3 == 0, chimenea=i % 2 == 0)
LEJOS = ((12.9, 4.8), (10.6, 9.6), (15.6, 9.1), (18.3, 5.0)); n = 0
while n < 270:
    x = G.uniform(-34, 17); y = 2.45+22*G.random()**1.7; e = G.uniform(.55, 1.25)*(1+.02*y)
    if any(abs(x-a) < 1.35 and -1.9 < y-b < 1.2 for a, b in CASAS): continue
    gi = G.random()*6; n += 1
    if not any(abs(x-a) < 1.35 and -1.9 < y-b < 1.2 for a, b in LEJOS): copia(AR[(n-1) % 4], (x, y, float(alto(x, y))+.02), (0, 0, gi), e)
n = 0
while n < 70:
    x = G2.uniform(17, 30); y = 2.45+22*G2.random()**1.7; e = G2.uniform(.55, 1.25)*(1+.02*y)
    if any(abs(x-a) < 1.35 and -1.9 < y-b < 1.2 for a, b in LEJOS): continue
    copia(AR[n % 4], (x, y, float(alto(x, y))+.02), (0, 0, G2.random()*6), e); n += 1
for x, y, e in ((-3.1, -2.25, .30), (.9, -2.35, .36), (4.6, -2.2, .28), (8.0, -2.4, .34), (11.3, -2.3, .30), (14.2, -2.5, .4), (17.4, -2.35, .30), (20.7, -2.5, .36)): copia(AR[int(x) % 4], (x, y, float(alto(x, y))), (0, 0, x), e)
[esconde(a) for a in AR]; F0 = farol(alto=1.75, luz=0); funde(F0)
for i in range(15): copia(F0, (-22+i*3.6, 1.98, float(alto(-22+i*3.6, 1.98))), (0, 0, 0), 1.0)
esconde(F0); gl = vacio()                                                                    # guirnalda entre faroles
for i in range(14):
    a, b = -22+i*3.6, -22+(i+1)*3.6; t = np.linspace(0, 1, 15); P = np.c_[a+(b-a)*t, 0*t+1.98, 1.50-.42*(1-(2*t-1)**2)+float(alto(a, 1.98))]; tubo(P, .014, 'verde3', 6, gl); [esfera((p[0], p[1]-.01, p[2]-.045), .042, ('lacar', 'laca', 'lacav')[j % 3], seg=10, padre=gl) for j, p in enumerate(P[1:-1])]
funde(gl)
# ---- el camioncito y su sorpresa ----
ce, cu, LL, RG, TAPA = camion(); BR = vacio((-.78, 0, 1.55), cu, 'ramo'); RO = [Rosa(24, 5+i, 15, 17) for i in range(2)]
MR = (petalo_mat('p_roja', '#3d0208', '#a30a19', '#d8182c', '#e0202a'), petalo_mat('p_blanca', '#e8b7b4', '#f6e4e0', '#fbf4f1', '#ffd9cf', .5, '#ffffff', .3), petalo_mat('p_rosada', '#c4616c', '#e99fa8', '#f6cdd0', '#ff9a9a', .5, '#ffffff', .3)); FL = []
for i, (x, y, z, m, e) in enumerate(((0, -.10, 1.02, 0, .40), (.52, -.22, .82, 1, .36), (-.50, -.26, .84, 2, .36), (.22, -.52, .60, 0, .34), (-.24, -.56, .58, 1, .33), (.80, -.10, .52, 0, .32), (-.80, -.14, .54, 0, .33), (.64, -.52, .42, 2, .30), (-.66, -.54, .40, 1, .30), (.10, .42, .92, 2, .36), (.55, .36, .70, 0, .34), (-.48, .38, .74, 1, .34), (.98, -.34, .26, 1, .28), (.02, -.70, .30, 0, .30))):
    r = RO[i % 2]; ej = vacio(padre=BR); d = Vector((x*.95, y*1.05, .62)).normalized(); o = r.objeto(np.clip(.25+.75*r.F, 0, 1), MR[m], name='flor'); o.parent = ej; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); FL.append((ej, Vector((x, y, z)), e, i))
HJ = [hoja_rosal(.62, i) for i in range(2)]; q = vacio(padre=BR)
for i in range(30): a = i*2.39996; r = G.uniform(.45, .98); h = copia(HJ[i % 2], (r*.75*math.cos(a), r*.62*math.sin(a), G.uniform(.10, .62)), (0, -G.uniform(.1, .6), a), G.uniform(.7, 1.1), q)
HQ = q; [esconde(h) for h in HJ]; FRS = []
for i, (x, y, z, n_) in enumerate(((-.32, -.26, 1.26, 1), (.34, -.34, 1.18, 4), (.02, .10, 1.46, 2))): f = flacon(*(((1, .52, .48, 1), '#ff2430', 'nectar'), ((1, .86, .84, 1), '#ffb3ad', 'nectar2'), ((.62, .95, .80, 1), '#2c8a66', 'nectar3'))[i], brilla=(.34, .52, .30)[i]); mono(f, .20, 'laca', (0, -.17, .80), (-.12, 0, 0), colas=(.85, .8), seed=8, vuelo=-.86); f.parent = BR; f.scale = (.80,)*3; funde(f); FRS.append((f, Vector((x, y, z)), i))
# ---- pétalos que salen volando (algunos llegan hasta el lente y tapan el cuadro) ----
nu, nv = 7, 8; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); VV, UU = np.meshgrid(v, u, indexing='ij'); an = (.30+.70*np.sin(np.clip(VV/.60, 0, 1)*PI/2))*np.sqrt(np.clip(1-np.clip((VV-.62)/.38, 0, 1)**2.6, .02, 1)); PT = np.stack([UU*an*.56, (VV-.5)*1.05-.06*np.exp(-(UU/.25)**2)*(VV > .95), .30*(UU*an)**2+.24*(VV-.45)**2], -1).reshape(-1, 3); NP = 230; fp = [tuple(a+i*nu*nv for a in f) for i in range(NP) for f in tejido(nv, nu)]
p0 = np.c_[g.uniform(-1.6, .25, NP), g.uniform(-.55, .55, NP), np.full(NP, 2.1)]; v0 = np.c_[g.normal(.5, 1.0, NP), g.normal(-.6, 1.0, NP), g.uniform(3.6, 7.6, NP)]; ej = g.normal(size=(NP, 3)); ej /= np.linalg.norm(ej, axis=1)[:, None]; w0 = g.uniform(3, 9, NP); f0 = g.random(NP)*TAU; es = g.uniform(.10, .21, NP); re = g.uniform(0, .30, NP)
def rota(P, eje, a):
    c, s = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; k = eje[:, None, :]; P = np.broadcast_to(P, (len(a),)+P.shape[-2:]); return P*c+np.cross(np.broadcast_to(k, P.shape), P)*s+k*(P@eje[:, :, None])*(1-c)
CAMP = {}
def petalos(k):
    t = np.clip((k-KB)/FPS-re*.6, 0, None)[:, None]; dr = 1.5; c = (1-np.exp(-dr*t))/dr; P = p0+v0*c+np.array([0, 0, -1.0])*(t-c)*2.6/dr+np.c_[.22*np.sin(3.1*t[:, 0]+f0), .2*np.cos(2.7*t[:, 0]+f0), 0*f0]*np.clip(t, 0, 1); P[:, 0] += X(KB)
    R_ = rota(PT, ej, f0+w0*t[:, 0]); return (P[:, None]+R_*(es*np.clip((k-KB)/4, 0, 1))[:, None, None]).reshape(-1, 3)
pe = objeto('petalos', petalos(90), fp, mat('petalo_s', '#c50f1e', .5, sheen=.5), True)
# ---- nieve que levantan las llantas y copos en el aire ----
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); ic = np.array([q_.co[:] for q_ in bm.verts]); fi_ = [tuple(q_.index for q_ in f.verts) for f in bm.faces]; bm.free(); ni = len(ic); N1, N2 = 620, 520
bk = g.uniform(-20, 79, N1); lado = g.choice((-1, 1), N1)*.66; rx = g.choice((-1.22, 1.34), N1); bv = np.c_[-g.uniform(.2, 1.6, N1), np.sign(lado)*g.uniform(.1, 1.0, N1), g.uniform(.5, 1.7, N1)]; br = g.uniform(.008, .034, N1); cp = np.c_[g.uniform(-9, 20, N2), g.uniform(-6.5, 9, N2), g.uniform(0, 8, N2)]; cr_ = g.uniform(.010, .026, N2); cf = g.random((N2, 2))*TAU; N3, N4 = 440, 200
suma = lambda a, b: np.concatenate([a, b]); bk = suma(bk, g2.uniform(79, KF1+2, N3)); lado = suma(lado, g2.choice((-1, 1), N3)*.66); rx = suma(rx, g2.choice((-1.22, 1.34), N3)); l3 = np.sign(lado[N1:]); bv = suma(bv, np.c_[-g2.uniform(.2, 1.6, N3), l3*g2.uniform(.1, 1.0, N3), g2.uniform(.5, 1.7, N3)]); br = suma(br, g2.uniform(.008, .034, N3)); N1 += N3
cp = suma(cp, np.c_[g2.uniform(20, 28, N4), g2.uniform(-6.5, 9, N4), g2.uniform(0, 8, N4)]); cr_ = suma(cr_, g2.uniform(.010, .026, N4)); cf = suma(cf, g2.random((N4, 2))*TAU); N2 += N4; X0 = np.array([X(b) for b in bk])
def polvo(k):
    t = (k-bk)/FPS; viva = (t > 0) & (t < .75); P = np.c_[X0+rx-.25, lado, np.full(N1, .10)]+bv*t[:, None]; P[:, 2] -= 2.4*t*t; P[~viva] = -50; r1 = br*(1-np.clip(t/.75, 0, 1)*.6); tt = k/FPS; Q = cp+np.c_[.25*np.sin(tt+cf[:, 0]), .2*np.cos(tt*.8+cf[:, 1]), np.full(N2, -.75*tt)]; Q[:, 2] %= 8
    return (np.r_[P, Q][:, None]+ic[None]*np.r_[r1, cr_][:, None, None]).reshape(-1, 3)
pv = objeto('polvo', polvo(30), [tuple(a+i*ni for a in f) for i in range(N1+N2) for f in fi_], 'nievelisa', True); anima_malla(pv, polvo, K0-1, K1+1)
# ---- mañana clara ----
cielo('#fdeeea', '#bcdcd3', 1.0, luz=(.70, .84, .90, 1), fuerza_luz=.50, z0=.02, z1=.42); s_ = bpy.data.lights.new('sol', 'SUN'); s_.energy = 2.5; s_.angle = .06; s_.color = (1, .86, .74); so = bpy.data.objects.new('sol', s_); raiz.objects.link(so); so.rotation_euler = Vector((-.62, .78, -.62)).to_track_quat('-Z', 'Y').to_euler()
def bruma(color, d0, d1, tope, deja=()):
    """Aire frío: lo lejano se va perdiendo en el color del cielo."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name in deja: continue
        nt = m.node_tree; o = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL']
        if not o or not o[0].inputs['Surface'].links: continue
        f = o[0].inputs['Surface'].links[0].from_socket; c = nt.nodes.new('ShaderNodeCameraData'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = d0; r.inputs['From Max'].default_value = d1; r.inputs['To Max'].default_value = tope; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(color); l = nt.nodes.new('ShaderNodeLightPath'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; x = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(c.outputs['View Distance'], r.inputs['Value']); nt.links.new(r.outputs[0], mu.inputs[0]); nt.links.new(l.outputs['Is Camera Ray'], mu.inputs[1]); nt.links.new(mu.outputs[0], x.inputs[0]); nt.links.new(f, x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o[0].inputs['Surface']); m.cycles.emission_sampling = 'NONE' if e else m.cycles.emission_sampling
bruma('#fbe9e4', 9, 38, .88)
# ---- movimiento ----
def salto(k):
    """Brinco en cada golpe (el de 50.41 es el grande)."""
    z = 0
    for b, h, d in ((.75, .10, 9), (25.75, .10, 9), (34.1, .06, 7), (50.4, .20, 11), (67, .05, 7), (84, .09, 9), (100.4, .18, 11), (117.4, .06, 7)):
        u = (k-b)/d
        if 0 < u < 1: z += h*4*u*(1-u)
        elif 1 <= u < 2.2: z -= h*.22*math.sin((u-1)*PI/.6)*math.exp(-2.6*(u-1))
    return z
cam = Camara(40, .9)
for k in range(K0-1, K1+2):
    x = X(k); s = salto(k); ac = -(X(k+1)-2*X(k)+X(k-1))*FPS; fr = max(0, min(1, (k-KF0)/5))*(1 if k < KF1 else math.exp(-(k-KF1)/5)*math.cos((k-KF1)*.62)); llave(ce, k, loc=(x, 0, max(0, s)*.35)); llave(cu, k, loc=(0, 0, s*.8+.012*math.sin(k*.9)*(k < KF1)), rot=(.012*math.sin(k*.52)*(k < KF1), .055*fr+.10*(s > .06)*(-.35), 0)); anda(LL, RG, k, x, s*.75)
    a = rebote((k-KB+1.5)/20) if k > KB-1.5 else 0; llave(TAPA, k, rot=(0, -1.95*a, 0)); r = suave((k-KB)/3); llave(BR, k, loc=(-.78, 0, 1.45+.62*a), esc=max(.001, .55+.45*a) if k > KB-2 else .001)
    for o, p, e, i in FL: q_ = rebote((k-KB-.55*i)/18) if k > KB+.55*i else 0; llave(o, k, loc=tuple(Vector((p.x*q_, p.y*q_, p.z*q_-.35*(1-q_)))), esc=max(.001, e*q_), rot=(.05*math.sin(k*.3+i), .05*math.cos(k*.27+i), i*1.3))
    llave(HQ, k, esc=max(.001, a))
    for o, p, i in FRS: q_ = rebote((k-KB-7.4-2*i)/18) if k > KB+7.4+2*i else 0; llave(o, k, loc=(p.x, p.y, p.z-1.1*(1-q_)), rot=(.12, 0, .2*(i-1)+.10*math.sin(k*.22+i)))
    v = suave5((k+4)/36); z_ = suave((k-KB+6.4)/16); ac_ = suave5((k-KB-10)/32); lej = suave((k-96)/54); el = math.radians(56*(1-v)+11.5*v+3*z_); az = math.radians(20*(1-v)+(50-10*suave((k-30)/60)-5*lej)*v-3*z_); d = 11.5*(1-v)+(7.35-.25*suave((k-34)/40))*v-.25*z_-.95*ac_; m_ = Vector((x-.10+.24*v*(1-z_)-.42*z_-.20*ac_+.10*fr, 0, 1.55*(1-v)+2.05*v+.62*z_+.30*ac_)); po = m_+Vector((d*math.sin(az)*math.cos(el), -d*math.cos(az)*math.cos(el), d*math.sin(el))); cam.en(k, tuple(po), tuple(m_), foco=d-.75, giro=-.015*math.sin(k*.06))
    CAMP[k] = (np.array(po), np.array(cam.q.to_matrix()))
# los que van al lente: se acomodan como tejas y cubren todo en el cuadro 100
NL = 34; gx, gy = np.meshgrid(np.linspace(-1, 1, 4), np.linspace(-1, 1, 9), indexing='ij'); GX, GY = np.r_[gx.ravel()[:NL]], np.r_[gy.ravel()[:NL]]; GX = GX+g.normal(0, .10, NL)+.12*(np.arange(NL) % 2-.5); GY = GY+g.normal(0, .06, NL); ds = g.uniform(.40, .62, NL); e2 = g.normal(size=(NL, 3)); e2 /= np.linalg.norm(e2, axis=1)[:, None]; fa = g.random(NL)*TAU; KL_ = g.uniform(193, 199, NL); KB2 = 176.4
def lente(k):
    c, M3 = CAMP[max(K0-1, min(K1+1, k))]; u = np.clip((k-KB2-6)/(KL_-KB2-6), 0, 1)[:, None]; w = u**1.6; fin = np.c_[GX*.33*ds, GY*.585*ds, -ds]@M3.T+c; ini = np.c_[X(KB)-.8+GX*.5, -.2+0*GX, np.full(NL, 2.3)]; med = ini+np.c_[GX*1.6, GY*0-1.6, 2.2+GY*1.2]
    P = ini*(1-w)**2+2*med*w*(1-w)+fin*w**2; ang = fa*(1-w[:, 0])*2.5+(1-w[:, 0])*7; R_ = rota(PT, e2, ang); R_ = R_@M3.T; es_ = (.16+.17*w[:, 0]*ds/.5)*np.clip((k-KB2-5)/3, 0, 1); return (P[:, None]+R_*es_[:, None, None]).reshape(-1, 3)
le = objeto('lente', lente(99), [tuple(a+i*nu*nv for a in f) for i in range(NL) for f in tejido(nv, nu)], 'petalo_s', True); anima_malla(le, lente, K0-1, K1+1); anima_malla(pe, petalos, K0-1, K1+1)
rinde(A, rebotes=(7, 2, 2, 6))
