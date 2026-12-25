# Papeles estampados para el interior de las cajas.
import cv2, numpy as np
C=dict(rojo=(0xc8,0x12,0x1d),rojo2=(0x9c,0x0f,0x19),verde=(0x1f,0x5a,0x45),verde2=(0x2c,0x74,0x5b),verde3=(0x10,0x3a,0x2d),blanco=(0xf7,0xf0,0xea),rosa=(0xef,0xa6,0xae))
def lienzo(c,w=1024,h=1024): return np.full((h,w,3),C[c],np.uint8)
def guarda(n,a): cv2.imwrite(f'pat_{n}.png',cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)[...,::-1])
a=lienzo('blanco'); 
for i in range(0,1024,128): a[:,i:i+64]=C['rojo']
guarda('rayas',a)
a=lienzo('verde')
for j in range(8):
    for i in range(8): cv2.circle(a,(int(64+128*i+(64 if j%2 else 0))%1024,64+128*j),21,C['blanco'],-1,cv2.LINE_AA)
guarda('puntos',a)
a=lienzo('rojo')
def estrella(a,x,y,r,c,n=5): p=np.array([[x+(r if k%2==0 else r*.42)*np.sin(k*np.pi/n),y-(r if k%2==0 else r*.42)*np.cos(k*np.pi/n)] for k in range(2*n)],np.int32); cv2.fillPoly(a,[p],c,cv2.LINE_AA)
for j in range(5):
    for i in range(5): estrella(a,int(102+205*i+(102 if j%2 else 0))%1024,102+205*j,44,C['blanco']); 
guarda('estrellas',a)
a=lienzo('blanco')                                                                             # pinitos
for j in range(4):
    for i in range(5):
        x=int(102+205*i+(102 if j%2 else 0))%1024; y=200+256*j; c=C['verde'] if (i+j)%3 else C['rojo']
        for k in range(3): r=62-15*k; yy=y-44*k; cv2.fillPoly(a,[np.array([[x-r,yy],[x+r,yy],[x,yy-72]],np.int32)],c,cv2.LINE_AA)
        cv2.rectangle(a,(x-7,y),(x+7,y+18),C['rojo2'],-1)
guarda('pinitos',a)
