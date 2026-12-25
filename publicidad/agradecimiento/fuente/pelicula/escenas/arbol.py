# Escenas 15 y 18: dentro de la boutique, el árbol crece un nivel con cada golpe; al final se enciende la estrella.
# "A quienes volvieron y nos recomendaron, gracias por hablar tan bonito de nosotros." / "Gracias por ser parte de nuestra historia." / "¡Feliz Navidad!"
from vehiculo import *
from rosa import *
A = argumentos(); K0, K1 = -1, 316; G = random.Random(33); g = np.random.default_rng(33)       # cuadro 0 = 52.40 s
GOLPE = lambda i: .75+25*i
ALT = (.50, 1.10, 1.70, 2.28, 2.84, 3.36); LAR = (1.50, 1.30, 1.09, .87, .65, .44); ELE = (-15, -13, -9, -4, 4, 16); TOPE = 4.22
Rz = lambda z: float(np.interp(z, (.3, .50, 1.10, 1.70, 2.28, 2.84, 3.36, 4.0), (1.40, 1.46, 1.25, 1.03, .81, .60, .40, .10)))
def alza(k):
    """Altura que lleva el árbol."""
    return .55+sum((TOPE-.55)/6*rebote((k-GOLPE(i))/20) for i in range(6) if k > GOLPE(i))
# ---- el árbol ----
mat('pino', '#2f6e50', .7); RA = [rama_pino(1.3, 30+i, .42) for i in range(4)]; NIV = []; RAM = []
mat('hondo', '#0f2f24', .9)
for i, (z, L, el) in enumerate(zip(ALT, LAR, ELE)):
    ej = vacio((0, 0, z), name=f'nivel{i}'); NIV.append(ej); nb = 17-2*i
    torno([(0, -.32), (L*.46, -.20), (L*.30, .28), (0, .62 if i == 5 else .34)], 'hondo', seg=24, padre=ej)
    for r_, (dz, fl, de) in enumerate(((0, 1.0, 0), (.17, .90, 7), (.36, .74, 16))):
        for j in range(nb):
            a = TAU*(j+.33*r_)/nb+G.uniform(-.10, .10); o = copia(RA[(j+r_) % 4], (0, 0, dz), (G.uniform(-.5, .5), 0, a), .01, ej); RAM.append((o, i, a, math.radians(el+de+G.uniform(-4, 4)), L*fl/1.3*G.uniform(.92, 1.08), GOLPE(i)+r_*1.4+G.uniform(0, 1.2)))
for i in range(6):                                                                               # cada nivel lleva su copete, para que el árbol se vea completo aunque le falten niveles
    for j in range(7): a = TAU*j/7+.4*(i % 2); o = copia(RA[(i+j) % 4], (0, 0, .42 if i == 5 else .30), (0, 0, a), .01, NIV[i]); RAM.append((o, i, a, math.radians(58 if i == 5 else (66 if j % 2 else 44)), .30 if i == 5 else .40-.02*i, GOLPE(i)+3-(i < 5)*2))
[esconde(a) for a in RA]; TR = torno([(.115, 0), (.10, 1.5), (.05, 3.9), (0, 4.0)], 'madera', seg=16); cil(0, 0, 0, .34, .26, 'lacar', .05, 40); cil(0, 0, .20, .36, .07, 'laca', .02, 40)
# ---- adornos: esferas, rosas, perfumes y foquitos ----
AD = []; MB = [brillo(f'foq{j}', '#ffbe78', 11) for j in range(3)]; FOC = []; RO = [Rosa(22, 5+i, 13, 15) for i in range(2)]
MR = (petalo_mat('p_roja', '#3d0208', '#a30a19', '#d8182c', '#e0202a'), petalo_mat('p_blanca', '#e8b7b4', '#f6e4e0', '#fbf4f1', '#ffd9cf', .5, '#ffffff', .3), petalo_mat('p_rosada', '#c4616c', '#e99fa8', '#f6cdd0', '#ff9a9a', .5, '#ffffff', .3)); MRO = [RO[i % 2].objeto(np.clip(.25+.7*RO[i % 2].F, 0, 1), m, name=f'flor{i}') for i, m in enumerate(MR)]
FLA = flacon(); mono(FLA, .20, 'laca', (0, -.17, .80), (-.12, 0, 0), colas=(.85, .8), seed=8, vuelo=-.86); cinta([(0, 0, 1.28), (.02, 0, 1.45), (0, 0, 1.62)], .06, W=(1, 0, 0), padre=FLA); funde(FLA)
BOL = {}
for m in ('lacar', 'laca', 'lacap', 'cromo'): e = vacio(); esfera((0, 0, 0), 1, m, seg=40, padre=e); cil(0, 0, .95, .20, .20, 'cromo', .02, 20, e); funde(e); BOL[m] = e
def donde(i, a, fr, dz=0.0):
    L = LAR[i]*fr+.07; return Vector((L*math.cos(a), L*math.sin(a), L*math.sin(math.radians(ELE[i]))*.8-.06*L+dz))
