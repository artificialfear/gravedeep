# turns the sculpted passes in /tmp/bake into hand-sized pixel art: few colours, hard edges, dark outlines
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
B='/tmp/bake/'
def rd(f):
    b=open(B+f,'rb').read();w,h,c=np.frombuffer(b[:12],'<i4');a=np.frombuffer(b[12:],'u1').reshape(h,w,c).astype('f4')/255;return a[...,0] if c==1 else a
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],'f4')/255
OUT=np.array([14,8,12],'f4')/255
# gothic palette: every sprite that isn't ore is matched to these
PAL=hx('0e080c 1c1218 2b1d22 3e2b2c 553c37 725245 936f58 b89272 d9bb93 f3e3bd 1a1a26 2a2c3d 3f4559 5b647a 8490a3 b7c2c9 e6ece6 3a1014 5e161a 8c2320 b93a26 de6a2c f29b3c fbd06a fff2b0 40270f 6b4418 9c6a22 cf9c35 1d2b24 30483a 4c6f52 7a9c68 2c1838 4b2760 744394 a873c4')
def lab(c):
    c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92);m=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]);x=c@m.T/[.9505,1,1.089];f=np.where(x>.008856,np.cbrt(np.maximum(x,1e-9)),7.787*x+16/116);return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def near(c,pal):L=lab(pal);q=lab(c);return pal[((q[...,None,:]-L)**2*[1.0,1.15,1.15]).sum(-1).argmin(-1)]
def rot(a,deg,fill):return np.stack([np.asarray(Image.fromarray(a[...,i]).rotate(deg,Image.BILINEAR,expand=False,fillcolor=fill)) for i in range(a.shape[2])],-1)
def small(n,w,ang=0,crop=None):
    C=rd(n+'.c');N=rd(n+'.n').copy();N[...,:2]=N[...,:2]*2-1
    if crop:x0,y0,x1,y1=crop;C=C[y0:y1,x0:x1];N=N[y0:y1,x0:x1]
    if ang:
        C=rot(C,ang,0);N=rot(N,ang,0);t=np.radians(ang);x,y=N[...,0].copy(),N[...,1].copy();N[...,0]=x*np.cos(t)-y*np.sin(t);N[...,1]=x*np.sin(t)+y*np.cos(t)
    H,W=C.shape[:2];h=round(H*w/W);a=C[...,3:];f=lambda q:np.stack([np.asarray(Image.fromarray((q*a)[...,i]).resize((w,h),Image.BOX)) for i in range(q.shape[2])],-1);A=np.asarray(Image.fromarray(a[...,0]).resize((w,h),Image.BOX));d=np.maximum(A,1e-4)[...,None];return f(C[...,:3])/d,f(N)/d,A
def shade(N,l=(-.45,.65,.62)):
    l=np.array(l)/np.linalg.norm(l);nz=np.sqrt(np.clip(1-(N[...,:2]**2).sum(-1),0,1));return np.clip(N[...,0]*l[0]+N[...,1]*l[1]+nz*l[2],0,1),nz
