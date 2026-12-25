# Escena 13 (8 segundos): amanece sobre las nubes; las cartas llegan volando, le platican al sol, el sol despierta sonriendo y guiña de frente antes de que la cámara se vaya.
# "Y cuando nos escriben para contarnos que le encantó, la sonrisa es nuestra."
from piezas import *
from mathutils import noise
A = argumentos(); K0, K1 = -1, 201                                                            # cuadro 0 = 44.40 s; aquí la canción toca dos veces la misma frase de 4 s
PULSO = lambda n: .75+25/3*n                                                                   # 44.43 y cada tercio de segundo
G = random.Random(9)
# ---- nubes esponjosas ----
def nube_mat(name='nube', color='#fffdfc', orilla=.62):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = srgb(color); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Color'].default_value = srgb('#ffcfd3'); b.inputs['Emission Strength'].default_value = .17; t = nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = srgb('#ffe6e2'); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .30; nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2])
    l = nt.nodes.new('ShaderNodeLayerWeight'); l.inputs[0].default_value = .5; r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = orilla; r.inputs['From Max'].default_value = 1.0; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); y = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(l.outputs['Facing'], r.inputs['Value']); nt.links.new(r.outputs[0], y.inputs[0]); nt.links.new(x.outputs[0], y.inputs[1]); nt.links.new(tr.outputs[0], y.inputs[2]); nt.links.new(y.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
NUBE = nube_mat()
def nube(seed, ancho=2.6, n=24, fina=.036):
    """Montón de bolas fundidas en una sola masa, con la base más plana y bultitos."""
    g = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        u = g.gauss(0, .33); u = max(-.9, min(.9, u)); r = ancho*(.105+.13*(1-abs(u))**1.3)*g.uniform(.75, 1.15); M4 = Matrix.Translation((u*ancho*.5, g.uniform(-.13, .13)*ancho, r*.55+g.uniform(0, .20)*ancho*(1-abs(u))**1.5)); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=M4)
    me = bpy.data.meshes.new('nube'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('nube', me); raiz.objects.link(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = fina*ancho/2.6; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 9; s.factor = .6
    bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); P = np.empty(len(m2.vertices)*3); m2.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N_ = np.empty(len(P)*3); m2.vertices.foreach_get('normal', N_); N_ = N_.reshape(-1, 3)
    def bola(p, f, q): return 1-min(1, 2.6*abs(noise.noise(Vector(p)*(f*2.6/ancho)+Vector((seed*7.1, q, 0)))))
    d = np.array([bola(p, 1.9, 1)+.52*bola(p, 4.1, 5)+.13*bola(p, 8.6, 9) for p in P])-.9; P = P-N_*(-d*.115*ancho/2.6)[:, None]*-1; P[:, 2] = np.where(P[:, 2] < 0, P[:, 2]*.45, P[:, 2]); m2.vertices.foreach_set('co', P.ravel()); m2.update(); m2.materials.clear(); m2.materials.append(NUBE); m2.shade_smooth(); o = bpy.data.objects.new('nube', m2); raiz.objects.link(o); return o
NB = [nube(i) for i in range(4)]; DERIVA = []
def pon_nube(i, x, y, z, e, vel=0.0): o = copia(NB[i % 4], (x, y, z), (0, 0, G.uniform(-.5, .5)+(PI if i % 2 else 0)), (e*G.uniform(.95, 1.25), e, e*G.uniform(.85, 1.05))); DERIVA.append((o, x, z, vel)); return o
for i, (x, y, z, e, v) in enumerate(((-1.75, .9, -2.35, .95, .05), (1.70, 1.0, -2.30, 1.0, -.04), (.10, 1.5, -2.45, 1.05, .03), (-2.4, 2.4, -1.55, 1.05, .05), (2.55, 2.6, -1.45, 1.10, -.05), (-.95, -.75, -2.75, .72, .10), (1.10, -.9, -2.80, .75, -.09),
                                     (-3.6, 5.5, -1.0, 1.9, .04), (3.4, 5.8, -.8, 2.0, -.04), (0, 6.2, -1.9, 2.3, .02), (-5.0, 11, .9, 2.6, .05), (5.4, 11.5, 1.6, 2.7, -.05), (-2.4, 14, -.8, 3.4, .03), (3.0, 15, -.6, 3.6, -.03), (-6.5, 17, 4.6, 2.4, .05), (6.8, 18, 5.6, 2.2, -.05), (-1.30, -2.35, -1.72, .30, .16), (1.45, -2.5, -1.60, .32, -.16))): pon_nube(i, x, y, z, e, v)
[esconde(o) for o in NB]
# ---- el sol: amanece dormido, despierta con las cartas y sonríe ----
RS = .92; ABRE, GUINO, CIERRA = PULSO(12), PULSO(19)-.6, 18; S = vacio(name='sol')               # todo lo de la cara cuelga de S. Despierta en 101 y guiña de 158 a 180
def despierta(k, d=0.0, dur=15): return rebote((k-ABRE-d)/dur) if k > ABRE+d else 0.0
def guino(k): return suave((k-GUINO)/4)-suave((k-GUINO-CIERRA)/6)
def ladea(k): return (rebote((k-GUINO)/15) if k > GUINO else 0)-suave((k-GUINO-CIERRA)/14)           # inclina la cabeza al guiñar
ms = mat('sol', '#fff1ea', .9, sheen=.25); nt = ms.node_tree; em = nt.nodes['Principled BSDF']
l_ = nt.nodes.new('ShaderNodeLayerWeight'); l_.inputs[0].default_value = .5; cr = nt.nodes.new('ShaderNodeValToRGB'); ce = cr.color_ramp.elements; ce[0].position = .05; ce[0].color = srgb('#fff2e9'); ce[1].position = .95; ce[1].color = srgb('#ffb3a6'); nt.links.new(l_.outputs['Facing'], cr.inputs[0])
tc = nt.nodes.new('ShaderNodeTexCoord'); rub = nt.nodes.new('ShaderNodeValue'); suma = None
for s_ in (-1, 1):                                                                             # chapitas
    dd = nt.nodes.new('ShaderNodeVectorMath'); dd.operation = 'DISTANCE'; dd.inputs[1].default_value = (s_*.60, -.66, -.115); nt.links.new(tc.outputs['Object'], dd.inputs[0]); r_ = nt.nodes.new('ShaderNodeMapRange'); r_.interpolation_type = 'SMOOTHERSTEP'; r_.inputs['From Min'].default_value = .30; r_.inputs['From Max'].default_value = .02; nt.links.new(dd.outputs['Value'], r_.inputs['Value'])
    if suma is None: suma = r_.outputs[0]
    else: q_ = nt.nodes.new('ShaderNodeMath'); q_.operation = 'ADD'; nt.links.new(suma, q_.inputs[0]); nt.links.new(r_.outputs[0], q_.inputs[1]); suma = q_.outputs[0]
q_ = nt.nodes.new('ShaderNodeMath'); q_.operation = 'MULTIPLY'; nt.links.new(suma, q_.inputs[0]); nt.links.new(rub.outputs[0], q_.inputs[1]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = srgb('#f58c8f'); nt.links.new(q_.outputs[0], mx.inputs['Factor']); nt.links.new(cr.outputs[0], mx.inputs['A'])
sal_ = [o_ for o_ in mx.outputs if o_.type == 'RGBA'][0]; nt.links.new(sal_, em.inputs['Emission Color']); nt.links.new(sal_, em.inputs['Base Color']); em.inputs['Emission Strength'].default_value = .20
for k in range(K0-1, K1+2): rub.outputs[0].default_value = .35+.60*min(1.05, despierta(k, 1, 18)); rub.outputs[0].keyframe_insert('default_value', frame=k)
SOL = esfera((0, 0, 0), RS, ms, seg=112, padre=S)
def cinta(P, ancho, nw=9, alto=.045, off=.004):
    """Listón abombado pegado a la cara del sol: P = puntos (x, z) de la línea; ancho puede cambiar a lo largo."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; N_ = np.c_[-T[:, 1], T[:, 0]]; w = np.linspace(-1, 1, nw); a = np.asarray(ancho)*np.ones(len(P)); Q = (P[:, None]+N_[:, None]*(a[:, None]*w[None]/2)[..., None]).reshape(-1, 2); h = (alto*np.sqrt(np.clip(1-w[None]**2, 0, 1))*(a/max(a.max(), 1e-6))[:, None]).ravel()+off
    n = np.c_[Q[:, 0], -np.sqrt(np.clip(RS**2-(Q**2).sum(1), .02, None)), Q[:, 1]]; return n*(1+h/RS)[:, None]
def redondo(a, r=.10): return np.sqrt(np.clip(1-(1-np.clip((1-np.abs(a))/r, 0, 1))**2, .0004, 1))    # puntas redondas
NS = 96; u_ = np.linspace(-1, 1, NS)
def fsonrisa(k):
    g = despierta(k); g += (.17*suave((k-66)/16)+.05*math.sin((k-66)*.22)*suave((k-66)/16))*(1-suave((k-ABRE)/5))                    # se le va dibujando la sonrisa mientras le cuentan
    an = math.radians(46+28*g); r = .115+.355*g; cz = -.235+.205*g+.010*math.sin(k*.14); th = u_*an; P = np.c_[r*np.sin(th), cz-r*np.cos(th)*(1-.02*g)]; P[:, 1] += .035*guino(k)*np.clip(u_, 0, 1)**2; return cinta(P, (.058+.074*g)*redondo(u_, .24-.16*min(1, max(0, g))))
SO = objeto('sonrisa', fsonrisa(80), tejido(NS, 9), 'saten', True, S); anima_malla(SO, fsonrisa, K0-1, K1+1)
def ojo(cx, d):
    n = 48; a = np.linspace(-1, 1, n)
    def f(k):
        c = -1+2*despierta(k, d, 12)                                                             # -1 dormido, 1 contento
        w = guino(k) if cx > 0 else 0; c -= 1.55*w
        P = np.c_[cx+.135*a, .135+.045*max(0, c)+.115*c*(np.cos(a*PI/2*.96)-.45)]; return cinta(P, .070*(1+.10*w)*redondo(a, .18), alto=.032)
    o = objeto('ojo', f(80), tejido(n, 9), 'saten', True, S); anima_malla(o, f, K0-1, K1+1); return o
OJ = [ojo(-.335, 0), ojo(.335, 1.5)]
# ---- las cartas ----
def modelo(papel, sello, forro):
    e, q = sobre(papel=papel, sello=sello, forro=forro); fl = vacio(); [setattr(h, 'parent', fl) for h in list(q.children)]; f = funde(fl, 'solapa'); q_ = q; q_.parent = None; bpy.data.objects.remove(q_); c = funde(e, 'cuerpo'); [setattr(o, 'parent', None) for o in (f, c)]; f.location = c.location = (0, 0, -60); return c, f
mat('papel_r', '#f4c3c6', .8); mat('forro_r', '#d31b27', .7); mat('forro_p', '#f07f8a', .7); MO = [modelo('papel', 'lacar', 'forro_r'), modelo('papel_r', 'lacar', 'forro_p'), modelo('papelr', 'laca', 'papel')]
def carta(m, esc, padre=None):
    """Carta ligera (comparte sus mallas): eje que vuela, y la solapa que aletea."""
    e = vacio(name='carta', padre=padre); e.rotation_mode = 'QUATERNION'; c, f = MO[m]; a = copia(c, padre=e); q = vacio((0, .92/2-.012, .018), e, 'aleteo'); b = copia(f, padre=q); e.scale = (esc,)*3; return e, q
for n_, f_ in (('papel', .16), ('papel_s', .13), ('papel_r', .10)): i_ = M(n_).node_tree.nodes['Principled BSDF'].inputs; i_['Emission Color'].default_value = i_['Base Color'].default_value; i_['Emission Strength'].default_value = f_      # papel más luminoso, como al amanecer
FRENTE = Euler((PI/2, 0, 0)).to_quaternion()
def bez(a, b, c, d, u): return a*(1-u)**3+b*3*u*(1-u)**2+c*3*u*u*(1-u)+d*u**3
# los rayos: doce cartas que llegan de dos en dos con cada golpe y, cuando el sol sonríe, abren la solapa hacia afuera
NR = 12; RUEDA = lambda k: -.05-.0052*k-.62*sale((k-ABRE)/34, 3)*(k > ABRE)
for j in range(NR):
    (e, q) = carta(j % 2, .50, S); g = j if j < 6 else j-6; orden = (0, 3, 1, 4, 2, 5)[g]; kl = PULSO(1+orden); dur = 34+3*(j % 4); lado = 1 if j < 6 else -1; ini = Vector((lado*(2.0+.22*g), -2.6+.35*(j % 3), -1.9-.25*(j % 4))); eje = Vector((G.uniform(-1, 1), G.uniform(-1, 1), G.uniform(-1, 1))).normalized(); gi = G.choice((-1, 1))*G.uniform(5, 7.5); ant = None
    for k in range(K0-1, K1+2):
        th = TAU*(j+.5)/NR+RUEDA(k); t = (k-kl)/FPS; asienta = .085*math.exp(-6*t)*math.sin(17*t) if t > 0 else 0; late = .020*math.exp(-((k-.75) % 25)/7.0)*(k > ABRE); r = 1.075+.055*despierta(k, .5+.45*j, 14)-asienta+late; fin = Vector((r*math.sin(th), .055+.050*(j % 2), r*math.cos(th))); u = min(1, max(0, (k-(kl-dur))/dur)); w = 1-(1-u)**1.8
        p = bez(ini, ini+Vector((lado*.3, .6, 2.3)), fin+Vector((math.sin(th)*.75, -1.25, math.cos(th)*.75)), fin, w); qf = Quaternion((0, 1, 0), th) @ FRENTE; rq = Quaternion(eje, gi*(1-w)**1.5) @ qf
        if ant is not None and ant.dot(rq) < 0: rq.negate()
        ant = rq.copy(); e.location = p; e.rotation_quaternion = rq; [e.keyframe_insert(d_, frame=k) for d_ in ('location', 'rotation_quaternion')]
        ab = 2.70*despierta(k, .5+.55*((j*5) % NR), 15)+.10*math.sin(k*.33+j)*(k > ABRE+14)+2.0*sum(math.exp(-((k-61.5-1.55*j-18.5*m_)/3.4)**2) for m_ in (0, 1))*(1-suave((k-95)/6)); q.rotation_euler = ((.95+.75*math.sin(k*.95+j))*(1-suave((u-.80)/.2))+ab, 0, 0); q.keyframe_insert('rotation_euler', frame=k)
# las demás vuelan alrededor, por arriba y por abajo de la cara
VU = [(carta(G.choice((0, 0, 0, 1, 1, 2)), G.uniform(.17, .30)), G.uniform(1.75, 2.9), G.uniform(0, TAU), G.uniform(.75, 1.25)*(1 if j % 5 else -1), (-1)**j*G.uniform(.98, 1.25)-.12, G.uniform(.06, .16), G.uniform(0, TAU), G.uniform(0, 34)) for j in range(26)]
for (e, q), R, f0, w, h, inc, f1, ret in VU:
    ant = None
    for k in range(K0-1, K1+2):
        t = k/FPS
        def pos(t): lle = sale((t*FPS-ret+22)/46, 3); a = f0+w*t*1.25; r = R*(1+.9*(1-lle)); return Vector((r*math.cos(a), .35+r*.85*math.sin(a), -.15+h*.95+R*inc*math.sin(a+f1)-3.6*(1-lle)))
        p = pos(t); v = (pos(t+.04)-pos(t-.04)); d = v.normalized(); r = d.to_track_quat('X', 'Z') @ Euler((.9*math.sin(k*.11+f1), -.35, 0)).to_quaternion()
        if ant is not None and ant.dot(r) < 0: r.negate()
        ant = r.copy(); e.location = p; e.rotation_quaternion = r; [e.keyframe_insert(d_, frame=k) for d_ in ('location', 'rotation_quaternion')]; q.rotation_euler = (1.0+.95*math.sin(k*.85+f0*3), 0, 0); q.keyframe_insert('rotation_euler', frame=k)
# ---- luz de amanecer ----
cielo('#fde0d8', '#eda3ae', 1.0, luz=(.92, .70, .76, 1), fuerza_luz=.60, z0=-.12, z1=.42); area((5.5, 5.0, 3.6), (0, 1.5, -1), 3, 3, 330, (1, .80, .70)); area((-4.2, -3.8, 5.6), (0, 1.5, -.9), 2.0, 2.0, 300, (1, .96, .94)); area((-7, 6, 6), (0, 9, 0), 4, 4, 640, (1, .93, .93)); punto((0, 1.7, -1.0), 16, (1, .80, .70), .8)
tr_ = area((-.5, -4.3, .75), (0, 0, -.9), 2.6, .35, 105, (1, .97, .95)); gl = bpy.data.collections.new('liston'); scn.collection.children.link(gl); [gl.objects.link(o) for o in [SO]+OJ]; tr_.light_linking.receiver_collection = gl
cam = Camara(40, .55); CERCA = 3.75
for k in range(K0-1, K1+2):
    v = suave5((k-1)/50); c = suave5((k-136)/22); D = (3.5+1.5*v+.12*math.sin(k*.05)*v-.42*suave5((k-52)/42)*(1-suave5((k-97)/13)))*(1-c)+(CERCA-.006*(k-158))*c; w = entra((k-179)/20.5, 1.9); z = .24*v*(1-c)-.12*c; x = .16*math.sin(k*.045)*v*(1-.6*c)     # se acerca despacito, el sol guiña con la cámara quieta y hasta entonces se clava en una nube: todo queda blanco
    p0, m0 = Vector((x*1.8, -D, z+.05*math.sin(k*.07)*v)), Vector((x*.3, 0, z)); p1, m1 = Vector((.08, .12, -1.98)), Vector((.10, 1.5, -2.02)); p, m_ = p0.lerp(p1, w), m0.lerp(m1, suave((k-177)/20)); cam.en(k, tuple(p), tuple(m_), foco=max(.6, (D-.05-.24*suave((k-54)/30))*(1-w)+.85*w), giro=.02*math.sin(k*.05)*v)
    llave(S, k, loc=(0, .55, -.30-2.45*(1-suave5((k+2)/42))), rot=(-.05+.04*math.sin(k*.07), .035*math.sin(k*.09)*suave((k-ABRE)/20)+.105*ladea(k), .05*math.sin(k*.06)), esc=1+.016*math.sin(k*.12)+.05*math.exp(-((k-ABRE-5)/6)**2))
    for o, x0, z0, vel in DERIVA: o.location.x = x0+vel*k/FPS; o.keyframe_insert('location', index=0, frame=k)
rinde(A, rebotes=(5, 3, 2, 3))
