# Herramientas de pantalla: nieve con sprites, brillo de luces, paso de render a pantalla.
import numpy as np, cv2, math, os
from exr import lee_exr, srgb
W, H, FPS = 1080, 1920, 25; AQUI = os.path.dirname(os.path.abspath(__file__)); BLANCO = np.float32([251, 246, 242])
RAD = np.array([.45, .65, .95, 1.35, 1.9, 2.7, 3.8, 5.4, 7.6, 10.6, 15, 21, 29])
def _sp(r):
    b = max(.9, r*.55) if r < 6 else r*.9; n = int(math.ceil(r+b+1)); g = np.arange(-n, n+1); d = np.hypot(*np.meshgrid(g, g)); return np.clip((r+b/2-d)/b, 0, 1).astype(np.float32)
SPR = [_sp(r) for r in RAD]
def copia_puntos(x, y, r, a, w=W, h=H):
    """Cobertura 0-1 de muchos puntos redondos con posición subpíxel."""
    out = np.zeros((h, w), np.float32); ok = (r > .2) & (a > .01) & (x > 1) & (x < w-3) & (y > 1) & (y < h-3); x, y, r, a = x[ok], y[ok], r[ok], a[ok]
    if not len(x): return out
    q = np.abs(np.log(r)[:, None]-np.log(RAD)).argmin(1)
    for i in np.unique(q):
        m = q == i; X, Y = x[m]-.5, y[m]-.5; al = a[m]*np.minimum(1.25, (r[m]/RAD[i])**2); x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X-x0, Y-y0; g = np.zeros(h*w)
        for dx, dy, w_ in ((0, 0, (1-fx)*(1-fy)), (1, 0, fx*(1-fy)), (0, 1, (1-fx)*fy), (1, 1, fx*fy)): g += np.bincount((y0+dy)*w+x0+dx, w_*al, minlength=h*w)
        l = cv2.filter2D(g.reshape(h, w).astype(np.float32), -1, SPR[i], borderType=cv2.BORDER_CONSTANT); out = 1-(1-out)*(1-np.minimum(l, 1))
    return out
def sube(a):
    """Agranda un render al tamaño final."""
    return a if a.shape[0] == H else cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
def halo(L, f=1.0):
    """Brillo suave alrededor de las luces encendidas (lineal)."""
    s = cv2.resize(np.clip(L-1.0, 0, 5), (W//4, H//4), interpolation=cv2.INTER_AREA); return cv2.resize((.10*cv2.GaussianBlur(s, (0, 0), 4)+.10*cv2.GaussianBlur(s, (0, 0), 14))*f, (W, H), interpolation=cv2.INTER_LINEAR)
def pantalla8(L, nitidez=.35):
    """De luz lineal a RGB 0-255, con un poco de nitidez."""
    a = srgb(L).astype(np.float32)*255
    if nitidez: a += nitidez*(a-cv2.GaussianBlur(a, (0, 0), 1.3))
    return np.clip(a, 0, 255)
def encima(out, m, col=BLANCO): m = m[..., None]; out *= 1-m; out += col*m; return out
def guarda(p, a, comp=1): cv2.imwrite(p, np.clip(a, 0, 255).round().astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, comp])