def outline(rgb,m,col=OUT):
    p=np.pad(m,1);o=(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&~m;rgb=rgb.copy();rgb[o]=col;return rgb,m|o
def rgba(rgb,m):return np.dstack([rgb,m.astype('f4')])
def pad(a,k=1):return np.pad(a,((k,k),(k,k),(0,0)))
def tidy(idx,m): # lone pixels join their neighbours
    o=idx.copy();H,W=idx.shape
    for y in range(1,H-1):
        for x in range(1,W-1):
            if not m[y,x]:continue
            q=[idx[y+j,x+i] for j,i in((0,1),(0,-1),(1,0),(-1,0)) if m[y+j,x+i]]
            if len(q)>2 and idx[y,x] not in q:o[y,x]=sorted(q)[len(q)//2]
    return o
def sprite(n,w,ang=0,gain=2.3,crop=None,th=.45,glow=True):
    C,N,A=small(n,w,ang,crop);C=.4*C+.6*np.stack([gaussian_filter(C[...,i]*A,2.2)/np.maximum(gaussian_filter(A,2.2),.05) for i in range(3)],-1);C,N,A=pad(C),pad(N),np.pad(A,1);m=A>th;s,nz=shade(N);k=np.floor(s*5.2)/5;v=C*(.22+1.05*k[...,None])*gain+(k>.95)[...,None]*.05;v=v**.80;e=N[...,2:3]
    if glow:v=np.where(e>.4,np.clip(C*1.35,0,1)**.8,v)
    q=near(np.clip(v,0,1),PAL);ix=(q*[255,255,255]).astype(int);code=ix[...,0]*65536+ix[...,1]*256+ix[...,2];t=tidy(tidy(code,m),m);q=np.stack([t>>16,(t>>8)&255,t&255],-1)/255.;q,m=outline(q,m);return rgba(q,m),e[...,0]
NULL=hx('0e0c16 1c1a2a 2e2b44 8c88b4 f4f2ff')
def ramp(c,g=0): # five steps, cold shadows, warm lights
    if abs(c[0]-.80)+abs(c[1]-.78)+abs(c[2]-.94)<.01:return NULL # nullstone: black, with a hard white edge
    c=np.array(c,'f4');c=c/c.max();r=[]
    for k,(v,wm) in enumerate(((.20,-.5),(.40,-.25),(.66,0),(.92,.12),(1.0,.55))):
        x=c*v if wm<=0 else c*v+(1-c*v)*wm;x=x+(np.array([.05,.02,.12])*-wm if wm<0 else 0);r.append(x)
    return np.clip(np.array(r),0,1)
ROCK=hx('17121a 2a232b 463b41 675a58 8e7e70')
def node(k,col,w=30):
    C,N,A=small(f'node{k}',w);C,N,A=pad(C),pad(N),np.pad(A,1);m=A>.45;s,nz=shade(N);ore=N[...,2]>.5;lum=C.mean(-1);i=np.clip(np.floor(s*5.4+(lum-.5)*1.2*ore-.55),0,4).astype(int);i=tidy(i+ore*10,m);ore=i>=10;i=i%10;R=ramp(col);q=np.where(ore[...,None],R[i],ROCK[np.clip(i,0,4)]);
    # each crystal keeps an inner edge where ore meets rock
    q,m=outline(q,m);return rgba(q,m)
def im(a):return Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'))

SK=["..#########..",".#WWWWWWWWL#.","#WWWWWWWWLLS#","#WWWWWWWLLSS#","#W###WL###LS#","#W#E#WL#E#LS#","#W###LL###SS#",".#LWL##LLSS#.","..#W#L#L#S#..","..#L#L#S#S#..","...#######..."]
def stamp(a,rows,x,y,pal):
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c!='.' and 0<=y+j<a.shape[0] and 0<=x+i<a.shape[1]:a[y+j,x+i,:3]=pal[c];a[y+j,x+i,3:]=1
def skpal(R,eye):return{'#':OUT,'W':R[4],'L':R[3],'S':R[2],'E':np.array(eye)}
BONE=hx('3e2b2c 725245 b89272 d9bb93 f3e3bd');rng=np.random.default_rng(7)
def put(a,s,x,y):
    h,w=s.shape[:2]
    for j in range(h):
        for i in range(w):
            if s[j,i,3]>.5 and 0<=y+j<a.shape[0] and 0<=x+i<a.shape[1]:a[y+j,x+i]=s[j,i] if a.shape[2]==4 else s[j,i,:3]
def vn(h,w,s,o=3): # soft noise
    r=np.zeros((h,w));k=1.;t=0
    for _ in range(o):
        g=rng.random((int(h/s)+3,int(w/s)+3));r+=k*np.asarray(Image.fromarray(g.astype('f4')).resize((int((g.shape[1])*s),int(g.shape[0]*s)),Image.BICUBIC))[:h,:w];t+=k;k*=.5;s=max(2,s/2)
    r/=t;return (r-r.min())/(r.max()-r.min())
def cells(h,w,sz,jit=.8,sy=1.):
    P=[(( i+.5+(rng.random()-.5)*jit)*sz+(j%2)*sz/2-sz,(j+.5+(rng.random()-.5)*jit)*sz*sy-sz) for j in range(int(h/sz/sy)+4) for i in range(int(w/sz)+4)];P=np.array(P);y,x=np.mgrid[0:h,0:w];D=np.maximum(abs(x[...,None]-P[:,0]),abs(y[...,None]-P[:,1])/sy)*.6+np.hypot(x[...,None]-P[:,0],(y[...,None]-P[:,1])/sy)*.5;return D.argmin(-1),np.sort(D,-1)[...,:2]
def stones(h,w,sz,R,jit=.8,sy=1.,gap=1.3): # paving: dark joints, a lit upper edge, a shaded lower one
    id_,D=cells(h,w,sz,jit,sy);e=D[...,1]-D[...,0];j=e<gap;p=np.pad(j,2,mode='edge');up=p[1:-3,2:-2]|p[2:-2,1:-3];dn=p[3:-1,2:-2]|p[2:-2,3:-1];b=rng.integers(0,3,id_.max()+1)[id_];n=vn(h,w,6);i=1+(b>0)+(n>.62)-(n<.30);i=np.where(up,i+1,i);i=np.where(dn,i-1,i);i=np.clip(i,1,len(R)-1);i[j]=0;sp=rng.random((h,w))<.018;i[sp&~j]=np.clip(i[sp&~j]-1,1,9);return R[i].copy(),id_,j
