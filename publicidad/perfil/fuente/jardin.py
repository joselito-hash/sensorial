# El jardín de noche: fondo con los rayos de la luna del logo, mesa, frascos y plantas. De aquí salen el banner de Instagram y el fondo de TikTok.
from frascos import *
from casa import casa
MESA, MESA2 = '#3f323a', '#4a3b44'
def rayos(cx, cy, R, c, m=36, a=.25, fase=0.0, r0=0):
    o = ''
    for i in range(m):
        a0, a1 = TAU*(i-a)/m+fase, TAU*(i+a)/m+fase; o += (f'M{n(cx+r0*math.sin(a1))} {n(cy-r0*math.cos(a1))}L{n(cx+r0*math.sin(a0))} {n(cy-r0*math.cos(a0))}' if r0 else f'M{n(cx)} {n(cy)}')+f'L{n(cx+R*math.sin(a0))} {n(cy-R*math.cos(a0))}L{n(cx+R*math.sin(a1))} {n(cy-R*math.cos(a1))}Z'
    return f(o, c, data_s=f'r {n(cx)} {n(cy)} {n(R)}')
def texto(x, y, lineas, tam, inter=.98, color=CREMA, ancla='start'):
    return ''.join(f'<text x="{n(x)}" y="{n(y+i*tam*inter)}" font-family="Redonda" font-size="{n(tam)}" fill="{color}" text-anchor="{ancla}">{t}</text>' for i, t in enumerate(lineas))
def silueta(q, c): return re.sub(r'(fill|stroke)="#[0-9a-fA-F]{6}"', lambda m: f'{m.group(1)}="{c}"', q)
def sombra(x, y, w, h=None, c='#1c1619', op=.55): return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w)}" ry="{n(h or w*.13)}" fill="{c}" opacity="{op}" data-s="0"/>'
