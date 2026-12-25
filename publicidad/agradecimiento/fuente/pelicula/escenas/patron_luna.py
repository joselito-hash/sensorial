# Papel de regalo de la casa: lunas, frasquitos y destellos sobre verde. La loseta se repite sin que se note la unión.
import cv2, numpy as np, math
N = 2048; S = 8; C = dict(verde=(0x1b, 0x55, 0x43), claro=(0x2a, 0x6d, 0x57), crema=(0xf8, 0xf1, 0xeb), rosa=(0xf0, 0xa9, 0xb0)); a = np.full((N, N, 3), C['verde'], np.uint8)
def poli(P, c):
    for dx in (-N, 0, N):
        for dy in (-N, 0, N): cv2.fillPoly(a, [np.round((np.asarray(P)+[dx, dy])*S).astype(np.int32)], C[c], cv2.LINE_AA, 3)
def gira(P, x, y, an, e=1.0): P = np.asarray(P, float)*e; c, s = math.cos(an), math.sin(an); return np.c_[P[:, 0]*c-P[:, 1]*s+x, P[:, 0]*s+P[:, 1]*c+y]
def luna(x, y, r, an, c='crema'):
    t = np.linspace(math.radians(62), math.radians(298), 60); A = np.c_[np.cos(t), np.sin(t)]*r; d = .46*r; q = math.hypot(A[0, 0]-d, A[0, 1]); s = np.linspace(math.atan2(A[-1, 1], A[-1, 0]-d), math.atan2(A[0, 1], A[0, 0]-d)-2*math.pi, 60); poli(gira(np.r_[A, np.c_[d+q*np.cos(s), q*np.sin(s)]], x, y, an), c)
def destello(x, y, r, c='crema', an=0): poli(gira([[0+(r if k % 2 == 0 else r*.30)*math.sin(k*math.pi/4)*(1 if k % 4 == 0 or k % 2 else .72), -(r if k % 2 == 0 else r*.30)*math.cos(k*math.pi/4)] for k in range(8)], x, y, an), c)
def redondo(w, h, r, x0=0, y0=0):
    P = []
    for cx, cy, a0 in ((w/2-r, -h/2+r, -90), (w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180)): P += [[x0+cx+r*math.cos(math.radians(a0+q)), y0+cy+r*math.sin(math.radians(a0+q))] for q in range(0, 91, 10)]
    return np.array(P)
def frasco(x, y, e, an, c, d): [poli(gira(P, x, y, an, e), q) for P, q in ((redondo(150, 170, 38, 0, 40), c), (redondo(44, 40, 6, 0, -58), c), (redondo(74, 62, 14, 0, -104), d), (redondo(86, 66, 10, 0, 52), 'verde'))]; luna(*gira([[0, 52]], x, y, an, e)[0], 24*e, an+.5, c)
def punto(x, y, r, c): poli([[x+r*math.cos(q), y+r*math.sin(q)] for q in np.linspace(0, 2*math.pi, 28)], c)
for x, y, r, an, c in ((430, 470, 128, .5, 'crema'), (1454, 1494, 128, -.4, 'rosa')): luna(x, y, r, an, c)
for x, y, an, c, d in ((1454, 500, .16, 'crema', 'rosa'), (430, 1510, -.18, 'rosa', 'crema')): frasco(x, y, 1.12, an, c, d)
for x, y, r, c in ((942, 250, 112, 'rosa'), (1966, 760, 104, 'crema'), (942, 1274, 104, 'crema'), (1966, 1784, 112, 'rosa'), (940, 790, 62, 'crema'), (1964, 1290, 60, 'rosa'), (940, 1790, 62, 'crema'), (1964, 262, 60, 'crema')): destello(x, y, r, c)
for x, y in ((160, 200), (690, 180), (720, 660), (170, 760), (1200, 210), (1720, 250), (1740, 760), (1190, 740), (160, 1230), (700, 1220), (720, 1730), (170, 1790), (1190, 1230), (1720, 1250), (1740, 1760), (1200, 1780), (430, 960), (1454, 970), (430, 1990), (1454, 1990)): punto(x, y, 15, 'claro' if (x+y) % 3 else 'crema')
cv2.imwrite('pat_luna.png', cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1])
