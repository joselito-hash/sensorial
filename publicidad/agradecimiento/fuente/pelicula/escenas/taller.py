# Taller: materiales, piezas y utilidades 3D que comparten todas las escenas de la película (Blender / Cycles).
# x a la derecha, y hacia el fondo, z hacia arriba.
import bpy, bmesh, math, random, os, sys, struct, json, time, argparse
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
AQUI = os.path.dirname(os.path.abspath(__file__)); PI = math.pi; TAU = 2*math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; raiz = scn.collection; FPS = 25

# ---------- color y materiales ----------
def srgb(h, f=1.0):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(min(1, f*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)) for c in v)+(1,)
MATS = {}
def mat(name, color, rough=.5, metal=0.0, trans=0.0, ior=1.45, coat=0.0, sheen=0.0, spec=.5, emis=None, fuerza=0.0, sub=0.0, aniso=0.0, grano=None, alfa=1.0):
    """Material principal. grano=(escala, fuerza, distancia) le da textura fina."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    color = srgb(color) if isinstance(color, str) else color
    I['Base Color'].default_value = color; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Transmission Weight'].default_value = trans; I['IOR'].default_value = ior
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08; I['Sheen Weight'].default_value = sheen; I['Specular IOR Level'].default_value = spec; I['Anisotropic'].default_value = aniso; I['Alpha'].default_value = alfa
    if sub: I['Subsurface Weight'].default_value = sub; I['Subsurface Radius'].default_value = (.12, .10, .10)
    if emis: I['Emission Color'].default_value = srgb(emis) if isinstance(emis, str) else emis; I['Emission Strength'].default_value = fuerza
    if grano:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = grano[0]; n.inputs['Detail'].default_value = 3; c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], n.inputs['Vector'])
        bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = grano[1]; bu.inputs['Distance'].default_value = grano[2]; nt.links.new(n.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], I['Normal'])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m; return m
def luz_mat(name, color, fuerza):
    """Material que brilla (focos, ventanas). No ilumina: para eso van luces de verdad."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(color) if isinstance(color, str) else color; e.inputs[1].default_value = fuerza
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); m.cycles.emission_sampling = 'NONE'; MATS[name] = m; return m
ROJO = srgb('#d7141f')
def M(n):
    """Materiales de la casa, creados la primera vez que se usan."""
    if n in MATS: return MATS[n]
    return {
        'verde':   lambda: mat('verde', '#1f5a45', .62, grano=(9, .22, .02)), 'verde2': lambda: mat('verde2', '#2a6b54', .5), 'verde3': lambda: mat('verde3', '#0d3226', .34, coat=.3),
        'rojo':    lambda: mat('rojo', '#c3101b', .42, coat=.15), 'rojo2': lambda: mat('rojo2', '#8e0b16', .3, coat=.4), 'blanco': lambda: mat('blanco', '#f4eeea', .5), 'laca': lambda: mat('laca', '#fbf6f2', .22, coat=.5),
        'lacar':   lambda: mat('lacar', '#b20d18', .2, coat=.6), 'lacav': lambda: mat('lacav', '#1c5a44', .18, coat=.7), 'lacap': lambda: mat('lacap', '#f3b7bd', .2, coat=.6), 'rosa': lambda: mat('rosa', '#e9a5ad', .55),
        'cromo':   lambda: mat('cromo', (.90, .90, .92, 1), .12, metal=1), 'nieve': lambda: mat('nieve', '#fbf8f8', .82, sheen=.25, grano=(16, .20, .012)), 'nievelisa': lambda: mat('nievelisa', '#fbf8f8', .85),
        'pino':    lambda: mat('pino', '#1f4636', .7), 'madera': lambda: mat('madera', '#5b3420', .6, grano=(14, .2, .01)), 'vidrio': lambda: mat('vidrio', (1, 1, 1, 1), 0.0, trans=1.0, ior=1.45), 'rubi': lambda: mat('rubi', (.50, .02, .035, 1), 0.0, trans=1.0, ior=1.34),
        'rosado':  lambda: mat('rosado', (.98, .62, .62, 1), 0.0, trans=1.0, ior=1.34), 'saten': lambda: mat('saten', '#c20c18', .44, sheen=.28, aniso=.55, spec=.55), 'papel': lambda: mat('papel', '#fbf6f0', .8), 'papelr': lambda: mat('papelr', '#c8111c', .72),
        'papelv':  lambda: mat('papelv', '#1f5a45', .75), 'goma': lambda: mat('goma', '#18211e', .6), 'ventana': lambda: luz_mat('ventana', '#ffcf8f', 1.6), 'foco': lambda: luz_mat('foco', '#ffdcae', 5.0)}[n]()