nf = 0
for i in range(6):
    n = (9, 8, 7, 6, 4, 3)[i]
    for j in range(n):
        a = -PI/2+TAU*(j+(.5 if i % 2 else 0))/n+G.uniform(-.12, .12); t = (i*2+j) % 5; nace = GOLPE(i)+25/3*(1+(j % 2))+G.uniform(-1, 1)
        if t in (0, 3): m = (i+j) % 3; p = donde(i, a, 1.02, .16 if i else .30); o = copia(MRO[m], p, (0, 0, 0), .01, NIV[i]); d = Vector((math.cos(a), math.sin(a), .55)).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); AD.append((o, nace, (.150-.010*i)))
        elif t == 2 and i < 5: o = copia(FLA, donde(i, a, 1.10, -.36), (0, 0, a+PI/2), .01, NIV[i]); AD.append((o, nace, .30))
        else: r = G.uniform(.10, .145)*(1-.05*i); o = copia(BOL[('lacar', 'laca', 'lacap', 'cromo')[(j+i) % 4]], donde(i, a, 1.08, -.08), (0, 0, a), .01, NIV[i]); AD.append((o, nace, r))
    for q_ in range(3):
        e = vacio(padre=NIV[i])
        for j in range(int(13*(1-.11*i))): a = TAU*(j+q_/3)/int(13*(1-.11*i))+G.uniform(-.12, .12); esfera(donde(i, a, G.uniform(.66, .97), G.uniform(.05, .32)), .030, MB[q_], seg=8, padre=e)
        FOC.append((funde(e, 'foquitos'), i, q_))
[esconde(o) for o in MRO+[FLA]+list(BOL.values())]
def listón_(k):
    n = 420; pr = suave((k-104)/46.0); u = np.linspace(0, 1, n)*max(.004, pr); z = .60+3.34*u; r = np.array([Rz(q) for q in z])*1.0+.03; a = -PI/2-.6+TAU*4.6*u**.92; P = np.c_[r*np.cos(a), r*np.sin(a), z+.035*np.sin(a*5.0)-.02]; return cinta_malla(P, .125, W=(0, 0, 1), comba=.012, k=5)
