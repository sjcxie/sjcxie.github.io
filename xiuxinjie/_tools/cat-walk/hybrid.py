import sys; sys.argv=['x']
import numpy as np, cv2
from PIL import Image
import hires as Hh
from deco import headoff
Hh.WARP=False; Hh.SWAPHEAD=False
K,P=Hh.K,Hh.P
src=np.array(Image.open('old-cat-wa.png').convert('RGBA')).astype(np.float32)/255
H0,W0=src.shape[:2]; OUTH=H0+8
yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# body = original painting with its four legs faded out below the belly
CUTS=[(25,190,352),(190,272,382),(335,472,388),(515,605,372)]
BAND=14
bal=src[...,3].copy()
for x0,x1,c in CUTS:
    win=sm(x0-6,x0+6,xx)*(1-sm(x1-6,x1+6,xx))
    bal=bal*(1-win*sm(c-BAND,c+BAND,yy))
body=src.copy(); body[...,3]=bal
FX0,FX1,OX0,OX1=62,148,193,480
FY0,FY1,OY0,OY1=100,168,360,488
SX=(OX1-OX0)/(FX1-FX0); SY=(OY1-OY0)/(FY1-FY0)
def legs(i):
    im=np.array(Hh.render(i)).astype(np.float32)/255
    # keep only the legs: below the FF belly and not the orange tail
    src_ff=Image.open('f%02d.png'%i)
    col,al,Wm,inner,det=Hh.colours(src_ff)
    Wu=cv2.resize(Wm.astype(np.float32),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
    Y=np.mgrid[0:im.shape[0],0:im.shape[1]][0]/K-P
    keep=Hh.ss(96,104,Y)*(1-Hh.ss(0.45,0.6,Wu))
    im[...,3]*=keep
    pm=np.dstack([im[...,:3]*im[...,3:],im[...,3:]])
    M=np.float32([[SX/K,0,OX0-SX*(FX0+P)],[0,SY/K,OY0-SY*(FY0+P)]])
    return cv2.warpAffine(pm,M,(W0,OUTH),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderValue=0)
def frame(i):
    dx,dy=headoff(i)
    L=legs(i)
    b=np.zeros((OUTH,W0,4),np.float32); off=int(round(dy*1.6))
    b[off:off+H0]=np.dstack([body[...,:3]*body[...,3:],body[...,3:]])
    a=b[...,3:]+L[...,3:]*(1-b[...,3:])
    rgb=b[...,:3]+L[...,:3]*(1-b[...,3:])
    out=np.dstack([rgb/np.maximum(a,1e-4),a])
    return Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'RGBA')
if __name__=='__main__':
    import sys as s2
    for i in range(12):
        frame(i).save('y%02d.png'%i)
    w,h=W0//2,OUTH//2
    c=Image.new('RGBA',(w*4,h*3),(239,228,203,255))
    for i in range(12):
        c.alpha_composite(Image.open('y%02d.png'%i).resize((w,h),Image.LANCZOS),((i%4)*w,(i//4)*h))
    c.save('ygrid.png')