# ---------- piezas ----------
def objeto(name, vs, fs, m, suave=False, padre=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs] if not isinstance(vs, np.ndarray) else vs.tolist(), [], fs); me.update()
    if suave: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if uv is not None: l = me.uv_layers.new(); l.data.foreach_set('uv', np.asarray([uv[i] for p in fs for i in p], np.float32).ravel())
    return pone(me, m, padre)
def pone(me, m=None, padre=None, name=None):
    o = bpy.data.objects.new(name or me.name, me); raiz.objects.link(o)
    if m is not None: me.materials.append(M(m) if isinstance(m, str) else m)
    if padre: o.parent = padre
    return o
def vacio(loc=(0, 0, 0), padre=None, name='eje', rot=None, esc=None):
    e = bpy.data.objects.new(name, None); raiz.objects.link(e); e.location = loc
    if rot: e.rotation_euler = rot
    if esc: e.scale = (esc,)*3 if not isinstance(esc, tuple) else esc
    if padre: e.parent = padre
    return e
def copia(o, loc=(0, 0, 0), rot=(0, 0, 0), esc=1.0, padre=None):
    """Repite un objeto (y lo que cuelga de él) sin duplicar su malla."""
    n = o.copy(); raiz.objects.link(n); n.parent = padre; n.matrix_parent_inverse = Matrix(); n.location = loc; n.rotation_euler = rot; n.scale = (esc,)*3 if not isinstance(esc, tuple) else esc
    for h in [h for h in o.children]:
        k = copia(h, h.location, h.rotation_euler, tuple(h.scale), n); k.matrix_parent_inverse = h.matrix_parent_inverse.copy()
    return n
def esconde(o, si=True):
    o.hide_render = si
    for h in o.children: esconde(h, si)
def caja(x0, x1, y0, y1, z0, z1, m, bis=.015, padre=None, seg=2, name='caja'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector(((x0+x1)/2+v.co.x*(x1-x0), (y0+y1)/2+v.co.y*(y1-y0), (z0+z1)/2+v.co.z*(z1-z0)))
    if bis: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bis, .45*min(x1-x0, y1-y0, z1-z0)), segments=seg, profile=.7, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return pone(me, m, padre)
def torno(perfil, m, loc=(0, 0, 0), seg=48, mod=None, suave=True, padre=None, rot=None, name='torno', arco=TAU):
    vs, fs, filas = [], [], []; cer = abs(arco-TAU) < 1e-6; n = seg if cer else seg+1; th = [arco*j/seg for j in range(n)]
    for r, z in perfil:
        if r < 1e-5: filas.append([len(vs)]*n); vs.append((0, 0, z))
        else:
            b = len(vs); filas.append(list(range(b, b+n)))
            for t in th: q = r*(mod(t, z) if mod else 1); vs.append((q*math.cos(t), q*math.sin(t), z))
    for a, b in zip(filas[:-1], filas[1:]):
        for j in range(seg):
            k = (j+1) % n; f = []
            for v in (a[j], a[k], b[k], b[j]):
                if v not in f: f.append(v)
            if len(f) > 2: fs.append(tuple(f))
    o = objeto(name, vs, fs, m, suave, padre); o.location = loc
    if rot: o.rotation_euler = rot
    return o
