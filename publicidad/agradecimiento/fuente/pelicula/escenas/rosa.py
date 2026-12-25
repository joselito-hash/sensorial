# La rosa de invierno: pétalos que se abren uno por uno, con escarcha y gotitas de hielo. También las hojas y las ramas nevadas de su jardín.
from piezas import *
def curva(x): x = np.clip(x, 0, 1); return 1-np.exp(-5.2*x)*np.cos(5.6*x)*(1-x**4)               # abre con un rebote suave
class Rosa:
    def __init__(s, N=40, seed=12, nu=25, nv=29):
        s.N, s.nu, s.nv = N, nu, nv; s.U, s.V = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); g = np.random.default_rng(seed); s.g = g; s.F = np.arange(N)/(N-1); s.TH = np.arange(N)*math.radians(137.508)+g.normal(0, .08, N); s.R = np.clip(g.normal(size=(6, N)), -1.8, 1.8)
        v = s.V; s.forma = (.36+.64*np.sin(np.clip(v/.58, 0, 1)*PI/2)**1.15)*np.sqrt(np.clip(1-np.clip((v-.70)/.30, 0, 1)**3.0, 0, 1)); s.forma[-1] = .16
        s.fs = [(b+i*nv+j, b+i*nv+j+1, b+(i+1)*nv+j+1, b+(i+1)*nv+j) for b in range(0, N*nu*nv, nu*nv) for i in range(nu-1) for j in range(nv-1)]
        s.uv = np.tile(np.stack(np.meshgrid(s.U*.5+.5, s.V, indexing='ij'), -1).reshape(-1, 2), (N, 1)); s.azar = np.repeat(g.random(N), nu*nv)
    def puntos(s, o, t=0.0):
        """o: apertura de cada pétalo (0 botón, 1 abierta). Devuelve (N, nu, nv, 3)."""
        N, VV, U = s.N, s.V[None], s.U; f = s.F[:, None]; TH = s.TH; R = s.R; o = np.broadcast_to(np.asarray(o, float), (N,))[:, None]; oo = np.clip(o, 0, 1)
        L = .86+1.02*f**.9+.05*R[0][:, None]; W = .40+.76*f**.8+.03*R[1][:, None]; r0 = .20+.16*f; z0 = .16-.36*f; ov = np.clip(o*1.12-.18*VV*(1-o), 0, 1.25)
        fc = np.radians(31+8*f)*(1-VV)**1.15-np.radians(35-8*f)*VV**1.3
        ab = np.radians(20+47*f**.72+4*R[2][:, None]); rizo = np.radians(16+40*f+9*R[3][:, None]); fo = ab*(.60+.40*VV**.8)+rizo*VV**3.0-np.radians(15)*np.sin(PI*VV)*(1-.35*f)
        fi = fc*(1-ov)+fo*ov+.020*np.sin(t*2.1+TH[:, None])*VV*oo; dv = 1/(s.nv-1); sn, cs = np.sin(fi)*L, np.cos(fi)*L
        cr = r0+np.concatenate([np.zeros((N, 1)), np.cumsum((sn[:, 1:]+sn[:, :-1])/2, 1)*dv], 1); cz = z0+np.concatenate([np.zeros((N, 1)), np.cumsum((cs[:, 1:]+cs[:, :-1])/2, 1)*dv], 1)
        cr = cr*(1-(1-oo)*(.32-.20*f)*VV); q = np.clip(ov, 0, 1); Rw = np.maximum(.10, cr*.98)*(1-q)+(.50+.95*f)*np.clip(ov, 0, 1.25); w = W*s.forma[None]
        an = np.clip(U[:, None, None]*w[None]/Rw[None], -2.3, 2.3); tg = Rw[None]*np.sin(an); den = Rw[None]*(1-np.cos(an)); u = np.abs(U)[:, None, None]; UU = U[:, None, None]
        orilla = np.clip((np.maximum(u*np.clip(VV*1.5, 0, 1)[None], VV[None])-.62)/.38, 0, 1); rz = .13*W[None]*orilla**2.1*(.30+.70*oo[None])*(1+.25*np.sin(UU*2.6+R[4][None, :, None]*3))      # la orilla se enrolla hacia afuera
        on = (.026*W[None]*u**2+.022*VV[None]**3)*np.sin(UU*4.6+VV[None]*5+TH[None, :, None]*3+R[5][None, :, None])*(.3+.7*oo[None])
        den = den-rz+on; rr = cr[None]-np.cos(fi)[None]*den; zz = cz[None]+np.sin(fi)[None]*den; ct, st = np.cos(TH)[None, :, None], np.sin(TH)[None, :, None]
        return np.stack([rr*ct-tg*st, rr*st+tg*ct, zz], -1).transpose(1, 0, 2, 3)
    def objeto(s, o, m, t=0.0, name='rosa_flor'):
        ob = objeto(name, s.puntos(o, t).reshape(-1, 3), s.fs, m, True, uv=s.uv); a = ob.data.attributes.new('azar', 'FLOAT', 'POINT'); a.data.foreach_set('value', s.azar.astype(np.float32)); return ob
    def gotas(s, n=170, seed=3):
        """Gotitas de hielo pegadas a los pétalos: devuelve (caras, función que da los vértices para cada estado)."""
        g = np.random.default_rng(seed); p = g.integers(int(s.N*.12), s.N, n); iu = g.integers(2, s.nu-2, n); iv = np.clip((s.nv*(1-.62*g.random(n)**1.6)).astype(int), 6, s.nv-2); r = .0065+.018*g.random(n)**3.2
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); ic = np.array([v.co[:] for v in bm.verts]); fi = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); k = len(ic)
        return [tuple(a+i*k for a in f) for i in range(n) for f in fi], lambda P: (P[p, iu, iv][:, None]+ic[None]*r[:, None, None]).reshape(-1, 3)
