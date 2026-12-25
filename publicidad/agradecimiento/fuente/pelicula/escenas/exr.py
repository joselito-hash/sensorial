# Lectura de renders EXR (lineales, con alfa premultiplicada) y paso a sRGB.
import OpenEXR, cv2, numpy as np, sys, os
def lee_exr(p):
    c=OpenEXR.File(p).channels(); k=next(iter(c)); return np.ascontiguousarray(c[k].pixels).astype(np.float32)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
if __name__=='__main__':
    for p in sys.argv[2:]:
        a=lee_exr(p); c=a[...,:3]
        if a.shape[2]==4: c=c+(1-a[...,3:])*np.float32([.004,.018,.014])
        cv2.imwrite(sys.argv[1]+'/'+os.path.basename(p)[:-4]+'.png',(srgb(c)*255).round().astype(np.uint8)[...,::-1])