def cil(x, y, z, r, h, m, b=.02, seg=48, padre=None): return torno([(0, 0), (r-b, 0), (r, b), (r, h-b), (r-b, h), (0, h)], m, (x, y, z), seg, suave=False, padre=padre)
def esfera(p, r, m, esc=(1, 1, 1), seg=32, padre=None):
    n = max(6, seg//2); return_ = torno([(r*math.sin(PI*i/n), -r*math.cos(PI*i/n)) for i in range(n+1)], m, p, seg, padre=padre, name='esfera'); return_.scale = esc; return return_
def tubo(P, r, m, seg=10, padre=None, cerrado=False, tapa=True, name='tubo'):
    """Tubo que sigue una lista de puntos; r puede ser número o lista."""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0) if not cerrado else np.roll(P, -1, 0)-np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-9; N, B = marcos(P, T); r = np.broadcast_to(np.asarray(r, float), n); a = np.linspace(0, TAU, seg, endpoint=False)
    V = (P[:, None]+r[:, None, None]*(np.cos(a)[None, :, None]*N[:, None]+np.sin(a)[None, :, None]*B[:, None])).reshape(-1, 3); fs = []
    for i in range(n if cerrado else n-1):
        k = (i+1) % n
        for j in range(seg): fs.append((i*seg+j, i*seg+(j+1) % seg, k*seg+(j+1) % seg, k*seg+j))
    if tapa and not cerrado: fs += [tuple(range(seg))[::-1], tuple(range((n-1)*seg, n*seg))]
    return objeto(name, V, fs, m, True, padre)
def marcos(P, T, n0=None):
    """Marco sin torsión a lo largo de una curva."""
    n0 = np.array([0, 0, 1.0]) if n0 is None else np.asarray(n0, float)
    if abs(n0@T[0]) > .95: n0 = np.array([1.0, 0, 0])
    n = n0-T[0]*(n0@T[0]); n /= np.linalg.norm(n); N = [n]
    for i in range(1, len(P)):
        n = N[-1]-T[i]*(N[-1]@T[i]); N.append(n/(np.linalg.norm(n)+1e-9))
    N = np.array(N); return N, np.cross(T, N)
