import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from deco import headoff
from tailmask import tailmask
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
PAPER=hexc('#fbf6ec'); WSH=hexc('#ddd0bf'); LO=hexc('#efc791'); OR=hexc('#dc9a58'); DEEP=hexc('#bd7a42'); INK=hexc('#4a4438')
P=12; K=3
H0,W0=172,228; H,W=H0+P,W0+2*P
yy,xx=np.mgrid[0:H,0:W].astype(float); xx-=P; yy-=P   # coordinates in original crop space
rng=np.random.default_rng(3)
def lowfreq(h,w,cells,blur,seed):
    r=np.random.default_rng(seed); a=(r.random(cells)*255).astype(np.uint8)
    return np.array(Image.fromarray(a).resize((w,h),Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur)))/255.0
blot=lowfreq(H,W,(9,12),6,3)
blot2=lowfreq(H,W,(14,18),3,9)
def colours(src):
    a=np.zeros((H,W,4)); a[P:P+H0,P:P+W0]=np.array(src).astype(float)/255
    rgb=a[...,:3]; al=a[...,3]
    L=rgb@[0.3,0.59,0.11]
    t=np.clip((L-0.06)/(0.62-0.06),0,1)*(al>0.02)
    ts=cv2.GaussianBlur(t,(0,0),1.3)
    tb=cv2.GaussianBlur(t,(0,0),3.5)
    white=np.zeros((H,W))
    white=np.maximum(white, ss(100,122,yy))
    white=np.maximum(white, ss(82,104,yy)*0.85)
    white=np.maximum(white, ss(78,58,xx)*ss(40,58,yy))
    white=np.maximum(white, ss(30,20,xx)*ss(37,42,yy))
    white=np.maximum(white, ss(14,8,xx)*ss(30,36,yy))
    white=np.clip(white+(blot-0.5)*0.5*(white>0.05),0,1)
    white=white*(1-ss(160,180,xx))
    Wm=1-white
    tone=np.clip((0.35*ts+0.65*tb)**0.8+(blot2-0.5)*0.45,0,1)
    orange=np.where(tone[...,None]<0.5, DEEP+(OR-DEEP)*(tone[...,None]/0.5), OR+(LO-OR)*((tone[...,None]-0.5)/0.5))
    orange=orange*0.5+OR*0.5
    whitec=WSH+(PAPER-WSH)*ss(0.04,0.4,0.3*t+0.7*ts)[...,None]
    col=whitec+(orange-whitec)*Wm[...,None]
    inner=(1-ss(0.0,0.10,t))*(al>0.5)
    det=(t-ts)*(al>0.5)
    return col,al,Wm,inner,det
def up(x,interp=cv2.INTER_LANCZOS4): return cv2.resize(x,(W*K,H*K),interpolation=interp)
def deco_layer(dx,dy):
    ov=Image.new('RGBA',(W*K,H*K),(0,0,0,0)); d=ImageDraw.Draw(ov)
    Q=lambda x,y:((x+dx+P)*K,(y+dy+P)*K)
    d.polygon([Q(22.5,8),Q(27.5,19),Q(21.5,19.5)],fill=(232,168,160,150))
    # eye: bigger, rounder, ink rim
    d.ellipse([Q(15.6,31.4),Q(22.4,37.4)],fill=(140,98,58,255),outline=tuple(int(c*255) for c in INK)+(255,),width=int(0.9*K))
    d.ellipse([Q(16.9,32.4),Q(20.3,36.6)],fill=(40,30,24,255))
    d.ellipse([Q(18.6,32.8),Q(20.0,34.2)],fill=(255,255,250,255))
    d.ellipse([Q(3.0,41.3),Q(6.2,44.0)],fill=(222,138,132,235))
    ink=tuple(int(c*255) for c in INK)
    for (x0,y0,x1,y1,x2,y2) in [(10,45,1,41,-8,40),(10,46,1,46,-8,48),(11,47,3,50,-5,54)]:
        pts=[Q((1-u)**2*x0+2*(1-u)*u*x1+u*u*x2,(1-u)**2*y0+2*(1-u)*u*y1+u*u*y2) for u in np.linspace(0,1,20)]
        d.line(pts,fill=ink+(150,),width=max(1,int(0.35*K)))
    pts=[Q(29.5+t*31,57.5-t*8.5-np.sin(t*np.pi)*1.6) for t in np.linspace(0,1,40)]
    d.line(pts,fill=(150,40,30,255),width=int(2.4*K),joint='curve')   # 朱砂红绳
    d.ellipse([Q(30.0,57.2),Q(35.6,62.8)],fill=(214,172,72,255),outline=(95,68,34,255),width=int(0.7*K))
    d.line([Q(32.8,60.6),Q(32.8,62.4)],fill=(80,55,30,255),width=int(0.7*K))
    d.ellipse([Q(31.1,58.1),Q(32.6,59.5)],fill=(255,244,200,230))
    return np.array(ov.filter(ImageFilter.GaussianBlur(0.6))).astype(float)/255
