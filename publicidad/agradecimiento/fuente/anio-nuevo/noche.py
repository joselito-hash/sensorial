"""La noche de Año Nuevo en 3D: el mar, los cerros y los frascos encendidos. Las luces chiquitas, la estrella, los fuegos y las letras van en arma.py.
   python noche.py r/%04d --k 0-1058 --spp 32 --esc 1 --faltantes          (con TARJETA=1 usa la tarjeta NVIDIA)"""
import os, sys; AQUI_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI_, os.path.join(AQUI_, '..', 'pelicula', 'escenas')]
from taller import *
import guion as G
from guion import color
MASCARA = 'mascara'
def marca(m):
    """Escribe 1 en la máscara donde está este material: sirve para que las luces de la ciudad no se pinten encima de los frascos."""
    nt = m.node_tree; a = nt.nodes.new('ShaderNodeOutputAOV'); a.aov_name = MASCARA; a.inputs['Value'].default_value = 1.0; return m
def nodo(nt, tipo, ent=(), **pr):
    n = nt.nodes.new(tipo)
    for k, v in pr.items(): setattr(n, k, v)
    for i, v in (ent.items() if isinstance(ent, dict) else enumerate(ent)):
        if hasattr(v, 'is_output'): nt.links.new(v, n.inputs[i])
        elif v is not None: n.inputs[i].default_value = v
    return n
def mate(nt, op, *v): return nodo(nt, 'ShaderNodeMath', v, operation=op).outputs[0]
rgba = lambda c, f=1.0: tuple(float(x)*f for x in c)+(1.,)

