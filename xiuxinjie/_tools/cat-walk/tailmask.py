import numpy as np, cv2
from PIL import Image
def tailmask(i):
    f=np.array(Image.open('f%02d.png'%i)).astype(np.float32)/255
    L=f[...,:3]@np.array([0.3,0.59,0.11],np.float32)
    m=((f[...,3]>0.5)&(L>0.24)).astype(np.uint8); m[:96]=0
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,connectivity=4)
    t=np.zeros(m.shape,bool)
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if a>20 and x>=165 and cen[k][0]>172 and y+h<=158: t|=lab==k
    t=cv2.dilate(t.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0
    return t
if __name__=='__main__':
    for i in range(12):
        t=tailmask(i); ys,xs=np.nonzero(t); print(i,t.sum(),xs.min(),ys.min(),ys.max())
