import numpy as np,json,re,subprocess,os
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
B='/tmp/bake/';A='art/'
def rd(f):
    b=open(B+f,'rb').read();w,h,c=np.frombuffer(b[:12],'<i4');a=np.frombuffer(b[12:],'u1').reshape(h,w,c);return a[...,0] if c==1 else a
def bleed(c):i=edt(c[...,3]<200,return_distances=False,return_indices=True);o=c.copy();o[...,:3]=c[i[0],i[1],:3];return o
def sv(a,n,q):Image.fromarray(a).save(A+n+'.webp',quality=q,method=6,exact=a.shape[2]==4)
for i in range(3):
    sv(rd(f'floor{i}.c')[...,:3],f'floor{i}',80);n=rd(f'floor{i}.n').copy();n[...,2]=rd(f'floor{i}.z');sv(n,f'floor{i}n',80)
for n in('obelisk','pick'):sv(bleed(rd(n+'.c')),n,86);sv(rd(n+'.n'),n+'n',88)
for o,L in(('nodes',['node0','node1','node2']),('fam',['fam0','fam1','fam2','fam3'])):sv(bleed(np.hstack([rd(x+'.c') for x in L])),o,88);sv(np.hstack([rd(x+'.n') for x in L]),o+'n',90)
T=json.loads(subprocess.check_output(['node','-e','const t=require("./tune.js");console.log(JSON.stringify({o:t.ores.map(x=>[x[2],x[3]]),d:Object.values(t.draughts).map(x=>x.tint)}))']))
def lit(n,tint=None,glow=.12):
    C=rd(n+'.c').astype('f4')/255;N=rd(n+'.n').astype('f4')/255;c=C[...,:3].copy();em=N[...,2:3].copy()
    if tint is not None:
        m=np.clip(em*1.3,0,1);c=c*(1-m)+c*np.array(tint)*1.35*m;em=em*glow*m
    h,w=c.shape[:2];y,x=np.mgrid[0:h,0:w]/(w/2)-1;nx,ny=N[...,0]*2-1,N[...,1]*2-1;nz=np.sqrt(np.clip(1-nx**2-ny**2,0,1))
    L=np.dstack([-.55-x,.75+y,np.full((h,w),.75)]);d=np.sqrt((L**2).sum(-1));L/=d[...,None];D=np.clip(nx*L[...,0]+ny*L[...,1]+nz*L[...,2],0,1)/(.35+.55*d*d);H=L+[0,0,1];H/=np.sqrt((H**2).sum(-1))[...,None];s=np.clip(nx*H[...,0]+ny*H[...,1]+nz*H[...,2],0,1)**22;rim=np.clip(nx*.7-ny*.5,0,1)**2
    o=c*(D[...,None]*[2.1,1.6,1.12]+np.array([.05,.055,.07])+rim[...,None]*[.10,.13,.22])+(s*D)[...,None]*[.20,.17,.12]+em*c*1.3;o=(1-np.exp(-o*1.9))**(1/1.75);return np.dstack([o*255,C[...,3]*255]).clip(0,255).astype('u1')
R=lambda a,z:np.asarray(Image.fromarray(a).resize((z,z),3))
ore=[R(lit(f'node{s}',c,.25),112) for c,s in T['o']];ing=[R(lit('ingot',c,.10),112) for c,s in T['o']];sv(np.vstack([np.hstack(ore),np.hstack(ing)]),'ores',86)
small=['nail','coin','shackle','candle','tooth','idol','pot','chain','plenty','memory','echo','jar','casket','reliq','bowl','ruby'];row=[lit(n,(.95,.05,.05),.3) if n=='ruby' else lit(n,(.55,.85,.65),.5) if n=='jar' else lit(n) for n in small]+[lit('vial',t,.35) for t in T['d']]
sv(np.hstack([R(x,128) for x in row]),'small',88)
f=lit('fam1');sv(R(f,200),'famface',86)
# title: the obelisk alone in the dark, lit from its own marks
C=rd('obelisk.c').astype('f4')/255;N=rd('obelisk.n').astype('f4')/255;h,w=1400,900;im=np.zeros((h,w,3),'f4');y,x=np.mgrid[0:h,0:w];r=np.random.default_rng(2)
from scipy.ndimage import gaussian_filter as gf,zoom
cl=sum(zoom(r.random((int(h/s)+2,int(w/s/1.8)+2)),(s,s*1.8),order=3)[:h,:w]*k for s,k in((260,.5),(120,.28),(56,.15),(24,.07)));gl=np.exp(-(((x-450)/430)**2+((y-560)/520)**2));im+=(gl*np.clip(cl-.32,0,1)*1.7)[...,None]*[.42,.05,.035]
fl=rd('floor2.c')[600:1300].astype('f4')/255;g=np.asarray(Image.fromarray((fl[...,:3]*255).astype('u1')).resize((1500,320),3)).astype('f4')[:,300:1200]/255;sh=np.clip((y[1080:]-1080)/90,0,1)*np.exp(-((x[1080:]-450)/420.)**2)*np.exp(-(y[1080:]-1080)/260.);im[1080:]=im[1080:]*(1-np.clip((y[1080:,:,None]-1080)/60,0,1))+g*sh[...,None]*[1.0,.62,.5]*1.1
Y=130;ch=C.shape[0];nx,ny=N[...,0]*2-1,N[...,1]*2-1;nz=np.sqrt(np.clip(1-nx**2-ny**2,0,1));yy,xx=np.mgrid[0:ch,0:900]/450-1;L=np.dstack([-.7-xx,-.55+yy*1,np.full(xx.shape,.7)]);d=np.sqrt((L**2).sum(-1));L/=d[...,None];D=np.clip(nx*L[...,0]-ny*-L[...,1]+nz*L[...,2],0,1)/(.2+d*d)
o=C[...,:3]*(D[...,None]*[.95,.60,.34]+np.clip(nx*.8+.1,0,1)[...,None]*[.42,.07,.05]+.02);e=(N[...,2]>.55)[...,None]*C[...,3:];o=o*(1-e*.4)+e*np.array([.95,.16,.05])*.75;a=C[...,3:];im[Y:Y+ch]=im[Y:Y+ch]*(1-a)+o*a
E_=np.zeros((h,w),'f4');E_[Y:Y+ch]=e[...,0];im+=(gf(E_,9)*.55+gf(E_,40)*.9)[...,None]*[.95,.15,.05];im=(1-np.exp(-im*2))**(1/1.9)+(r.random((h,w,1))-.5)*.02
t=Image.fromarray((im.clip(0,1)*255).astype('u1'));t.save(A+'title.webp',quality=80,method=6);t.crop((0,60,900,1260)).resize((450,600),3).save(A+'thumb.jpg',quality=82);s=t.crop((100,170,800,870))
for z in(180,192,512):s.resize((z,z),3).save(A+f'icon-{z}.png')
w=rd('floor0.c')[...,:3].astype('f4')[900:1412,256:768];n=rd('floor0.n').astype('f4')[900:1412,256:768]/255;p=w*(.6+.9*(n[...,1]-.5)-.5*(n[...,0]-.5))[...,None]*.4;p=p*.5+p.mean((0,1))*.3;Image.fromarray(p.clip(0,255).astype('u1')).save(A+'slab.webp',quality=70)
print(sum(os.path.getsize(A+f) for f in os.listdir(A))//1024,'KB')
