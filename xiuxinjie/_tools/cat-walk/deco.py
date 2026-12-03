import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import recolor as R
def headoff(i):
    a0=np.array(Image.open('f00.png'))[...,3].astype(float)[0:60,0:70]
    a=np.array(Image.open('f%02d.png'%i))[...,3].astype(float)
    best=None
    for dy in range(-5,6):
        for dx in range(-5,6):
            sub=np.zeros_like(a0)
            ys=slice(max(0,dy),60+min(0,dy)) ; 
            win=np.pad(a,10)[10+dy:70+dy,10+dx:80+dx]
            e=((win-a0)**2).sum()
            if best is None or e<best[0]: best=(e,dx,dy)
    return best[1],best[2]
def S(k):  # supersample factor
    return k
def deco(im,dx,dy):
    k=4; W,H=im.size
    ov=Image.new('RGBA',(W*k,H*k),(0,0,0,0)); d=ImageDraw.Draw(ov)
    P=lambda x,y:((x+dx)*k,(y+dy)*k)
    # inner ear pink
    d.polygon([P(22.5,8),P(27.5,19),P(21.5,19.5)],fill=(236,170,160,170))
    # eye
    d.ellipse([P(16.2,32.2),P(21.8,36.4)],fill=(150,105,62,255),outline=(80,55,40,255),width=k)
    d.ellipse([P(17.2,33.0),P(19.6,35.8)],fill=(55,38,28,255))
    d.ellipse([P(18.7,33.3),P(19.7,34.2)],fill=(255,255,250,255))
    # nose
    d.ellipse([P(3.2,41.5),P(6.0,43.8)],fill=(226,140,135,230))
    # collar
    pts=[P(29.5+t*31, 57.5-t*8.5-np.sin(t*np.pi)*1.6) for t in np.linspace(0,1,24)]
    d.line(pts,fill=(120,85,45,255),width=int(2.6*k),joint='curve')
    d.line(pts,fill=(196,150,82,255),width=int(1.6*k),joint='curve')
    # bell
    d.ellipse([P(30.0,57.2),P(35.6,62.8)],fill=(222,178,70,255),outline=(110,78,35,255),width=int(0.8*k))
    d.line([P(32.8,60.6),P(32.8,62.4)],fill=(90,60,30,255),width=int(0.7*k))
    d.ellipse([P(31.2,58.2),P(32.6,59.4)],fill=(255,240,190,220))
    ov=ov.resize((W,H),Image.LANCZOS)
    # clip overlay to cat alpha
    al=np.array(im)[...,3]
    o=np.array(ov); o[...,3]=(o[...,3].astype(int)*(al>0)).astype(np.uint8)
    out=im.copy(); out.alpha_composite(Image.fromarray(o)); return out
if __name__=='__main__':
    for i in range(12):
        dx,dy=headoff(i); print(i,dx,dy)
        f=R.recolor(Image.open('f%02d.png'%i)); f=deco(f,dx,dy); f.save('r%02d.png'%i)
    f=Image.open('r00.png'); c=Image.new('RGBA',(1300,520),(239,228,203,255))
    c.alpha_composite(f.resize((f.width*3,f.height*3),Image.LANCZOS),(0,0)); c.alpha_composite(Image.open('old-cat-wa.png'),(700,0)); c.save('cmp3.png')
