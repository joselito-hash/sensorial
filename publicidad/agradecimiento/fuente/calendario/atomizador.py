# Atomizador de perfume propio de Sensorial, modelado y renderizado con Blender (Cycles).
# uso: python atomizador.py /ruta/completa/salida.png [--px 1200] [--spp 96] [--apretar 0..1] [--borla grados] [--region x0 y0 x1 y1]
# requiere: pip install bpy==5.2.6 numpy  (los cuadros de la perilla se hacen con perilla.sh)
import bpy, bmesh, math, sys, os, argparse, random
from mathutils import Vector, Matrix
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('salida')
ap.add_argument('--px', type=int, default=1200)
ap.add_argument('--spp', type=int, default=96)
ap.add_argument('--apretar', type=float, default=0.0)
ap.add_argument('--borla', type=float, default=0.0)   # balanceo de la borla, en grados
ap.add_argument('--region', type=float, nargs=4)       # 0..1, origen abajo a la izquierda
ap.add_argument('--inclinar', type=float, default=22)
ap.add_argument('--oleaje', default='')               # cuadros del oleaje (25 por segundo), p. ej. 1-60 o 5,20; la salida lleva %03d
A = ap.parse_args(sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection
TILT = math.radians(A.inclinar)
ROT = Matrix.Rotation(TILT, 4, 'Y')          # la parte de arriba se va a la derecha

def srgb(h):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple((c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in v)
ROJO = srgb('#d7141f')

# ---------- utilidades de geometría ----------
def spline(pts, n):
    """Catmull-Rom centrípeta por puntos (r, z)."""
    P = np.array(pts, float); P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    out = []
    for k in range(1, len(P)-2):
        p0, p1, p2, p3 = P[k-1:k+3]
        m = max(2, int(n/(len(P)-3)))
        for t in np.linspace(0, 1, m, endpoint=False):
            t2, t3 = t*t, t*t*t
            out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2]); return np.array(out)

