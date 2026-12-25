# Fachada-calendario de Sensorial Boutique, modelada y renderizada con Blender (Cycles).
# 1 unidad = 100 px del cartel (1080 x 1920). x a la derecha, z hacia arriba, y hacia el fondo; la cámara mira de frente.
import bpy, bmesh, math, sys, argparse, random, os
from mathutils import Vector, Matrix
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('salida')                                   # /ruta/nombre_%02d.png
ap.add_argument('--k', default='0')                         # cuadros de apertura: "0,15" o "0-15"
ap.add_argument('--zoom', type=float, default=1.0)          # resolución: 1 = 1080x1920
ap.add_argument('--region', type=float, nargs=4)            # px del cartel: x0 y0 x1 y1 (y hacia abajo)
ap.add_argument('--spp', type=int, default=16)
ap.add_argument('--paleta', default='verde')
ap.add_argument('--mate', action='store_true')              # solo la silueta del fondo de la puerta 24
ap.add_argument('--borroso', action='store_true')           # barrido natural de las hojas
ap.add_argument('--cerrar', action='store_true')            # las hojas se cierran en 12 cuadros en vez de abrirse
ap.add_argument('--abiertas', default='')                   # solo se abren estas, p. ej. 7,9; vacío = todas
ap.add_argument('--faltantes', action='store_true')         # salta los cuadros que ya existen, para poder retomar
A = ap.parse_args(sys.argv[1:])
KS = [int(x) for x in A.k.split(',')] if '-' not in A.k else list(range(int(A.k.split('-')[0]), int(A.k.split('-')[1])+1))
if A.faltantes: KS = [k for k in KS if not os.path.exists(A.salida % k if '%' in A.salida else A.salida)]
if not KS: sys.exit()

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; col = scn.collection
def srgb(h, f=1.0):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(min(1, f*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)) for c in v)+(1,)
ROJO = srgb('#d7141f')
PAL = {'ciruela': dict(muro='#7d4a60', zocalo='#6e4055', moldura='#93607a', hoja='#451f33', cielo=(.34, .30, .40)),
       'rosa':    dict(muro='#f0a3b1', zocalo='#e893a3', moldura='#fdf0ee', hoja='#fbf0ee', numero='#d7141f', cielo=(.62, .58, .66)),
       'verde':   dict(muro='#1f5a45', zocalo='#1a4d3b', moldura='#2a6b54', hoja='#0d3226', cielo=(.36, .40, .44)),
       'nieve':   dict(muro='#e9e6ea', zocalo='#dcd8de', moldura='#f7f5f7', hoja='#b20f1b', cielo=(.60, .62, .70))}[A.paleta]

# ---------- materiales ----------
def mat(name, color, rough=.5, metal=0.0, emis=None, fuerza=1.0, trans=0.0, ior=1.45, coat=0.0, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = color; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior; b.inputs['Coat Weight'].default_value = coat; b.inputs['Sheen Weight'].default_value = sheen
    if emis:
        nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = emis; e.inputs[1].default_value = fuerza
        nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m
def grano(m, esc, fuerza, dist=.02):
    nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = 5
    c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], n.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = fuerza; bu.inputs['Distance'].default_value = dist
    nt.links.new(n.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
MURO = mat('muro', srgb(PAL['muro']), .75); grano(MURO, 9, .25)
ZOCALO = mat('zocalo', srgb(PAL['zocalo']), .7); grano(ZOCALO, 9, .25)
MOLD = mat('moldura', srgb(PAL['moldura']), .55)
HOJA = mat('hoja', srgb(PAL['hoja']), .32, coat=.35)
NUM = mat('numero', srgb(PAL.get('numero', '#fbf6f2')), .28, coat=.3)
LETRA = mat('letrero', srgb('#fbf6f2'), .25, coat=.4)
CROMO = mat('cromo', (.90, .90, .92, 1), .14, metal=1)
NIEVE = mat('nieve', srgb('#fbf8f8'), .85, sheen=.3); grano(NIEVE, 24, .25, .01)
ROJOM = mat('rojo_interior', srgb('#c01019'), .6)
FONDO = mat('fondo_rojo', ROJO, emis=ROJO, fuerza=1.0)
PUERTA = mat('fondo_puerta', ROJO, emis=ROJO, fuerza=1.0)        # aquí se monta el cartel rojo con el atomizador
FONDO_T = mat('fondo_texto', (.175, .0018, .0036, 1), 1.0); b_ = FONDO_T.node_tree.nodes['Principled BSDF']; b_.inputs['Specular IOR Level'].default_value = 0; b_.inputs['Emission Color'].default_value = ROJO; b_.inputs['Emission Strength'].default_value = .50
TEXTO = mat('texto', srgb('#fbf6f2'), .5); nt = TEXTO.node_tree; b_ = nt.nodes['Principled BSDF']; g_ = nt.nodes.new('ShaderNodeNewGeometry'); x_ = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g_.outputs['Normal'], x_.inputs[0])
r_ = nt.nodes.new('ShaderNodeMapRange'); r_.inputs['From Min'].default_value = -.95; r_.inputs['From Max'].default_value = -.6; nt.links.new(x_.outputs['Y'], r_.inputs['Value'])
for ent, f, c in (('Base Color', '#fbf6f2', '#7d0a12'), ('Emission Color', '#fbf6f2', '#4a0509')):
    q_ = nt.nodes.new('ShaderNodeMix'); q_.data_type = 'RGBA'; q_.inputs[6].default_value = srgb(f); q_.inputs[7].default_value = srgb(c); nt.links.new(r_.outputs[0], q_.inputs[0]); nt.links.new(q_.outputs[2], b_.inputs[ent])
