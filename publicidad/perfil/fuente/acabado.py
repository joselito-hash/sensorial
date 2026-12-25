# Sombreado con grano, como de cartel impreso: cada figura se oscurece hacia abajo a la derecha y se aclara hacia arriba a la izquierda, con puntitos en lugar de degradado liso.
# En los dibujos, data-s dice qué hacer con cada figura: "0" no lleva grano, "n" es plana y "r x y radio" recibe la luz de la luna desde ese punto.
import re, subprocess, os
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__))
DEG = '<linearGradient id="sg" x1="0.10" y1="0" x2="0.90" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".34" stop-color="#8c8c8c"/><stop offset=".46" stop-color="#808080"/><stop offset=".62" stop-color="#707070"/><stop offset="1" stop-color="#000000"/></linearGradient>'
def mapa(svg):
    """El mismo dibujo, pero con luz y sombra en grises: 128 es sin cambio."""
    defs = [DEG]
    def cambia(m):
        s = m.group(0); d = re.search(r'data-s="([^"]*)"', s)
        if d and d.group(1) == '0': return ''
        if d and d.group(1) == 'n': return re.sub(r'fill="#[0-9a-fA-F]{6}"', 'fill="#808080"', s)
        if d and d.group(1)[0] == 'r':
            _, x, y, r = d.group(1).split(); i = f'lu{len(defs)}'; defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{r}"><stop offset="0" stop-color="#cccccc"/><stop offset=".10" stop-color="#c0c0c0"/><stop offset=".36" stop-color="#9c9c9c"/><stop offset=".56" stop-color="#808080"/></radialGradient>')
            return re.sub(r'fill="#[0-9a-fA-F]{6}"', f'fill="url(#{i})"', s)
        s = re.sub(r'fill="#[0-9a-fA-F]{6}"', 'fill="url(#sg)"', s); return re.sub(r'stroke="#[0-9a-fA-F]{6}"', 'stroke="#808080" stroke-opacity="0"', s)
    svg = re.sub(r'<(?:path|circle|ellipse|rect|g)\b[^>]*>', lambda m: m.group(0) if 'clip-path' in m.group(0) or 'clipPath' in m.group(0) else cambia(m), svg)
    svg = re.sub(r'(<clipPath[^>]*>)(.*?)(</clipPath>)', lambda m: m.group(1)+re.sub(r'fill="[^"]*"', '', m.group(2))+m.group(3), svg)
    return re.sub(r'(<svg[^>]*>)', lambda m: m.group(1)+'<defs>'+''.join(defs)+'</defs>', svg, count=1)
def saca(pares, esc=1):
    A = []
    for o, s in pares: A += [o, s, str(esc)]
    subprocess.run(['node', f'{AQUI}/saca.js', *A], check=True, stdout=subprocess.DEVNULL)
def grano(h, w, seed=7, b=.55):
    N = np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32); N = cv2.GaussianBlur(N, (0, 0), b); return N/N.std()
def acaba(nombre, arte, letras=None, esc=1, oscuro=.62, claro=.55, seed=7, fondo=True):
    """arte y letras son SVG completos; regresa la imagen BGR ya terminada."""
    for k, s in (('a', arte), ('m', mapa(arte)), ('l', letras)):
        if s: open(f'{nombre}_{k}.svg', 'w').write(s)
    saca([(f'{nombre}_{k}.png', f'{nombre}_{k}.svg') for k in 'aml' if k != 'l' or letras], esc)
    a = cv2.imread(f'{nombre}_a.png').astype(np.float32)/255; m = cv2.imread(f'{nombre}_m.png', 0).astype(np.float32)/255; h, w = m.shape; N = grano(h, w, seed)
    d, l = np.clip((.5-m)*2, 0, 1), np.clip((m-.5)*2, 0, 1); suav = lambda x: np.clip(.5+x*.8, 0, 1)
    D = suav((d-.66)*2.9+N*.85)*np.clip(d*8, 0, 1); L = suav((l-.70)*2.9+cv2.flip(N, 1)*.85)*np.clip(l*8, 0, 1)
    c = a*(1-a); b = a-oscuro*D[..., None]*c-.085*D[..., None]*a*np.float32([.55, 1.0, .75]); b = b+claro*L[..., None]*c     # la sombra y la luz son del mismo color de cada pieza
    b = b*(1+.008*N[..., None])                                                                # papel
    if letras: t = cv2.imread(f'{nombre}_l.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/255; al = t[..., 3:]; b = b*(1-al)+t[..., :3]*al
    return (np.clip(b, 0, 1)*255).round().astype(np.uint8)