LI = objeto('liston', listón_(200), tejido(420, 5), 'saten', True); anima_malla(LI, listón_, K0-1, K1+1); [(setattr(LI, 'hide_render', v), LI.keyframe_insert('hide_render', frame=k)) for k, v in ((K0-1, True), (103, True), (104, False))]
ES = vacio((0, 0, TOPE+.18), name='estrella'); P = [((.36 if k % 2 == 0 else .155)*math.sin(k*PI/5), (.36 if k % 2 == 0 else .155)*math.cos(k*PI/5)) for k in range(10)]; ESM = mat('estrella_p', '#fff1de', .16, coat=.9, emis='#ffc78a', fuerza=.3); nt = ESM.node_tree; oi = nt.nodes.new('ShaderNodeObjectInfo'); sc_ = nt.nodes.new('ShaderNodeSeparateColor'); mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = .42; nt.links.new(oi.outputs['Color'], sc_.inputs[0]); nt.links.new(sc_.outputs[0], mk.inputs[0]); nt.links.new(mk.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Strength']); est = objeto('est', [(a, 0, b) for a, b in P]+[(0, -.12, 0), (0, .12, 0)], [(k, (k+1) % 10, 10) for k in range(10)]+[((k+1) % 10, k, 11) for k in range(10)], 'laca', padre=ES); est2 = objeto('est2', [(a*.985, -.006, b*.985) for a, b in P]+[(0, -.128, 0), (0, .128, 0)], [(k, (k+1) % 10, 10) for k in range(10)]+[((k+1) % 10, k, 11) for k in range(10)], ESM, padre=ES); LE = punto((0, -.55, TOPE+.2), 0, (1, .84, .62), .15)
# ---- la boutique ----
mw_ = mat('muro', '#a30f1a', .6); nt = mw_.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (PI/2, 0, 0); mp.inputs['Scale'].default_value = (1.05,)*3; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{AQUI}/pat_tapiz.png'); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0]); nt.links.new(ti.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); mat('muro2', '#8c0c16', .5); YW = 3.3; W2, ZS_, = 1.95, 3.30
def arcoide(w, zb, zs, n=40): return [(-w, zb), (w, zb), (w, zs)]+[(w*math.cos(a), zs+w*math.sin(a)) for a in np.linspace(0, PI, n)][1:-1]+[(-w, zs)]
pts = [(-7, 0), (7, 0), (7, 10), (-7, 10)]; hueco = arcoide(W2, .55, ZS_)
bm = bmesh.new(); va = [bm.verts.new((x, YW, z)) for x, z in pts]; vb = [bm.verts.new((x, YW, z)) for x, z in hueco]; ea = [bm.edges.new((va[i], va[(i+1) % 4])) for i in range(4)]+[bm.edges.new((vb[i], vb[(i+1) % len(vb)])) for i in range(len(vb))]; bmesh.ops.triangle_fill(bm, edges=ea, use_beauty=True); me = bpy.data.meshes.new('muro'); bm.to_mesh(me); bm.free(); mu = pone(me, 'muro')
def moldura(P, r, m='laca', y=YW, cerrado=True): return tubo([(x, y, z) for x, z in P], r, m, 10, cerrado=cerrado)
moldura(arcoide(W2+.05, .50, ZS_), .085); moldura(arcoide(W2+.24, .30, ZS_), .040); caja(-W2-.32, W2+.32, YW-.34, YW+.02, .36, .50, 'laca', .03)
for s in (-1, 1):                                                                               # derrame de la ventana
    caja(s*W2-.02, s*W2+.02, YW, YW+.5, .5, ZS_, 'laca', 0)
n = 40; a = np.linspace(0, PI, n); rejilla(*[np.outer(np.ones(2), v_) if q_ != 1 else np.outer((YW, YW+.5), np.ones(n)) for q_, v_ in enumerate((W2*np.cos(a), None, ZS_+W2*np.sin(a)))], 'laca')
for x in (-.65, .65): caja(x-.028, x+.028, YW+.30, YW+.36, .5, ZS_+math.sqrt(W2*W2-x*x), 'verde3', .006)
for z in (1.75, 3.15, 4.35): caja(-(W2 if z < 3.4 else 1.55), (W2 if z < 3.4 else 1.55), YW+.30, YW+.36, z-.028, z+.028, 'verde3', .006)
rejilla(*np.meshgrid(np.linspace(-W2, W2, 40), np.linspace(YW+.02, YW+.48, 6), indexing='ij'), .53+.06*ondas(5, 1.2, 4)(np.linspace(-W2, W2, 40)[:, None]*np.ones(6)+0, np.ones((40, 6))) if False else np.full((40, 6), .56), 'nieve'); fondo_luces(24, YW+7.5, 0, 4.6, .60)
# repisas con perfumes a los lados
q = vacio(); lz = luz_mat('tira', '#ffd3a0', 7.5)
for s in (-1, 1):
    x0, x1 = (2.42, 4.3) if s > 0 else (-4.3, -2.42); placa([(x0-.06, .9), (x1+.06, .9), (x1+.06, 4.92), (x0-.06, 4.92)], .04, 'muro2', .01, q, (0, YW-.01, 0)); moldura([(x0-.08, .85), (x1+.08, .85), (x1+.08, 4.97), (x0-.08, 4.97)], .045, y=YW-.03)
    for j, z in enumerate((1.05, 2.02, 2.99, 3.96)):
        caja(x0-.02, x1+.02, YW-.42, YW, z-.05, z, 'laca', .012, q); caja(x0+.03, x1-.03, YW-.06, YW-.035, z+.012, z+.034, lz, 0, q)
        for i in range(4): f = frasco((i*2+j*3+(s > 0)) % 6, q, (x0+.24+i*.46, YW-.23, z), .36)
funde(q)
for s in (-1, 1):
    for z in (1.6, 3.4): punto((s*3.3, YW-.75, z), 9, (1, .78, .52), .25)
# zoclo, piso de ajedrez brillante y tapete
caja(-7, -W2-.3, YW-.07, YW, 0, .30, 'laca', .02); caja(W2+.3, 7, YW-.07, YW, 0, .30, 'laca', .02); mat('piso1', '#b9656d', .16, coat=.5); mat('piso2', '#ecd9d5', .16, coat=.5); T = .62; vs, f1, f2 = [], [], []; c45 = math.sqrt(.5)
for i in range(-14, 15):
    for j in range(-14, 15):
        b = len(vs); P4 = [((i+a)*T, (j+b_)*T) for a, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]; vs += [((x-y)*c45, (x+y)*c45, 0) for x, y in P4]; (f1 if (i+j) % 2 else f2).append((b, b+1, b+2, b+3))
objeto('piso1', vs, f1, 'piso1'); objeto('piso2', vs, f2, 'piso2')
R_ = np.linspace(0, 1, 40); TH = np.linspace(0, TAU, 160); RR, TT = np.meshgrid(R_, TH, indexing='ij'); rr = RR*(2.62+.03*np.sin(TT*40)*(RR > .97)); mt = mat('tapete', '#123c2e', .95, sheen=.5, grano=(26, .5, .03)); rejilla(rr*np.cos(TT), rr*np.sin(TT), .035*(1-RR**14)+.004, 'tapete'); tubo([(2.45*math.cos(a), 2.45*math.sin(a), .040) for a in np.linspace(0, TAU, 120, endpoint=False)], .026, 'blanco', 6, cerrado=True)
# ---- regalos, camioncito y pétalos en el piso ----
RE = []
for i, (x, y, w, h, m, l, r, na) in enumerate(((-.92, -.72, .52, .46, 'papelr', 'laca', .3, 1), (.86, -.82, .60, .40, 'papel', 'saten', -.25, 2), (-.30, -1.12, .40, .34, 'papelv', 'saten', .12, 3), (.36, -1.16, .34, .46, 'papelr', 'laca', -.4, 4), (-1.32, -.20, .46, .62, 'papelv', 'laca', .6, 2), (1.36, -.22, .44, .56, 'papelv', 'saten', -.6, 3), (0, 1.1, .6, .5, 'papel', 'saten', 0, 1))): e, _ = regalo(w, w, h, m, l, loc=(x, y, .04), rot=(0, 0, r), dobles=True, seed=i); funde(e); RE.append((e, GOLPE(na)+25/3*(i % 3)))
ce, cu, LL, RG, TAPA = camion(); ce.scale = (.27,)*3; RC = 1.98
nu, nv = 7, 8; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); VV, UU = np.meshgrid(v, u, indexing='ij'); an = (.30+.70*np.sin(np.clip(VV/.60, 0, 1)*PI/2))*np.sqrt(np.clip(1-np.clip((VV-.62)/.38, 0, 1)**2.6, .02, 1)); PT = np.stack([UU*an*.56, (VV-.5)*1.05-.06*np.exp(-(UU/.25)**2)*(VV > .95), .30*(UU*an)**2+.24*(VV-.45)**2], -1).reshape(-1, 3); mat('petalo_s', '#c50f1e', .5, sheen=.5)
def rota(P, eje, a):
    c, s = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; k = eje[:, None, :]; P = np.broadcast_to(P, (len(a),)+P.shape[-2:]); return P*c+np.cross(np.broadcast_to(k, P.shape), P)*s+k*(P@eje[:, :, None])*(1-c)