b_.inputs['Emission Strength'].default_value = .45
LUZ = mat('foco', (1, 1, 1, 1), emis=srgb('#fff0dc'), fuerza=1.0)
nt = LUZ.node_tree; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(lw.outputs['Facing'], rp.inputs[0])
rp.color_ramp.elements[0].color = (1.0, .93, .80, 1); rp.color_ramp.elements[1].color = (.93, .50, .24, 1); em = [n for n in nt.nodes if n.type == 'EMISSION'][0]; nt.links.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.25
LUCES = mat('lucecitas', (1, 1, 1, 1), emis=srgb('#ffe9cf'), fuerza=9.0)
PINO = mat('pino', srgb('#1f3f33'), .7)
MACETA = mat('maceta', srgb('#fbf1ee'), .4, coat=.2)
VID = mat('vidrio', (1, 1, 1, 1), 0.0, trans=1.0, ior=1.45)
RUBI = mat('rubi', (.50, .02, .035, 1), 0.0, trans=1.0, ior=1.34)
ROSADO = mat('rosado', (.98, .62, .62, 1), 0.0, trans=1.0, ior=1.34)
LACA = mat('laca', srgb('#fbf6f2'), .22, coat=.5)
LACAR = mat('laca_roja', srgb('#8e0b16'), .2, coat=.6)
LACAV = mat('laca_verde', srgb('#1c5a44'), .18, coat=.7)
LACAP = mat('laca_rosa', srgb('#f3b7bd'), .2, coat=.6)

# ---------- geometría ----------
def objeto(name, vs, fs, m, suave=False, padre=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    if suave:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m)
    if padre: cuelga(o, padre)
    return o
def cuelga(o, padre):
    o.parent = padre; o.matrix_parent_inverse = Matrix.Translation(-Vector(padre.location))
def caja(x0, x1, y0, y1, z0, z1, m, bis=.015, padre=None, name='caja'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector(((x0+x1)/2+v.co.x*(x1-x0), (y0+y1)/2+v.co.y*(y1-y0), (z0+z1)/2+v.co.z*(z1-z0)))
    if bis: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bis, .45*min(x1-x0, y1-y0, z1-z0)), segments=2, profile=.7, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m)
    if padre: cuelga(o, padre)
    return o
def torno(name, perfil, seg, m, loc=(0, 0, 0), mod=None, suave=True):
    vs, fs, filas = [], [], []; th = [2*math.pi*j/seg for j in range(seg)]
    for r, z in perfil:
        if r < 1e-5: filas.append([len(vs)]*seg); vs.append((0, 0, z))
        else:
            b = len(vs); filas.append(list(range(b, b+seg)))
            for t in th: q = r*(mod(t, z) if mod else 1); vs.append((q*math.cos(t), q*math.sin(t), z))
    for a, b in zip(filas[:-1], filas[1:]):
        for j in range(seg):
            k = (j+1) % seg; f = []
            for v in (a[j], a[k], b[k], b[j]):
                if v not in f: f.append(v)
            if len(f) > 2: fs.append(tuple(f))
    o = objeto(name, vs, fs, m, suave); o.location = loc; return o
rng = random.Random(24)
def ondas(n, lam, seed):
    r = random.Random(seed); w = [(2*math.pi/(lam*r.uniform(.6, 1.7)), r.uniform(0, 6.28), r.uniform(.5, 1)) for _ in range(n)]
    s = math.sqrt(sum(a*a for *_, a in w)/2); return lambda x: sum(a*math.sin(k*x+p) for k, p, a in w)/s
def nieve(x0, x1, y0, y1, z, alto, seed, vuelo=.05):
    """Montoncito de nieve sobre una repisa (y0 es la orilla de enfrente)."""
    n = max(14, int((x1-x0)/.05)); q = 13; f1, f2 = ondas(5, .9, seed), ondas(5, .55, seed+9); vs, fs = [], []
    for i in range(n+1):
        u = i/n; x = x0+(x1-x0)*u; pun = max(0, 1-abs(2*u-1)**9)**.5; h = alto*pun*(1+.26*f1(x)); fr = y0-.012-vuelo*(1+.6*math.tanh(f2(x)))*(.35+.65*pun)
        for j in range(q+1):
            v = math.pi*j/q; y = (fr+y1)/2-(y1-fr)/2*math.copysign(abs(math.cos(v))**.55, math.cos(v)); zz = z+h*max(0, math.sin(v))**.62-(.050*(1+.75*math.tanh(f2(x+3)))*pun if j == 0 else 0)
            vs.append((x, y, zz))
    for i in range(n):
        for j in range(q): a = i*(q+1)+j; fs.append((a, a+1, a+q+2, a+q+1))
    return objeto('nieve', vs, fs, NIEVE, True)

