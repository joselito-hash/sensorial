# Fondo de luces desenfocadas (textura): bokeh_noche.png
import numpy as np, cv2
def discos(W,H,n,rmin,rmax,sem,fondo,tonos,fuerza=(.25,.9),franja=None):
    g=np.random.default_rng(sem); y,x=np.mgrid[0:H,0:W].astype(np.float32); im=np.zeros((H,W,3),np.float32); v=(y/H)[...,None]; im+=np.float32(fondo[0])*(1-v)+np.float32(fondo[1])*v
    for i in range(n):
        r=g.uniform(rmin,rmax)*(1.0 if g.random()<.7 else .6); cx=g.uniform(-r,W+r); cy=g.uniform(-r,H+r) if franja is None else g.normal(franja[0],franja[1])*H; f=g.uniform(*fuerza)*(.55 if r>rmax*.75 else 1); c=np.float32(tonos[g.choice(len(tonos),p=[.62,.20,.18][:len(tonos)] if len(tonos)==3 else None)])
        x0,x1,y0,y1=int(max(0,cx-r-6)),int(min(W,cx+r+6)),int(max(0,cy-r-6)),int(min(H,cy+r+6))
        if x1<=x0 or y1<=y0: continue
        d=np.hypot(x[y0:y1,x0:x1]-cx,y[y0:y1,x0:x1]-cy); a=np.clip((r-d)/(r*.05+1.5)+.5,0,1)*(.72+.28*np.clip(d/r,0,1)**6)*f; im[y0:y1,x0:x1]+=c*a[...,None]
    return im
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
if __name__=='__main__':
    im=discos(4096,1800,170,34,112,4,((.003,.016,.012),(.006,.026,.020)),((1.0,.56,.20),(.80,.05,.05),(1.0,.86,.66)),(.10,.62)); cv2.imwrite('bokeh_noche.png',(srgb(im)*255).round().astype(np.uint8)[...,::-1])
