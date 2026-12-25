# Escena 10: esferas de cristal con los gustos de cada quien. "Nos hablan de alguien especial, de sus gustos y de lo que le haría ilusión."
from rosa import *
A = argumentos(); K0, K1 = -2, 106                                                            # cuadro 0 = 32.40 s
def vidrio_fino():
    """Cristal delgado: deja ver a través y refleja más en la orilla."""
    m = bpy.data.materials.new('cristal'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.985, 1, .99, 1); b = nt.nodes.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .02; b.inputs[0].default_value = (1, 1, 1, 1)
    l = nt.nodes.new('ShaderNodeLayerWeight'); l.inputs[0].default_value = .28; p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2.0; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .045; r.inputs['To Max'].default_value = .85; x = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(l.outputs['Facing'], p.inputs[0]); nt.links.new(p.outputs[0], r.inputs['Value']); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(b.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
CRISTAL = vidrio_fino(); R = .64
mat('petalo', '#c20d1a', .5, sheen=.5); mat('hoja_v', '#2c6b4c', .5); mat('naranja', '#e06a16', .32, coat=.3, emis='#c44c08', fuerza=.22); mat('albedo', '#f3d9ae', .7, emis='#d08a45', fuerza=.10); mat('cascara', '#b9480f', .5); mat('canela', '#7a3d1f', .75, grano=(20, .3, .01)); mat('cafe', '#3b1d12', .38, coat=.2); mat('petalo_b', '#fffaf6', .55, sheen=.2, emis='#ffe4da', fuerza=.12); mat('polen', '#e9b23e', .7)
def rosita(padre, r=.40, loc=(0, 0, 0), rot=(0, 0, 0), n=24, m='petalo', seed=1):
    e = vacio(loc, padre, 'rosa', rot); g = random.Random(seed); nu, nv = 13, 11; U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    for i in range(n):
        t = ((i+.5)/n)**.8; f = i*2.39996+g.uniform(-.1, .1); w = 1.75-1.0*t; an = w*np.clip(np.sin(PI*(.10+.78*V)), 0, 1)**.55*U; ab = .10+.92*t; Ra = r*(.05+ab*np.sin(V*PI/2*(.75+.30*t))**1.1*(1-.10*U**2*(1-t))+.16*t*np.clip(V-.72, 0, 1)*3.2*t); Z = r*((1.12-.42*t)*np.sin(V*PI/2*(1-.10*t))-.42*t*np.clip(V-.66, 0, 1)*2.4*t-.07*(1-t)*U**2*V+.03*np.sin(U*5+i)*V*t)
        rejilla(Ra*np.cos(f+an), Ra*np.sin(f+an), Z, m, padre=e, name='petalo')
    for i in range(5): f = i*TAU/5+.3; v = np.linspace(0, 1, 9); u = np.linspace(-1, 1, 7); VV, UU = np.meshgrid(v, u, indexing='ij'); an = f+UU*.33*np.sin(PI*np.clip(VV*.95+.05, 0, 1)); q = r*(.25+1.0*VV); rejilla(q*np.cos(an), q*np.sin(an), r*(-.02-.18*VV+.25*VV**2+.04*UU**2), 'hoja_v', padre=e, name='sepalo')
    return e
def hojita(padre, L, loc, rot, m='hoja_v'):
    v = np.linspace(0, 1, 12); u = np.linspace(-1, 1, 7); VV, UU = np.meshgrid(v, u, indexing='ij'); return_ = rejilla(L*VV, UU*L*.27*np.sin(PI*VV**.85), L*(.16*VV-.24*VV**2)+.05*L*np.abs(UU)+.012*L*np.sin(VV*24)*np.abs(UU), m, padre=padre, name='hoja'); return_.location = loc; return_.rotation_euler = rot; return return_
def rodaja(padre, r=.40, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Rodaja de naranja seca, con la cara hacia -y."""
    e = vacio(loc, padre, 'rodaja', rot); g = .045; torno([(r*.90, -g), (r*.99, -g*.8), (r*1.02, 0), (r*.99, g*.8), (r*.90, g)], 'cascara', seg=48, padre=e, rot=(PI/2, 0, 0), mod=lambda t, z: 1+.012*math.sin(7*t)); torno([(0, -g*.55), (r*.93, -g*.6), (r*.93, g*.6), (0, g*.55)], 'albedo', seg=48, padre=e, rot=(PI/2, 0, 0)); N = 9
    for i in range(N):
        a0 = TAU*i/N+.06; a1 = TAU*(i+1)/N-.06; am = (a0+a1)/2; p = [(r*.10*math.cos(am), r*.10*math.sin(am))]+[(r*.55*math.cos(a0+.02), r*.55*math.sin(a0+.02))]+[(r*(.83+.035*math.sin(PI*k/8))*math.cos(a0+(a1-a0)*k/8), r*(.83+.035*math.sin(PI*k/8))*math.sin(a0+(a1-a0)*k/8)) for k in range(9)]+[(r*.55*math.cos(a1-.02), r*.55*math.sin(a1-.02))]; placa(p, g*2.1, 'naranja', .012, e)
    return e
def canela(padre, L=.9, r=.055, loc=(0, 0, 0), rot=(0, 0, 0)):
    a = np.linspace(0, 1, 40); pts = []
    for s in (1, -1): th = a*TAU*1.15; q = r*(1-.62*a); pts.append(np.c_[s*(r*.55)+s*(-1)*q*np.cos(th)*1.0, q*np.sin(th)])
    P = np.r_[pts[0][::-1], pts[1]]; z = np.linspace(-L/2, L/2, 6); X = np.repeat(P[:, :1], 6, 1); Y = np.repeat(P[:, 1:], 6, 1); Z = np.repeat(z[None], len(P), 0); o = rejilla(X*(1+.05*np.sin(Z*9)), Y*(1+.05*np.cos(Z*7)), Z, 'canela', padre=padre, name='canela'); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .010; o.location = loc; o.rotation_euler = rot; return o
def grano_cafe(padre, r, loc, rot):
    n, k = 13, 18; vs = []; th = np.linspace(0, PI, n); ph = np.linspace(0, TAU, k, endpoint=False); T, H_ = np.meshgrid(th, ph, indexing='ij'); X = 1.35*np.cos(T); Y = np.sin(T)*np.cos(H_); Z = np.sin(T)*np.sin(H_); Z = np.where(Z < 0, Z*.42, Z); c = np.exp(-(Y/.13)**2)*(Z < .02)*.30*np.sin(T)**.5; Z = Z+c; V = np.stack([X*r, Y*r*.95, Z*r*.85], -1).reshape(-1, 3); fs = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n-1) for j in range(k)]; o = objeto('cafe', V, fs, 'cafe', True, padre); o.location = loc; o.rotation_euler = rot; return o
def vainilla(padre, r=.40, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = vacio(loc, padre, 'flor', rot); v = np.linspace(0, 1, 14); u = np.linspace(-1, 1, 9); VV, UU = np.meshgrid(v, u, indexing='ij')
    for i in range(6): a = TAU*i/6+(.0 if i % 2 else .1); an = np.clip(np.sin(PI*VV**.8*.96+.04), 0, 1)**.7*.34*(1 if i % 2 else .85); x = r*(.06+.98*VV); y = UU*r*an; z = r*(.10+.42*VV-.52*VV**2.2)+.10*r*UU**2-(0 if i % 2 else .05*r)+.02*r*np.sin(VV*9+i); rejilla(x*np.cos(a)-y*np.sin(a), x*np.sin(a)+y*np.cos(a), z, 'petalo_b', padre=e, name='petalo')
    torno([(.03*r, 0), (.10*r, .15*r), (.16*r, .38*r), (.26*r, .52*r), (.30*r, .50*r)], 'petalo_b', seg=30, mod=lambda t, z: 1+.10*math.sin(6*t)*(z > .4*r), padre=e); esfera((0, 0, .30*r), .10*r, 'polen', seg=16, padre=e)
    return e
def adorno(x, y, z, L, contenido, lazo_=True):
    """Esfera que cuelga de su listón: el eje queda arriba para que se meza."""
    e = vacio((x, y, z+L), name='pendulo'); c = vacio((0, 0, -L), e, 'centro'); o = torno([(R*math.sin(PI*i/40), -R*math.cos(PI*i/40)) for i in range(38)], CRISTAL, seg=72, padre=c, name='vidrio'); q = vacio(padre=c)
    torno([(0, R+.02), (.145, R+.015), (.15, R-.055), (.155, R-.085), (.13, R-.09)], 'cromo', seg=40, padre=q, mod=lambda t, zz: 1+.03*math.sin(16*t)*(zz < R-.02)); torno([(.052+.012*math.cos(w), .012*math.sin(w)) for w in np.linspace(0, TAU, 9)], 'cromo', (0, 0, R+.066), 26, rot=(PI/2, 0, 0), padre=q)
    s = np.linspace(0, 1, 30); cinta(np.c_[.020*np.sin(s*3), 0*s, R+.09+(L-R-.09)*s], .055, W=(1, 0, 0), padre=q)
    if lazo_: mono(q, .21, loc=(0, -.05, R+.13), rot=(-.12, 0, 0), seed=int(x*3)+2)
    u = np.linspace(0, 1, 14); th = np.linspace(0, TAU, 48); zz = -.60*R; rr = math.sqrt((R*.965)**2-zz**2); f = ondas(4, 1.5, int(x*7)+1); UU, TT = np.meshgrid(u, th, indexing='ij'); xx, yy = rr*UU*np.cos(TT), rr*UU*np.sin(TT); rejilla(xx, yy, zz+.035*f(xx*3+yy*2)*(1-UU**3)+.04*(1-UU**2), 'nieve', padre=q); torno([(R*.965*math.sin(w), -R*.965*math.cos(w)) for w in np.linspace(0, math.acos(.60/.965*1.0) if False else math.acos(.60/.965), 14)], 'nievelisa', seg=48, padre=q)
    contenido(vacio((0, 0, zz), q)); funde(q); return e
def c_cereza(e):
    """Cerezas y frambuesas con nieve."""
    mat('cereza', '#a30714', .10, coat=1.0); mat('frambuesa', '#c21230', .30, coat=.5, sub=.0)
    for x, y, z, r, a in ((-.13, -.12, .20, .155, .3), (.17, -.06, .17, .145, -.5)):
        q = vacio((x, y, z), e, rot=(.25, a*.5, a)); torno([(0, -r*.98)]+[(r*1.04*math.sin(t)*(1-.10*math.exp(-((math.pi-t)/.35)**2)), -r*.98*math.cos(t)-(.20*r*math.exp(-((math.pi-t)/.42)**2))) for t in np.linspace(.12, PI-.04, 26)]+[(0, r*.78)], 'cereza', seg=40, padre=q)
        P = np.array([(x, y, z+r*.80), (x*.9+.01, y+.02, z+r*1.5), (x*.45+.02, y+.05, .56), (.03, .0, .74)]); t = np.linspace(0, 1, 14)[:, None]; tubo([tuple(v) for v in (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]], .010, 'hoja_v', 8, e)
    hojita(e, .34, (.03, .0, .73), (.5, .55, -.5)); hojita(e, .30, (.03, .0, .73), (-.3, .50, 3.5))
    g = random.Random(4)
    for x, y, r, inc, az in ((-.36, -.20, .085, 1.2, .4), (.38, -.22, .080, 1.35, -.5), (.02, -.36, .078, 1.1, .1)):
        q = vacio((x, y, r*.95), e, rot=(inc, 0, az))
        for i in range(46): u = 1-2*(i+.5)/46; h = math.sqrt(1-u*u); f = i*2.39996; w = .80+.20*(u+1)/2; esfera((r*w*h*math.cos(f), r*w*h*math.sin(f), r*1.18*u), r*.24, 'frambuesa', seg=10, padre=q)
def c_naranja(e):
    rodaja(e, .36, (-.13, -.10, .36), (-.12, .25, .28)); rodaja(e, .31, (.20, .10, .36), (-.05, -.3, -.42)); [canela(e, .72, .05, (.02+.10*i, -.26+.03*i, .07+.02*(i % 2)), (PI/2, 0, 1.25+.16*i)) for i in range(-1, 2)]; esfera((-.36, -.14, .05), .05, 'rojo', seg=16, padre=e); esfera((-.30, -.24, .045), .045, 'rojo', seg=16, padre=e)
def c_flor(e):
    vainilla(e, .37, (.0, -.06, .42), (.95, 0, .2)); vainilla(e, .22, (.24, -.12, .15), (.8, .5, .6)); tubo([(0, .05, .40), (.04, .14, .2), (.02, .15, -.05)], .015, 'hoja_v', padre=e); g = random.Random(5); [grano_cafe(e, .062, (g.uniform(-.38, .30), g.uniform(-.36, .02), .045), (g.uniform(-.5, .5)+(PI if g.random() < .6 else 0), g.uniform(-.3, .3), g.uniform(0, 6))) for _ in range(17)]; hojita(e, .30, (-.05, .02, .20), (0, .2, 3.4))
def c_capullo(e):
    """El botón de la rosa de la escena que sigue, visto justo como ella lo empieza: así el corte no se nota."""
    c = e.parent.parent; S = .95/2.25; q = vacio((0, -.27+1.02*S*math.sin(EL), -.03-1.02*S*math.cos(EL)), c, 'capullo', (EL, 0, 0), S); g_ = vacio(padre=q, rot=(0, 0, .50)); R0 = Rosa(); o = R0.objeto(0, petalo_mat('p_roja', '#3d0208', '#a30a19', '#d8182c', '#e0202a')); o.parent = g_; torno([(0, .125), (.10, .125), (.155, .105), (.185, .05), (.33, -.23), (.29, -.31), (0, -.35)], mat('corazon', '#4a040c', .7), seg=48, padre=g_)
    for i in range(7): a = i*TAU/7+.3; h = hoja_rosal(.30, i); h.parent = e; h.location = (.10*math.cos(a), .10+.10*math.sin(a), .03); h.rotation_euler = (0, -.12, a)
EL = math.radians(60)
XS = (0, 2.55, 5.10, 7.65); ZS = (0, .16, -.08, .10); YS = (0, .10, -.05, .05); LL = (1.55, 1.40, 1.62, 1.45)
AD = [adorno(x, y, z, L, c) for x, y, z, L, c in zip(XS, YS, ZS, LL, (c_cereza, c_naranja, c_flor, c_capullo))]
def bola(x, y, z, r, L, m):
    e = vacio((x, y, z+L), name='pendulo'); q = vacio((0, 0, -L), e); esfera((0, 0, 0), r, m, seg=64, padre=q); cil(0, 0, r-.02, .22*r, .16*r, 'cromo', .01, 28, q); s = np.linspace(0, 1, 12); cinta(np.c_[0*s, 0*s, r+.1*r+(L-r)*s], .05, W=(1, 0, 0), padre=q); funde(q); return e
BO = [bola(*b) for b in ((1.25, 1.1, .55, .26, 1.0, 'lacar'), (-1.15, .9, .5, .22, 1.0, 'lacav'), (3.75, 1.2, .30, .30, 1.2, 'laca'), (6.35, 1.0, .50, .25, 1.0, 'lacar'), (8.75, 1.1, .35, .27, 1.1, 'lacav'), (4.35, 2.0, .75, .22, .8, 'lacar'), (1.95, 2.1, -.45, .20, 2.0, 'lacav'), (7.05, 2.2, -.50, .22, 2.0, 'laca'))]
# rama de pino con nieve
RA = [rama_pino(1.7, 3), rama_pino(1.5, 4), rama_pino(1.3, 5)]; g = random.Random(8); z0 = 1.52
for i in range(46): x = -2.2+i*.27; copia(RA[i % 3], (x, .15+g.uniform(-.25, .55), z0+g.uniform(-.10, .28)), (g.uniform(-.5, .5), g.uniform(.05, .75), g.choice((0, PI))+g.uniform(-.55, .55)), g.uniform(.65, 1.0))
for i in range(16): x = -2.2+i*.78; copia(RA[i % 3], (x, g.uniform(-.55, -.15), z0+.30+g.uniform(0, .2)), (g.uniform(-.4, .4), g.uniform(.2, .8), g.choice((0, PI))+g.uniform(-.5, .5)), g.uniform(.6, .85))
CERCA = [copia(RA[i % 3], (x, -2.15, z), (r1, r2, r3), .55) for i, (x, z, r1, r2, r3) in enumerate(((1.75, .95, .2, .4, 2.7), (6.7, 1.05, .1, .5, 2.9)))]
for a in RA: esconde(a)
luces = vacio(); 
for i in range(70): x = -2.4+i*.18; esfera((x, -.16+.30*math.sin(i*1.7), z0-.02+.14*math.sin(i*.9)), .036, 'foco', seg=8, padre=luces)
funde(luces)
fondo_luces(21.0, 6.5, 3.8, -.6)
# luces y tarjetas que se reflejan en el cristal
cielo('#0c2a23', '#0c2a23', 1.0, luz=(.045, .075, .07, 1), fuerza_luz=1.0); mov = vacio()
area((-3.0, -3.4, 2.6), (0, 0, 0), 1.5, 2.6, 150, (1, .95, .90), mov); area((3.2, -2.2, .6), (0, 0, 0), .7, 2.4, 42, (1, .82, .62), mov); area((.6, 3.4, 1.6), (0, 0, .2), 3.0, 1.6, 130, (.85, 1, .95), mov); area((0, -1.0, -3.0), (0, 0, 0), 2.5, 1.2, 14, (1, .90, .80), mov)
refl = vacio(padre=mov); rr = random.Random(2)
for i in range(46): a = rr.uniform(PI*.05, PI*1.95); esfera((5.2*math.sin(a), -5.2*math.cos(a)*.9, rr.uniform(-2.2, 3.4)), rr.uniform(.05, .10), 'foco', seg=8, padre=refl)
for i in range(2):                                                                            # reflejo de ventana
    for j in range(3): x_, z_ = -3.1+.62*i, 1.05+.74*j; objeto('panel', [(x_, -3.0, z_), (x_+.56, -3.25, z_), (x_+.56, -3.25, z_+.68), (x_, -3.0, z_+.68)], [(0, 1, 2, 3)], luz_mat('ventana_r', '#fff6ec', 5.5), padre=refl)
f = funde(refl); f.visible_camera = False; f.visible_diffuse = False; f.visible_shadow = False
def paso(k, a, b): return suave5((k-a)/(b-a))
cam = Camara(46, .11); LB = area((XS[3]-.75, -1.75, ZS[3]+1.5), (XS[3], -.1, ZS[3]), .8, .8, 0, (1, .95, .92))
for k in range(K0-1, K1+2):
    t = k/FPS; x = 2.55*(paso(k, 17, 36)+paso(k, 42, 61)+paso(k, 67, 86)); v = 2.55*(paso(k+.5, 17, 36)-paso(k-.5, 17, 36)+paso(k+.5, 42, 61)-paso(k-.5, 42, 61)+paso(k+.5, 67, 86)-paso(k-.5, 67, 86)); z = np.interp(x, XS, ZS); en = sale((k+3)/22); d = 3.85-.35*en-.16*(k/104)+.9*abs(v)
    p0, m0, f0 = Vector((x-.10+.05*math.sin(t), -d, z-.10+.12*math.sin(t*.8))), Vector((x+.55*v, 0, z-.30)), d-.27; w = min(1, max(0, (k-85)/15)); w = w**2.3*(1+.0*w); reg = Vector((XS[3], YS[3]-.27, ZS[3]-.03)); DF = .95; lg = math.exp(math.log(d-.22)*(1-w)+math.log(DF)*w); q = (lg-DF)/(d-.22-DF); p1 = reg+Vector((0, -DF, 0))   # al final la cámara entra hasta el regalo de la última esfera
    cam.en(k, tuple(p1.lerp(p0, q)), tuple(reg.lerp(m0, q)), foco=f0*q+(DF-.27)*(1-q), giro=-.10*v); cam.c.dof.aperture_fstop = .11+.75*suave((k-86)/11); cam.c.dof.keyframe_insert('aperture_fstop', frame=k); LB.data.energy = 26*suave((k-78)/18); LB.data.keyframe_insert('energy', frame=k); llave(mov, k, loc=(x*.92, 0, 0))
    for i, e in enumerate(AD): a = .050*math.sin(TAU*(t-.03)/2+i*1.1)+(-.55*v if abs(x-XS[i]) < 2 else 0); llave(e, k, rot=(.02*math.sin(TAU*t/2+i), a, .30*math.sin(TAU*t/4+i*1.7)-.12 if i < 3 else -.62*(1-suave((k-58)/40))))
    for i, e in enumerate(BO): llave(e, k, rot=(0, .05*math.sin(TAU*t/2+i*2.1), 0))
rinde(A, rebotes=(6, 1, 3, 2))