# ---------- medidas ----------
CX = [2.05, 5.4, 8.75]; FILAS = [9.38, 12.72, 16.06]; VW, VH = 1.9, 2.4
PX0, PX1, PZ0, PZ1 = 3.825, 6.975, 1.05, 6.65                                                  # puerta 24 (9:16)
NUMS = {(0, 2): 21, (1, 2): 7, (2, 2): 15, (0, 1): 9, (1, 1): 12, (2, 1): 22, (0, 0): 18, (1, 0): 23, (2, 0): 4}
CON_TEXTO = (21, 22, 23)

# ---------- muros ----------
X0, X1 = -2.0, 12.8
def muro(x0, x1, z0, z1, m=None): caja(x0, x1, 0, .5, z0, z1, m or MURO, bis=0)
z = 8.7
for zf in FILAS+[21.5]:
    muro(X0, X1, z, min(zf, 21.5))
    if zf > 21: break
    xs = [X0]+[v for c in CX for v in (c-VW/2, c+VW/2)]+[X1]
    for a, b in zip(xs[::2], xs[1::2]): muro(a, b, zf, zf+VH)
    z = zf+VH
zz = -.4                                                                                      # planta baja de sillares
while zz < 6.7:
    zt = min(zz+.6545, 6.8)
    caja(X0, PX0-.02, 0, .5, zz, zt, ZOCALO, bis=.045); caja(PX1+.02, X1, 0, .5, zz, zt, ZOCALO, bis=.045); zz = zt
muro(PX0-.05, PX1+.05, PZ1, 7.0, ZOCALO); muro(X0, X1, 6.8, 8.75)
for a, b in ((PX0-.03, PX0-.002), (PX1+.002, PX1+.03)): caja(a, b, .005, .5, PZ0-.1, PZ1+.1, ZOCALO, bis=0)   # tapa la rendija entre el muro y el cuarto de la puerta
# cornisa principal
for i, (za, zb, v) in enumerate([(6.92, 7.02, .10), (8.36, 8.46, .10), (8.62, 8.74, .24), (8.74, 8.88, .36), (8.88, 9.0, .46)]): caja(X0, X1, -v, .1, za, zb, MOLD, bis=.025)
x = X0+.11
while x < X1: caja(x, x+.15, -.19, .05, 8.46, 8.62, MOLD, bis=.012); x += .30
nieve(X0, X1, -.44, .05, 8.99, .17, 5, .07)
for zf in FILAS[1:]: caja(X0, X1, -.07, .1, zf-.62, zf-.52, MOLD, bis=.02)

# ---------- interiores ----------
def interior(x0, x1, z0, z1, fondo, prof=.62):
    x0 += .004; x1 -= .004; z0 += .004; z1 -= .004
    f = lambda vs, m: objeto('int', vs, [(0, 1, 2, 3)], m)
    f([(x0, prof, z0), (x1, prof, z0), (x1, prof, z1), (x0, prof, z1)], fondo)
    f([(x0, 0, z0), (x0, prof, z0), (x0, prof, z1), (x0, 0, z1)], ROJOM); f([(x1, prof, z0), (x1, 0, z0), (x1, 0, z1), (x1, prof, z1)], ROJOM)
    f([(x0, 0, z0), (x1, 0, z0), (x1, prof, z0), (x0, prof, z0)], ROJOM); f([(x0, prof, z1), (x1, prof, z1), (x1, 0, z1), (x0, 0, z1)], ROJOM)
    L = bpy.data.lights.new('int', 'AREA'); L.shape = 'RECTANGLE'; L.size = (x1-x0)*.9; L.size_y = (z1-z0)*.9; L.energy = 3.4*(x1-x0)*(z1-z0); L.color = (1, .30, .27)
    o = bpy.data.objects.new('int', L); col.objects.link(o); o.location = ((x0+x1)/2, prof-.03, (z0+z1)/2); o.rotation_euler = (math.radians(90), 0, 0); o.visible_camera = False; o.visible_glossy = False; o.visible_transmission = False

# ---------- hojas con número ----------
FUENTE = bpy.data.fonts.load(f'{AQUI}/letra.ttf')
def digito(txt, xc, zc, alto, y, cortar=None):
    """Malla del número en relieve; cortar=(x, lado) deja solo una mitad."""
    c = bpy.data.curves.new('n', 'FONT'); c.body = txt; c.font = FUENTE; c.align_x = 'CENTER'; c.extrude = .02; c.bevel_depth = .006; c.bevel_resolution = 1; c.size = 1; c.resolution_u = 10
    o = bpy.data.objects.new('n', c); col.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    v = np.array([p.co[:] for p in me.vertices]); a, b = v.min(0), v.max(0); s = alto/(b[1]-a[1])
    for p in me.vertices: p.co = Vector((xc+(p.co.x-(a[0]+b[0])/2)*s, y-p.co.z, zc+(p.co.y-(a[1]+b[1])/2)*s))
    if cortar:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(cortar[0], 0, 0), plane_no=(1, 0, 0), clear_outer=cortar[1] < 0, clear_inner=cortar[1] > 0); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('num', me); col.objects.link(ob); me.materials.append(NUM); return ob
