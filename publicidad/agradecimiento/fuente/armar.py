# Arma los cuadros: fondo rojo, sombra, atomizador (con la perilla que se aprieta), texto, logo y bruma.
# uso: python armar.py cuadros <carpeta> <desde> <hasta>   |   python armar.py fijo <salida.png>
import sys, os, numpy as np
from PIL import Image, ImageFilter
import bruma as B, perilla_tiempo as K
FPS = 25; N = int(B.T*FPS)
AQUI = B.AQUI
N0 = 1300                                               # lado del render original
def capa(p): return np.asarray(Image.open(p).convert('RGBA').convert('RGBa'), float)
BASE = capa(f'{AQUI}/atomizador.png')
# la región de la perilla se funde con el render principal por la orilla izquierda y de arriba
gx = np.clip((np.arange(N0)/N0-.645)/.012, 0, 1); gy = np.clip((np.arange(N0)/N0-.362)/.010, 0, 1)
FUNDE = (gx[None, :]*gy[:, None])[..., None]
TEXTO = Image.open(f'{AQUI}/capa_texto.png').convert('RGBA')
PIVOTE = (.545*N0, .23*N0)
cache = {}
def fondo(k):
    """Todo menos la bruma, para el cuadro k del gesto (0 = reposo)."""
    if k in cache: return cache[k]
    a = BASE if k == 0 else BASE*(1-FUNDE)+capa(f'{AQUI}/perilla/p{k:02d}.webp')*FUNDE
    im = Image.fromarray(a.round().clip(0, 255).astype('uint8'), 'RGBa')
    if k: im = im.rotate(-K.golpe(k/FPS), resample=Image.BICUBIC, center=PIVOTE)      # se gira en grande y luego se reduce
    im = im.resize((B.AT_W, B.AT_W), Image.LANCZOS).convert('RGBA')
    lay = Image.new('RGBA', (B.W, B.H), (0, 0, 0, 0)); lay.paste(im, (B.AT_X, B.AT_Y))
    som = Image.new('L', (B.W, B.H), 0); som.paste(lay.getchannel('A'), (22, 36)); som = som.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v*.42))
    out = Image.new('RGBA', (B.W, B.H), tuple(int(c) for c in B.ROJO)+(255,))
    out.paste(Image.new('RGBA', out.size, (90, 0, 6, 255)), (0, 0), som); out.alpha_composite(lay); out.alpha_composite(TEXTO)
    cache[k] = np.asarray(out.convert('RGB'), float); return cache[k]
def gesto(i):
    """Cuadro del gesto que toca en el cuadro i de la animación."""
    for p in (B.P1, B.P2, B.P3):
        k = (i-round((p-.08)*FPS)) % N
        if 0 < k < 24: return k
    return 0
def cuadro(i, k=None):
    f = fondo(gesto(i) if k is None else k).copy(); m = B.bruma((i % N)/FPS)[..., None]; f[:1000] = f[:1000]*(1-m)+B.BLANCO*m
    return Image.fromarray(f.round().clip(0, 255).astype('uint8'))
if __name__ == '__main__':
    if sys.argv[1] == 'fijo': cuadro(0, 0).save(sys.argv[2], optimize=True)
    else:
        d, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(d, exist_ok=True)
        for i in range(a, b): cuadro(i).save(f'{d}/f{i:03d}.png', compress_level=1)
