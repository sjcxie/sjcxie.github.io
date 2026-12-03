import numpy as np, cv2
from PIL import Image, ImageDraw
from deco import headoff
from tailmask import tailmask
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)/255
LIGHT=hexc('#fcf9f3'); SHADE=hexc('#d8cdc1'); DEEPSH=hexc('#c6bbaf'); INK=hexc('#35392d')
src=np.array(Image.open('old-cat-wa.png').convert('RGBA')).astype(np.float32)/255
H0,W0=src.shape[:2]; OUTH=H0+8
yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32)
# 原画身子：腿从肚子下沿淡出（一条连续的切线，避免竖直断口）
cx=[0,25,190,272,335,472,515,605,746]; cy=[352,352,368,384,392,388,376,372,372]
cut=np.interp(xx[0],cx,cy)[None,:]
BAND=13
bal=src[...,3]*(1-sm(cut-BAND,cut+BAND,yy)*sm(15,35,xx)*(1-sm(600,625,xx)))
body=src.copy(); body[...,3]=bal
FX0,FX1,OX0,OX1=62,148,193,480
FY0,FY1,OY0,OY1=100,168,360,488
SX=(OX1-OX0)/(FX1-FX0); SY=(OY1-OY0)/(FY1-FY0)
BB=(20,47)   # crop offset of f??.png inside the 256 frame (mirrored)
rng=np.random.default_rng(21)
def noise(h,w,cell,blur,seed):
    r=np.random.default_rng(seed); a=r.random((h//cell+2,w//cell+2)).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),blur)
WASH=noise(OUTH,W0,18,6,4); WASH=(WASH-WASH.mean())/WASH.std()
FUR=cv2.GaussianBlur(np.random.default_rng(5).random((OUTH,W0)).astype(np.float32),(0,0),sigmaX=0.6,sigmaY=2.2)
FUR=(FUR-FUR.mean())/FUR.std()
def legs(i):
    f=np.array(Image.open('f%02d.png'%i)).astype(np.float32)/255
    h,w=f.shape[:2]
    Yf,Xf=np.mgrid[0:h,0:w].astype(np.float32)
    L=f[...,:3]@np.array([0.3,0.59,0.11],np.float32)
    rgbm=f[...,:3]; sat=rgbm.max(-1)-rgbm.min(-1)
    a=f[...,3]*sm(96,104,Yf)
    a*= 1-cv2.GaussianBlur(tailmask(i).astype(np.float32),(0,0),0.6)   # 素材的尾巴不要，原画有自己的尾巴
    # FF 坐标 → 原画坐标
    M=np.float32([[SX,0,OX0-SX*FX0],[0,SY,OY0-SY*FY0]])
    A=cv2.warpAffine(a,M,(W0,OUTH),flags=cv2.INTER_CUBIC)
    T=cv2.warpAffine(L,M,(W0,OUTH),flags=cv2.INTER_CUBIC)
    A=cv2.GaussianBlur(np.clip(A,0,1),(0,0),1.2); A=sm(0.35,0.6,A)
    # drop crumbs
    n,lab,st,_=cv2.connectedComponentsWithStats((A>0.3).astype(np.uint8),8)
    for k in range(1,n):
        if st[k,4]<400: A[lab==k]=0
    T=cv2.GaussianBlur(T,(0,0),7.0)
    t=np.clip((T-0.22)/(0.48-0.22),0,1)
    col=DEEPSH+(SHADE-DEEPSH)*sm(0,0.45,t)[...,None]
    col=col+(LIGHT-col)*sm(0.35,0.9,t)[...,None]
    col=col*(1+0.018*WASH[...,None]+0.022*FUR[...,None])
    # 墨线：细、断续，带一点毛
    er=cv2.erode(A,np.ones((3,3),np.uint8),iterations=1)
    edge=np.clip(A-er,0,1)
    brk=noise(OUTH,W0,10,2.5,i+40); brk=sm(0.25,0.55,brk)
    ink=edge*(0.55+0.45*brk)
    col=col+(INK-col)*ink[...,None]
    # 毛尖：沿轮廓零星短毛
    img=Image.fromarray((np.dstack([np.clip(col,0,1),A])*255).astype(np.uint8),'RGBA')
    d=ImageDraw.Draw(img)
    gy,gx=np.gradient(cv2.GaussianBlur(A,(0,0),2))
    ys,xs=np.nonzero((edge>0.35))
    r=np.random.default_rng(100+i)
    for j in r.choice(len(xs),size=min(len(xs),70),replace=False):
        x,y=xs[j],ys[j]; vx,vy=-gx[y,x],-gy[y,x]; nrm=np.hypot(vx,vy)+1e-6
        if y<380: continue
        L2=r.uniform(3,7); ang=r.uniform(-0.6,0.6)
        ux,uy=vx/nrm,vy/nrm; ux,uy=ux*np.cos(ang)-uy*np.sin(ang),ux*np.sin(ang)+uy*np.cos(ang)
        d.line([(x,y),(x+ux*L2,y+uy*L2)],fill=(53,57,45,int(r.uniform(90,170))),width=1)
    return np.array(img).astype(np.float32)/255
def frame(i):
    dx,dy=headoff(i)
    Lg=legs(i)
    b=np.zeros((OUTH,W0,4),np.float32); off=int(round(dy*1.6))
    b[off:off+H0]=np.dstack([body[...,:3]*body[...,3:],body[...,3:]])
    La=Lg[...,3:]; Lp=Lg[...,:3]*La
    a=b[...,3:]+La*(1-b[...,3:]); rgb=b[...,:3]+Lp*(1-b[...,3:])
    out=np.dstack([rgb/np.maximum(a,1e-4),a])
    return Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'RGBA')
if __name__=='__main__':
    for i in range(12): frame(i).save('y%02d.png'%i)
    w,h=W0//2,OUTH//2
    c=Image.new('RGBA',(w*4,h*3),(239,228,203,255))
    for i in range(12): c.alpha_composite(Image.open('y%02d.png'%i).resize((w,h),Image.LANCZOS),((i%4)*w,(i//4)*h))
    c.save('ygrid.png')
    c=Image.new('RGBA',(746*2,250),(239,228,203,255))
    for k,i in enumerate((2,8)): c.alpha_composite(Image.open('y%02d.png'%i).crop((0,261,746,511)),(k*746,0))
    c.save('yzoom.png')