# geometry (in original crop coords, before P offset)
Y0,Y1,Y2,YB=60.0,108.0,118.0,170.0
def yinv(yd):  # dest y -> src y
    return np.where(yd<Y0,yd,np.where(yd<Y2, Y0+(yd-Y0)*(Y1-Y0)/(Y2-Y0), np.where(yd<YB, Y1+(yd-Y2)*(YB-Y1)/(YB-Y2), yd)))
HS=1.0
WARP=True
SWAPHEAD=True
def maps(dx,dy):
    ys,xs=np.mgrid[0:H*K,0:W*K].astype(np.float32)
    xo=xs/K-P; yo=ys/K-P            # dest coords in crop space
    sy=yinv(yo) if WARP else yo.copy(); sx=xo.copy()
    px,py=44+dx,60+dy
    hx=px+(xo-px)/HS; hy=py+(yo-py)/HS
    hm=ss(78+dx,66+dx,xo)*ss(70+dy,62+dy,yo)
    mx=(sx*(1-hm)+hx*hm); my=(sy*(1-hm)+hy*hm)
    return ((mx+P)*K).astype(np.float32),((my+P)*K).astype(np.float32)
grain=None
def paper(h,w):
    r=np.random.default_rng(7)
    g=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),1.2)
    f=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),sigmaX=18,sigmaY=2)  # horizontal fibres
    g=(g-g.mean())/g.std(); f=(f-f.mean())/f.std()
    return g*0.018+f*0.005