def petalo_mat(name, fondo, medio, punta, luz, escarcha=.5, brillo_='#ff9aa4', pasa=.24, rocio='#f4a9b0'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs; lk = nt.links.new
    def n(t, **k):
        q = nt.nodes.new(t); [setattr(q, a, v) for a, v in k.items()]; return q
    def ma(op, a, b_=None, c=None):
        q = n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b_, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: lk(v, q.inputs[i])
        return q.outputs[0]
    def rango(v, a, b_, c=0, d=1): q = n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); lk(v, q.inputs['Value']); q.inputs['From Min'].default_value = a; q.inputs['From Max'].default_value = b_; q.inputs['To Min'].default_value = c; q.inputs['To Max'].default_value = d; return q.outputs[0]
    uv = n('ShaderNodeTexCoord'); sp = n('ShaderNodeSeparateXYZ'); lk(uv.outputs['UV'], sp.inputs[0]); x, y = sp.outputs['X'], sp.outputs['Y']; at = n('ShaderNodeAttribute', attribute_name='azar')
    r = n('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = srgb(fondo); e[1].position = 1; e[1].color = srgb(punta); q = e.new(.50); q.color = srgb(medio); lk(ma('MULTIPLY_ADD', at.outputs['Fac'], .22, ma('SUBTRACT', y, .11)), r.inputs[0])
    lado = ma('MULTIPLY', ma('ABSOLUTE', ma('SUBTRACT', x, .5)), 2.0); orilla = ma('MAXIMUM', ma('MULTIPLY', lado, rango(y, .42, .80)), y)
    no = n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 26; no.inputs['Detail'].default_value = 5; no.inputs['Roughness'].default_value = .7; lk(uv.outputs['Object'], no.inputs['Vector']); n3 = n('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 2.6; lk(uv.outputs['Object'], n3.inputs['Vector'])
    # la orilla se aclara poco a poco y encima lleva cristalitos muy finos de escarcha, solo en algunos tramos
    nf = n('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value = 130; nf.inputs['Detail'].default_value = 3; nf.inputs['Roughness'].default_value = .75; lk(uv.outputs['Object'], nf.inputs['Vector'])
    mr = n('ShaderNodeMix', data_type='RGBA'); lk(rango(orilla, .88, 1.0, 0, .32), mr.inputs[0]); lk(r.outputs[0], mr.inputs[6]); mr.inputs[7].default_value = srgb(rocio)
    es = ma('MULTIPLY', rango(ma('ADD', orilla, ma('MULTIPLY_ADD', nf.outputs[0], .16, -.08)), .965, 1.012), ma('MULTIPLY', rango(y, .72, .90), rango(n3.outputs[0], .36, .66, 0, escarcha)))
    mc = n('ShaderNodeMix', data_type='RGBA'); lk(es, mc.inputs[0]); lk(mr.outputs[2], mc.inputs[6]); mc.inputs[7].default_value = srgb('#fdf3f3'); lk(mc.outputs[2], I['Base Color'])
    I['Roughness'].default_value = .50; I['Sheen Weight'].default_value = .55; I['Sheen Roughness'].default_value = .32; I['Sheen Tint'].default_value = srgb(brillo_); I['Specular IOR Level'].default_value = .30
    mp = n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (52, 2.6, 1); lk(uv.outputs['UV'], mp.inputs[0]); n2 = n('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1; n2.inputs['Detail'].default_value = 2; lk(mp.outputs[0], n2.inputs['Vector']); bu = n('ShaderNodeBump'); bu.inputs['Strength'].default_value = .20; bu.inputs['Distance'].default_value = .010; lk(n2.outputs[0], bu.inputs['Height']); lk(bu.outputs[0], I['Normal'])
    tr = n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = srgb(luz); ms = n('ShaderNodeMixShader'); ms.inputs[0].default_value = pasa; lk(b.outputs[0], ms.inputs[1]); lk(tr.outputs[0], ms.inputs[2]); lk(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
def hielo_mat():
    m = bpy.data.materials.new('hielo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (1, .96, .96, 1); b = nt.nodes.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .06; l = nt.nodes.new('ShaderNodeLayerWeight'); l.inputs[0].default_value = .45; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .16; r.inputs['To Max'].default_value = .95; x = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(l.outputs['Facing'], r.inputs['Value']); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(b.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
def hoja_rosal(L=.9, seed=1):
    """Hoja de rosal con la orilla dentada y escarcha."""
    nv, nu = 46, 11; v = np.linspace(0, 1, nv); u = np.linspace(-1, 1, nu); VV, UU = np.meshgrid(v, u, indexing='ij'); di = 1+.085*(((v*15) % 1)-.4)*np.sin(PI*v)**.4; an = L*.36*np.sin(PI*v**.82)**.80*di; an[0] = an[-1] = .004*L; X = L*VV; Y = UU*an[:, None]; Z = L*(.10*VV-.30*VV**2)+.20*np.abs(Y)-.010*L*np.abs(np.sin((VV*7.5-np.abs(UU)*1.3)*PI))*np.abs(UU)+.02*L*np.sin(VV*6+seed)*UU
    if 'hojar' not in MATS:
        m = mat('hojar', '#163f30', .42, coat=.12, grano=(7, .2, .01)); nt = m.node_tree; b = nt.nodes['Principled BSDF']; uv = nt.nodes.new('ShaderNodeAttribute'); uv.attribute_name = 'orilla'; no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 30; no.inputs['Detail'].default_value = 4; a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .34; nt.links.new(no.outputs[0], a.inputs[0]); nt.links.new(uv.outputs['Fac'], a.inputs[2]); r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = 1.08; r.inputs['From Max'].default_value = 1.26; nt.links.new(a.outputs[0], r.inputs['Value']); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = srgb('#163f30'); x.inputs[7].default_value = srgb('#eef5f2'); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    o = rejilla(X, Y, Z, 'hojar', name='hoja'); a = o.data.attributes.new('orilla', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.maximum(np.abs(UU), np.abs(VV*2-1)**3).ravel().astype(np.float32)); return o
def rama_pino(L, seed, n_=1.0):
    r = random.Random(seed); vs, fs, ns, nf = [], [], [], []; Z = Vector((0, 0, 1)); e = vacio(name='rama')
    def tallo(p, d, l, na, paso):
        lado = d.cross(Z).normalized(); arr = lado.cross(d).normalized(); n = int(l/paso)
        for i in range(n):
            s = (i+.5)/n; q = p+d*l*s-Z*.10*l*s*s
            for a in range(5): w = a*TAU/5+i*1.1+r.uniform(-.3, .3); c = lado*math.cos(w)+arr*math.sin(w)*.75; u = (d*r.uniform(.7, 1.1)+c).normalized(); m = na*(1-.35*s)*r.uniform(.75, 1.15); k = u.cross(d).normalized()*.0062; b = len(vs); vs.extend([q-k, q+k, q+u*m+k*.3, q+u*m-k*.3]); fs.append((b, b+1, b+2, b+3))
            if r.random() < .30*n_ and s > .08:
                an = r.uniform(.035, .075); b = len(ns); lg = r.uniform(.07, .15); f = r.uniform(0, 6)
                for ii in range(6):
                    t = ii/5; es = max(.02, math.sin(PI*min(1, .05+.9*t)))**.6
                    for j in range(7): w = PI*j/6; ns.append(q+d*(lg*(t-.5))+lado*math.cos(w)*an*es*(1+.2*math.sin(3*t+f))+arr*(math.sin(w)*an*.75*es+.022))
                for ii in range(5):
                    for j in range(6): a_ = b+ii*7+j; nf.append((a_, a_+1, a_+8, a_+7))
    D = Vector((1, 0, 0)); tallo(Vector((0, 0, 0)), D, L, .17, .017)
    for i in range(int(L*7)): s = r.uniform(.05, .82); sg = -1 if i % 2 else 1; d = (D*r.uniform(.5, .9)+Vector((0, sg*r.uniform(.4, .9), r.uniform(-.35, .25)))).normalized(); tallo(Vector((L*s, 0, -.10*L*s*s)), d, L*(1-s)*.55+.18, .145, .019)
    objeto('agujas', vs, fs, 'pino', padre=e); objeto('nieve', ns, nf, 'nievelisa', True, e); tubo([(L*t, 0, -.10*L*t*t) for t in np.linspace(0, 1, 8)], [.022*(1-.7*t) for t in np.linspace(0, 1, 8)], 'madera', 8, e); return e
def fondo_luces(ancho, y, x=0, z=0, fuerza=1.0):
    im = bpy.data.images.load(f'{AQUI}/bokeh_noche.png'); mb = luz_mat('bokeh', (1, 1, 1, 1), fuerza); nt = mb.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; nt.links.new(tx.outputs[0], [n for n in nt.nodes if n.type == 'EMISSION'][0].inputs[0]); bw, bh = ancho, ancho*1800/4096
    fo = objeto('fondo', [(-bw/2, 0, -bh/2), (bw/2, 0, -bh/2), (bw/2, 0, bh/2), (-bw/2, 0, bh/2)], [(0, 1, 2, 3)], mb, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); fo.location = (x, y, z); fo.visible_diffuse = False; fo.visible_shadow = False; return fo
def flacon(color=(1, .52, .48, 1), luz='#ff2430', name='nectar', seg=1, brilla=.09):
    """El perfume de la casa: vidrio acanalado, primo del atomizador, con tapón de cristal."""
    e = vacio(name='flacon'); gaj = lambda t, z: 1-.045*abs(math.sin(t*9)); P = [(.02, 0), (.20, 0), (.30, .035), (.40, .13), (.455, .27), (.455, .42), (.40, .56), (.29, .67), (.17, .74), (.125, .79), (.125, .86), (0, .86)]
    def fino(P, n=7): P = np.array(P); t = np.linspace(0, len(P)-1, (len(P)-1)*n+1); i = np.clip(t.astype(int), 0, len(P)-2); u = (t-i)[:, None]; q = np.pad(P, ((1, 1), (0, 0)), 'edge'); a, b, c, d = q[i], q[i+1], q[i+2], q[i+3]; r = .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3); r[:, 0] = np.maximum(r[:, 0], 0); return [tuple(v) for v in r]
    torno(fino(P), 'vidrio', seg=18*12, mod=gaj, padre=e); torno(fino([(0, .05), (.19, .05), (.285, .085), (.375, .17), (.420, .29), (.418, .40), (.405, .455)])+[(0, .455)], mat(name, color, 0, trans=1, ior=1.33, emis=luz, fuerza=brilla), seg=96, padre=e)
    torno([(.10, .80), (.165, .80), (.180, .815), (.180, .835), (.165, .85), (.165, .865), (.185, .88), (.185, .915), (.16, .93), (0, .93)], 'cromo', seg=64, padre=e); [esfera((.183*math.cos(a), .183*math.sin(a), .8575), .0125, 'cromo', seg=8, padre=e) for a in np.linspace(0, TAU, 40, endpoint=False)]
    torno([(0, .92), (.055, .92), (.06, .955), (.13, 1.03), (.165, 1.13), (.13, 1.23), (.06, 1.29), (0, 1.30)], 'vidrio', seg=10, suave=False, padre=e); return e
