import numpy as np, cv2
from PIL import Image, ImageDraw
bg=np.array(Image.open('bg.png').convert('RGB')).astype(np.float32)/255
k=1120/720
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def matte(rect,hull,solid):
    x0,y0,x1,y1=rect; X0,Y0,X1,Y1=[int(round(v*k)) for v in rect]
    rgb=bg[Y0:Y1,X0:X1]; h,w=rgb.shape[:2]
    L=rgb@np.array([0.3,0.59,0.11],np.float32)
    clo=cv2.morphologyEx(L,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
    clo=cv2.GaussianBlur(clo,(0,0),4)
    d=clo-L
    a=sm(0.025,0.11,d)
    # 只在画好的树冠范围里取（排除地面裂纹、光影）
    def poly(pts,blur):
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).polygon([((px-x0)*k,(py-y0)*k) for px,py in pts],fill=255)
        return cv2.GaussianBlur(np.array(m).astype(np.float32)/255,(0,0),blur)
    a=a*poly(hull,3)
    a=np.maximum(a,poly(solid,2.5)) if solid else a
    # 针叶边缘稍稍扩一点，免得猫从针缝里透出来
    a=np.clip(a,0,1)
    out=np.dstack([rgb,a]); return Image.fromarray((out*255).astype(np.uint8),'RGBA'),(x0,y0,x1-x0,y1-y0)
R=dict(
 pine=((360,870,720,1310),
   [(365,1125),(395,1060),(460,990),(550,915),(630,885),(660,900),(720,905),(720,1310),(686,1310),(662,1200),(600,1182),(470,1180),(372,1162)],
   [(636,990),(668,975),(702,1010),(720,1040),(720,1310),(690,1310),(670,1235),(654,1155),(642,1085),(632,1025)]),
 pineL=((0,850,270,1100),
   [(0,870),(55,885),(105,925),(175,935),(262,945),(258,1000),(205,1052),(125,1062),(60,1080),(0,1098)],
   None))
if __name__=='__main__':
    for n,(rect,hull,solid) in R.items():
        im,box=matte(rect,hull,solid); im.save('occ-%s.png'%n); print(n,im.size,box)
        c=Image.new('RGBA',im.size,(255,0,255,255)); c.alpha_composite(im); c.save('occvis-%s.png'%n)