PIVOTES = []
def hojas(x0, x1, z0, z1, num, alto, tope, marco=.12, puerta=False):
    xm = (x0+x1)/2; ya, yb = -.135, -.07; g = .006
    for lado in (-1, 1):
        a, b = (x0-.03, xm-g) if lado < 0 else (xm+g, x1+.03)
        e = bpy.data.objects.new('pivote', None); col.objects.link(e); e.location = (a if lado < 0 else b, yb, 0); bpy.context.view_layer.update()
        caja(a, b, ya, yb, z0, z1, HOJA, bis=.012, padre=e)
        caja(a+.004, b-.004, yb-.002, yb+.010, z0+.004, z1-.004, ROJOM, bis=.004, padre=e)
        for za, zb in ([(z0+.13, z1-.13)] if not puerta else [(z0+.16, z0+1.30), (z0+1.58, z1-.16)]): caja(a+.13, b-.13, yb, yb+.026, za, zb, ROJOM, bis=.02, padre=e)
        paneles = [(z0, z1)] if not puerta else [(z0, z0+1.45), (z0+1.45, z1)]
        for za, zb in paneles:                                                                  # bastidor en relieve
            t = marco; yy = ya-.03
            caja(a, a+t, yy, ya+.01, za, zb, HOJA, bis=.012, padre=e); caja(b-t, b, yy, ya+.01, za, zb, HOJA, bis=.012, padre=e)
            caja(a+t-.01, b-t+.01, yy, ya+.01, za, za+t, HOJA, bis=.012, padre=e); caja(a+t-.01, b-t+.01, yy, ya+.01, zb-t, zb, HOJA, bis=.012, padre=e)
            caja(a+t+.07, b-t-.07, ya-.014, ya+.01, za+t+.07, zb-t-.07, HOJA, bis=.013, padre=e)
        zc = (paneles[-1][0]+paneles[-1][1])/2; s = str(num)
        if len(s) == 2: cuelga(digito(s[0 if lado < 0 else 1], (a+b)/2, zc, alto, ya-.034), e)
        else: cuelga(digito(s, xm, zc, alto, ya-.05, (xm, lado)), e)
        bx = b-.055 if lado < 0 else a+.055                                                      # tirador
        if puerta: caja(bx-.022, bx+.022, ya-.14, ya-.10, z0+1.75, z0+3.0, CROMO, bis=.02, padre=e); [caja(bx-.018, bx+.018, ya-.12, ya, z0+h, z0+h+.05, CROMO, bis=.01, padre=e) for h in (1.85, 2.85)]
        else:
            o = torno('perilla', [(0, 0), (.018, .0), (.018, .03), (.036, .045), (.042, .07), (.030, .095), (0, .102)], 20, CROMO); o.rotation_euler = (math.radians(90), 0, 0); o.location = (bx, ya-.028, (z0+z1)/2); bpy.context.view_layer.update(); cuelga(o, e)
        PIVOTES.append((e, lado, tope if not A.abiertas or str(num) in A.abiertas.split(',') else 0))

for (i, j), num in NUMS.items():
    xc, z0 = CX[i], FILAS[j]; x0, x1, z1 = xc-VW/2, xc+VW/2, z0+VH
    interior(x0, x1, z0, z1, FONDO_T if num in CON_TEXTO else FONDO, .40 if num in CON_TEXTO else .95)
    t = .17                                                                                     # jamba, dintel y repisa
    caja(x0-t, x0-.0, -.055, .05, z0, z1+t, MOLD); caja(x1+.0, x1+t, -.055, .05, z0, z1+t, MOLD); caja(x0-.01, x1+.01, -.055, .05, z1, z1+t, MOLD)
    caja(x0-t-.10, x1+t+.10, -.22, .05, z1+t+.02, z1+t+.13, MOLD, bis=.02); nieve(x0-t-.09, x1+t+.09, -.21, .02, z1+t+.125, .085, 40+num)
    caja(x0-t-.05, x1+t+.05, -.30, .05, z0-.15, z0-.01, MOLD, bis=.02); nieve(x0-t-.04, x1+t+.04, -.29, -.15, z0-.015, .10, 70+num, .045)
    for s in (-1, 1): caja(xc+s*(VW/2-.10)-.07, xc+s*(VW/2-.10)+.07, -.18, .05, z0-.36, z0-.14, MOLD, bis=.025)
    hojas(x0, x1, z0+.02, z1+.02, num, 1.06, math.radians(118))