def objeto(name, verts, faces, mat, smooth=True, mw=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    if mat: me.materials.append(mat)
    if mw is not None: ob.matrix_world = mw
    return ob

def torno(name, perfil, seg, mat, mod=None, flip=False, mw=None):
    """Sólido de revolución alrededor de Z. mod(theta, z, r) modula el radio."""
    verts, faces = [], []
    th = np.linspace(0, 2*math.pi, seg, endpoint=False)
    rows = []
    for r, z in perfil:
        if r < 1e-5:
            rows.append([len(verts)]*seg); verts.append((0, 0, z))
        else:
            base = len(verts)
            for t in th:
                rr = r if mod is None else r*mod(t, z)
                verts.append((rr*math.cos(t), rr*math.sin(t), z))
            rows.append(list(range(base, base+seg)))
    for a, b in zip(rows[:-1], rows[1:]):
        for j in range(seg):
            k = (j+1) % seg
            q = [a[j], a[k], b[k], b[j]]
            f = []
            for v in q:
                if v not in f: f.append(v)
            if len(f) >= 3: faces.append(tuple(reversed(f)) if flip else tuple(f))
    return objeto(name, verts, faces, mat, mw=mw)

def entre(a, b, r0, r1, seg, mat, name='cil', biselado=.18):
    """Cilindro/cono con cantos suaves entre dos puntos."""
    a, b = Vector(a), Vector(b); L = (b-a).length; e = min(r0, r1)*biselado
    per = [(0, 0), (r0-e, 0), (r0-e*.3, e*.3), (r0, e), (r1, L-e), (r1-e*.3, L-e*.3), (r1-e, L), (0, L)]
    q = (b-a).to_track_quat('Z', 'Y')
    return torno(name, per, seg, mat, mw=Matrix.Translation(a) @ q.to_matrix().to_4x4())

# ---------- materiales ----------
def principled(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m, b
VIDRIO, _ = principled('vidrio', **{'Base Color': (1, 1, 1, 1), 'Transmission Weight': 1.0, 'Roughness': 0.0, 'IOR': 1.5, 'Specular IOR Level': .25})
LIQUIDO, _ = principled('liquido', **{'Base Color': (.45, .018, .032, 1), 'Transmission Weight': 1.0, 'Roughness': 0.0, 'IOR': 1.34, 'Specular IOR Level': .25})
CROMO, _ = principled('cromo', **{'Base Color': (.93, .93, .95, 1), 'Metallic': 1.0, 'Roughness': .09})
# cantos oscuros en el metal: sin esto el borde refleja el rojo del fondo y la silueta se pierde
def cantos(mat, bsdf):
    N = mat.node_tree.nodes; K = mat.node_tree.links
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
    e[0].position = .50; e[0].color = (.95, .95, .97, 1); e[1].position = .97; e[1].color = (.10, .05, .06, 1)
    m_ = e.new(.78); m_.color = (.50, .42, .44, 1)
    K.new(lw.outputs['Facing'], rp.inputs[0]); K.new(rp.outputs[0], bsdf.inputs['Base Color'])
cantos(CROMO, CROMO.node_tree.nodes['Principled BSDF'])
OSCURO, _ = principled('orificio', **{'Base Color': (.02, .003, .004, 1), 'Roughness': .6})
CANULA, _ = principled('canula', **{'Base Color': (.95, .93, .92, 1), 'Roughness': .35})
SEDA, sb = principled('seda', **{'Base Color': (*srgb('#fbf6f2'), 1), 'Roughness': .62, 'Sheen Weight': .35, 'Sheen Roughness': .4})

def trenzado(mat, bsdf, u, v, fuerza, dist):
    """Relieve de cordón tejido: rombos por arriba y por abajo."""
    nt = mat.node_tree; N = nt.nodes; K = nt.links
    uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); K.new(uv.outputs[0], sep.inputs[0])
    def math_(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: K.new(x, n.inputs[k])
        return n.outputs[0]
    U = math_('MULTIPLY', sep.outputs[0], u*math.pi); V = math_('MULTIPLY', sep.outputs[1], v*math.pi)
    a = math_('ABSOLUTE', math_('SINE', math_('ADD', U, V))); b = math_('ABSOLUTE', math_('SINE', math_('SUBTRACT', U, V)))
    h = math_('MAXIMUM', math_('POWER', a, 1.6), math_('POWER', b, 1.6))
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = fuerza; bump.inputs['Distance'].default_value = dist
    K.new(h, bump.inputs['Height']); K.new(bump.outputs[0], bsdf.inputs['Normal'])
    # los huecos del tejido quedan un poco más oscuros
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (*srgb('#d9b9b4'), 1); mix.inputs[7].default_value = (*srgb('#fbf6f2'), 1)
    K.new(h, mix.inputs[0]); K.new(mix.outputs[2], bsdf.inputs['Base Color'])
trenzado(SEDA, sb, 40, 17, .9, .02)
HILO, _ = principled('hilo', **{'Base Color': (*srgb('#fbf3ee'), 1), 'Roughness': .5, 'Sheen Weight': .3})
CORDON, cb = principled('cordon', **{'Base Color': (*srgb('#fbf6f2'), 1), 'Roughness': .6, 'Sheen Weight': .3})
trenzado(CORDON, cb, 6, 46, .9, .012)

# ---------- frasco: esfera gajeada de vidrio grueso ----------
ext = spline([(0, -.80), (.22, -.80), (.44, -.80), (.60, -.745), (.80, -.555), (.952, -.28), (1.0, 0), (.955, .28),
              (.81, .535), (.585, .735), (.395, .845), (.315, .93), (.30, 1.06)], 150)
ext[0, 0] = 0
N_GAJOS = 28
def gajos(t, z):
    u = ((t*N_GAJOS/(2*math.pi)) % 1)*2-1
    h = (math.sqrt(1-.86*u*u)-math.sqrt(.14))/(1-math.sqrt(.14))
    w = min(1, max(0, (z+.79)/.16))*min(1, max(0, (.87-z)/.20)); w = w*w*(3-2*w)
    return 1-.060*w*(1-h)
torno('frasco', ext, N_GAJOS*26, VIDRIO, mod=gajos, mw=ROT)
cav = spline([(0, -.60), (.20, -.60), (.42, -.575), (.62, -.45), (.78, -.22), (.835, .02), (.79, .27), (.66, .48),
              (.46, .655), (.28, .765), (.20, .86), (.20, 1.05)], 110); cav[0, 0] = 0
torno('cavidad', cav, 160, VIDRIO, flip=True, mw=ROT)
# cierra el vidrio arriba (anillo del cuello)
objeto('labio', [(r*math.cos(t), r*math.sin(t), z) for r, z in ((.30, 1.06), (.20, 1.05)) for t in np.linspace(0, 2*math.pi, 64, endpoint=False)],
       [(j, (j+1) % 64, 64+(j+1) % 64, 64+j) for j in range(64)], VIDRIO, mw=ROT)

# líquido: misma cavidad, cortada por la superficie del perfume (el frasco está inclinado, el perfume no)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oleaje
NIVEL = .20
def llena(t=None):
    """Malla del perfume en el instante t (None = quieto). Se endereza la ola, se corta plano y se vuelve a ondular."""
    h = (lambda x, y: 0.0) if t is None else (lambda x, y: float(oleaje.altura(np.array(x), np.array(y), t)))
    tmp = torno('tmp', cav*np.array([1.004, 1.0])+np.array([0, -.002]), 200, LIQUIDO); tmp.data.transform(ROT)
    bm = bmesh.new(); bm.from_mesh(tmp.data); me0 = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me0)
    for v in bm.verts: v.co.z -= h(v.co.x, v.co.y)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, NIVEL), plane_no=(0, 0, 1), clear_outer=True)
    bor = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    # orilla ordenada
    vec = {}
    for e in bor:
        for a, b in (e.verts, reversed(e.verts)): vec.setdefault(a, []).append(b)
    ini_ = bor[0].verts[0]; lazo = [ini_]; ant, act = None, ini_
    while True:
        sig = [v for v in vec[act] if v is not ant][0]
        if sig is ini_: break
        lazo.append(sig); ant, act = act, sig
    c = sum((v.co for v in lazo), Vector())/len(lazo); aros = [lazo]
    for f in (.97, .92, .85, .76, .66, .55, .44, .33, .22, .11): aros.append([bm.verts.new(c+(v.co-c)*f) for v in lazo])
    cen = bm.verts.new(c); n = len(lazo); tapa = []
    for a, b in zip(aros[:-1], aros[1:]):
        for i in range(n): tapa.append(bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i])))
    for i in range(n): tapa.append(bm.faces.new((aros[-1][i], aros[-1][(i+1) % n], cen)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    for i in range(n):
        for e in lazo[i].link_edges:
            if e.other_vert(lazo[i]) is lazo[(i+1) % n]: e.smooth = False                       # canto vivo donde el perfume toca el vidrio
    for v in bm.verts: v.co.z += h(v.co.x, v.co.y)
    me = bpy.data.meshes.new('liquido'); bm.to_mesh(me); orilla = [v.co.copy() for v in lazo]; bm.free(); me.materials.append(LIQUIDO); return me, orilla
def filo(orilla, rad=.0075):
    """Línea de luz donde el perfume se pega al vidrio: un hilo cerrado que sigue la orilla."""
    n = len(orilla); c = sum(orilla, Vector())/n; vs, fs = [], []; m = 8
    for i, p in enumerate(orilla):
        tg = (orilla[(i+1) % n]-orilla[i-1]).normalized(); a = (c-p); a = (a-tg*a.dot(tg)).normalized(); b = tg.cross(a)
        for j in range(m): w = 2*math.pi*j/m; vs.append(p+a*(.012+rad*math.cos(w))+b*rad*math.sin(w))
    for i in range(n):
        for j in range(m): q, q2 = i*m, ((i+1) % n)*m; fs.append((q+j, q+(j+1) % m, q2+(j+1) % m, q2+j))
    me = bpy.data.meshes.new('filo'); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); me.materials.append(FILO)
    for p in me.polygons: p.use_smooth = True
    return me
FILO, b_ = principled('filo', **{'Base Color': (.95, .50, .50, 1), 'Roughness': .25}); b_.inputs['Emission Color'].default_value = (1, .42, .42, 1); b_.inputs['Emission Strength'].default_value = .55
m_, o_ = llena(); LIQ = bpy.data.objects.new('liquido', m_); col.objects.link(LIQ); MEN = bpy.data.objects.new('filo', filo(o_)); col.objects.link(MEN)
torno('canula', [(0, -.52), (.035, -.52), (.035, 1.0), (0, 1.0)], 24, CANULA, mw=ROT)

# ---------- cabezal cromado ----------
def M(ob): ob.matrix_world = ROT @ ob.matrix_world; return ob
collar = spline([(.33, .875), (.385, .885), (.40, .92), (.40, .99), (.392, 1.02), (.36, 1.035)], 40)
torno('collar', np.vstack([[(0, .875)], collar, [(.35, 1.037)], spline([(.35, 1.037), (.325, 1.075), (.25, 1.115), (.165, 1.14), (.115, 1.17), (.10, 1.21), (.10, 1.28)], 60), [(0, 1.28)]]), 128, CROMO, mw=ROT)
for k in range(44):                                             # perlitas del collar
    t = 2*math.pi*k/44
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.0275, location=(.405*math.cos(t), .405*math.sin(t), .96))
    o = bpy.context.object; o.data.materials.append(CROMO)
    for p in o.data.polygons: p.use_smooth = True
    M(o)
