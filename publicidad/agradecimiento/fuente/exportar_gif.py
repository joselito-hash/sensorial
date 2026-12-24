# Convierte los cuadros a GIF con una sola paleta de 256 colores (el rojo del fondo queda exacto, sin ruido).
# uso: python exportar_gif.py <carpeta de cuadros> <salida.gif> <ancho> <paso> <lossy>
import sys, os, glob, subprocess, shutil, numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
src, out, W, paso, lossy = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
fs = sorted(glob.glob(f'{src}/f*.png'))[::paso]; H = round(W*1920/1080)
def lin(a): a = a/255.; return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
def lab(rgb):
    L = lin(rgb.astype(float)) @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])
    L = np.cbrt(L); return L @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])
def inv(L):
    l = L @ np.array([[1, 1, 1], [.3963377774, -.1055613458, -.0894841775], [.2158037573, -.0638541728, -1.2914855480]])
    r = (l**3) @ np.array([[4.0767416621, -1.2684380046, -.0041960863], [-3.3077115913, 2.6097574011, -.7034186147], [.2309699292, -.3413193965, 1.7076147010]])
    r = np.clip(r, 0, 1); return (255*np.where(r <= .0031308, 12.92*r, 1.055*r**(1/2.4)-.055)).round().astype('uint8')
rng = np.random.default_rng(3); rojo = np.array([0xd7, 0x14, 0x1f], 'uint8')
# la sombra lleva sus propios tonos, de 2 en 2, para que se apague sin escalones
eje = np.array([90, 0, 6])-rojo.astype(float); rampa = np.array([rojo+eje*(2*i/125) for i in range(1, 28)]).round().astype('uint8')
def en_sombra(p):
    d = p.astype(float)-rojo; k = np.clip(d @ eje/(eje @ eje), 0, .45); return np.abs(d-k[:, None]*eje).max(1) < 2.2
im = [np.asarray(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS)) for f in fs]
m = []
for a in im[::max(1, len(im)//24)]:
    p = a.reshape(-1, 3); p = p[(np.abs(p.astype(int)-rojo).sum(1) > 6) & ~en_sombra(p)]; m.append(p[rng.choice(len(p), min(9000, len(p)), replace=False)])
m = np.vstack(m); q = np.unique(m//3*3, axis=0); q = np.vstack([q[rng.choice(len(q), min(26000, len(q)), replace=False)], m[rng.choice(len(m), 40000)]])  # colores raros + colores frecuentes
c, _ = kmeans2(lab(q), 226, iter=24, minit='++', seed=5); c = c[~np.isnan(c).any(1)]
pal = np.unique(np.vstack([rojo[None], rampa, inv(c), [[0xfb, 0xf6, 0xf2]]])[:256], axis=0); i0 = int(np.where((pal == rojo).all(1))[0][0]); pal[[0, i0]] = pal[[i0, 0]]
tree = cKDTree(lab(pal)); tmp = out+'.tmp'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
flat = np.zeros(768, 'uint8'); flat[:len(pal)*3] = pal.ravel(); lut = {}
for k, a in enumerate(im):
    key = a.reshape(-1, 3).astype(np.int64) @ np.array([65536, 256, 1]); u, inv_ = np.unique(key, return_inverse=True)
    uc = np.c_[u >> 16, (u >> 8) & 255, u & 255]; idx = tree.query(lab(uc))[1].astype('uint8'); g = Image.fromarray(idx[inv_].reshape(H, W), 'P'); g.putpalette(flat.tobytes()); g.save(f'{tmp}/g{k:03d}.gif')
dl = 4*paso
subprocess.run(['gifsicle', '--no-warnings', '--careful', f'--delay={dl}', '--loopcount=0', '-O3']+([f'--lossy={lossy}'] if lossy else [])+sorted(glob.glob(f'{tmp}/g*.gif'))+['-o', out], check=True)
shutil.rmtree(tmp); print(os.path.basename(out), len(im), 'cuadros', len(pal), 'colores', round(os.path.getsize(out)/1e6, 2), 'MB')
