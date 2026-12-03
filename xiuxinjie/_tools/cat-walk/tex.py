import numpy as np, cv2
from PIL import Image
o=np.array(Image.open('old-cat-wa.png').convert('RGBA'))
a=o[...,3]
L=o[...,:3].astype(np.float32)@np.array([0.3,0.59,0.11])/255
valid=(cv2.erode((a>200).astype(np.uint8),np.ones((3,3),np.uint8),iterations=11)>0)&(L>0.5)
# 头部不要（头会整块换上原画的头），免得眼睛鼻子被抹到身上
yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
valid&=~((xx<200)&(yy<225))
rgb=o[...,:3].copy(); rgb[~valid]=0
pad=60
big=cv2.copyMakeBorder(rgb,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
mask=cv2.copyMakeBorder((~valid).astype(np.uint8)*255,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=255)
small=cv2.resize(big,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA); sm=cv2.resize(mask,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_NEAREST)
fill=cv2.inpaint(cv2.cvtColor(small,cv2.COLOR_RGB2BGR),sm,12,cv2.INPAINT_TELEA)
fill=cv2.cvtColor(cv2.resize(fill,(big.shape[1],big.shape[0]),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB)
v=cv2.GaussianBlur(cv2.copyMakeBorder(valid.astype(np.float32),pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0),(0,0),2)[...,None]
out=(big*v+fill*(1-v))
# 压掉零星墨点：比周围暗很多的像素用中值替换
med=cv2.medianBlur(out.astype(np.uint8),9).astype(np.float32)
Lo=out@np.array([0.3,0.59,0.11]); Lm=med@np.array([0.3,0.59,0.11])
dark=np.clip((Lm-Lo-12)/25,0,1)[...,None]
out=(out*(1-dark)+med*dark).astype(np.uint8)
Image.fromarray(out).save('furtex.png'); print(out.shape)