BOLA = Vector((0, 0, 1.30))
torno('bola', [(.150*math.sin(a), 1.30-.150*math.cos(a)) for a in np.linspace(0, math.pi, 40)], 64, CROMO, mw=ROT)
ang = math.radians(180-33); d = Vector((math.cos(ang), 0, math.sin(ang)))   # eje del cañón
def canon(per): # perfil (distancia sobre el eje, radio)
    q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return torno('canon', [(r, z) for z, r in per], 64, CROMO, mw=ROT @ Matrix.Translation(BOLA) @ q)
canon([(.05, 0), (.05, .086), (.29, .074), (.295, .096), (.305, .103), (.335, .103), (.345, .096), (.35, .064), (.45, .052), (.60, .045), (.625, .050), (.65, .068), (.672, .080), (.695, .080), (.705, .072), (.705, .028), (.69, .026), (.69, 0)])
M(entre(BOLA+d*.689, BOLA+d*.691, .026, .026, 24, OSCURO, 'orificio'))
canon([(-.05, 0), (-.05, .084), (-.27, .084), (-.275, .104), (-.285, .110), (-.335, .110), (-.345, .104), (-.348, 0)])
torno('poste', np.vstack([[(.080, 1.42)], spline([(.080, 1.42), (.050, 1.438), (.034, 1.458), (.036, 1.478), (.062, 1.500), (.082, 1.540), (.080, 1.585), (.052, 1.632), (.022, 1.672), (.006, 1.700)], 70), [(0, 1.702)]]), 48, CROMO, mw=ROT)
# ---------- manguera, perilla y borla (cuelgan con la gravedad, no con la inclinación) ----------
ini = (ROT @ Matrix.Translation(BOLA-d*.33)).translation; dirw = (ROT.to_3x3() @ (-d)).normalized()
s = A.apretar
top = Vector((1.235, -.12, .70)); eje = Vector((.13, -.02, -1)).normalized()      # dónde y hacia dónde cuelga la perilla
B = [((1-t)**3)*ini+3*(1-t)**2*t*(ini+dirw*.34)+3*(1-t)*t*t*(top-eje*.52)+t**3*(top-eje*.05) for t in [i/119 for i in range(120)]]
def tubo(name, pts, rad, seg, mat):
    vs, fs, uvs = [], [], []; n = len(pts); up = Vector((0, 1, 0))
    for i, p in enumerate(pts):
        tg = (pts[min(i+1, n-1)]-pts[max(i-1, 0)]).normalized(); sx = tg.cross(up).normalized(); sy = tg.cross(sx).normalized()
        for j in range(seg+1):
            w = 2*math.pi*j/seg; vs.append(p+(sx*math.cos(w)+sy*math.sin(w))*rad); uvs.append((j/seg, i/(n-1)))
    for i in range(n-1):
        for j in range(seg): fs.append((i*(seg+1)+j, i*(seg+1)+j+1, (i+1)*(seg+1)+j+1, (i+1)*(seg+1)+j))
    ob = objeto(name, vs, fs, mat); ul = ob.data.uv_layers.new(name='UVMap')
    for lp in ob.data.loops: ul.data[lp.index].uv = uvs[lp.vertex_index]
    return ob