HSC=0.32; AO=(146,184); AF=(47,58)
def _m(px,py): return (AF[0]+(px-AO[0])*HSC, AF[1]+(py-AO[1])*HSC)
CF=_m(82,218); CB=_m(210,148)
def _head():
    im=Image.open('old-cat-wa.png').convert('RGBA'); a=np.array(im).astype(np.float32)/255
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([(0,0),(240,0),(236,150),(218,162),(150,212),(118,236),(112,262),(70,266),(0,266)],fill=255)
    m=np.array(m.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255
    al=a[...,3]*m
    return np.dstack([a[...,:3]*al[...,None],al]).astype(np.float32)
HEAD=_head()
FURTEX=np.array(Image.open('furtex.png')).astype(np.float32)/255
TPAD=60; TSX,TSY=3.10,2.70; TOX,TOY=55.0,40.0
_o=np.array(Image.open('old-cat-wa.png').convert('RGB')).astype(np.float32)/255
WTILE=np.ascontiguousarray(_o[262:320,125:200])
def render(i):
    src=Image.open('f%02d.png'%i); dx,dy=headoff(i)
    col,al,Wm,inner,det=colours(src)
    du=cv2.GaussianBlur(up(det.astype(np.float32)),(0,0),1.0)
    pre=np.dstack([col*al[...,None],al])
    U=up(pre.astype(np.float32)); U=np.clip(U,0,1)
    U=cv2.GaussianBlur(U,(0,0),0.9)
    Wu=cv2.GaussianBlur(up(Wm.astype(np.float32)),(0,0),2)
    inn=cv2.GaussianBlur(up(inner.astype(np.float32)),(0,0),1.2)
    mx,my=maps(dx,dy)
    rem=lambda x:cv2.remap(x,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    U=rem(U); du=rem(du); Wu=rem(Wu); inn=rem(inn)
    a=U[...,3]; rgb=U[...,:3]/np.maximum(a,1e-4)[...,None]
    a=ss(0.35,0.65,a)                  # crisp, smooth silhouette
    rgb=rgb*(1+0.12*du[...,None])   # keep the painted fur strokes
    # watercolour pooling: darker rim where the orange wash ends
    pool=np.clip(Wu-cv2.GaussianBlur(Wu,(0,0),6),0,1)
    rgb=rgb*(1-0.22*pool[...,None])
    # gentle wash variation
    var=cv2.resize(lowfreq(24,32,(6,8),2,11).astype(np.float32),(W*K,H*K))
    rgb=rgb*(0.96+0.08*var[...,None]*Wu[...,None])
    # —— 原画笔触：身子贴原画身上的毛色，腿贴原画胸前的白毛，尾巴保留上色 ——
    ysp,xsp=np.mgrid[0:H*K,0:W*K].astype(np.float32)
    fx=xsp/K-P; fy=ysp/K-P-dy                      # FF crop coords (pre-warp), body-relative
    tmx=(fx*TSX+TOX+TPAD).astype(np.float32); tmy=(fy*TSY+TOY+TPAD).astype(np.float32)
    torso=cv2.remap(FURTEX,tmx,tmy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    th,tw=WTILE.shape[:2]
    wx=np.abs(((xsp*0.75)%(2*tw))-tw).clip(0,tw-1).astype(np.float32); wy=np.abs((((ysp-dy*K)*0.75)%(2*th))-th).clip(0,th-1).astype(np.float32)
    legs=cv2.remap(WTILE,wx,wy,cv2.INTER_LINEAR)
    wl=ss(97,108,fy+dy)[...,None].astype(np.float32)
    texpre=torso*(1-wl)+legs*wl
    tm=np.zeros((H,W),np.float32); tm[P:P+H0,P:P+W0]=tailmask(i)
    tm=np.maximum(tm,((xx>168+(yy-60)*0.15)&(yy>58)&(yy<104)).astype(np.float32))   # 尾巴根
    tmu=cv2.GaussianBlur(up(tm),(0,0),2)
    # FF 自身的明暗（远侧腿更暗）低频保留
    src_a=np.array(src).astype(np.float32)/255; Lf=np.zeros((H,W),np.float32)
    Lf[P:P+H0,P:P+W0]=(src_a[...,:3]@np.array([0.3,0.59,0.11],np.float32))*(src_a[...,3]>0.3)
    Lb=cv2.GaussianBlur(up(Lf),(0,0),12); Ab=cv2.GaussianBlur(up(np.pad(src_a[...,3],((P,H-P-H0),(P,W-P-W0)))),(0,0),12)
    Ln=Lb/np.maximum(Ab,1e-3)
    tex=rem(texpre); tmu=rem(tmu); Ln=rem(Ln)
    med=np.median(Ln[a>0.5]) if (a>0.5).any() else 0.4
    shade=np.clip(1+0.55*(Ln/med-1),0.72,1.06)[...,None]
    tex=tex*(1-(1-shade)*0.85)
    rgb=tex*(1-tmu[...,None])+rgb*tmu[...,None]
    # ink: silhouette line with brush-like width variation + inner strokes
    er=cv2.erode(a,np.ones((3,3),np.uint8),iterations=1)
    edge=np.clip(a-er,0,1)
    bw=cv2.resize(lowfreq(16,20,(8,10),1,5).astype(np.float32),(W*K,H*K))
    edge=edge*(0.45+0.75*bw)
    inkw=np.clip(np.maximum(edge*0.9, ss(0.6,0.95,inn)*0.1),0,1)
    rgb=rgb+(INK-rgb)*inkw[...,None]
    # deco on top
    rgb=np.clip(rgb*(1+paper(H*K,W*K)[...,None]),0,1)
    if not SWAPHEAD:
        return Image.fromarray((np.dstack([rgb,a])*255).astype(np.uint8),'RGBA')
    # 换上原来那只猫的头（含铃铛项圈），身子和腿仍是素材的走路姿势
    ys,xs=np.mgrid[0:H*K,0:W*K].astype(np.float32); xo=xs/K-P-dx; yo=ys/K-P-dy
    (x1,y1),(x2,y2)=CF,CB
    side=(xo-x1)*(y2-y1)-(yo-y1)*(x2-x1)          # >0 above the collar line
    er=ss(-1.5,1.5,side/np.hypot(x2-x1,y2-y1))*ss(80,72,xo)
    a=a*(1-er)
    M=np.float32([[HSC*K,0,(AF[0]+P+dx)*K-AO[0]*HSC*K],[0,HSC*K,(AF[1]+P+dy)*K-AO[1]*HSC*K]])
    hd=cv2.warpAffine(HEAD,M,(W*K,H*K),flags=cv2.INTER_CUBIC,borderValue=0)
    ha=np.clip(hd[...,3],0,1); hr=np.clip(hd[...,:3]/np.maximum(ha,1e-4)[...,None],0,1)
    out_a=ha+a*(1-ha)
    out_rgb=(hr*ha[...,None]+rgb*a[...,None]*(1-ha[...,None]))/np.maximum(out_a,1e-4)[...,None]
    return Image.fromarray((np.dstack([np.clip(out_rgb,0,1),out_a])*255).astype(np.uint8),'RGBA')
if __name__=='__main__':
    import sys
    idx=[int(v) for v in sys.argv[1:]] or range(12)
    for i in idx:
        render(i).save('t%02d.png'%i); print(i)