def placa(pts, esp, m, bis=.03, padre=None, loc=(0, 0, 0)):
    """Silueta plana (x, z) con grosor en y y orillas suaves."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, -esp/2, b)) for a, b in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, esp, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bis: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6 or len(pts) < 12], offset=bis, segments=2, profile=.7, affect='EDGES')
    me = bpy.data.meshes.new('placa'); bm.to_mesh(me); bm.free(); o = pone(me, m, padre); o.location = loc; return o
FUENTES = {}
def letra(txt, tam, m, loc=(0, 0, 0), rot=(PI/2, 0, 0), grosor=.02, bisel=.004, padre=None, fuente='letra.ttf', alinea='CENTER', interlinea=.95):
    if fuente not in FUENTES: FUENTES[fuente] = bpy.data.fonts.load(f'{AQUI}/{fuente}')
    c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.font = FUENTES[fuente]; c.align_x = alinea; c.align_y = 'CENTER'; c.size = tam; c.extrude = grosor; c.bevel_depth = bisel; c.offset = -.85*bisel; c.bevel_resolution = 2; c.resolution_u = 8; c.space_line = interlinea
    o = bpy.data.objects.new('t', c); raiz.objects.link(o); c.materials.append(M(m) if isinstance(m, str) else m); o.location = loc; o.rotation_euler = rot; o.parent = padre; return o
def talla(textos, cabe, tope=9e9, fuente='letra.ttf'):
    """Tamaño de letra para que el renglón más largo mida `cabe`."""
    w = 0
    for s in textos: o = letra(s, 1.0, 'blanco', grosor=0, bisel=0, fuente=fuente); bpy.context.view_layer.update(); w = max(w, o.dimensions.x); bpy.data.objects.remove(o)
    return min(tope, cabe/w)
def ondas(n, lam, seed):
    r = random.Random(seed); w = [(TAU/(lam*r.uniform(.6, 1.7)), r.uniform(0, 6.28), r.uniform(.5, 1)) for _ in range(n)]
    s = math.sqrt(sum(a*a for *_, a in w)/2); return lambda x: sum(a*np.sin(k*x+p) for k, p, a in w)/s
def rejilla(X, Y, Z, m, suave=True, padre=None, cerrada=False, name='rejilla'):
    n, k = X.shape; V = np.stack([X, Y, Z], -1).reshape(-1, 3); fs = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(k-1)]; return objeto(name, V, fs, m, suave, padre)
def nieve(x0, x1, y0, y1, z, alto, seed, vuelo=.05, m='nieve', padre=None, paso=.05):
    """Montoncito de nieve sobre una repisa (y0 es la orilla de enfrente)."""
    n = max(14, int((x1-x0)/paso)); q = 13; f1, f2 = ondas(5, .9*paso/.05, seed), ondas(5, .55*paso/.05, seed+9); vs, fs = [], []
    for i in range(n+1):
        u = i/n; x = x0+(x1-x0)*u; pun = max(0, 1-abs(2*u-1)**9)**.5; h = alto*pun*(1+.26*f1(x)); fr = y0-.012-vuelo*(1+.6*math.tanh(f2(x)))*(.35+.65*pun)
        for j in range(q+1):
            v = PI*j/q; y = (fr+y1)/2-(y1-fr)/2*math.copysign(abs(math.cos(v))**.55, math.cos(v)); zz = z+h*max(0, math.sin(v))**.62-(alto*.5*(1+.75*math.tanh(f2(x+3)))*pun if j == 0 else 0); vs.append((x, y, zz))
    for i in range(n):
        for j in range(q): a = i*(q+1)+j; fs.append((a, a+1, a+q+2, a+q+1))
    return objeto('nieve', vs, fs, m, True, padre)
def gorro(x0, x1, y0, y1, z, alto, seed=1, vuelo=.04, padre=None, n=22):
    """Nieve acolchada sobre una tapa rectangular, con la orilla un poco colgada."""
    u = np.linspace(-1, 1, n); U, V = np.meshgrid(u, u, indexing='ij'); f = ondas(5, 1.1, seed); g = ondas(5, .7, seed+5); e = 1-np.maximum(np.abs(U), np.abs(V)); d = np.clip(e/.34, 0, 1); h = np.sqrt(np.clip(1-(1-d)**2, 0, 1))
    sx, sy = np.sign(U)*np.abs(U)**.9, np.sign(V)*np.abs(V)**.9; X = (x0+x1)/2+sx*((x1-x0)/2+vuelo*(1+.35*g(V*3+U))); Y = (y0+y1)/2+sy*((y1-y0)/2+vuelo*(1+.35*g(U*3-V+7))); Z = z+alto*h*(1+.14*f(U*2.1+V*1.3))-(d < .02)*alto*(.35+.25*np.tanh(g(U*4+V*5)))
    return rejilla(X, Y, Z, 'nieve', padre=padre, name='gorro')
def pino_malla(alto, rad, seed, niveles=17, fina=1.0, nieve_=.8, atras=True):
    """Pino con agujas y copos de nieve, como los de la entrada. Devuelve un eje con todo colgado."""
    r = random.Random(seed); vs, fs, ns, nf = [], [], [], []; Z = Vector((0, 0, 1)); e0 = vacio(name='pino')
    def agujas(p, d, L, paso, na):
        lado = d.cross(Z).normalized(); arr = lado.cross(d).normalized(); n = max(2, int(L/paso))
        for i in range(n):
            s = (i+.5)/n; q = p+d*L*s
            for a in (0, 1, 2, 3):
                w = [-.25, .55, PI-.55, PI+.25][a]+r.uniform(-.35, .35); e = (lado*math.cos(w)+arr*math.sin(w)); u = (d*r.uniform(.55, .95)+e).normalized(); l = na*(1-.45*s)*r.uniform(.8, 1.15); k = u.cross(d).normalized()*.0075*fina; b = len(vs)
                vs.extend([q-k, q+k, q+u*l+k*.25, q+u*l-k*.25]); fs.append((b, b+1, b+2, b+3))
    def copo(p, d, L, an, al):
        lado = d.cross(Z).normalized(); arr = lado.cross(d).normalized(); n, m = 6, 6; b = len(ns); f = r.uniform(0, 6)
        for i in range(n+1):
            t = i/n; e = max(.02, math.sin(PI*min(1, max(0, .04+.92*t))))**.55*(1+.20*math.sin(5*t+f))
            for j in range(m+1): w = PI*j/m; ns.append(p+d*L*t+lado*math.cos(w)*an*e+arr*(math.sin(w)*al*e+.018-.02*abs(math.cos(w))))
        for i in range(n):
            for j in range(m): a = b+i*(m+1)+j; nf.append((a, a+1, a+m+2, a+m+1))
    for i in range(niveles):
        u = (i+.25)/niveles; h = alto*u; R = rad*(1-u)**.86*(1+.05*math.sin(i*2.3)); nb = int(7+11*(1-u)); el = math.radians(-20+60*u**1.6)
        for k in range(nb):
            t = TAU*(k+.5*(i % 2)+r.uniform(-.22, .22))/nb; L = R*r.uniform(.86, 1.12); o = Vector((math.cos(t), math.sin(t), 0)); d = (o*math.cos(el)+Z*math.sin(el+r.uniform(-.08, .08))).normalized(); p = Vector((0, 0, h+.10*alto/3.3))
            if not atras and o.y > .55: continue
            agujas(p+d*L*.30, d, L*.70, .034*fina, .115*rad/.86)
            for s_ in (.45, .72):
                for sg in (-1, 1): dd = (d+d.cross(Z).normalized()*sg*.85).normalized(); agujas(p+d*L*s_, dd, L*(1-s_)*.85+.05*rad/.86, .042*fina, .085*rad/.86)
            if r.random() < nieve_: copo(p+d*L*r.uniform(.38, .5), d, L*r.uniform(.42, .60), (.052+.050*(1-u)*r.uniform(.7, 1.3))*rad/.86, (.040+.022*r.random())*rad/.86)
    objeto('agujas', vs, fs, 'pino', padre=e0)
    if ns: objeto('nieve_pino', ns, nf, 'nievelisa', True, e0)
    torno([(0, 0), (rad*.66, .08), (rad*.30, alto*.55), (0, alto*.96)], 'pino', seg=24, padre=e0); torno([(.06*rad, -.25*alto/3.3), (.05*rad, .4)], 'madera', seg=10, padre=e0); torno([(0, alto+.10*rad), (.035*rad, alto+.06*rad), (.08*rad, alto-.05*rad), (.10*rad, alto-.14*rad), (.02*rad, alto-.12*rad)], 'nievelisa', seg=16, padre=e0)
    return e0

# ---------- luz, cámara y render ----------
def area(loc, hacia, sx, sy, pot, color=(1, 1, 1), padre=None):
    L = bpy.data.lights.new('area', 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = pot; L.color = color; o = bpy.data.objects.new('area', L); raiz.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(hacia)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.parent = padre; return o
def punto(loc, pot, color=(1, .74, .46), radio=.2, padre=None):
    L = bpy.data.lights.new('punto', 'POINT'); L.energy = pot; L.color = color; L.shadow_soft_size = radio; o = bpy.data.objects.new('punto', L); raiz.objects.link(o); o.location = loc; o.visible_camera = False; o.parent = padre; return o
def cielo(abajo, arriba, fuerza=1.0, luz=None, z0=-.05, z1=.75, fuerza_luz=1.0):
    """Cielo en degradado para la cámara; `luz` es el color parejo con el que ilumina."""
    w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = z0; r.inputs['From Max'].default_value = z1
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = srgb(abajo) if isinstance(abajo, str) else abajo; x.inputs[7].default_value = srgb(arriba) if isinstance(arriba, str) else arriba; v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs['Scale'].default_value = -1.0
    nt.links.new(g.outputs['Incoming'], v.inputs[0]); nt.links.new(v.outputs[0], s.inputs[0]); nt.links.new(s.outputs['Z'], r.inputs['Value']); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(x.outputs[2], b.inputs[0]); b.inputs[1].default_value = fuerza
    if luz:
        b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = srgb(luz) if isinstance(luz, str) else luz; b2.inputs[1].default_value = fuerza_luz; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(b2.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs['Surface'])
class Camara:
    def __init__(s, lente=50, fstop=None):
        s.c = bpy.data.cameras.new('cam'); s.o = bpy.data.objects.new('cam', s.c); raiz.objects.link(s.o); scn.camera = s.o; s.c.sensor_fit = 'HORIZONTAL'; s.c.sensor_width = 24; s.c.lens = lente; s.c.clip_start = .02; s.c.clip_end = 400; s.o.rotation_mode = 'QUATERNION'
        if fstop: s.c.dof.use_dof = True; s.c.dof.aperture_fstop = fstop; s.c.dof.aperture_blades = 0
        s.q = None
    def en(s, k, pos, mira, foco=None, giro=0.0, lente=None):
        """Fija la cámara en el cuadro k: posición, a dónde mira, distancia de enfoque."""
        d = Vector(mira)-Vector(pos); q = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), giro)
        if s.q is not None and s.q.dot(q) < 0: q.negate()
        s.q = q.copy(); s.o.location = pos; s.o.rotation_quaternion = q; s.o.keyframe_insert('location', frame=k); s.o.keyframe_insert('rotation_quaternion', frame=k)
        if s.c.dof.use_dof: s.c.dof.focus_distance = foco if foco is not None else d.length; s.c.dof.keyframe_insert('focus_distance', frame=k)
        if lente: s.c.lens = lente; s.c.keyframe_insert('lens', frame=k)
def llave(o, k, loc=None, rot=None, esc=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=k)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=k)
    if esc is not None: o.scale = (esc,)*3 if not isinstance(esc, (tuple, list)) else esc; o.keyframe_insert('scale', frame=k)
def anima_malla(o, f, k0, k1):
    """Malla que se deforma: f(k) devuelve los vértices en el cuadro k (se guarda en un archivo para que también tenga barrido)."""
    p = f'{AQUI}/tmp/{os.getpid()}_{o.name}.pc2'; os.makedirs(os.path.dirname(p), exist_ok=True); n = len(o.data.vertices)
    Q = np.stack([np.asarray(f(k), np.float32) for k in range(k0, k1+1)]); assert Q.shape[1:] == (n, 3), (Q.shape, n)
    with open(p, 'wb') as h: h.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, n, float(k0), 1.0, k1-k0+1)); h.write(Q.tobytes())
    o.data.vertices.foreach_set('co', Q[np.argmax(np.prod(np.ptp(Q, axis=1)+1e-3, axis=1))].ravel()); o.data.update()   # la malla de base necesita forma: sin ella el brillo del satén sale negro
    m = o.modifiers.new('mov', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = p; m.frame_start = k0; m.interpolation = 'LINEAR'; return p
# suavizados
def suave(x): x = min(1.0, max(0.0, x)); return x*x*(3-2*x)
def suave5(x): x = min(1.0, max(0.0, x)); return x*x*x*(x*(6*x-15)+10)
def sale(x, p=3): x = min(1.0, max(0.0, x)); return 1-(1-x)**p
def entra(x, p=3): x = min(1.0, max(0.0, x)); return x**p
def rebote(x, a=1.0):
    """De 0 a 1 pasándose un poquito, como algo que brota."""
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1-math.exp(-6.2*x)*math.cos(8.2*x*a)*(1-x**5)
def mezcla(a, b, u): return tuple(p+(q-p)*u for p, q in zip(a, b))
def limpia_lineal():
    for a in bpy.data.actions:
        cs = a.fcurves if hasattr(a, 'fcurves') else [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
        for c in cs:
            for p in c.keyframe_points: p.interpolation = 'LINEAR'
def argumentos():
    ap = argparse.ArgumentParser(); ap.add_argument('salida'); ap.add_argument('--k', default='0'); ap.add_argument('--esc', type=float, default=.8); ap.add_argument('--spp', type=int, default=8); ap.add_argument('--faltantes', action='store_true'); ap.add_argument('--png', action='store_true'); ap.add_argument('--sinborroso', action='store_true'); ap.add_argument('--fondo', action='store_true'); ap.add_argument('--camara', default=''); ap.add_argument('--rebotes', type=int, default=0)
    A = ap.parse_args(sys.argv[1:]); A.salida = os.path.abspath(A.salida); os.makedirs(os.path.dirname(A.salida), exist_ok=True); return A
def tarjeta():
    """Con TARJETA=1 calcula en la tarjeta gráfica, si la hay; si no, en el procesador."""
    if os.environ.get('TARJETA'):
        try:
            pr = bpy.context.preferences.addons['cycles'].preferences
            for tipo in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
                try: pr.compute_device_type = tipo
                except TypeError: continue
                pr.get_devices(); hay = [d for d in pr.devices if d.type == tipo]
                if hay:
                    for d in pr.devices: d.use = d.type == tipo
                    print('tarjeta gráfica:', ', '.join(d.name for d in hay), flush=True); return 'GPU'
        except Exception as x: print('no se pudo usar la tarjeta gráfica:', x, flush=True)
        print('sin tarjeta gráfica: se usa el procesador', flush=True)
    return 'CPU'
def rinde(A, rebotes=(5, 2, 2, 4), borroso=.5, sinfondo=False, pases=(), antes=None):
    """Render de los cuadros pedidos (--k 0-111:2 o 3,9)."""
    if os.environ.get('ANTES'): exec(os.environ['ANTES'], globals())
    if os.environ.get('REBOTES'): rebotes = tuple(int(x) for x in os.environ['REBOTES'].split(','))
    limpia_lineal(); ks = []
    for t in A.k.split(','):
        if '-' in t: a, b = t.split('-'); b, p = b.split(':') if ':' in b else (b, 1); ks += list(range(int(a), int(b)+1, int(p)))
        else: ks.append(int(t))
    ext = '.png' if A.png else '.exr'; ruta = lambda k: (A.salida % k if '%' in A.salida else A.salida)+ext
    if A.camara:
        co = scn.camera; T = {}
        for k in ks: scn.frame_set(k); T[k] = dict(m=[list(l) for l in co.matrix_world], lente=co.data.lens, foco=co.data.dof.focus_distance if co.data.dof.use_dof else 0)
        json.dump(T, open(A.camara, 'w')); print('camara', len(T), flush=True); return
    if A.faltantes: ks = [k for k in ks if not os.path.exists(ruta(k))]
    r = scn.render; r.engine = 'CYCLES'; r.resolution_x = round(1080*A.esc/2)*2; r.resolution_y = round(1920*A.esc/2)*2; r.resolution_percentage = 100; r.use_persistent_data = True; r.film_transparent = sinfondo; r.filter_size = 1.3; r.fps = FPS
    c = scn.cycles; c.device = tarjeta(); c.samples = A.spp; c.use_adaptive_sampling = bool(os.environ.get('ADAPTA')); c.adaptive_threshold = float(os.environ.get('ADAPTA') or .1); c.adaptive_min_samples = 3; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_quality = os.environ.get('CALIDAD', 'HIGH'); c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = rebotes; c.transparent_max_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.blur_glossy = 1.0; c.use_light_tree = True; c.seed = 7
    if borroso and not A.sinborroso: r.use_motion_blur = True; r.motion_blur_shutter = borroso
    v = scn.view_settings; v.view_transform = 'Standard'; v.look = 'None'; f = r.image_settings
    if A.png: f.file_format = 'PNG'; f.color_mode = 'RGBA' if sinfondo else 'RGB'; f.color_depth = '8'
    else: f.file_format = 'OPEN_EXR'; f.color_mode = 'RGBA' if sinfondo else 'RGB'; f.color_depth = '16'; f.exr_codec = 'DWAA'
    for k in ks:
        t = time.time(); antes and antes(k); scn.frame_set(k); tmp = ruta(k)[:-4]+'.tmp'+ext; r.filepath = tmp; r.use_file_extension = False; bpy.ops.render.render(write_still=True); os.replace(tmp, ruta(k)); print('CUADRO', k, round(time.time()-t, 1), 's', flush=True)