tubo('manguera', B, .062, 32, CORDON)

LARGO, RADIO = 1.06, .395
q = (-eje).to_track_quat('Z', 'Y').to_matrix().to_4x4()
ex = Vector((1, 0, 0)); ex = (ex-eje*ex.dot(eje)).normalized(); ey = eje.cross(ex).normalized()
def perilla(ap):
    vs, fs, uvs = [], [], []; NT, NA = 150, 192
    for i in range(NT+1):
        t = i/NT; r0 = RADIO*(math.sin(math.pi*min(1, t**.80))**.62 if 0 < t < 1 else 0)
        r0 = max(r0, .075*(1-t)*(t < .12)+.05*(t > .97))
        z = t*LARGO*(1+.05*ap); pin = math.exp(-((t-.50)/.23)**2)
        for j in range(NA+1):
            w = 2*math.pi*j/NA; c, sn = math.cos(w), math.sin(w)
            rib = 1-.020*(1-abs(math.cos(w*18)))*math.sin(math.pi*t)
            # dedos invisibles: se hunde de los lados y se abomba hacia la cámara
            fx = 1-.50*ap*pin*(abs(c)**.8*.6+.4); fy = 1+.16*ap*pin
            gl = 1+.05*ap*math.exp(-((t-.86)/.12)**2)
            vs.append(top+eje*z+ex*(r0*rib*c*fx*gl)+ey*(r0*rib*sn*fy*gl)); uvs.append((j/NA, t))
    for i in range(NT):
        for j in range(NA): fs.append((i*(NA+1)+j, i*(NA+1)+j+1, (i+1)*(NA+1)+j+1, (i+1)*(NA+1)+j))
    ob = objeto('perilla', vs, fs, SEDA); ul = ob.data.uv_layers.new(name='UVMap')
    for lp in ob.data.loops: ul.data[lp.index].uv = uvs[lp.vertex_index]
    return ob