# ---------- materiales ----------
cristal = marca(mat('cristal', (.975, .988, 1, 1), 0.0, trans=1.0, ior=1.46)); oro = marca(mat('oro', (1.0, .70, .34, 1), .17, metal=1)); oro_liso = marca(mat('oro_liso', (1.0, .74, .40, 1), .19, metal=1)); laca = marca(mat('laca_noche', (.010, .020, .055, 1), .10, coat=1.0))
def licor(name, foco, r1=.100, claro='#ffd27a', hondo='#ea8a1c', a=2.3, b=.050):
    """Perfume dorado que brilla desde la estrella. Cuánto brilla lo dice el color del objeto (canal rojo), así cada frasco se prende por separado."""
    m = mat(name, (1.0, .72, .34, 1), 0.0, trans=1.0, ior=1.36); nt = m.node_tree; p = nt.nodes['Principled BSDF']; tc = nodo(nt, 'ShaderNodeTexCoord'); d = nodo(nt, 'ShaderNodeVectorMath', {0: tc.outputs['Object'], 1: foco}, operation='SUBTRACT')
    l = nodo(nt, 'ShaderNodeVectorMath', {0: d.outputs[0]}, operation='LENGTH').outputs['Value']; f = mate(nt, 'EXPONENT', mate(nt, 'DIVIDE', l, -r1)); inf = nodo(nt, 'ShaderNodeObjectInfo'); q = nodo(nt, 'ShaderNodeSeparateColor', [inf.outputs['Color']]).outputs[0]
    onda = nodo(nt, 'ShaderNodeTexNoise', {'Vector': tc.outputs['Object'], 'Scale': 5.5, 'Detail': 2.0, 'Distortion': 1.4}, noise_dimensions='4D'); onda.name = 'onda'; w = mate(nt, 'ADD', .45, mate(nt, 'MULTIPLY', onda.outputs[0], 1.1))
    x = nodo(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(mate(nt, 'MINIMUM', 1.0, mate(nt, 'MULTIPLY', f, 2.6)), x.inputs[0]); x.inputs[6].default_value = rgba(color(hondo)); x.inputs[7].default_value = rgba(color(claro))
    e = nodo(nt, 'ShaderNodeEmission', {0: x.outputs[2], 1: mate(nt, 'MULTIPLY', mate(nt, 'MULTIPLY', q, w), mate(nt, 'ADD', b, mate(nt, 'MULTIPLY', f, a)))}); s = nodo(nt, 'ShaderNodeAddShader', [p.outputs[0], e.outputs[0]]); nt.links.new(s.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return marca(m)
def nucleo():
    m = bpy.data.materials.new('nucleo'); m.use_nodes = True; nt = m.node_tree; inf = nodo(nt, 'ShaderNodeObjectInfo'); q = nodo(nt, 'ShaderNodeSeparateColor', [inf.outputs['Color']]).outputs[0]
    e = nodo(nt, 'ShaderNodeEmission', {0: rgba(color('#ffe7b8')), 1: mate(nt, 'MULTIPLY', q, 26.0)}); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; return marca(m)
NUCLEO = nucleo()

# ---------- los cuatro frascos ----------
def estrella4(r, m, padre, loc, gr=.35):
    """La estrella de cuatro picos del logo, con volumen."""
    vs, fs, n = [(0, -r*gr, 0), (0, r*gr, 0)], [], 40
    for i in range(n): t = TAU*i/n; q = r*(.16+.84*abs(math.cos(2*t))**7) if False else r/( (abs(math.cos(t))**.62+abs(math.sin(t))**.62)**(1/.62)); vs.append((q*math.cos(t), 0, q*math.sin(t)))
    for i in range(n): a, b = 2+i, 2+(i+1) % n; fs += [(0, a, b), (1, b, a)]
    o = objeto('estrella', vs, fs, m, False, padre); o.location = loc; return o
def anillo(z, r, h, m, padre, b=.012, seg=56): return torno([(0, z), (r-b, z), (r, z+b), (r, z+h-b), (r-b, z+h), (0, z+h)], m, seg=seg, suave=False, padre=padre)
def redondo(r, z, m, padre, achata=1.0): n = 24; return torno([(r*math.sin(PI*i/n), z-achata*r*math.cos(PI*i/n)) for i in range(n+1)], m, seg=48, padre=padre)
def prisma(ancho, fondo, z0, z1, m, padre, bis, seg=5): return caja(-ancho/2, ancho/2, -fondo/2, fondo/2, z0, z1, m, bis=bis, padre=padre, seg=seg)
def suaviza(o, ang=35):
    o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); m = o.modifiers.new('n', 'WEIGHTED_NORMAL'); m.keep_sharp = False; return o
def f_luna(e):
    """Disco de cristal con una luna de perfume adentro: la luna del logo, con la estrella en el hueco."""
    R, T, n = .47, .30, 40; q = [(R*math.sin(PI/2*i/n)**.8, -T/2*(1-(math.sin(PI/2*i/n)**.8)**5.5)**.42) for i in range(n+1)]; q[-1] = (R, 0); perfil = q+[(r, -y) for r, y in q[::-1][1:]]
    o = torno(perfil, cristal, seg=96, padre=e, name='disco'); me = o.data; me.transform(Matrix.Rotation(PI/2, 4, 'X'))
    for v in me.vertices:
        if v.co.z < -.395: v.co.z = -.395-.055*math.tanh((-.395-v.co.z)/.055*.35)*.5                                                     # base plana, como de frasco
    a, b, cx, cz = .345, .276, .086, .076; d = math.hypot(cx, cz); al = math.atan2(cz, cx); h = math.acos((a*a+d*d-b*b)/(2*a*d)); V, C, n, s = [], [], 110, 22                # el borde de adentro es un círculo corrido
    for q in np.linspace(al+h+.012, al+TAU-h-.012, n):
        ro = d*math.cos(q-al)+math.sqrt(b*b-(d*math.sin(q-al))**2); w = max(.002, (a-ro)/2); m = (a+ro)/2; g = .078*min(1, w/.05)**.7
        for u in np.linspace(0, TAU, s, endpoint=False): x = m+w*math.copysign(abs(math.cos(u))**.8, math.cos(u)); V.append((x*math.cos(q), g*math.copysign(abs(math.sin(u))**.8, math.sin(u)), x*math.sin(q)))
    C = [(i*s+k, i*s+(k+1) % s, (i+1)*s+(k+1) % s, (i+1)*s+k) for i in range(n-1) for k in range(s)]+[tuple(range(s))[::-1], tuple(range((n-1)*s, n*s))]
    l = objeto('luna', V, C, licor('licor_luna', (.09, -.05, .085), r1=.145, a=4.4, b=.13), True, e); bm = bmesh.new(); bm.from_mesh(l.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(l.data); bm.free()
    estrella4(.075, NUCLEO, e, G.ESTRELLA['luna']); anillo(.455, .085, .06, cristal, e); anillo(.475, .118, .055, oro, e); redondo(.128, .655, oro_liso, e)
def f_alto(e):
    prisma(.50, .29, -.45, .37, cristal, e, .055); suaviza(prisma(.355, .165, -.30, .285, licor('licor_alto', (0, 0, -.02)), e, .04)); estrella4(.052, NUCLEO, e, G.ESTRELLA['alto']); anillo(.355, .095, .05, cristal, e); anillo(.385, .112, .05, oro, e); suaviza(prisma(.27, .205, .44, .70, laca, e, .022)); prisma(.276, .211, .455, .478, oro, e, .004, 2)
def f_gota(e):
    p = lambda R, z0, z1, m, nom: torno([(R*math.sin(PI*t)**.92*(1-.30*t), z0+(z1-z0)*(1-math.cos(PI*t))/2) for t in np.linspace(0, 1, 34)], m, seg=72, padre=e, name=nom); p(.49, -.46, .44, cristal, 'gota'); p(.285, -.29, .20, licor('licor_gota', (0, 0, -.03)), 'licor')
    estrella4(.052, NUCLEO, e, G.ESTRELLA['gota']); anillo(.385, .092, .07, cristal, e); anillo(.425, .110, .05, oro, e); torno([(0, .475), (.075, .475), (.088, .50), (.105, .60), (.085, .70), (.038, .81), (.010, .875), (0, .885)], oro_liso, seg=48, padre=e)
def f_gema(e):
    f = lambda P, m, nom, s=8: torno(P, m, seg=s, suave=s > 8, padre=e, rot=(0, 0, PI/8), name=nom); f([(0, -.44), (.27, -.44), (.445, -.20), (.445, .08), (.20, .36), (0, .36)], cristal, 'gema'); f([(0, -.29), (.15, -.29), (.265, -.145), (.265, .02), (.11, .19), (0, .19)], licor('licor_gema', (0, 0, -.08), r1=.115, a=4.2, b=.045), 'licor', 56)
    anillo(.35, .100, .05, cristal, e); anillo(.385, .122, .05, oro, e); torno([(0, .44), (.105, .44), (.150, .52), (.150, .60), (.085, .70), (0, .70)], laca, seg=8, suave=False, padre=e)
MODELOS = {}
for t, f in (('luna', f_luna), ('alto', f_alto), ('gota', f_gota), ('gema', f_gema)): e = vacio((0, 0, -500), name=t); f(e); MODELOS[t] = e
def todos(o): return [o]+[x for h in o.children for x in todos(h)]
FR = []
for j, d in enumerate(G.FRASCOS): o = copia(MODELOS[d['tipo']], esc=d['esc']); FR.append((o, [h for h in todos(o) if h.type == 'MESH']))
for e in MODELOS.values(): esconde(e)

# ---------- cielo, cerros y mar ----------
w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True; nt = w.node_tree; geo = nodo(nt, 'ShaderNodeNewGeometry'); dire = nodo(nt, 'ShaderNodeVectorMath', {0: geo.outputs['Incoming'], 'Scale': -1.0}, operation='SCALE').outputs[0]; sep = nodo(nt, 'ShaderNodeSeparateXYZ', [dire])
z = mate(nt, 'ABSOLUTE', sep.outputs['Z']); rampa = nodo(nt, 'ShaderNodeValToRGB', [z]); cr = rampa.color_ramp; cr.interpolation = 'B_SPLINE'
for i, (p, c) in enumerate(((0.0, (.0330, .0300, .0400)), (.055, (.0190, .0265, .0520)), (.16, (.0078, .0160, .0400)), (.36, (.0034, .0078, .0235)), (.70, (.0014, .0034, .0125)))): el = cr.elements[i] if i < 2 else cr.elements.new(p); el.position = p; el.color = c+(1,)
nub = nodo(nt, 'ShaderNodeTexNoise', {'Vector': nodo(nt, 'ShaderNodeMapping', {'Vector': dire, 'Scale': (2.2, 2.2, 7.5)}).outputs[0], 'Scale': 1.35, 'Detail': 6.0, 'Roughness': .56, 'Distortion': .5}, noise_dimensions='4D'); NUBES = nub
v = mate(nt, 'POWER', nodo(nt, 'ShaderNodeMapRange', {'Value': nub.outputs[0], 'From Min': .44, 'From Max': .78}).outputs[0], 1.4); nubes = nodo(nt, 'ShaderNodeMix', {0: mate(nt, 'MULTIPLY', v, .62)}, data_type='RGBA'); nt.links.new(rampa.outputs[0], nubes.inputs[6]); nubes.inputs[7].default_value = (.0205, .0300, .0600, 1); nt.links.new(nubes.outputs[2], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 1.0
for i, c in enumerate(G.CERROS):
    th = np.linspace(-.62, .62, 520); hh = G.cresta(i, th); D = c['d']; vs = np.concatenate([np.stack([D*np.sin(th), D*np.cos(th), 0*th-2], 1), np.stack([D*np.sin(th), D*np.cos(th), hh], 1)]); n = len(th); m = luz_mat(f'cerro{i}', c['base'], 1.0); nt = m.node_tree; g = nodo(nt, 'ShaderNodeNewGeometry'); zz = nodo(nt, 'ShaderNodeSeparateXYZ', [g.outputs['Position']]).outputs['Z']
    em = [x for x in nt.nodes if x.type == 'EMISSION'][0]; f = mate(nt, 'EXPONENT', mate(nt, 'DIVIDE', zz, -16.0-10*i)); mx = nodo(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(f, mx.inputs[0]); mx.inputs[6].default_value = rgba(color(c['base'])*.75); mx.inputs[7].default_value = (.060, .044, .036, 1); nt.links.new(mx.outputs[2], em.inputs[0]); objeto(f'cerro{i}', vs, [(a, a+1, n+a+1, n+a) for a in range(n-1)], m)   # abajo, el resplandor cálido de la ciudad
def cortina():
    """La ciudad difuminada: solo la ven el agua y el cristal, así los reflejos salen limpios."""
    P, I, C, _ = G.ciudad(); aw, ah = 1024, 128; th = np.arctan2(P[:, 0], P[:, 1]); el = P[:, 2]/np.hypot(P[:, 0], P[:, 1]); X = (th+.62)/1.24*aw; Y = el/.17*ah; im = np.zeros((ah, aw, 3), np.float64); ok = (Y >= 0) & (Y < ah-1)
    np.add.at(im, (Y[ok].astype(int), X[ok].astype(int)), (C*I[:, None])[ok]*.42); from scipy.ndimage import gaussian_filter; im = sum(a*np.stack([gaussian_filter(im[..., c], (sy, sx)) for c in range(3)], -1) for a, sy, sx in ((.62, 1.6, 1.5), (.38, 4.5, 6)))
    b = bpy.data.images.new('ciudad', aw, ah, float_buffer=True, alpha=False); b.colorspace_settings.name = 'Non-Color'; b.pixels.foreach_set(np.dstack([im, np.ones((ah, aw))]).astype(np.float32).ravel()); b.update()
    t = np.linspace(-.62, .62, 160); D = 448; vs = np.concatenate([np.stack([D*np.sin(t), D*np.cos(t), 0*t], 1), np.stack([D*np.sin(t), D*np.cos(t), 0*t+D*.17], 1)]); u = [((x+.62)/1.24, 0) for x in t]+[((x+.62)/1.24, 1) for x in t]; m = luz_mat('ciudad', (1, 1, 1, 1), 1.0); nt = m.node_tree; e = [x for x in nt.nodes if x.type == 'EMISSION'][0]
    tx = nodo(nt, 'ShaderNodeTexImage', extension='CLIP'); tx.image = b; tr = nodo(nt, 'ShaderNodeBsdfTransparent'); nt.links.new(tx.outputs[0], e.inputs[0]); s = nodo(nt, 'ShaderNodeAddShader', [e.outputs[0], tr.outputs[0]]); nt.links.new(s.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    o = objeto('ciudad', vs, [(a, a+1, 160+a+1, 160+a) for a in range(159)], m, uv=u); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; return o
cortina()
def mar():
    """Mar tranquilo: olas largas y rizo fino; de lejos el rizo se vuelve brillo suave."""
    m = mat('mar', (.0012, .0034, .0090, 1), .03, ior=1.333, spec=.5); nt = m.node_tree; p = nt.nodes['Principled BSDF']; g = nodo(nt, 'ShaderNodeNewGeometry'); cam = nodo(nt, 'ShaderNodeCameraData'); lejos = nodo(nt, 'ShaderNodeMapRange', {'Value': cam.outputs['View Distance'], 'From Min': 6.0, 'From Max': 90.0}, interpolation_type='SMOOTHSTEP').outputs[0]; W_ = []
    def capa(esc, estira, det, giro):
        mp = nodo(nt, 'ShaderNodeMapping', {'Vector': g.outputs['Position'], 'Rotation': (0, 0, giro), 'Scale': (1/estira, 1, 1)}); n = nodo(nt, 'ShaderNodeTexNoise', {'Vector': mp.outputs[0], 'Scale': esc, 'Detail': det, 'Roughness': .5}, noise_dimensions='4D'); W_.append((n, mp)); return n.outputs[0]
    b1 = nodo(nt, 'ShaderNodeBump', {'Strength': 1.0, 'Distance': .20, 'Height': capa(.42, 2.2, 1.0, .10)}); b2 = nodo(nt, 'ShaderNodeBump', {'Strength': 1.0, 'Distance': .050, 'Height': capa(1.7, 1.8, 2.0, -.25), 'Normal': b1.outputs[0]})
    b3 = nodo(nt, 'ShaderNodeBump', {'Distance': .0085, 'Height': capa(8.5, 1.5, 2.0, .35), 'Normal': b2.outputs[0]}); nt.links.new(mate(nt, 'SUBTRACT', 1.0, lejos), b3.inputs['Strength']); nt.links.new(b3.outputs[0], p.inputs['Normal']); nt.links.new(mate(nt, 'ADD', .025, mate(nt, 'MULTIPLY', lejos, .14)), p.inputs['Roughness'])
    objeto('mar', [(-900, -30, 0), (900, -30, 0), (900, 1200, 0), (-900, 1200, 0)], [(0, 1, 2, 3)], m); return W_
OLAS = mar()

# ---------- lo que el agua y el cristal ven de la estrella y de los fuegos artificiales ----------
NC = 7000
def chispero():
    me = bpy.data.meshes.new('chispero'); v = np.zeros((NC*4, 3), np.float32); v[:, 2] = -900; me.from_pydata(v.tolist(), [], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(NC)]); me.color_attributes.new('luz', 'FLOAT_COLOR', 'POINT'); m = bpy.data.materials.new('chispero'); m.use_nodes = True; nt = m.node_tree; a = nodo(nt, 'ShaderNodeAttribute', attribute_name='luz')
    e = nodo(nt, 'ShaderNodeEmission', {0: a.outputs['Color'], 1: 1.0}); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; o = pone(me, m); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False; return o
CHISPAS = chispero()
def pinta_chispas(k):
    c, r, u, f, _ = G.camara(k); P, C, S = [], [], []
    for Q, col in G.fuego(k, 4, .16): P.append(Q.reshape(-1, 3)); C.append(col.reshape(-1, 3)*1.1); S.append(np.full(Q.shape[0]*Q.shape[1], 1.25))
    for Q, q in G.cohete(k): P.append(Q[-6:]); C.append(q[-6:, None]*color('#ffd38a')*1.6); S.append(np.full(6, 1.2))
    b = G.B(k)
    if b < 6: P.append(G.estrella(b)[None]); d = max(1.0, (P[-1][0]-c)@f); C.append(color('#ffdfa6')[None]*6); S.append(np.array([.0105*d]))
    if P: P, C, S = np.concatenate(P)[:NC], np.concatenate(C)[:NC], np.concatenate(S)[:NC]
    n = len(P); V = np.zeros((NC, 4, 3), np.float32); V[..., 2] = -900; L = np.zeros((NC, 4, 4), np.float32)
    if n: V[:n] = P[:, None]+S[:, None, None]*np.stack([-r, -u, r, u])[None]*1.25; L[:n, :, :3] = C[:, None]; L[:n, :, 3] = 1
    me = CHISPAS.data; me.vertices.foreach_set('co', V.ravel()); me.color_attributes['luz'].data.foreach_set('color', L.ravel()); me.update()

# ---------- luz de luna, cámara y cuadros ----------
area((-7, 9, 9), (0, 5.5, .8), 7, 3.2, 300, (.62, .76, 1.0)); area((8, 13, 6), (0, 6, .8), 3, 5, 150, (.60, .74, 1.0)); area((-2, -9, 5), (0, 6, .8), 9, 5, 150, (.86, .90, 1.0))
area((0, -9, 8), (0, 6, .4), 13, 7, 150, (1.0, .90, .74)); area((-11, 2, 4), (0, 6, .8), 3, 7, 60, (1.0, .84, .62))
CAM = Camara(G.LENTE, G.FSTOP); CAM.o.rotation_mode = 'QUATERNION'; CAM.c.clip_end = 6000; CAM.c.clip_start = .05
def antes(k):
    c, r, u, f, s = G.camara(k); t = k/G.FPS; CAM.o.matrix_world = Matrix(np.vstack([np.column_stack([r, u, -f, c]), [0, 0, 0, 1]]).tolist()); CAM.c.dof.focus_distance = s
    for j, (o, H_) in enumerate(FR):
        p, rot, l = G.frasco(j, k); o.location = p; o.rotation_euler = rot
        for h in H_: h.color = (l, 0, 0, 1)
    for (n, mp), v, (vx, vy) in zip(OLAS, (.20, .42, .95), ((.05, -.16), (-.10, -.20), (.12, -.22))): n.inputs['W'].default_value = t*v; mp.inputs['Location'].default_value = (vx*t, vy*t, 0)
    NUBES.inputs['W'].default_value = t*.012
    for m in bpy.data.materials:
        if m.name.startswith('licor'): m.node_tree.nodes['onda'].inputs['W'].default_value = t*.55
    pinta_chispas(k)
if __name__ == '__main__':
    if sys.platform == 'win32': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # mientras calcula, le pide a Windows que no se duerma
    A = argumentos(); vl = scn.view_layers[0]; a = vl.aovs.add(); a.name = MASCARA; a.type = 'VALUE'; ks = []
    for t in A.k.split(','):
        if '-' in t: x, y = t.split('-'); y, p = y.split(':') if ':' in y else (y, 1); ks += list(range(int(x), int(y)+1, int(p)))
        else: ks.append(int(t))
    r = scn.render; r.engine = 'CYCLES'; r.resolution_x = round(1080*A.esc/2)*2; r.resolution_y = round(1920*A.esc/2)*2; r.use_persistent_data = True; r.filter_size = 1.35; r.fps = G.FPS; c = scn.cycles; c.device = tarjeta(); c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = max(4, A.spp//3)
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_quality = os.environ.get('CALIDAD', 'HIGH'); c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = os.environ.get('PREFILTRO', 'ACCURATE'); c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 12, 1, 4, 10; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.blur_glossy = .3; c.seed = 7; scn.view_settings.view_transform = 'Standard'
    if c.device == 'GPU':
        try: c.denoising_use_gpu = True
        except Exception: pass
    f = r.image_settings
    try: f.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '16'; f.exr_codec = 'DWAA'; vl.use_pass_combined = True; ruta = lambda k: (A.salida % k if '%' in A.salida else A.salida)+'.exr'
    if A.faltantes: ks = [k for k in ks if not os.path.exists(ruta(k))]
    for k in ks: t = time.time(); antes(k); r.filepath = ruta(k)[:-4]+'.tmp.exr'; r.use_file_extension = False; bpy.ops.render.render(write_still=True); os.replace(r.filepath, ruta(k)); print('CUADRO', k, round(time.time()-t, 1), 's', flush=True)
