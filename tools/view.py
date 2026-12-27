# quick look at baked passes under a lantern:  view.py out.jpg name [name...]
import sys,numpy as np
from PIL import Image
def rd(f):
    b=open(f,'rb').read();w,h,c=np.frombuffer(b[:12],'<i4');return np.frombuffer(b[12:],'u1').reshape(h,w,c).astype('f4')/255
def lit(n,l=(-.25,.35,.55)):
    C=rd(f'/tmp/bake/{n}.c');N=rd(f'/tmp/bake/{n}.n');h,w=C.shape[:2];y,x=np.mgrid[0:h,0:w];s=w/2;P=np.dstack([(x-w/2)/s,(h/2-y)/s])
    nx=N[...,0]*2-1;ny=N[...,1]*2-1;nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1));L=np.dstack([l[0]-P[...,0],l[1]-P[...,1],np.full((h,w),l[2])]);d=np.sqrt((L**2).sum(-1));L/=d[...,None]
    D=np.clip(nx*L[...,0]+ny*L[...,1]+nz*L[...,2],0,1)/(0.15+d*d*1.3);o=C[...,:3]*(D[...,None]*np.array([1.9,1.35,.85])*1.3+np.array([.05,.06,.085]))+N[...,2:3]*np.array([1.6,.6,.15]);o=o*C[...,3:]+(1-C[...,3:])*.02
    return Image.fromarray((np.clip(1-np.exp(-o*2.2),0,1)**(1/1.7)*255).astype('u1'))
ims=[lit(n) for n in sys.argv[2:]];H=min(900,max(i.height for i in ims));ims=[i.resize((i.width*H//i.height,H)) for i in ims];W=Image.new('RGB',(sum(i.width for i in ims),H));x=0
for i in ims:W.paste(i,(x,0));x+=i.width
W.save(sys.argv[1],quality=88)