perilla(s)
entre(top-eje*.07, top+eje*.05, .092, .105, 48, CROMO, 'casquillo')
fin = top+eje*(LARGO*(1+.05*s)-.015)
entre(fin, fin+eje*.075, .085, .070, 48, CROMO, 'casquillo2')
# borla
ab = Matrix.Rotation(math.radians(A.borla), 3, 'Y') @ Vector((.05, 0, -1)); ab.normalize()
nudo = fin+eje*.075+ab*.08
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=nudo); o = bpy.context.object
o.scale = (.082, .082, .095); o.data.materials.append(HILO)
for p in o.data.polygons: p.use_smooth = True
entre(nudo+ab*.075, nudo+ab*.125, .062, .066, 40, CROMO, 'aro3')
rnd = random.Random(7); hc = bpy.data.curves.new('borla', 'CURVE'); hc.dimensions = '3D'; hc.bevel_depth = .0062; hc.bevel_resolution = 1; hc.resolution_u = 8
ax = Vector((1, 0, 0)); ax = (ax-ab*ax.dot(ab)).normalized(); ay = ab.cross(ax).normalized()
for k in range(430):
    w = rnd.random()*2*math.pi; rr = math.sqrt(rnd.random()); L = .50*(1+rnd.uniform(-.045, .045))
    e1 = ax*math.cos(w)+ay*math.sin(w); p0 = nudo+ab*.115+e1*rr*.052; ab2 = (ab+Vector((0, 0, -1))*.0).normalized()
    p3 = nudo+ab*(.115+L)+e1*rr*(.125+rnd.uniform(-.012, .02)); sp = hc.splines.new('BEZIER'); sp.bezier_points.add(1)
    a, b = sp.bezier_points; a.co = p0; a.handle_left = p0-ab*.05; a.handle_right = p0+ab*L*.35+e1*rr*.055
    b.co = p3; b.handle_left = p3-ab*L*.38-e1*rr*.012; b.handle_right = p3+ab*.05
bo = bpy.data.objects.new('borla', hc); col.objects.link(bo); hc.materials.append(HILO)