NS_ = 90; an_ = g.random(NS_)*TAU; ra = np.sqrt(g.uniform(1.4, 14, NS_)); sp = np.c_[ra*np.cos(an_), ra*np.sin(an_)-.6, np.full(NS_, .055)]; e3 = np.tile([0., 0, 1], (NS_, 1)); objeto('caidos', (sp[:, None]+rota(PT, e3, g.random(NS_)*TAU)*g.uniform(.09, .14, NS_)[:, None, None]).reshape(-1, 3), [tuple(a+i*nu*nv for a in f) for i in range(NS_) for f in tejido(nv, nu)], 'petalo_s', True)
# ---- nieve finita que cae al final ----
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); ic = np.array([q_.co[:] for q_ in bm.verts]); fi_ = [tuple(q_.index for q_ in f.verts) for f in bm.faces]; bm.free(); ni = len(ic); N2 = 420; cp = np.c_[g.uniform(-4, 4, N2), g.uniform(-7, 2.4, N2), g.uniform(0, 7.5, N2)]; cr_ = g.uniform(.008, .020, N2); cf = g.random((N2, 2))*TAU
def polvo(k): tt = k/FPS; Q = cp+np.c_[.22*np.sin(tt*.9+cf[:, 0]), .2*np.cos(tt*.8+cf[:, 1]), np.full(N2, -.55*tt)]; Q[:, 2] %= 7.5; return (Q[:, None]+ic[None]*(cr_*suave((k-20)/60))[:, None, None]).reshape(-1, 3)
pv = objeto('polvo', polvo(200), [tuple(a+i*ni for a in f) for i in range(N2) for f in fi_], 'nievelisa', True); anima_malla(pv, polvo, K0-1, K1+1)
# ---- luz ----
cielo('#0c2a23', '#0c2a23', 1.0, luz=(.42, .22, .21, 1), fuerza_luz=.62); area((-3.8, -4.6, 6.2), (0, 0, 1.6), 2.6, 2.6, 400, (1, .93, .86)); area((4.4, -3.4, 3.4), (0, 0, 1.6), 1.6, 3.0, 170, (1, .82, .70)); area((0, YW+1.2, 5.2), (0, 0, 2.2), 3.2, 3.0, 260, (.74, .95, 1)); area((0, -1.5, 8.5), (0, 0, 0), 4, 4, 130, (1, .90, .82)); area((0, .4, 8.2), (0, YW, 6.4), 4.5, .8, 60, (1, .86, .78))
LA = [punto((.55*math.cos(a), .55*math.sin(a)-.2, z), 0, (1, .74, .46), .3) for a, z in ((-1.2, .9), (-2.0, 1.9), (-1.4, 2.9))]
# ---- movimiento ----
for o, i, a, el, e, na in RAM:
    for k in [K0-1]+list(range(max(K0, int(na)-1), int(na)+32)): q_ = rebote((k-na)/24) if k > na else 0; o.rotation_euler = (o.rotation_euler.x, -(el*q_+math.radians(82)*(1-q_)), a); o.scale = (max(.002, e*q_),)*3; o.keyframe_insert('rotation_euler', frame=k); o.keyframe_insert('scale', frame=k)
