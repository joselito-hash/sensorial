# El frasco rojo de la casa: el atomizador del video, dibujado en 2D, con la S del logo y la luna como reflejo del vidrio.
from trazos import *
def casa(R=200, ese=True, perilla=True, costillas=.34, chorro=True, remate=True):
    """Dibujo con la base en (0, 0). R es el radio del frasco."""
    r_, o = ROJO, []; osc, prof, cla = '#b30f1a', '#8a0a14', '#f0686c'; cy = -.935*R; a0 = math.acos(.935); bx = R*math.sin(a0)
    cuerpo = f'M{n(-bx)} 0A{n(R)} {n(R)} 0 1 1 {n(bx)} 0Q0 {n(.03*R)} {n(-bx)} 0Z'
    # manguera y perilla, por atrás
    if perilla:
        P = f'M{n(.20*R)} {n(-2.13*R)}C{n(.62*R)} {n(-1.86*R)} {n(.74*R)} {n(-2.62*R)} {n(1.12*R)} {n(-2.50*R)}C{n(1.36*R)} {n(-2.42*R)} {n(1.34*R)} {n(-2.20*R)} {n(1.34*R)} {n(-2.02*R)}'
        o += [raya(P, HUMO, .140*R), raya(P, CREMA, .118*R), raya(P, HUMO, .118*R, stroke_dasharray=f'{n(.012*R)} {n(.052*R)}', stroke_linecap='butt').replace('stroke-linecap="round" ', '', 1)]
        px, py = 1.34*R, -2.02*R; L, W = 1.02*R, .385*R
        o.append(f(rec(px-.085*R, py-.02*R, px+.085*R, py+.10*R, .02*R), HUMO)); py += .08*R
        huevo = f'M{n(px)} {n(py)}C{n(px+.62*W)} {n(py)} {n(px+W)} {n(py+.22*L)} {n(px+W)} {n(py+.46*L)}C{n(px+W)} {n(py+.76*L)} {n(px+.44*W)} {n(py+L)} {n(px)} {n(py+L)}C{n(px-.44*W)} {n(py+L)} {n(px-W)} {n(py+.76*L)} {n(px-W)} {n(py+.46*L)}C{n(px-W)} {n(py+.22*L)} {n(px-.62*W)} {n(py)} {n(px)} {n(py)}Z'
        t = [f(huevo, CREMA), f'<path d="{huevo}" fill="{HUMO}" opacity=".55" transform="translate({n(.17*R)} {n(.05*R)})"/>'.replace('/>', '/>')]
        malla = ''
        for i in range(-9, 10):
            x = px+i*.105*R
            for s in (-1, 1): malla += f'M{n(x-s*.42*R)} {n(py-.05*R)}Q{n(x+s*.10*R)} {n(py+.5*L)} {n(x+s*.52*R)} {n(py+L+.05*R)}'
        luz = f'<path d="{huevo}" fill="{CREMA}" transform="translate({n(-.13*R)} {n(-.02*R)})"/>'
        o.append(f(huevo, HUMO)+recorta(huevo, luz+raya(malla, '#a8989f', .011*R, opacity='.62'))); py += L
        o += [f(rec(px-.075*R, py-.03*R, px+.075*R, py+.05*R, .015*R), HUMO), bola(px, py+.115*R, .078*R, CREMA), f(rec(px-.058*R, py+.175*R, px+.058*R, py+.215*R, .012*R), HUMO)]
        y0, y1 = py+.205*R, py+.62*R; o.append(f(f'M{n(px-.05*R)} {n(y0)}L{n(px+.05*R)} {n(y0)}Q{n(px+.10*R)} {n((y0+y1)/2)} {n(px+.135*R)} {n(y1)}Q{n(px)} {n(y1+.025*R)} {n(px-.135*R)} {n(y1)}Q{n(px-.10*R)} {n((y0+y1)/2)} {n(px-.05*R)} {n(y0)}Z', CREMA)); o.append(raya(''.join(f'M{n(px+q*.045*R)} {n(y0+.03*R)}Q{n(px+q*.085*R)} {n((y0+y1)/2)} {n(px+q*.118*R)} {n(y1-.012*R)}' for q in (-.75, -.45, -.15, .15, .45, .75)), '#b9abb2', .011*R))
    # frasco
    d = [f(cuerpo, r_)]
    q = .885*R; cav = f'M{n(-.30*R)} {n(cy-.80*R)}A{n(q)} {n(q)} 0 1 0 {n(.30*R)} {n(cy-.80*R)}Z'
    d.append(f(cav, osc))
    d.append(recorta(cav, f'<rect x="{n(-R)}" y="{n(-2.2*R)}" width="{n(2*R)}" height="{n(.505*R)}" fill="{cla}" data-s="0"/><path d="M{n(-R)} {n(-1.695*R)}H{n(R)}" stroke="#ffc4c4" stroke-width="{n(.018*R)}"/>'+bola(.52*R, cy+.30*R, 1.02*q, osc, data_s=0)+f(f'M{n(R)} {n(-2*R)}V{n(.1*R)}H{n(-.2*R)}A{n(1.18*R)} {n(1.18*R)} 0 0 0 {n(.70*R)} {n(-1.75*R)}Z', prof, opacity='.72', data_s=0)))
    if costillas:
        for u in (-.86, -.66, -.42, -.14, .14, .42, .66, .86):
            rx = R*abs(u); yy = .985*R*math.sqrt(1-(u*.32)**2); s = 1 if u > 0 else 0
            x1 = u*.34*R; d.append(raya(f'M{n(x1)} {n(cy-.90*R)}C{n(u*1.28*R)} {n(cy-.55*R)} {n(u*1.28*R)} {n(cy+.55*R)} {n(x1)} {n(cy+.915*R)}', '#f59a9c' if u < 0 else '#d63b45', .020*R, opacity=n(costillas*(1 if u < 0 else .9))))
    d.append(luna_logo(-.005*R, cy+.01*R, 1.74*R, '#ff8f90', 'opacity=".55" data-s="0"'))
    o += d
    if ese: o.append(letra_s(.015*R, cy+.05*R, 1.14*R).replace('/>', ' data-s="0"/>'))
    o.append(raya(f'M{n(-.83*R)} {n(cy-.36*R)}A{n(.905*R)} {n(.905*R)} 0 0 1 {n(-.50*R)} {n(cy-.755*R)}', CREMA, .050*R, opacity='.92')); o.append(bola(-.875*R, cy-.215*R, .027*R, CREMA, opacity='.92'))
    # cabezal
    y = -1.80*R; o.append(f(camino([(-.30*R, y+.03*R), (-.10*R, y-.26*R), (.10*R, y-.26*R), (.30*R, y+.03*R)], .05*R), HUMO)); o.append(f(camino([(-.30*R, y+.03*R), (-.10*R, y-.26*R), (.01*R, y-.26*R), (-.04*R, y+.03*R)], .04*R), CREMA))
    o.append(f(rec(-.385*R, y, .385*R, y+.165*R, .055*R), HUMO)); o.append(f(rec(-.385*R, y, .17*R, y+.165*R, .055*R), CREMA))
    o.append(''.join(bola((i-4)*.082*R, y+.0825*R, .031*R, HUMO if i < 7 else '#a8989f') for i in range(9)))
    by = y-.37*R
    if chorro:
        a = math.radians(180+33); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        def can(a0, a1, w0, w1, c, r=.02): return f(camino([(ux*a0*R+vx*w0*R, by+uy*a0*R+vy*w0*R), (ux*a1*R+vx*w1*R, by+uy*a1*R+vy*w1*R), (ux*a1*R-vx*w1*R, by+uy*a1*R-vy*w1*R), (ux*a0*R-vx*w0*R, by+uy*a0*R-vy*w0*R)], r*R), c)
        o += ([can(-.36, 0, .082, .082, HUMO), can(-.40, -.31, .108, .108, '#a8989f')] if perilla else [])+[can(0, .33, .086, .074, CREMA), can(.29, .37, .104, .104, HUMO), can(.36, .68, .056, .048, CREMA), can(.64, .74, .062, .086, HUMO)]
    o += [bola(0, by, .150*R, HUMO), recorta(f'M{n(-.15*R)} {n(by)}a{n(.15*R)} {n(.15*R)} 0 1 1 {n(.30*R)} 0a{n(.15*R)} {n(.15*R)} 0 1 1 {n(-.30*R)} 0Z', bola(-.045*R, by-.02*R, .135*R, CREMA))]
    ty = by-.135*R
    if remate: o.append(f(f'M{n(-.045*R)} {n(ty+.02*R)}L{n(-.030*R)} {n(ty-.05*R)}C{n(-.13*R)} {n(ty-.13*R)} {n(-.075*R)} {n(ty-.22*R)} 0 {n(ty-.34*R)}C{n(.075*R)} {n(ty-.22*R)} {n(.13*R)} {n(ty-.13*R)} {n(.030*R)} {n(ty-.05*R)}L{n(.045*R)} {n(ty+.02*R)}Z', CREMA))
    return '<g>'+''.join(o)+'</g>'