# ---------- luz de estudio: fondo rojo del cartel, banderas oscuras a los lados y softboxes ----------
w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; K = nt.links
bg = N['Background']; geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); K.new(geo.outputs['Incoming'], sep.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1; mr.inputs['From Max'].default_value = -1; K.new(sep.outputs['Y'], mr.inputs['Value'])
rp = N.new('ShaderNodeValToRGB'); K.new(mr.outputs[0], rp.inputs[0]); K.new(rp.outputs[0], bg.inputs[0])
el = rp.color_ramp.elements; el[0].position = 0; el[0].color = (.60, .52, .51, 1); el[1].position = 1; el[1].color = (*ROJO, 1)
for pos, c in ((.20, (.40, .30, .30, 1)), (.36, (.10, .004, .008, 1)), (.56, (.045, .0, .002, 1)), (.72, (.30, .002, .006, 1)), (.84, (*ROJO, 1))):
    e = el.new(pos); e.color = c
def caja(name, loc, sx, sy, pot, hacia=(0, 0, .3), color=(1, .985, .97)):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = pot; L.color = color
    o = bpy.data.objects.new(name, L); col.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(hacia)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
caja('principal', (-4.2, -5.2, 5.2), 3.2, 3.2, 640)
rell = caja('relleno', (1.5, -9, 2.5), 5, 5, 170); rell.visible_glossy = False; rell.visible_transmission = False
caja('techo', (.4, -1.5, 6.5), 3.5, 2.0, 150)
caja('tira_der', (5.0, -1.6, 1.2), .9, 6.0, 260)
caja('tira_izq', (-4.6, -.4, .6), .7, 6.0, 190)
caja('contra_izq', (-2.7, 3.6, .4), .35, 5.0, 60)
caja('contra_der', (2.9, 3.6, .6), .35, 5.0, 60)

cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); col.objects.link(co); scn.camera = co
centro = Vector((.345, 0, .325)); elev = math.radians(7); dist = 15.0
co.location = centro+Vector((0, -math.cos(elev)*dist, math.sin(elev)*dist)); co.rotation_euler = (centro-co.location).to_track_quat('-Z', 'Y').to_euler()
cam.sensor_fit = 'HORIZONTAL'; ANCHO = 3.3; cam.angle = 2*math.atan(ANCHO/2/dist)

r = scn.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x = r.resolution_y = A.px; r.resolution_percentage = 100
c = scn.cycles; c.device = 'CPU'; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .012
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 24; c.transmission_bounces = 20; c.glossy_bounces = 10; c.transparent_max_bounces = 12
c.caustics_reflective = False; c.caustics_refractive = True; c.blur_glossy = .4; c.sample_clamp_indirect = 6; c.film_transparent_glass = False
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
if A.region:
    r.use_border = True; r.use_crop_to_border = False
    r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = A.region
r.filepath = A.salida
# posición de la boquilla en el cuadro, para que la bruma salga de ahí
from bpy_extras.object_utils import world_to_camera_view as wv
bpy.context.view_layer.update()
for nm, p in (('boquilla', ROT @ (BOLA+d*.71)), ('direccion', ROT @ (BOLA+d*1.71)), ('perilla', top+eje*LARGO*.5), ('frasco', Vector((0, 0, 0)))):
    v = wv(scn, co, p); print('PUNTO', nm, round(v.x, 5), round(1-v.y, 5))
if not A.oleaje: bpy.ops.render.render(write_still=True)
else:
    import time
    KS = [int(x) for x in A.oleaje.split(',')] if '-' not in A.oleaje else list(range(int(A.oleaje.split('-')[0]), int(A.oleaje.split('-')[1])+1))
    KS = [k for k in KS if not os.path.exists(A.salida % k)]                                   # retoma donde se quedó
    r.use_persistent_data = True; r.use_crop_to_border = True
    for k in KS:
        q0 = time.time(); v1, v2 = LIQ.data, MEN.data; m_, o_ = llena(k/25); LIQ.data = m_; MEN.data = filo(o_); bpy.data.meshes.remove(v1); bpy.data.meshes.remove(v2); r.filepath = A.salida % k; bpy.ops.render.render(write_still=True); print('OLA', k, round(time.time()-q0, 1), 's', flush=True)
