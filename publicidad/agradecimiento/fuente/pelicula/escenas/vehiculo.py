# El letrero de la tienda en relieve y el camioncito de juguete que reparte (forma propia).
from piezas import *
import re
def svg_curvas(ruta):
    t = open(ruta).read(); vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', t).group(1).split()]; letras = []
    for d in re.findall(r'\sd="([^"]+)"', t):
        tk = re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?', d); i = 0; subs = []; cur = None; cmd = None
        while i < len(tk):
            if tk[i].isalpha(): cmd = tk[i]; i += 1
            if cmd in 'zZ': continue
            n = {'M': 2, 'L': 2, 'C': 6}[cmd]; v = [float(q) for q in tk[i:i+n]]; i += n
            if cmd == 'M': cur = [[v, v, v]]; subs.append(cur); cmd = 'L'
            elif cmd == 'L': cur.append([v, v, v])
            else: cur[-1][2] = v[:2]; cur.append([v[2:4], v[4:6], v[4:6]])
        letras.append(subs)
    return vb, letras
def letrero(ancho, m, grosor=.02, bisel=.005, padre=None, loc=(0, 0, 0), rot=(PI/2, 0, 0), name='letrero'):
    """"Sensorial" con las letras del logo, en relieve."""
    vb, letras = svg_curvas(f'{AQUI}/letrero.svg'); k = ancho/vb[2]; e = vacio(loc, padre, name, rot)
    for subs in letras:
        c = bpy.data.curves.new('letra', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = grosor; c.bevel_depth = bisel; c.bevel_resolution = 1; c.resolution_u = 5
        for sp in subs:
            P = [list(q) for q in sp]
            if math.dist(P[0][1], P[-1][1]) < 1e-3: P[0] = [P[-1][0], P[0][1], P[0][2]]; P = P[:-1]
            if len(P) < 3: continue
            b = c.splines.new('BEZIER'); b.bezier_points.add(len(P)-1); b.use_cyclic_u = True
            for q, (h1, p, h2) in zip(b.bezier_points, P):
                f = lambda v: ((v[0]-vb[0]-vb[2]/2)*k, -(v[1]-vb[1]-vb[3]/2)*k, 0); q.handle_left_type = q.handle_right_type = 'FREE'; q.co = f(p); q.handle_left = f(h1); q.handle_right = f(h2)
        o = bpy.data.objects.new('letra', c); raiz.objects.link(o); c.materials.append(M(m) if isinstance(m, str) else m); o.parent = e
    return e
def llanta(padre, x, y, z, R=.36, a=.24, lado=-1):
    e = vacio((x, y, z), padre, 'llanta'); q = vacio(padre=e, rot=(PI/2, 0, 0)); torno([(R*.55, -a/2), (R*.86, -a/2), (R*.97, -a*.36), (R, -a*.18), (R, a*.18), (R*.97, a*.36), (R*.86, a/2), (R*.55, a/2)], 'goma', seg=40, padre=q)
    for s in (-1, 1): torno([(R*.60, s*(a/2-.004)), (R*.62, s*(a/2+.012)), (R*.76, s*(a/2+.012)), (R*.78, s*(a/2-.004))], 'blanco', seg=40, padre=q); torno([(0, s*(a/2+.045)), (R*.16, s*(a/2+.040)), (R*.22, s*(a/2+.012)), (R*.50, s*(a/2+.016)), (R*.60, s*(a/2+.004)), (R*.58, 0)][::s], 'cromo', seg=40, padre=q); [esfera((R*.37*math.cos(j*TAU/5), R*.37*math.sin(j*TAU/5), s*(a/2+.018)), R*.055, 'rojo2', seg=10, padre=q) for j in range(5)]
    funde(q); return e
def camion(padre=None, loc=(0, 0, 0), rot=(0, 0, 0), regalos=True):
    """Mira hacia +x. Devuelve (eje, carrocería que rebota, llantas, regalos del techo, tapa)."""
    e = vacio(loc, padre, 'camion', rot); c = vacio(padre=e, name='carroceria'); q = vacio(padre=c); Y = .74
    mat('rojoc', '#c5101c', .22, coat=.8); mat('vidriera', (.015, .035, .03, 1), .06, coat=1.0); mat('faro', '#fff3dc', .1, coat=1)
    # caja de carga, envuelta como regalo: listón blanco y moño en el techo
    caja(-1.95, .42, -Y, Y, .50, 2.00, 'rojoc', .07, q, 4); caja(-1.97, .44, -Y-.012, Y+.012, .78, .90, 'laca', .008, q)
    caja(-1.97, .44, -.13, .13, .55, 1.99, 'laca', .02, q); tapa = vacio((-1.97, 0, 2.0), c, 'tapa'); qt = vacio((1.97, 0, -2.0), tapa); caja(-2.00, .47, -Y-.05, Y+.05, 1.985, 2.135, 'rojoc', .06, qt, 4); caja(-2.012, .482, -.13, .13, 1.98, 2.15, 'laca', .02, qt)
    for s in (-1, 1): letrero(1.92, 'laca', .010, .005, q, (-.765, s*(Y+.006), 1.50), (PI/2, 0, 0 if s < 0 else PI))
    # cabina redondita
    P = [(.46, .50), (1.86, .50), (1.95, .60), (1.97, .82), (1.94, 1.00), (1.86, 1.10), (1.70, 1.155), (1.42, 1.18), (1.30, 1.24), (1.13, 1.72), (1.05, 1.82), (.92, 1.86), (.46, 1.86)]; placa(P, 1.36, 'rojoc', .06, q)
    for s in (-1, 1):
        placa([(.60, 1.23), (1.20, 1.23), (1.045, 1.66), (.60, 1.66)], .02, 'cromo', .005, q, (0, s*.690, 0)); placa([(.635, 1.262), (1.155, 1.262), (1.02, 1.628), (.635, 1.628)], .03, 'vidriera', .004, q, (0, s*.692, 0))
        caja(.545, .555, s*.68, s*.688, .62, 1.72, 'rojo2', 0, q); caja(1.205, 1.215, s*.68, s*.688, .62, 1.18, 'rojo2', 0, q); caja(.64, .78, s*.690, s*.712, 1.08, 1.11, 'cromo', .01, q)
        esfera((1.93, s*.47, .86), .150, 'cromo', (.55, 1, 1), 28, q); esfera((1.965, s*.47, .86), .118, 'faro', (.55, 1, 1), 24, q)
    v = vacio((1.232, 0, 1.475), q, rot=(0, -.335, 0)); caja(-.012, .012, -.55, .55, -.215, .215, 'cromo', .008, v); caja(-.012, .020, -.52, .52, -.19, .19, 'vidriera', .006, v); caja(.0, .026, -.012, .012, -.19, .19, 'cromo', 0, v)
    for i in range(7): caja(1.955, 1.985, -.30+i*.10-.018, -.30+i*.10+.018, .66, 1.0, 'cromo', .010, q)
    tubo([(1.90, -.80, .52), (2.03, -.66, .52), (2.07, -.35, .52), (2.07, .35, .52), (2.03, .66, .52), (1.90, .80, .52)], .055, 'cromo', 12, q); tubo([(-1.96, -.72, .52), (-2.02, -.55, .52), (-2.02, .55, .52), (-1.96, .72, .52)], .045, 'cromo', 10, q)
    for x in (-1.22, 1.34):                                                                   # salpicaderas
        for s in (-1, 1):
            n, k = 26, 9; t = np.linspace(-.10, PI+.10, n); w = np.linspace(-1, 1, k); T, V = np.meshgrid(t, w, indexing='ij'); R = .455+.045*np.sqrt(np.clip(1-V**2, 0, 1)); rejilla(x+R*np.cos(T)*1.04, s*(.66+.135*V), .40+R*np.sin(T), 'rojoc', padre=q)
    caja(-.70, .85, -.70, .70, .36, .54, 'rojo2', .03, q); caja(-1.9, 1.85, -.55, .55, .34, .52, 'goma', .03, q)
    gorro(.44, 1.10, -.66, .66, 1.855, .10, 4, .02, q); gorro(-1.97, .44, -Y-.02, -.16, 2.128, .09, 5, .03, qt, 26); gorro(-1.97, .44, .16, Y+.02, 2.128, .09, 6, .03, qt, 26); funde(qt, 'tapa')
    funde(q, 'carroceria'); mo = vacio((1.21, 0, .30), tapa, 'mono_techo', (-.62, 0, .55)); mono(mo, .66, 'laca', (0, 0, 0), (0, 0, 0), dobles=True, seed=4, colas=(.75, .7)); funde(mo)
    L = [llanta(e, x, s*.63, .36, lado=s) for x in (-1.22, 1.34) for s in (-1, 1)]; R = []
    if regalos:
        for x, y, z, w, h, m, l in ((.66, .30, 1.91, .40, .32, 'papelv', 'saten'), (.90, -.26, 1.91, .34, .26, 'papel', 'saten'), (.60, -.22, 1.91, .28, .38, 'papelv', 'laca')): g_, _ = regalo(w, w, h, m, l, c, loc=(x, y, z), rot=(0, 0, x*2)); funde(g_); R.append((g_, z))
    return e, c, L, R, tapa
def anda(L, R, k, x, bote=0.0, r=.36):
    """Gira las llantas según lo avanzado y hace brincar los regalos del techo."""
    for l in L: llave(l, k, rot=(0, x/r, 0))
    for i, (g_, z) in enumerate(R): g_.location.z = z+max(0, bote)*(1+.25*math.sin(i*2.1)); g_.keyframe_insert('location', frame=k)
if __name__ == '__main__':
    A = argumentos(); e, c, L, R, T = camion(rot=(0, 0, 0)); objeto('piso', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], 'nieve'); cielo('#dfeae5', '#c4d9d0', 1.0, luz=(.80, .92, .90, 1), fuerza_luz=.75); area((-5, -7, 9), (0, 0, 1), 4, 4, 1500, (1, .95, .88)); cam = Camara(50, 4)
    for k, a in enumerate((0, .75, -.75, 2.6)): cam.en(k, (9.5*math.sin(a), -9.5*math.cos(a), 2.6), (0, 0, 1.25))
    rinde(A)
