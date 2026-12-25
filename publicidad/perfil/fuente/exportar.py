# Vuelve a sacar todas las imágenes del perfil y textos.md. Uso: python3 exportar.py [carpeta de salida]
# Necesita python3 con numpy, opencv-python-headless y Pillow (pip install), y node con Playwright (npm i playwright).
import os, sys, tempfile, cv2
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f'{AQUI}/..')
from acabado import acaba
import banner, perfil, tiktok, destacadas, portada, textos
def guarda(ruta, im):
    p = f'{SAL}/{ruta}.jpg'; os.makedirs(os.path.dirname(p), exist_ok=True); cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print(f'{ruta}.jpg', f'{im.shape[1]}x{im.shape[0]}', os.path.getsize(p)//1000, 'KB', flush=True)
mal = textos.revisa()
if mal: sys.exit('\n'.join(mal))
os.makedirs(SAL, exist_ok=True); open(f'{SAL}/textos.md', 'w', encoding='utf-8').write(textos.hoja())
with tempfile.TemporaryDirectory() as t:
    os.chdir(t)                                                                                # los dibujos intermedios se borran solos
    guarda('foto-de-perfil', acaba('perfil', perfil.foto()))
    im = acaba('banner', *banner.banner())
    for i, k in enumerate(('3-izquierda', '2-centro', '1-derecha')): guarda(f'instagram/{k}', im[:, 1080*i:1080*(i+1)])          # el número es el orden para publicar: la última publicación queda a la izquierda
    for k in destacadas.TODAS: guarda(f'instagram/destacadas/{k}', acaba('dest', destacadas.portada(k)))
    guarda('tiktok/fondo', acaba('tiktok', tiktok.fondo())); guarda('portada-del-video', portada.portada()); os.chdir(AQUI)