# ---------- puerta 24 ----------
interior(PX0, PX1, PZ0, PZ1, PUERTA, .8); hojas(PX0, PX1, PZ0+.02, PZ1+.02, 24, 1.62, math.radians(114), .16, True)
for s in (-1, 1):
    a, b = (PX0-.62, PX0-.12) if s < 0 else (PX1+.12, PX1+.62)
    caja(a, b, -.16, .05, PZ0, PZ1+.05, MOLD, bis=.02); caja(a-.06, b+.06, -.22, .05, PZ0-.02, PZ0+.42, MOLD, bis=.025); caja(a-.05, b+.05, -.22, .05, PZ1-.12, PZ1+.12, MOLD, bis=.025)
    caja(a+.13, b-.13, -.175, .0, PZ0+.62, PZ1-.32, MOLD, bis=.012)
caja(PX0-.13, PX1+.13, -.10, .05, PZ1, PZ1+.12, MOLD); caja(PX0-.80, PX1+.80, -.34, .05, PZ1+.11, PZ1+.27, MOLD, bis=.03); nieve(PX0-.78, PX1+.78, -.33, .0, PZ1+.265, .13, 24, .06)
# escalones y nieve del suelo
caja(PX0-.95, PX1+.95, -1.0, .05, .52, PZ0-.01, MOLD, bis=.03); caja(PX0-1.5, PX1+1.5, -1.75, .05, -.05, .52, MOLD, bis=.03)
nieve(PX0-.95, PX0-.05, -.98, -.1, PZ0-.02, .16, 61, .06); nieve(PX1+.05, PX1+.95, -.98, -.1, PZ0-.02, .16, 62, .06); nieve(PX0-1.48, PX0-.5, -1.72, -1.0, .51, .15, 63); nieve(PX1+.5, PX1+1.48, -1.72, -1.0, .51, .15, 64)
f1, f2 = ondas(6, 3.2, 81), ondas(6, 1.3, 82); n, m_ = 150, 40; vs = [(X0+(X1-X0)*i/n, .05-5.5*j/m_, .16+.07*f1(X0+(X1-X0)*i/n+j*.11)+.03*f2(X0+(X1-X0)*i/n-j*.19)-.012*j) for i in range(n+1) for j in range(m_+1)]
objeto('suelo', vs, [(i*(m_+1)+j, i*(m_+1)+j+1, (i+1)*(m_+1)+j+1, (i+1)*(m_+1)+j) for i in range(n) for j in range(m_)], NIEVE, True)

# ---------- letrero con las letras del logo ----------
def svg_curvas(ruta):
    import re
    s = open(ruta).read(); vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]; out = []
    for d in re.findall(r'<path[^>]*?\sd="([^"]+)"', s, re.S):
        tk = re.findall(r'[MCLZz]|-?\d+\.?\d*(?:e-?\d+)?', d); i = 0; subs = []; cur = None; cmd = None
        while i < len(tk):
            if tk[i] in 'MCLZz': cmd = tk[i]; i += 1
            if cmd in 'Zz': continue
            if cmd == 'M': cur = [[(float(tk[i]), float(tk[i+1]))]*3]; subs.append(cur); i += 2; cmd = 'L'
            elif cmd == 'L': p = (float(tk[i]), float(tk[i+1])); cur.append([p, p, p]); i += 2
            elif cmd == 'C':
                c1, c2, p = [(float(tk[i+2*q]), float(tk[i+2*q+1])) for q in range(3)]; cur[-1] = [cur[-1][0], cur[-1][1], c1]; cur.append([c2, p, p]); i += 6
        out.append(subs)
    return vb, out
