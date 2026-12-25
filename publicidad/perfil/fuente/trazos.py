# Trazos y colores que comparten todos los dibujos del perfil de Sensorial. Los colores de cada familia son los mismos de la página (styles.css).
import math, re, os
AQUI = os.path.dirname(os.path.abspath(__file__)); PI = math.pi
NOCHE, NOCHE2, CIRUELA, CREMA, HUMO, ROJO = '#221c20', '#2a2327', '#332a30', '#f7f2f4', '#cbbfc6', '#d7141f'
FAM = dict(frescos='#9acde8', dulces='#f4aabe', amaderados='#a7d1b8', orientales='#eac28f', acuaticos='#8edbcf', aromaticos='#c3d68f', florales='#d9b4ec', frutales='#f6b394')
def rgb(h): return [int(h[i:i+2], 16) for i in (1, 3, 5)]
def hx(v): return '#'+''.join(f'{max(0, min(255, round(c))):02x}' for c in v)
def mez(a, b, t): return hx([p+(q-p)*t for p, q in zip(rgb(a), rgb(b))])                        # mezcla de a hacia b
def por(a, b=None): b = b or a; return hx([p*q/255 for p, q in zip(rgb(a), rgb(b))])             # tinta encima de tinta
def n(v): s = f'{v:.2f}'.rstrip('0').rstrip('.'); return '0' if s in ('-0', '') else s
_id = [0]
def uid(p='c'): _id[0] += 1; return f'{p}{_id[0]}'

_logo = re.findall(r'<path[^>]*?\sd="([^"]+)"', open(f'{AQUI}/logo.svg', encoding='utf-8').read(), flags=re.S)
S_LOGO, LUNA_LOGO = (' '.join(_logo[i].split()) for i in (0, 1))
def letra_s(x, y, alto, color=CREMA):
    """La S del logo, centrada en (x, y)."""
    k = alto/173; return f'<path d="{S_LOGO}" fill="{color}" transform="translate({n(x)} {n(y)}) scale({k:.4f}) translate(-190.5 -443.5)"/>'
def luna_logo(x, y, alto, color=CREMA, extra=''):
    """La luna del logo, centrada en su círculo."""
    k = alto/116; return f'<path d="{LUNA_LOGO}" fill="{color}" {extra} transform="translate({n(x)} {n(y)}) scale({k:.4f}) translate(-516 -317)"/>'
def logo(x, y, ancho, color=CREMA):
    """El logotipo completo con su esquina superior izquierda en (x, y)."""
    k = ancho/827; return f'<g transform="translate({n(x)} {n(y)}) scale({k:.4f}) translate(-112 -154)" fill="{color}">'+''.join(f'<path d="{" ".join(d.split())}"/>' for d in _logo)+'</g>'

def camino(P, r=0, cierra=True):
    """Polígono con esquinas redondas. Cada punto puede traer su propio radio: (x, y, r)."""
    P = [(p[0], p[1], p[2] if len(p) > 2 else r) for p in P]; m = len(P); o = []
    for i, (x, y, q) in enumerate(P):
        (ax, ay, _), (bx, by, _) = P[i-1], P[(i+1) % m]; u, v = (ax-x, ay-y), (bx-x, by-y); lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1; u, v = (u[0]/lu, u[1]/lu), (v[0]/lv, v[1]/lv)
        c = max(-1, min(1, u[0]*v[0]+u[1]*v[1])); a = math.acos(c)
        if q <= 0 or a > PI-1e-3 or a < 1e-3: o.append(('L', x, y)); continue
        t = min(q/math.tan(a/2), .5*lu, .5*lv); e = t*math.tan(a/2); s = 1 if (x-ax)*(by-y)-(y-ay)*(bx-x) > 0 else 0
        o.append(('L', x+u[0]*t, y+u[1]*t)); o.append(('A', e, s, x+v[0]*t, y+v[1]*t))
    d = ''
    for i, q in enumerate(o):
        if q[0] == 'L': d += f'{"M" if i == 0 else "L"}{n(q[1])} {n(q[2])}'
        else: d += f'A{n(q[1])} {n(q[1])} 0 0 {q[2]} {n(q[3])} {n(q[4])}'
    return d+('Z' if cierra else '')
def rec(x0, y0, x1, y1, r=0): return camino([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)
def f(d, color, **k): return f'<path d="{d}" fill="{color}"'+''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())+'/>'
def raya(d, color, ancho, **k): return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{n(ancho)}" stroke-linecap="round" stroke-linejoin="round"'+''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())+'/>'
def bola(x, y, r, color, **k): return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{color}"'+''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())+'/>'
def recorta(d, dentro): i = uid(); return f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{dentro}</g>'
def pon(x, y, que, esc=1.0, giro=0.0, espejo=False): return f'<g transform="translate({n(x)} {n(y)}) rotate({n(giro)}) scale({n(-esc if espejo else esc)} {n(esc)})">{que}</g>'
def hoja(w, h, dentro, fondo=None): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+(f'<rect width="{w}" height="{h}" fill="{fondo}"/>' if fondo else '')+dentro+'</svg>'