for o, na, e in AD:
    for k in [K0-1]+list(range(max(K0, int(na)-1), int(na)+26)): llave(o, k, esc=max(.0005, e*rebote((k-na)/20)) if k > na else .0005)
for i_, (o, na) in enumerate(RE):
    z0_ = o.location.z
    for k in range(int(148+i_), 275): o.location.z = z0_+sum(h*4*u*(1-u) for b, h in ((150.9, .06), (200.75, .16), (249.6, .10)) for u in [(k-b-i_*.8)/10] if 0 < u < 1); o.keyframe_insert('location', frame=k)
    for k in [K0-1]+list(range(max(K0, int(na)-1), int(na)+26)): llave(o, k, esc=max(.0005, rebote((k-na)/20)) if k > na else .0005)
cam = Camara(40, .75); CAMP = {}
for k in range(K0-1, K1+2):
    h = alza(k); t = k/FPS; TR.scale.z = max(.1, alza(k-5)-.34)/TOPE; TR.keyframe_insert('scale', frame=k)
    ola_ = lambda i: sum(h*math.exp(-max(0, k-b-i*1.1)/8)*math.sin(max(0, k-b-i*1.1)*.60) for b, h in ((150.9, .035), (200.75, .070), (249.6, .045)))
    for i, e in enumerate(NIV): na = GOLPE(i); q_ = rebote((k-na)/22) if k > na else 0; imp = sum(.035*math.exp(-(k-GOLPE(j))/7)*math.cos((k-GOLPE(j))*.55) for j in range(i+1, 6) if k > GOLPE(j))-ola_(i); llave(e, k, loc=(0, 0, ALT[i]*(.70+.30*q_)), rot=(0, 0, -.9*(1-q_)+.012*math.sin(t*1.3+i*.6)), esc=tuple(q*max(.001, suave((k-na+1)/7)) for q in (1+imp*.6, 1+imp*.6, 1-imp)))
    for o, i, j in FOC: na = GOLPE(i); o.hide_render = k < na+7; o.keyframe_insert('hide_render', frame=k); on = suave((k-na-6)/6); prende(o, k, on*(.55+.45*math.cos(TAU*(t-.03)/1.0*.5+j*TAU/3))*(1+.9*math.exp(-max(0, k-151)/14)*(k > 151)))
    q_ = rebote((k-GOLPE(5)-6)/22) if k > GOLPE(5)+6 else 0; llave(ES, k, loc=(0, 0, TOPE+.18+.0*k), rot=(0, 0, 1.6*(1-q_)+.10*math.sin(t*1.1)), esc=max(.001, 1.15*q_)); on = (suave((k-150)/3)*(1+1.4*math.exp(-max(0, k-152)/9))); prende(est2, k, on); LE.data.energy = 42*on; LE.data.keyframe_insert('energy', frame=k)
    for j, l in enumerate(LA): l.data.energy = 15*suave((k-GOLPE(j*2)-8)/12); l.data.keyframe_insert('energy', frame=k)
    aa = -PI*.95+1.02*(k-62)/FPS; s = max(0, math.sin((k-.75)/25*PI))**6*.05+sum(h*4*u*(1-u) for b, h in ((200.75, .5), (249.6, .3)) for u in [(k-b)/11] if 0 < u < 1); llave(ce, k, loc=(RC*math.cos(aa), RC*math.sin(aa), .04 if k > 40 else -9), rot=(0, 0, aa+PI/2)); llave(cu, k, loc=(0, 0, s)); anda(LL, RG, k, RC*aa/.27, s)
    v = suave5((k-2)/150); w = suave5((k-150)/60); w2 = min(1, max(0, (k-146)/158)); w2 = w2*w2*(3-2*w2)*.5+w2*.5; d = 4.6+4.0*v-.75*w2; H = d*1.0667; az = math.radians(-9+19*v-20*w2); el = math.radians(15-5.5*v-1.5*w2); top = h+(.55 if k > 100 else .15+.4*suave((k-60)/60)); zc = top-.165*H-.15*(1-v); zc = max(zc, .28*H-.35); m_ = Vector((.0, 0, zc)); po = m_+Vector((d*math.sin(az)*math.cos(el), -d*math.cos(az)*math.cos(el), d*math.sin(el))); cam.en(k, tuple(po), tuple(m_), foco=d-.9, giro=0); CAMP[k] = (np.array(po), np.array(cam.q.to_matrix()))