vb, letras = svg_curvas(f'{AQUI}/../../../../navidad/sensorial-wordmark.svg'); AN = 5.05; k = AN/vb[2]
for subs in letras:
    c = bpy.data.curves.new('letra', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = .045; c.bevel_depth = .010; c.bevel_resolution = 2; c.resolution_u = 6
    for sp in subs:
        P = sp[:]
        if math.dist(P[0][1], P[-1][1]) < 1e-3: P[0] = [P[-1][0], P[0][1], P[0][2]]; P = P[:-1]
        if len(P) < 3: continue
        b = c.splines.new('BEZIER'); b.bezier_points.add(len(P)-1); b.use_cyclic_u = True
        for q, (h1, p, h2) in zip(b.bezier_points, P):
            f = lambda v: ((v[0]-vb[0]-vb[2]/2)*k, -(v[1]-vb[1]-vb[3]/2)*k, 0)
            q.handle_left_type = q.handle_right_type = 'FREE'; q.co = f(p); q.handle_left = f(h1); q.handle_right = f(h2)
    o = bpy.data.objects.new('letra', c); col.objects.link(o); c.materials.append(LETRA); o.rotation_euler = (math.radians(90), 0, 0); o.location = (5.4, -.17, 7.70)

# ---------- pinos y faroles ----------
def pino(x, y, z0, alto, rad, seed):
    r = random.Random(seed); vs, fs, ns, nf = [], [], [], []; Z = Vector((0, 0, 1)); puntas = []
    def agujas(p, d, L, paso, na):
        lado = d.cross(Z).normalized(); arr = lado.cross(d).normalized(); n = max(2, int(L/paso))
        for i in range(n):
            s = (i+.5)/n; q = p+d*L*s
            for a in (0, 1, 2, 3):
                w = [-.25, .55, math.pi-.55, math.pi+.25][a]+r.uniform(-.35, .35); e = (lado*math.cos(w)+arr*math.sin(w)); u = (d*r.uniform(.55, .95)+e).normalized(); l = na*(1-.45*s)*r.uniform(.8, 1.15); k = u.cross(d).normalized()*.0075; b = len(vs)
                vs.extend([q-k, q+k, q+u*l+k*.25, q+u*l-k*.25]); fs.append((b, b+1, b+2, b+3))
    def copo(p, d, L, an, al):
        lado = d.cross(Z).normalized(); arr = lado.cross(d).normalized(); n, m = 7, 8; b = len(ns); f = r.uniform(0, 6)
        for i in range(n+1):
            t = i/n; e = max(.02, math.sin(math.pi*min(1, max(0, .04+.92*t))))**.55*(1+.20*math.sin(5*t+f))
            for j in range(m+1): w = math.pi*j/m; ns.append(p+d*L*t+lado*math.cos(w)*an*e+arr*(math.sin(w)*al*e+.018-.02*abs(math.cos(w))))
        for i in range(n):
            for j in range(m): a = b+i*(m+1)+j; nf.append((a, a+1, a+m+2, a+m+1))
    NT = 21
    for i in range(NT):
        u = (i+.25)/NT; h = alto*u; R = rad*(1-u)**.86*(1+.05*math.sin(i*2.3)); nb = int(8+13*(1-u)); el = math.radians(-20+60*u**1.6)
        for k in range(nb):
            t = 2*math.pi*(k+.5*(i % 2)+r.uniform(-.22, .22))/nb; L = R*r.uniform(.86, 1.12); o = Vector((math.cos(t), math.sin(t), 0)); d = (o*math.cos(el)+Z*math.sin(el+r.uniform(-.08, .08))).normalized(); p = Vector((0, 0, z0+h+.10))
            if o.y > .55: continue
            agujas(p+d*L*.30, d, L*.70, .026, .115)
            for s_ in (.45, .62, .78):
                for sg in (-1, 1): dd = (d+d.cross(Z).normalized()*sg*.85).normalized(); agujas(p+d*L*s_, dd, L*(1-s_)*.85+.05, .030, .085)
            if r.random() < .80: copo(p+d*L*r.uniform(.38, .5), d, L*r.uniform(.42, .60), .052+.050*(1-u)*r.uniform(.7, 1.3), .040+.022*r.random())
            if r.random() < .22: puntas.append(p+d*L*1.02-Z*.02)
    objeto('agujas', vs, fs, PINO).location = (x, y, 0); objeto('nieve_pino', ns, nf, NIEVE, True).location = (x, y, 0)
    torno('alma', [(0, z0+.02), (rad*.66, z0+.10), (rad*.30, z0+alto*.55), (0, z0+alto*.96)], 40, PINO, (x, y, 0))
    for p in puntas: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.030, location=(x+p.x, y+p.y, p.z)); bpy.context.object.data.materials.append(LUCES)
    torno('maceta', [(0, z0-.86), (.30, z0-.86), (.32, z0-.83), (.41, z0-.20), (.47, z0-.18), (.48, z0-.05), (.44, z0-.02), (.38, z0-.05), (0, z0-.08)], 56, MACETA, (x, y, 0), suave=False)
    torno('tronco', [(.06, z0-.1), (.05, z0+.4)], 16, PINO, (x, y, 0)); torno('nieve_mac', [(0, z0+.05), (.2, z0+.04), (.38, z0-.01), (.43, z0-.05)], 40, NIEVE, (x, y, 0))
    torno('copete', [(0, z0+alto+.10), (.035, z0+alto+.06), (.07, z0+alto-.04), (.085, z0+alto-.12), (.02, z0+alto-.11)], 28, NIEVE, (x, y, 0), mod=lambda t, zz: 1+.18*math.sin(3*t+1))
for s in (-1, 1): pino(5.4+s*3.62, -.95, 1.12, 3.35, .86, 7+s)
for s in (-1, 1):
    x = 5.4+s*3.62; zf = 5.72
    caja(x-.10, x+.10, -.05, .02, zf-.30, zf+.34, CROMO, bis=.02); torno('brazo', [(.022, 0), (.022, .34)], 16, CROMO, (x, -.02, zf-.16)).rotation_euler = (math.radians(90), 0, 0)
    torno('copa', [(0, -.20), (.07, -.20), (.09, -.16), (.13, -.12), (.13, -.10), (0, -.10)], 32, CROMO, (x, -.36, zf)); torno('globo', [(.21*math.sin(a), -.21*math.cos(a)+.08) for a in np.linspace(0, math.pi, 26)], 40, LUZ, (x, -.36, zf))
    torno('remate', [(.10, .265), (.10, .285), (.03, .31), (.022, .37), (0, .39)], 32, CROMO, (x, -.36, zf))
    L = bpy.data.lights.new('farol', 'POINT'); L.energy = 42; L.color = (1, .80, .60); L.shadow_soft_size = .21; o = bpy.data.objects.new('farol', L); col.objects.link(o); o.location = (x, -.62, zf+.08)

