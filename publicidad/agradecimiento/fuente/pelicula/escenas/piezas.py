# Piezas que se repiten entre escenas: arbolitos de cepillo, casitas, frascos, listones, moños, cajas de regalo y faroles.
from taller import *

def funde(e, name='fundido', suelta=False):
    """Une en una sola malla todo lo que cuelga de un eje (menos objetos, cálculo más rápido)."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hijos = [o for o in e.children_recursive if o.type in ('MESH', 'CURVE', 'FONT')]; inv = e.matrix_world.inverted(); bm = bmesh.new(); mats = []
    for o in hijos:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); X = inv @ o.matrix_world; me.transform(X)
        if X.determinant() < 0: me.flip_normals()
        ms = [s.material for s in o.material_slots] or [M('blanco')]
        for m in ms:
            if m not in mats: mats.append(m)
        a = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', a); me.polygons.foreach_set('material_index', np.array([mats.index(m) for m in ms], np.int32)[np.clip(a, 0, len(ms)-1)]); bm.from_mesh(me); bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for o in list(e.children_recursive):
        if o.type in ('MESH', 'CURVE', 'FONT', 'EMPTY'): bpy.data.objects.remove(o)
    for m in mats: out.materials.append(m)
    o = bpy.data.objects.new(name, out); raiz.objects.link(o); o.parent = e
    return o

def brillo(name, color, fuerza, borde=None):
    """Luz que se prende y se apaga: su fuerza sigue el color del objeto (objeto.color[0])."""
    if name in MATS: return MATS[name]
    m = luz_mat(name, color, fuerza); nt = m.node_tree; e = [n for n in nt.nodes if n.type == 'EMISSION'][0]; i = nt.nodes.new('ShaderNodeObjectInfo'); s = nt.nodes.new('ShaderNodeSeparateColor'); k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = fuerza
    nt.links.new(i.outputs['Color'], s.inputs[0]); nt.links.new(s.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], e.inputs[1]); return m
def prende(o, k, v): o.color = (v, v, v, 1); o.keyframe_insert('color', frame=k)

def mat_cepillo(name='cepillo', color='#1d4b39', punta='#eef3f0', desde=.55, hasta=1.0):
    """Verde en el centro y nieve en las puntas, según el atributo `p` de cada cerda."""
    if name in MATS: return MATS[name]
    m = mat(name, color, .8); nt = m.node_tree; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'p'; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = desde; r.inputs['From Max'].default_value = hasta; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = srgb(color); x.inputs[7].default_value = srgb(punta)
    nt.links.new(a.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(x.outputs[2], nt.nodes['Principled BSDF'].inputs['Base Color']); return m
def cepillo(alto=2.0, rad=.6, seed=1, n=9000, m=None, base=True, escarcha=.5, padre=None):
    """Arbolito de limpiabotellas, como los de las maquetas navideñas."""
    g = np.random.default_rng(seed); u = 1-np.sqrt(g.random(n)*.985); z = u*alto; R = rad*(1-u)**.92*(1+.05*np.sin(u*40+seed))+.012*alto; a = g.random(n)*TAU; el = -.16+.62*u+g.normal(0, .10, n); L = R*g.uniform(.80, 1.06, n); d = np.c_[np.cos(a)*np.cos(el), np.sin(a)*np.cos(el), np.sin(el)]; p0 = np.c_[np.zeros(n), np.zeros(n), z+.03*alto]; lado = np.c_[-np.sin(a), np.cos(a), np.zeros(n)]*(.0052*alto**.5*(n/9000)**-.5)[..., None] if False else np.c_[-np.sin(a), np.cos(a), np.zeros(n)]*(.0062*(alto/2)*(9000/n)**.5)
    V = np.empty((n*4, 3)); V[0::4] = p0+d*(L*.18)[:, None]-lado; V[1::4] = p0+d*(L*.18)[:, None]+lado; V[2::4] = p0+d*L[:, None]+lado*.8; V[3::4] = p0+d*L[:, None]-lado*.8; i = np.arange(n)*4; e0 = vacio(padre=padre, name='arbolito')
    o = objeto('cerdas', V, np.c_[i, i+1, i+2, i+3].tolist(), m or mat_cepillo(), padre=e0); at = o.data.attributes.new('p', 'FLOAT', 'POINT'); cl = np.sin(a*5+z/alto*23+seed)+.8*np.sin(a*11-z/alto*41+2*seed)+.6*np.sin(a*3+z/alto*61); s = np.where(cl+g.normal(0, .55, n) > 1.15-1.7*escarcha, g.uniform(.75, 1.2, n), g.uniform(0, .22, n)); q = np.empty(n*4); q[0::4] = q[1::4] = .10; q[2::4] = q[3::4] = .50+s*.62; at.data.foreach_set('value', q.astype(np.float32))
    cil(0, 0, -.02*alto, .022*alto, .10*alto, 'madera', .004, 10, e0)
    if base: cil(0, 0, -.045*alto, .13*alto, .045*alto, 'madera', .012*alto, 24, e0)
    return e0

# ---------- listones ----------
def cinta_malla(P, ancho, W=None, comba=0.0, k=7, giro=None):
    """Cinta a lo largo de P. W: dirección del ancho en cada punto. comba: qué tanto se curva a lo ancho. Devuelve vértices (n*k)."""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-9
    if W is None: N, W = marcos(P, T)
    else:
        W = np.broadcast_to(np.asarray(W, float), P.shape).copy(); W -= T*(W*T).sum(1, keepdims=True); W /= np.linalg.norm(W, axis=1, keepdims=True)+1e-9; N = np.cross(W, T)
    if giro is not None: c, s = np.cos(giro)[:, None], np.sin(giro)[:, None]; W, N = W*c+N*s, N*c-W*s
    a = np.broadcast_to(np.asarray(ancho, float), n); v = np.linspace(-1, 1, k); cb = np.broadcast_to(np.asarray(comba, float), n)
    return (P[:, None]+W[:, None]*(v[None, :, None]*a[:, None, None]/2)+N[:, None]*((v**2-.33)[None, :, None]*(cb*a)[:, None, None])).reshape(-1, 3)
def cinta(P, ancho, m='saten', padre=None, name='cinta', k=7, **kw):
    V = cinta_malla(P, ancho, k=k, **kw); n = len(P); return objeto(name, V, [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(k-1)], m, True, padre)
def lazo(L, D, w, sube, n=34, k=13, pellizco=.20, lado=1, abre=1.0, seed=0, pliegue=.10):
    """Una oreja del moño: sale del nudo, da la vuelta y regresa. Vértices (n*k)."""
    t = np.linspace(0, 1, n); s = np.sin(PI*t); f = ondas(4, 1.3, seed+3); r = np.clip(s, 0, 1)**.75; x = L*(.04+.96*r); y = D*np.sin(TAU*t)*abre*(.55+.45*s); W = w*(pellizco+(1-pellizco)*np.clip(s*1.25, 0, 1)**.8); v = np.linspace(-1, 1, k)
    X = np.repeat(x[:, None], k, 1); Y = np.repeat(y[:, None], k, 1); Z = v[None]*W[:, None]/2
    ar = (1-np.clip(s*1.1, 0, 1))**1.0; Y = Y+pliegue*w*np.cos(v[None]*PI*2.5)*ar[:, None]*np.sign(.5-t)[:, None]*.55; X = X+.06*L*(1-v[None]**2)*s[:, None]*(1 if abre else 0); Y = Y-.10*w*(v[None]**2)*np.sign(np.sin(TAU*t)+1e-9)[:, None]*s[:, None]; Z = Z+.05*w*f(t*2)[:, None]*s[:, None]
    a = sube; X, Z = X*math.cos(a)-Z*math.sin(a), X*math.sin(a)+Z*math.cos(a); return np.stack([X*lado, Y, Z], -1).reshape(-1, 3)
def cola(L, w, lado, n=30, k=9, cae=1.0, seed=0, vuelo=.20, pellizco=.22):
    """Punta que cuelga del nudo, ondulada y cortada en V."""
    t = np.linspace(0, 1, n); f = ondas(4, 1.2, seed); x = lado*L*(.36*t**.8+.10*np.sin(PI*t*1.1)); z = -L*cae*t**1.12; y = -vuelo*w*(np.sin(t*7.5+seed)*t**.6)-.10*w; W = w*(pellizco+(1-pellizco)*np.clip(t*3.2, 0, 1)**.8); v = np.linspace(-1, 1, k)
    P = np.c_[x, y, z]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, np.array([0, 1.0, 0])); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A)
    V = P[:, None]+A[:, None]*(v[None, :, None]*W[:, None, None]/2)+B[:, None]*((.06*w*np.sin(v[None]*2.4+5*t[:, None]+seed)*t[:, None]+.05*w*np.cos(v[None]*PI*2.5)*(1-np.clip(t*4, 0, 1))[:, None])[..., None]); V[-1] += T[-1]*((np.abs(v)-1)*w*.42)[:, None]; V[-2] += T[-2]*((np.abs(v)-1)*w*.20)[:, None]; return V.reshape(-1, 3)
def tejido(n, k): return [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(k-1)]
def mono(padre=None, esc=1.0, m='saten', loc=(0, 0, 0), rot=(0, 0, 0), colas=(1.0, .9), seed=0, sube=.30, dobles=False, vuelo=0.0):
    """Moño completo. Mide unas 2 unidades de ancho con esc=1; vuelo inclina las colas hacia adelante para que no se metan en lo que tienen atrás."""
    e = vacio(loc, padre, 'mono', rot, esc)
    for l in (-1, 1):
        if dobles: objeto('oreja', lazo(.78, .26, .50, sube+.42, lado=l, seed=seed+5+l), tejido(34, 13), m, True, e).location = (0, .10, .02)
        objeto('oreja', lazo(1.0, .30, .62, sube, lado=l, seed=seed+l), tejido(34, 13), m, True, e)
    for l, c in zip((-1, 1), colas):
        if c: o = objeto('cola', cola(1.35*c, .42, l, seed=seed+2*l), tejido(30, 9), m, True, e); o.location = (0, .03, -.02); o.rotation_euler = (vuelo, 0, 0)
    th = np.linspace(0, TAU, 25); ph = np.linspace(-1, 1, 13); A, B = np.meshgrid(th, ph, indexing='ij'); r = .17*(1-.30*B**2+.035*np.cos(B*9)); rejilla(np.cos(A)*r*1.05, np.sin(A)*r*.95-.02, B*.17*(1-.05*np.cos(A)), m, padre=e, name='nudo'); return e

# ---------- cajas y frascos ----------
def regalo(w, d, h, m='papelv', listón='saten', padre=None, tapa=True, moño=True, ancho=None, loc=(0, 0, 0), rot=(0, 0, 0), dobles=False, esc_m=None, seed=0):
    """Caja de regalo con tapa, listón cruzado y moño. El eje queda al centro de su base; la tapa cuelga de su propio eje."""
    e = vacio(loc, padre, 'regalo', rot); a = ancho or .16*min(w, d); ht = min(.24*h, .22*w); b = .012*w
    caja(-w/2, w/2, -d/2, d/2, 0, h, m, bis=b, padre=e); caja(-a/2, a/2, -d/2-.004*w, d/2+.004*w, -.001, h+.002, listón, bis=.004*w, padre=e); caja(-w/2-.004*w, w/2+.004*w, -a/2, a/2, -.001, h+.002, listón, bis=.004*w, padre=e)
    t = vacio((0, 0, h), e, 'tapa'); o = .022*w
    if tapa:
        caja(-w/2-o, w/2+o, -d/2-o, d/2+o, -ht, .03*w, m, bis=b*1.2, padre=t); caja(-a/2, a/2, -d/2-o-.004*w, d/2+o+.004*w, -ht-.002, .034*w, listón, bis=.004*w, padre=t); caja(-w/2-o-.004*w, w/2+o+.004*w, -a/2, a/2, -ht-.002, .034*w, listón, bis=.004*w, padre=t)
    if moño: mono(t, esc_m or .36*w, listón, (0, 0, .034*w+.11*w*(esc_m or .36*w)/(.36*w)), (-.35, 0, .12), dobles=dobles, seed=seed)
    return e, t
def frasco(n, padre=None, loc=(0, 0, 0), esc=1.0, rot=(0, 0, 0)):
    """Los seis frascos propios de las ventanas de la entrada (miden cerca de 1.6 de alto)."""
    e = vacio(loc, padre, 'frasco', rot, esc)
    if n == 0: caja(-.47, .47, -.24, .24, 0, .92, 'lacap', .075, e, 3); caja(-.478, .478, -.248, .248, .36, .44, 'cromo', .012, e); cil(0, 0, .915, .13, .11, 'cromo', padre=e); esfera((0, 0, 1.25), .26, 'cromo', padre=e)
    elif n == 1: cil(0, 0, 0, .34, 1.12, 'laca', .05, padre=e); cil(0, 0, 1.10, .30, .06, 'cromo', .01, padre=e); cil(0, 0, 1.15, .27, .52, 'cromo', .03, padre=e)
    elif n == 2:
        for p, m in (([(0, -.15), (.60, -.15), (.635, -.11), (.635, .11), (.60, .15), (0, .15)], 'cromo'), ([(0, -.20), (.44, -.20), (.54, -.175), (.575, -.13), (.575, .13), (.54, .175), (0, .20)], 'lacav')): torno(p, m, (0, 0, .63), 64, rot=(PI/2, 0, 0), padre=e)
        cil(0, 0, 1.25, .13, .08, 'cromo', padre=e); cil(0, 0, 1.32, .20, .33, 'laca', .04, padre=e)
    elif n == 3: placa([(-.44, 0), (.44, 0), (.44, .72)]+[(.44*math.cos(a), .72+.44*math.sin(a)) for a in np.linspace(.15, PI-.15, 22)]+[(-.44, .72)], .40, 'laca', .045, e); cil(0, 0, 1.15, .12, .09, 'cromo', padre=e); cil(0, 0, 1.23, .17, .36, 'lacav', .03, padre=e)
    elif n == 4:
        P = [((.66 if k % 2 == 0 else .29)*math.sin(k*PI/5), (.66 if k % 2 == 0 else .29)*math.cos(k*PI/5)) for k in range(10)]; objeto('estrella', [(a, 0, .74+b) for a, b in P]+[(0, -.24, .74), (0, .24, .74)], [(k, (k+1) % 10, 10) for k in range(10)]+[((k+1) % 10, k, 11) for k in range(10)], 'cromo', padre=e)
        caja(-.36, .36, -.20, .20, 0, .17, 'laca', .04, e); cil(0, 0, 1.36, .08, .08, 'cromo', padre=e); cil(0, 0, 1.43, .14, .27, 'laca', .03, padre=e)
    elif n == 5: torno([(0, 0), (.30, 0), (.46, .06), (.56, .24), (.58, .46), (.52, .70), (.36, .90), (.18, 1.0), (.15, 1.08), (0, 1.08)], 'lacar', seg=64, mod=lambda t, z: 1-.05*abs(math.sin(t*8)), padre=e); cil(0, 0, 1.06, .17, .09, 'cromo', padre=e); esfera((0, 0, 1.29), .17, 'cromo', padre=e)
    return e
def farol(padre=None, loc=(0, 0, 0), alto=1.5, luz=0, globo='foco'):
    e = vacio(loc, padre, 'farol'); s = alto/1.5
    cil(0, 0, 0, .09*s, .10*s, 'verde3', .02*s, 20, e); cil(0, 0, .08*s, .028*s, 1.22*s, 'verde3', .004, 14, e); torno([(0, 1.26*s), (.05*s, 1.27*s), (.09*s, 1.32*s), (0, 1.33*s)], 'verde3', seg=20, padre=e); esfera((0, 0, 1.43*s), .115*s, globo, seg=20, padre=e); torno([(.10*s, 1.50*s), (.09*s, 1.545*s), (.03*s, 1.585*s), (0, 1.60*s)], 'nieve', seg=18, padre=e); funde(e)
    if luz: punto((0, 0, 1.43*s), luz, radio=.12*s, padre=e)
    return e

# ---------- casitas ----------
def casa(w, d, h, techo, muro, teja='verde3', seed=0, padre=None, loc=(0, 0, 0), rot=0.0, pisos=2, tienda=False, chimenea=True, nieve_=.10, borde='blanco'):
    """Casita con techo de dos aguas (cumbrera al frente), nieve, puerta y ventanas. Devuelve su eje y el objeto de las ventanas."""
    r = random.Random(seed); e = vacio(loc, padre, 'casa', (0, 0, rot)); f = vacio(padre=e); y = -d/2
    b = .018*max(w, 1); H = h+techo
    placa([(-w/2, 0), (w/2, 0), (w/2, h), (0, H), (-w/2, h)], d, muro, b, f)
    for s in (-1, 1): caja(s*w/2-.035, s*w/2+.035, y-.02, y+.05, 0, h, borde, .008, f)
    a = math.atan2(techo, w/2); L = math.hypot(techo, w/2)+.13; vu = .13                      # techo y nieve
    for s in (-1, 1):
        t = vacio((0, 0, H+.02), f, rot=(0, s*a, 0)); x0, x1 = (0, L) if s > 0 else (-L, 0); caja(x0, x1, y-vu, d/2+vu, -.01, .05, teja, .012, t)
        n = 16; q = 9; f1 = ondas(4, .8, seed+s); X = np.linspace(x0, x1, n); Y = np.linspace(-1, 1, q*2); XX, YY = np.meshgrid(X, Y, indexing='ij'); eb = np.clip((1-np.abs(YY))/.16, 0, 1)**.5; lej = np.clip((L-np.abs(XX))/.10, 0, 1)**.5; Z = .048+nieve_*eb*lej*(1+.18*f1(XX*2+YY*1.3)); rejilla(XX, YY*(d/2+vu+.02)*(1+.02*f1(XX*3)), Z, 'nievelisa', padre=t)
    vent = []
    def ventana(xc, z0, vw, vh):
        t = .035; caja(xc-vw/2-t, xc+vw/2+t, y-.035, y+.01, z0-t, z0+vh+t, borde, .008, f); vent.append((xc, z0, vw, vh)); caja(xc-.010, xc+.010, y-.055, y-.02, z0, z0+vh, borde, 0, f); caja(xc-vw/2, xc+vw/2, y-.055, y-.02, z0+vh*.52, z0+vh*.52+.02, borde, 0, f); caja(xc-vw/2-t*1.6, xc+vw/2+t*1.6, y-.09, y, z0-t-.025, z0-t, borde, .006, f); nieve(xc-vw/2-t*1.4, xc+vw/2+t*1.4, y-.088, y-.03, z0-t-.002, .035, seed+int(xc*50), .015, 'nievelisa', f)
    hp = h/pisos; nv = 2 if w < 1.7 else 3; vw = w/nv*.46; vh = hp*.52
    for p in range(pisos):
        for i in range(nv):
            xc = (i-(nv-1)/2)*w/nv*.92
            if p == 0 and (tienda or i == nv//2 and nv == 3 or (nv == 2 and i == 0)): continue
            ventana(xc, p*hp+hp*.26, vw, vh)
    if techo > .7: ventana(0, h+techo*.16, vw*.8, vh*.8)
    if tienda:                                                                                 # aparador con toldo a rayas
        ventana(w*.17, hp*.14, w*.50, hp*.56); px = -w*.29; n = 9
        for i in range(n): x0 = -w/2+.02+(w-.04)*i/n; q = caja(x0, x0+(w-.04)/n, -.30, 0, -.012, .012, 'rojo' if i % 2 == 0 else 'blanco', .004, vacio((0, y-.01, hp*.90), f, rot=(.55, 0, 0)))
    else: px = 0 if nv == 3 else -w*.23
    pw, ph = min(.42, w*.24), hp*.68; caja(px-pw/2-.04, px+pw/2+.04, y-.04, y+.01, 0, ph+.04, borde, .01, f); caja(px-pw/2, px+pw/2, y-.055, y, 0, ph, 'rojo' if muro != 'rojo' else 'verde3', .008, f); torno([(.10+.032*math.cos(q), .032*math.sin(q)) for q in np.linspace(0, TAU, 9)], 'pino', (px, y-.075, ph*.68), 22, rot=(PI/2, 0, 0), padre=f); esfera((px, y-.10, ph*.68-.10), .022, 'rojo', seg=10, padre=f); caja(px-pw/2-.10, px+pw/2+.10, y-.20, y, -.02, .05, borde, .012, f)
    if chimenea: cx = r.choice((-1, 1))*w*.26; cz = h+techo*(1-abs(cx)/(w/2)); caja(cx-.09, cx+.09, -.02, .16, cz-.25, cz+.36, 'rojo2' if muro != 'rojo' else 'blanco', .01, f); gorro(cx-.10, cx+.10, -.03, .17, cz+.355, .06, seed, .012, f, 10)
    funde(f, 'casa'); vs, fs = [], []
    for xc, z0, vw_, vh_ in vent: i = len(vs); vs += [(xc-vw_/2, y-.037, z0), (xc+vw_/2, y-.037, z0), (xc+vw_/2, y-.037, z0+vh_), (xc-vw_/2, y-.037, z0+vh_)]; fs.append((i, i+1, i+2, i+3))
    v = objeto('ventanas', vs, fs, brillo('ventanita', '#ffc071', 1.5), padre=e); v.color = (1, 1, 1, 1); return e, v

# ---------- sobres ----------
def sobre(w=1.3, h=.92, padre=None, loc=(0, 0, 0), rot=(0, 0, 0), papel='papel', sello='lacar', forro='papelr', solapa=0.0):
    """Sobre de papel. Su cara con la solapa mira hacia +z; `solapa` es el ángulo con que se levanta."""
    e = vacio(loc, padre, 'sobre', rot); g = .012; caja(-w/2, w/2, -h/2, h/2, -g, g, papel, .010, e)
    mat('papel_s', '#efe6de', .82); p = [(-w/2+.012, h/2-.012), (w/2-.012, h/2-.012)]
    def pico(pts, z, m, grosor=.007):                                                         # solapas en punta con grosor
        n = len(pts); vs = [(x, y, z+grosor) for x, y in pts]+[(x, y, z) for x, y in pts]; o = objeto('solapa', vs, [tuple(range(n))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], m, padre=e); return o
    r = .06; pico([(-w/2+.012, -h/2+.012), (w/2-.012, -h/2+.012), (r, .02), (0, .045), (-r, .02)], g, 'papel_s', .004)
    for s in (-1, 1): pico([(s*(w/2-.012), h/2-.03), (s*(w/2-.012), -h/2+.03), (s*(w/2-.40), -.03), (s*(w/2-.40), .03)][::s], g+.001, 'papel_s', .002)
    q = vacio((0, h/2-.012, g+.006), e, 'eje_solapa', (solapa, 0, 0)); n = 14; pts = [(-w/2+.014, 0)]+[(w/2*(-1+t)*(1-.0)*.985, -h*.60*math.sin(PI/2*t)**1.05) for t in np.linspace(.04, .97, n)]+[(w/2*(1-t)*.985, -h*.60*math.sin(PI/2*t)**1.05) for t in np.linspace(.97, .04, n)]+[(w/2-.014, 0)]
    vs = [(x, y, .008) for x, y in pts]+[(x, y, 0) for x, y in pts]; m = len(pts); objeto('solapa', vs, [tuple(range(m))]+[(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)], papel, padre=q); objeto('forro', [(x, y, -.001) for x, y in pts], [tuple(range(m))[::-1]], forro, padre=q)
    if sello: torno([(0, 0), (.105, 0), (.118, .010), (.112, .026), (.088, .030), (.082, .022), (0, .022)], sello, (0, -h*.56, .008), 40, mod=lambda t, z: 1+.045*math.sin(5*t+1)*(z < .027), padre=q)
    return e, q
def hacia_camara(cam, k, d, giro=(0, 0, 0), dx=0.0, dy=0.0):
    """Posición y giro para poner algo a distancia d frente a la cámara en el cuadro k (con +z hacia el lente)."""
    scn.frame_set(k); m = cam.o.matrix_world.copy() if False else Matrix.LocRotScale(cam.o.location, cam.o.rotation_quaternion, None); return m @ Vector((dx, dy, -d)), m.to_quaternion() @ Euler(giro).to_quaternion()

# ---------- el listón que cruza frente al lente y tapa el cuadro (une una escena con la siguiente) ----------
def cruza_liston(cam, w_de_k, k0, k1, d=.34, m='saten', luz=1.6, inclina=.22):
    """w: 1 = todavía fuera por la derecha, 0 = cubre todo, -1 = ya salió por la izquierda."""
    nx, ny = 40, 46; U, V = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny), indexing='ij'); an = 24/cam.c.lens; ob = objeto('cruza', np.zeros((nx*ny, 3)), tejido(nx, ny), m, True)
    def f(k):
        w = w_de_k(k)
        if abs(w) > 1.45: return np.zeros((nx*ny, 3))-60
        scn.frame_set(int(k)); M4 = np.array(Matrix.LocRotScale(cam.o.location, cam.o.rotation_quaternion, None)); ph = k*.22; X = (w*1.15+U*.72+inclina*V*.55+.045*np.sin(V*5+ph))*an*d*1.0; Y = V*1.25*an*d*16/9*.60; Z = -d+d*(.035*np.sin(U*9+V*4+ph)+.022*np.sin(U*17-V*6-ph*1.4)+.05*U**2); P = np.stack([X, Y, Z, np.ones_like(X)], -1).reshape(-1, 4)@M4.T; return P[:, :3]
    bpy.context.view_layer.update(); anima_malla(ob, f, k0, k1); l = area((0, 0, 0), (0, 0, -1), .35, .35, 0, (1, .95, .90), cam.o); l.location = (-.22, .30, .12); l.rotation_euler = (-.55, -.40, 0)
    for k in range(k0, k1+1): w = abs(w_de_k(k)); l.data.energy = luz*suave(1.6-w) if w < 1.6 else 0; l.data.keyframe_insert('energy', frame=k)
    return ob