# los pétalos que tapaban el lente se abren y caen
NL = 40; gx, gy = np.meshgrid(np.linspace(-1, 1, 4), np.linspace(-1, 1, 10), indexing='ij'); GX = gx.ravel()+g.normal(0, .08, NL); GY = gy.ravel()+g.normal(0, .05, NL); ds = g.uniform(.40, .62, NL); e2 = g.normal(size=(NL, 3)); e2 /= np.linalg.norm(e2, axis=1)[:, None]; fa = g.random(NL)*TAU; vl = np.c_[GX*1.3+g.normal(0, .35, NL), GY*1.6+g.normal(0, .4, NL), g.uniform(-2.6, .4, NL)]
def lente(k):
    c, M3 = CAMP[0]; t = max(0, k-1)/FPS; q_ = np.c_[GX*.33*ds, GY*.585*ds, -ds]+vl*(1-math.exp(-2.6*t))/2.6*1.7; P = q_@M3.T+c+np.array([0, 0, -1.5*t*t]); R3 = rota(PT, e2, fa+t*g_w)@M3.T; return (P[:, None]+R3*(.33*ds/.5)[:, None, None]*(1-.55*min(1, t*1.6))).reshape(-1, 3) if k < 45 else np.full((NL*nu*nv, 3), -40.)