# ---------- mini perfumes (formas propias) ----------
def esfera(p, r, m, esc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r, location=p); o = bpy.context.object; o.scale = esc; o.data.materials.append(m)
    for q in o.data.polygons: q.use_smooth = True
def placa(pts, x, y, z0, esp, m, bis=.03):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x+a, y-esp/2, z0+b)) for a, b in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, esp, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6 or len(pts) < 12], offset=bis, segments=3, profile=.7, affect='EDGES')
    me = bpy.data.meshes.new('placa'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('placa', me); col.objects.link(o); me.materials.append(m); return o
def cil(x, y, z, r, h, m, b=.02, seg=48): return torno('cil', [(0, 0), (r-b, 0), (r, b), (r, h-b), (r-b, h), (0, h)], seg, m, (x, y, z), suave=False)
FUENTE4 = bpy.data.fonts.load(f'{AQUI}/letra_fina.ttf')
def renglon(txt, xc, zc, em, y, fte=None, grosor=.016):
    c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.font = fte or FUENTE; c.align_x = 'CENTER'; c.size = em; c.extrude = grosor; c.resolution_u = 12
    o = bpy.data.objects.new('t', c); col.objects.link(o); c.materials.append(TEXTO); o.rotation_euler = (math.radians(90), 0, 0); o.location = (xc, y, zc); return o
def ancho(txt, fte):
    o = renglon(txt, 0, 0, 1, 0, fte); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
# (renglones, nombre, lo que compró): una frase de tres reseñas reales de la página de la tienda; en la 22 solo se agregó el signo ¡
TESTIMONIOS = {21: (['Un aroma', 'que', 'enamora.'], 'Gicela', 'compró Ferrioni Woman'),
               22: (['¡Un imán', 'de', 'cumplidos!'], 'Fer', 'compró Prada Paradoxe Intense'),
               23: (['Una excelente', 'opción que', 'recomiendo.'], 'Mario', 'compró Donna Born in Roma')}
MAY = .70; CENTRO = {21: 1.35, 22: 1.33, 23: 1.29}                                          # alto de mayúscula por unidad de letra; centro visible de cada ventana
def parte(txt, em, tope):
    """Parte el renglón chico en dos si no cabe."""
    if ancho(txt, FUENTE4)*em <= tope: return [txt]
    p = txt.split(); return min(([' '.join(p[:i]), ' '.join(p[i:])] for i in range(1, len(p))), key=lambda l: max(ancho(q, FUENTE4) for q in l))
for (i, j), num in NUMS.items():
    if num not in TESTIMONIOS: continue
    lineas, nombre, compra = TESTIMONIOS[num]; xc, z0 = CX[i], FILAS[j]; em = min(.40, 1.56/max(ancho(l, FUENTE) for l in lineas)); il = em*1.04; ch = parte(compra, .125, 1.52)
    alto = MAY*em+il*2; pie = .30+MAY*.19+.17+.145*(len(ch)-1); z = z0+CENTRO[num]-(alto+pie)/2+pie+il*2
    for l in lineas: renglon(l, xc, z, em, .37); z -= il
    z += il-.30-MAY*.19; renglon(nombre, xc, z, .19, .38, None, .010); z -= .17
    for q in ch: renglon(q, xc, z, .125, .385, FUENTE4, .007); z -= .145
Y = .42
def perfume(num, x, z):
    if num == 7:      # cubo de laca rosa con franja cromada y tapón esférico
        caja(x-.47, x+.47, Y-.24, Y+.24, z, z+.92, LACAP, bis=.075); caja(x-.478, x+.478, Y-.248, Y+.248, z+.36, z+.44, CROMO, bis=.012); cil(x, Y, z+.915, .13, .11, CROMO); esfera((x, Y, z+1.25), .26, CROMO)
    elif num == 15:   # columna de laca con tapa cromada
        cil(x, Y, z, .34, 1.12, LACA, .05); cil(x, Y, z+1.10, .30, .06, CROMO, .01); cil(x, Y, z+1.15, .27, .52, CROMO, .03)
    elif num == 9:    # disco de laca verde con aro cromado y tapa blanca
        t = torno('aro', [(0, -.15), (.60, -.15), (.635, -.11), (.635, .11), (.60, .15), (0, .15)], 80, CROMO); t.rotation_euler = (math.radians(90), 0, 0); t.location = (x, Y, z+.63)
        t = torno('disco', [(0, -.20), (.44, -.20), (.54, -.175), (.575, -.13), (.575, .13), (.54, .175), (0, .20)], 80, LACAV); t.rotation_euler = (math.radians(90), 0, 0); t.location = (x, Y, z+.63); cil(x, Y, z+1.25, .13, .08, CROMO); cil(x, Y, z+1.32, .20, .33, LACA, .04)
    elif num == 12:   # esfera acanalada, prima del atomizador
        torno('gajos', [(.02, 0), (.34, 0), (.52, .10), (.63, .32), (.65, .52), (.60, .74), (.45, .95), (.24, 1.07), (.16, 1.12), (.16, 1.2), (0, 1.2)], 168, VID, (x, Y, z), mod=lambda t, zz: 1-.045*abs(math.sin(t*9))).scale = (1, .6, 1)
        torno('liq', [(0, .06), (.33, .06), (.50, .17), (.585, .40), (.60, .60), (0, .60)], 72, ROSADO, (x, Y, z)).scale = (1, .55, 1); cil(x, Y, z+1.17, .19, .09, CROMO); esfera((x, Y, z+1.40), .17, CROMO)
    elif num == 18:   # arco de laca blanca con tapa verde
        pts = [(-.44, 0), (.44, 0), (.44, .72)]+[(.44*math.cos(a), .72+.44*math.sin(a)) for a in np.linspace(.15, math.pi-.15, 22)]+[(-.44, .72)]
        placa(pts, x, Y, z, .40, LACA, .045); cil(x, Y, z+1.15, .12, .09, CROMO); cil(x, Y, z+1.23, .17, .36, LACAV, .03)
    elif num == 4:    # estrella cromada con caras en punta, sobre una base
        P = [((.66 if k % 2 == 0 else .29)*math.sin(k*math.pi/5), (.66 if k % 2 == 0 else .29)*math.cos(k*math.pi/5)) for k in range(10)]
        vs = [(x+a, Y, z+.74+b) for a, b in P]+[(x, Y-.24, z+.74), (x, Y+.24, z+.74)]; objeto('estrella', vs, [(k, (k+1) % 10, 10) for k in range(10)]+[((k+1) % 10, k, 11) for k in range(10)], CROMO)
        caja(x-.36, x+.36, Y-.20, Y+.20, z, z+.17, LACA, bis=.04); cil(x, Y, z+1.36, .08, .08, CROMO); cil(x, Y, z+1.43, .14, .27, LACA, .03)
for (i, j), num in NUMS.items():
    if num not in CON_TEXTO: perfume(num, CX[i], FILAS[j])

# ---------- luz ----------
w = bpy.data.worlds.new('w'); scn.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*PAL['cielo'], 1); w.node_tree.nodes['Background'].inputs[1].default_value = .74
def area(loc, hacia, sx, sy, pot, color):
    L = bpy.data.lights.new('area', 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = pot; L.color = color; o = bpy.data.objects.new('area', L); col.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(hacia)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
area((-20.5, -27, 41), (5.4, 0, 9.4), 10.5, 10.5, 21500, (1, .955, .93)); area((20, -17, 12), (5.4, 0, 9.0), 9, 12, 1150, (.86, .88, 1))

# ---------- cámara y render ----------
D = 30.0; cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); col.objects.link(co); scn.camera = co; co.location = (5.4, -D, 9.6); co.rotation_euler = (math.radians(90), 0, 0)
cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2*math.atan(5.4/D); cam.clip_end = 200
KF = 14                                                                                       # cuadros que tarda en abrir (25 por segundo)
def apertura(k):
    t = min(1, max(0, k/KF)); return 1-math.exp(-5.6*t**1.45)*math.cos(6.0*t**1.2)*(1-t**6)
