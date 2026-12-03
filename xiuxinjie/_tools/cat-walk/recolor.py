import numpy as np
from PIL import Image, ImageFilter
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
WHITE=hexc('#fdf8f0'); WSH=hexc('#dccbb6'); LO=hexc('#f3c891'); OR=hexc('#e39f5c'); DEEP=hexc('#c77b3d'); LINE=hexc('#6e4f3a')
H,W_=172,228
yy,xx=np.mgrid[0:H,0:W_].astype(float)
rng=np.random.default_rng(3)
blot=Image.fromarray((rng.random((9,12))*255).astype(np.uint8)).resize((W_,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
blot=np.array(blot)/255.0
grain=np.array(Image.fromarray((rng.random((H,W_))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))/255.0
def recolor(im):
    a=np.array(im).astype(float)/255; rgb=a[...,:3]; al=a[...,3]
    L=rgb@[0.3,0.59,0.11]
    t=np.clip((L-0.06)/(0.62-0.06),0,1)
    ts=np.array(Image.fromarray((t*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3)))/255.0
    # orange coverage
    W=np.ones((H,W_))
    white=np.zeros((H,W_))
    white=np.maximum(white, ss(100,122,yy))                       # legs
    white=np.maximum(white, ss(82,104,yy)*0.85)                   # belly
    white=np.maximum(white, ss(78,58,xx)*ss(40,58,yy))            # chest/throat
    white=np.maximum(white, ss(30,20,xx)*ss(37,42,yy))            # muzzle/chin
    white=np.maximum(white, ss(14,8,xx)*ss(30,36,yy))
    white=np.maximum(white, ss(150,175,xx)*ss(122,105,yy)*0)      # (tail stays orange)
    white=np.clip(white + (blot-0.5)*0.5*(white>0.05),0,1)
    white=white*(1-ss(160,180,xx))
    W=1-white
    tone=(0.4*t+0.6*ts)**0.8
    orange=np.where(tone[...,None]<0.5, DEEP+(OR-DEEP)*(tone[...,None]/0.5), OR+(LO-OR)*((tone[...,None]-0.5)/0.5))
    # soften stripes: pull toward OR
    orange=orange*0.55+OR*0.45
    whitec=WSH+(WHITE-WSH)*ss(0.04,0.4,0.3*t+0.7*ts)[...,None]
    col=whitec+(orange-whitec)*W[...,None]
    # ink line for darkest pixels
    lw=(1-ss(0.0,0.09,t))*0.7
    from PIL import ImageFilter as F
    am=Image.fromarray((al*255).astype(np.uint8))
    er=np.array(am.filter(F.MinFilter(3)))/255.0
    edge=np.clip(al-er,0,1)
    lw=np.maximum(lw, edge*0.75)
    col=col+(LINE-col)*lw[...,None]
    col=col*(0.97+0.06*grain[...,None])
    out=np.dstack([np.clip(col,0,1),al])
    return Image.fromarray((out*255).astype(np.uint8),'RGBA')
if __name__=='__main__':
    import sys
    fr=[recolor(Image.open('f%02d.png'%i)) for i in range(12)]
    for i,f in enumerate(fr): f.save('r%02d.png'%i)
    c=Image.new('RGBA',(1300,520),(239,228,203,255)); f=fr[0]
    c.alpha_composite(f.resize((f.width*3,f.height*3),Image.LANCZOS),(0,0)); b=Image.open('old-cat-wa.png'); c.alpha_composite(b,(700,0)); c.save('cmp2b.png')