KP = 200.75
for c_, (nm, ma_) in enumerate((('p1', 'petalo_s'), ('p2', mat('petalo_bl', '#fbeeec', .55, sheen=.4)), ('p3', mat('petalo_rs', '#f0b3ba', .55, sheen=.4)))):
    gp = np.random.default_rng(70+c_); n_ = 62; dv = gp.normal(size=(n_, 3)); dv /= np.linalg.norm(dv, axis=1)[:, None]; dv = dv*gp.uniform(3.2, 8.5, n_)[:, None]*np.array([.85, .95, .75])+np.array([0, -1.2, 2.2]); ex = gp.normal(size=(n_, 3)); ex /= np.linalg.norm(ex, axis=1)[:, None]; w_ = gp.uniform(1.6, 5, n_); f_ = gp.random((n_, 3))*TAU; e_ = gp.uniform(.085, .15, n_); re_ = gp.uniform(0, 26, n_)*(gp.random(n_) < .55); vt = gp.uniform(.55, .95, n_)
    def llueve(k, dv=dv, ex=ex, w_=w_, f_=f_, e_=e_, re_=re_, vt=vt):
        t = np.clip((k-KP-re_)/FPS, 0, None); q = (1-np.exp(-2.4*t))/2.4; P = np.array([0, -.1, TOPE+.2])+dv*q[:, None]; P[:, 2] -= vt*(t-q); P[:, 0] += .24*np.sin(1.9*t+f_[:, 0])*np.clip(t, 0, 1); P[:, 1] += .20*np.cos(1.6*t+f_[:, 1])*np.clip(t, 0, 1); piso = P[:, 2] < .06; P[:, 2] = np.maximum(P[:, 2], .06); esc_ = e_*np.clip(t*5, 0, 1); return (P[:, None]+rota(PT, ex, f_[:, 2]+w_*np.where(piso, 0, t))*esc_[:, None, None]).reshape(-1, 3)
    ll = objeto(nm, llueve(230), [tuple(a+i*nu*nv for a in f) for i in range(n_) for f in tejido(nv, nu)], ma_, True); anima_malla(ll, llueve, K0-1, K1+1)
g_w = g.uniform(2, 6, NL); le = objeto('lente', lente(0), [tuple(a+i*nu*nv for a in f) for i in range(NL) for f in tejido(nv, nu)], 'petalo_s', True); anima_malla(le, lente, K0-1, K1+1)
for m_ in bpy.data.materials: m_.cycles.emission_sampling = 'NONE'
QUIETO = {}
def barrido(k):
    """El barrido de movimiento cuesta: solo lo llevan los niveles que están creciendo y lo que de verdad se mueve rápido."""
    for i in range(6):
        si = GOLPE(i)-3 < k < GOLPE(i)+32
        if QUIETO.get(i) != si: QUIETO[i] = si; [setattr(o.cycles, 'use_motion_blur', si) for o in NIV[i].children_recursive if o.type == 'MESH']
    if QUIETO.get('polvo') is None: QUIETO['polvo'] = 1; pv.cycles.use_motion_blur = False
rinde(A, rebotes=(6, 1, 2, 6), antes=barrido)