def cierre(k):
    x = min(1, max(0, (k+1)/13)); return 1-x*x*x*(x*(6*x-15)+10)
for e, lado, tope in PIVOTES:
    for k in range(-1, KF+2): e.rotation_euler = (0, 0, lado*tope*(cierre if A.cerrar else apertura)(k)); e.keyframe_insert('rotation_euler', frame=k)
r = scn.render; r.engine = 'CYCLES'; r.resolution_x = round(1080*A.zoom); r.resolution_y = round(1920*A.zoom); r.resolution_percentage = 100
c = scn.cycles; c.device = 'CPU'; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.blur_glossy = .5
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'; r.use_persistent_data = True
if A.borroso: r.use_motion_blur = True; r.motion_blur_shutter = .55
if A.mate:
    for m in bpy.data.materials:
        nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); v = 1 if m is PUERTA else 0; e.inputs[0].default_value = (v, v, v, 1); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    for o in list(col.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0; scn.view_settings.view_transform = 'Raw'
if A.region:
    x0, y0, x1, y1 = A.region; r.use_border = True; r.use_crop_to_border = True; r.border_min_x = x0/1080; r.border_max_x = x1/1080; r.border_min_y = 1-y1/1920; r.border_max_y = 1-y0/1920
import time
for k in KS:
    t = time.time(); scn.frame_set(k); r.filepath = A.salida % k if '%' in A.salida else A.salida; bpy.ops.render.render(write_still=True); print('CUADRO', k, round(time.time()-t, 1), 's', flush=True)
