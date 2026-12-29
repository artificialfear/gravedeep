# one floor per ore, 220 x 470, the top 60 rows are wall. floors 0, 2 and 10 come from pixart.py. needs no baked passes
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pixel as P
from pixel import *
import numpy as np
from PIL import Image
A='art/';H,W=470,220;K_=hx('0e080c')[0];by,bx=np.mgrid[0:H,0:W];CK=(bx+by)%2==0
def seed(n):P.rng=np.random.default_rng(n);return P.rng
def save(a,n):im(a).quantize(256,dither=0).save(A+n+'.png',optimize=True)
def bones(a,k,x0,x1,y0,y1,C=BONE):
    for _ in range(k):
        x,y=int(r.uniform(x0,x1)),int(r.uniform(y0,y1));d=r.integers(0,4);L=r.integers(7,12);dx,dy=((1,0),(1,1),(0,1),(1,-1))[d];Q=[(x+dx*i,y+dy*i) for i in range(L)];b=np.zeros((H,W),bool)
        for px,py in Q+[(x-dy,y+dx),(x+dy,y-dx),(Q[-1][0]-dy,Q[-1][1]+dx),(Q[-1][0]+dy,Q[-1][1]-dx)]:
            if 0<=py<H and 0<=px<W:b[py,px]=1
        edge(a,b);a[b]=C[3]*.9
def edge(a,b):
    p=np.pad(b,1);o=(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&~b;a[o]=K_
def wall(a,R,sz,sy,jit=.25):
    a[:60]=stones(60,W,sz,R,jit,sy,1.2)[0];foot(a,R)
def foot(a,R):
    a[54:60]=R[0]*.6;a[52:54]=R[1]
    for y in range(60,74):a[y]*=(.35+.65*(y-60)/14 if y%2 else .30+.6*(y-60)/14)
def cracks(a,sz,C,halo,k=1.,jit=.95): # glowing seams. returns the mask that pulses
    _,D=cells(H,W,sz,jit);e=D[...,1]-D[...,0];n=vn(H,W,26,4);w=k*(.7+3.0*np.clip(n-.38,0,1));lv=np.full((H,W),-1);lv[e<w+1.4]=0;lv[e<w]=1;lv[e<w*.6]=2;lv[e<w*.25]=3;a[(e<w+5)&(lv<0)&CK]=hx(halo)[0]
    for q in range(4):a[lv==q]=C[q]
    lv[:74]=-1;return lv
def glow(lv,c,n,k=1):
    g=np.zeros((H,W,4));g[lv>=k]=np.r_[hx(c)[0],1];im(g).save(A+n+'.png',optimize=True)
def pools(a,C,hi,t=.70,s=40,bub=0): # flat liquid with a dark rim and a lit lower lip
    n=vn(H,W,s,3);b=n>t;b[:78]=0;edge(a,b);a[b]=C[0];a[n*(b)>t+.05]=C[1];a[n*(b)>t+.13]=C[2]
    up=b&~np.pad(b,((1,0),(0,0)))[:-1];a[up]=C[0]*.55;g=(vn(H,W,7,2)>.80)&(n*b>t+.05);a[g&(by%3==0)]=hx(hi)[0]
    ys,xs=np.where(n*b>t+.06)
    for q in r.integers(0,max(1,len(ys)),bub if len(ys) else 0):
        y,x=ys[q],xs[q]
        if 80<y<H-4 and 3<x<W-4:a[y-1:y+2,x-1:x+2]=C[2];a[y-1,x-1]=hx(hi)[0];a[y+1,x+1]=C[0]
def patch(a,C,t,s=34): # dithered stain
    n=vn(H,W,s,4);a[(n>t)&CK]=C[0];a[n>t+.07]=a[n>t+.07]*.45+C[0]*.55;a[(n>t+.15)&CK]=C[1]
def dirt(R,s=30):
    n=vn(H,W,s,4);i=np.digitize(n,[.30,.44,.60,.76])+1;a=R[np.clip(i,1,4)].copy();sp=r.random((H,W));a[sp<.02]=R[1];a[sp>.985]=R[5];return a
def plates(R,w,h,y0=0,y1=H,riv=True):
    a=np.zeros((H,W,3));n=vn(H,W,9)
    for j,y in enumerate(range(y0-h,y1+h,h)):
        for x in range(-w+(j%2)*w//2,W+w,w):
            t=r.integers(2,4);Y=slice(max(0,y),max(0,min(H,y+h)));X=slice(max(0,x),max(0,min(W,x+w)));a[Y,X]=R[t]
            def put(yy,xx,c):
                if 0<=yy<H and 0<=xx<W:a[yy,xx]=c
            for q in range(w):put(y,x+q,R[0]);put(y+1,x+q,R[t+1]);put(y+h-1,x+q,R[t-1])
            for q in range(h):put(y+q,x,R[0]);put(y+q,x+1,R[t+1]) if q else 0;put(y+q,x+w-1,R[t-1])
            if riv:
                for yy,xx in((5,5),(5,w-5),(h-5,5),(h-5,w-5)):put(y+yy,x+xx,R[5]);put(y+yy+1,x+xx,R[0]);put(y+yy,x+xx+1,R[t-1])
    m=(n>.66);a[m&CK]*=.82;return a
def chain(a,x,y,dx,dy,n,C):
    for k in range(n):
        X,Y=int(x+dx*k*5),int(y+dy*k*5+3*np.sin(k*.5));b=np.zeros((H,W),bool);h=k%2
        for j in range(-1,2):
            for i in range(-2,3):
                if (abs(j)==1 or abs(i)==2) and not (abs(j)==1 and abs(i)==2) and 0<=Y+j<H and 0<=X+i<W and (not h or j==0):b[Y+j,X+i]=1
        edge(a,b);a[b]=C[1];a[b&~np.pad(b,((1,0),(0,0)))[:-1]]=C[2]
def skulls(a,L,k,eye):
    for x,y in L:stamp(a,SK,int(x),int(y),skpal(BONE*np.array(k),hx(eye)[0]))
def sides(e0,e1,step):
    return [(int((r.uniform(-9,e0+e1*np.sin(y*.05))) if not s else W-13-r.uniform(-9,e0+e1*np.sin(y*.045+1))),y) for y in range(70,470,step) for s in(0,1) for _ in(0,1)]
# 1 grave iron: rusted flags, old chains
r=seed(101);R=hx('120b0a 281813 3a241c 4e3225 664433 805a45');a=stones(H,W,25,R,.7)[0];patch(a,hx('5e2d18 74381c'),.62);patch(a,hx('24140f 5c2c17'),.70,22)
for q in((20,120,1,.35,24),(205,300,-1,.25,30),(40,420,1,-.2,16)):chain(a,*q,hx('2a2c3d 5b647a 93a0b0'))
bones(a,7,10,200,90,440);wall(a,R*.8,16,.6);save(a,'floor1')
# 3 witchsilver: frozen blue stone, silver seams
r=seed(103);R=hx('090f17 152130 1f2f3f 2c4152 3d5668 547082');a=stones(H,W,21,R,.8)[0];patch(a,hx('5b7f92 8fb4c4'),.70,30);lv=cracks(a,62,hx('16303f 4b7d93 9fd0e0 e6fbff'),'2c4a5c',.62);bones(a,8,10,200,90,440);wall(a,R*.85,15,.62)
for x in range(4,W,9): # icicles
    h=int(r.integers(4,15));w=2
    for q in range(h):a[52+q,x:x+(w if q<h*.6 else 1)]=hx('8fc4d8')[0] if q<h-2 else hx('e6fbff')[0]
save(a,'floor3');glow(lv,'e6fbff','glow3',2)
# 4 bloodglass: dark tile under standing blood
r=seed(104);R=hx('10060a 210c12 301219 42191f 562329 6e3035');a=stones(H,W,20,R,.35)[0];pools(a,hx('3e080e 62101a 7c151c'),'d8584a',.64,44);bones(a,10,10,200,90,440);skulls(a,[(30,190),(170,130),(120,390),(182,330)],[.78,.62,.58],'0e080c');wall(a,R*.85,15,.62)
for x in r.integers(4,W-4,16): # it runs down the wall
    h=int(r.integers(12,50));a[4:4+h,x:x+2]=hx('8a1218')[0];a[4+h,x:x+2]=hx('d8382c')[0]
save(a,'floor4')
# 5 plague copper: verdigris, slime
r=seed(105);R=hx('07110d 11221a 193127 244436 335846 48715b');a=stones(H,W,17,R,.9)[0];patch(a,hx('4a3a22 7a5a30'),.72,26);pools(a,hx('103c25 195a36 24744a'),'7fd6a0',.67,36,60);bones(a,9,10,200,90,440);wall(a,R*.85,14,.65);save(a,'floor5')
# 6 tombgold: burial tiles, gold laid between them
r=seed(106);R=hx('110b07 21160d 2f2112 3f2e18 53401f 6c532e');a=plates(R,28,28,riv=False);G=hx('4a300e 8a5e1a bc8a30 ffe890')
for y in range(0,H,56):a[y:y+2]=G[1];a[y]=G[2]
for x in range(0,W,56):a[:,x:x+2]=G[1];a[:,x]=G[2]
for y in range(28,H,56):
    for x in range(28,W,56): # an eye in every fourth tile
        for q in range(-7,8):
            h=int(round(4*(1-(q/7.5)**2)**.5*1.0))
            for s in(-h,h):
                if 0<=y+s<H and 0<=x+q<W:a[y+s,x+q]=G[1]
        if y+2<H:a[y-1:y+2,x-1:x+2]=G[2]
n=vn(H,W,30,4);a[n>.62]*=.62;a[(n>.55)&(n<=.62)&CK]*=.68
for _ in range(46):
    x,y=r.integers(4,W-6),r.integers(80,H-6);b=np.zeros((H,W),bool);b[y:y+2,x:x+3]=1;edge(a,b);a[y,x:x+3]=G[3] if r.random()<.4 else G[2];a[y+1,x:x+3]=G[1]
bones(a,7,10,200,90,440);wall(a,R*.85,18,.6,.05);a[26:28]=G[1];a[26]=G[2];foot(a,R*.85);save(a,'floor6')
# 7 nightshard: violet glass, light in the breaks
r=seed(107);R=hx('090512 140c24 1d1334 2a1c46 3a295c 50397a');a=stones(H,W,24,R,1.)[0];lv=cracks(a,54,hx('24104e 5a2cb8 9a66f0 e6d4ff'),'30185e',.8);sp=(r.random((H,W))<.0022)&(by>80)&(lv<0);a[sp]=hx('d8c4ff')[0];bones(a,8,10,200,90,440,BONE*[.8,.75,.95]);wall(a,R*.85,19,.8,.8);save(a,'floor7');glow(lv,'f0e4ff','glow7',2)
# 8 marrowite: inside something. ribs along both sides
r=seed(108);R=hx('16080c 2a1016 3b181d 4d2226 603031 7a443f');a=dirt(R,34);_,D=cells(H,W,38,1.);e=D[...,1]-D[...,0];n=vn(H,W,30,3);v_=(e<1.5+1.6*n)&(n>.42);a[v_]=hx('8a2028')[0];a[(e<.7)&(n>.42)]=hx('c4483e')[0]
for y in range(84,H,26):
    for s in(0,1):
        L=int(r.integers(34,50));b=np.zeros((H,W),bool)
        for q in range(L):
            yy=int(y+(q/L)**2.2*15);x=q if not s else W-1-q
            for t in range(4 if q<L*.6 else 3 if q<L*.88 else 2):
                if yy+t<H:b[yy+t,x]=1
        edge(a,b);C=BONE*[.92,.78,.72];a[b]=C[2];u=b&~np.pad(b,((1,0),(0,0)))[:-1];a[u]=C[4];l=b&~np.pad(b,((0,1),(0,0)))[1:];a[l]=C[1]
a[:54]=R[0]
for y in range(-4,50,9):
    for x in range(-6+(y//9%2)*6,W,12):stamp(a,SK,x,y,skpal(BONE*[.62,.44,.42],K_))
foot(a,R*.8);save(a,'floor8')
# 9 hollow steel: riveted plate
r=seed(109);R=hx('090d16 151c2a 1f2939 2c394e 3d4d66 566985');a=plates(R,44,32)
for y,x in((130,66),(258,132),(386,22)): # vents
    a[y:y+24,x+6:x+38]=R[0]
    for k in range(3,24,5):a[y+k:y+k+2,x+8:x+36]=R[4];a[y+k,x+8:x+36]=R[5]
patch(a,hx('4a2c1e 6e3e24'),.76,20)
for q in((200,110,-1,.5,18),(12,330,1,.2,22)):chain(a,*q,hx('2a2c3d 6b7890 a8b8cc'))
bones(a,7,10,200,90,440);b=plates(R*.8,30,18);a[:60]=b[:60];foot(a,R*.8);save(a,'floor9')
# 11 godrot: a god's grave gone green
r=seed(111);R=hx('0a0e06 171d0b 232a10 313b17 424e20 5a6832');a=dirt(R,28);lv=cracks(a,48,hx('1e3408 5c8a12 a8d82c f2ffb0'),'34500e',.85)
for x,y in sides(15,8,9):skulls(a,[(x,y)],[.72,.80,.50],'c8ff3c')
bones(a,14,30,190,80,450,BONE*[.8,.88,.6]);a[:54]=R[0]
for y in range(-4,50,9):
    for x in range(-6+(y//9%2)*6,W,12):stamp(a,SK,x,y,skpal(BONE*[.46,.54,.32],hx('8ab81e')[0] if r.random()<.16 else K_))
lv[:,:22]=-1;lv[:,-22:]=-1;foot(a,R*.8);save(a,'floor11');glow(lv,'f2ffb0','glow11',2)
# ---- the deep
def disc(a,x,y,R_,c):
    m=np.hypot(bx-x,by-y)<R_;a[m]=hx(c)[0];return m
def seg(a,x0,y0,x1,y1,c,w=.6,dash=0):
    n=int(max(abs(x1-x0),abs(y1-y0)))+1
    for i in range(n):
        if dash and i%dash>=dash//2:continue
        X,Y=int(round(x0+(x1-x0)*i/n)),int(round(y0+(y1-y0)*i/n))
        if 0<=X<W and 0<=Y<H:a[Y,X]=hx(c)[0] if isinstance(c,str) else c
# 12 drownstone: the choir's nave, knee deep
r=seed(212);R=hx('050f12 0c2125 14323a 1d454e 2a5b64 3f7780');a=stones(H,W,23,R,.45)[0];pools(a,hx('06303a 0a4752 10606a'),'9af4ee',.50,64);skulls(a,[(26,170),(176,112),(150,300),(40,372),(182,410)],[.55,.80,.80],'0e080c')
for x,y in((70,130),(150,205),(60,290),(140,380),(96,440)): # rings on the water
    for q,c in((5,'2f98a0'),(10,'1b7882'),(16,'125f69')):
        d=np.hypot(bx-x,(by-y)*1.9);m=(abs(d-q)<.75)&((bx//3+by)%3>0);a[m]=hx(c)[0]
bones(a,8,10,200,90,440,BONE*[.75,.95,.95]);wall(a,R*.85,17,.62)
for x in r.integers(3,W-3,22):
    h=int(r.integers(14,50));a[3:3+h,x]=hx('2f98a0')[0];a[3+h:5+h,x]=hx('b0fff8')[0]
save(a,'floor12')
# 13 choirglass: tiles under fallen windows
r=seed(113);R=hx('0d0812 1c1324 291c34 382746 4b365c 644a78');a=plates(R,22,22,riv=False);GC=hx('c4489c 8a4ad8 3a78d0 d8a03c e070b8 5a2c98')
id_,D=cells(H,W,11,1.);e=D[...,1]-D[...,0];n=vn(H,W,44,3);n[:80]=0;m=n>.60;col=GC[r.integers(0,6,id_.max()+1)][id_]*(.45+.45*r.random(id_.max()+1)[id_])[...,None];keep=r.random(id_.max()+1)[id_]<.80;g_=m&keep;edge(a,g_);a[g_]=col[g_];a[g_&(e<1.2)]=K_;hi=g_&(e>=1.2)&(e<2.4)&(np.roll(e,1,0)<1.2);a[hi]=np.clip(a[hi]*1.7+.12,0,1);gm=g_&(e>4)&(r.random(id_.max()+1)[id_]<.35)
bones(a,8,10,200,90,440);a[:60]=stones(60,W,15,R*.8,.25,.62,1.2)[0];gw=np.zeros((H,W),bool)
for x0 in range(8,W-20,34): # lancet windows
    for y in range(6,48):
        h=min(10,int(3.2*(y-5)**.5));
        for x in range(10-h,10+h+1):
            ed=abs(x-10)>=h-1 or y>45;ld=(x==10)or(y%11==0);a[y,x0+x]=K_ if ed or ld else GC[(x//5+y//11+x0)%6]*(.62+.25*((x+y)%7<2))
            if not(ed or ld):gw[y,x0+x]=1
foot(a,R*.85);save(a,'floor13');g=np.zeros((H,W,4));g[gm|gw&CK]=np.r_[hx('ffd8f4')[0],1];g[gm|gw,3]*=.55;im(g).save(A+'glow13.png',optimize=True)
# 14 mournsilk: everything is wrapped
r=seed(114);R=hx('0b0b12 191a24 262833 363945 494d5a 646976');a=stones(H,W,22,R,.7)[0]
def web(x,y,L,k,ph,arc=6.283,c1='7c8296',c2='aab0c0'):
    A_=[ph+arc*i/k for i in range(k+(arc<6))];Lx=[L*r.uniform(.75,1.1) for _ in A_]
    for t,l in zip(A_,Lx):seg(a,x,y,x+np.cos(t)*l,y+np.sin(t)*l,c1)
    for q in range(1,6):
        for i in range(len(A_)-(arc<6)):
            t0,t1=A_[i],A_[(i+1)%len(A_)];f=q/6.2;p0=(x+np.cos(t0)*Lx[i]*f,y+np.sin(t0)*Lx[i]*f);j=(i+1)%len(A_);p1=(x+np.cos(t1)*Lx[j]*f,y+np.sin(t1)*Lx[j]*f);md=((p0[0]+p1[0])/2*.93+x*.07,(p0[1]+p1[1])/2*.93+y*.07);seg(a,*p0,*md,c2 if q%2 else c1);seg(a,*md,*p1,c2 if q%2 else c1)
web(62,176,54,11,.2);web(166,316,48,10,.5);web(0,74,72,5,0,1.5);web(W,74,64,5,1.6,1.5);web(40,430,40,9,.1);web(W-2,452,60,5,3.2,1.5)
for x,y,h in((20,250,26),(196,214,30),(118,96,20),(188,398,28),(22,340,24),(108,400,18)): # someone is in there
    m=((bx-x)/7.5)**2+((by-y)/(h/2.))**2<1;edge(a,m);a[m]=hx('8c91a3')[0];a[m&(bx<x-1)]=hx('b9bdcb')[0];a[m&(bx<x-3)&(by<y)]=hx('e4e6f0')[0];a[m&((by*2+bx)%7<2)]*=.72;a[m&(bx>x+4)]=hx('5b6072')[0]
bones(a,6,30,190,90,440);wall(a,R*.8,16,.62)
for x in range(0,W,11):
    s_=int(r.integers(8,30))
    for q in range(12):a[min(59,int(4+s_*(1-((q-5.5)/5.5)**2))),min(W-1,x+q)]=hx('aab0c0')[0]
save(a,'floor14')
# 15 leechstone: they are fed
r=seed(115);R=hx('12050c 240a18 370f24 4c1631 65203f 842f52');a=dirt(R,30);_,D=cells(H,W,42,1.);e=D[...,1]-D[...,0];n=vn(H,W,28,3);v_=(e<1.8+1.8*n)&(n>.36);a[v_]=hx('6e0c38')[0];a[(e<.8)&(n>.36)]=hx('a8285c')[0];pools(a,hx('3a0418 560824 7a0c34'),'ff7aa8',.74,34)
for _ in range(24):
    x,y,t=r.uniform(12,W-12),r.uniform(88,H-12),r.uniform(0,6.28);L=int(r.integers(9,17));b=np.zeros((H,W),bool);hd=None
    for q in range(L):
        X,Y=x+np.cos(t+np.sin(q*.35)*.6)*q,y+np.sin(t+np.sin(q*.35)*.6)*q;w_=1.6+2.0*np.sin(3.14*(q+1)/(L+1));b|=np.hypot(bx-X,by-Y)<w_;hd=(X,Y)
    edge(a,b);a[b]=hx('2c1020')[0];u=b&~np.pad(b,((1,0),(0,0)))[:-1];a[u]=hx('8a5470')[0];a[np.roll(u,1,0)&b]=hx('54283f')[0];disc(a,hd[0],hd[1],1.3,'f0508c')
bones(a,6,20,200,90,440);wall(a,R*.85,18,.7,.6);save(a,'floor15')
# 16 fallen star: it came through the ceiling
r=seed(116);R=hx('04050f 0a0e22 111833 192447 24335f 34487e');a=stones(H,W,27,R,.95)[0];cx,cy=118,262;g=np.zeros((H,W,4));d=np.hypot(bx-cx,(by-cy)*1.25)
for q,k in((66,.72),(50,.55),(34,.42)):a[(d<q+vn(H,W,12)*10)]*=k
for i in range(17): # scorch
    t=i*6.283/17+r.uniform(-.1,.1);L=r.uniform(80,170);seg(a,cx+np.cos(t)*30,cy+np.sin(t)*24,cx+np.cos(t)*L,cy+np.sin(t)*L*.8,'2c4cb0');seg(g[...,:3],cx+np.cos(t)*30,cy+np.sin(t)*24,cx+np.cos(t)*L*.7,cy+np.sin(t)*L*.56,'6a9cff')
g[...,3]=(g[...,:3].sum(-1)>0)*1.
for q in range(-11,12): # what fell
    for u,v in((q,0),(0,q),(q//2,q//2),(q//2,-q//2)):
        c=hx('e8f0ff')[0] if abs(q)<4 else hx('7aa8ff')[0] if abs(q)<8 else hx('3a62d0')[0];a[cy+v,cx+u]=c;g[cy+v,cx+u]=np.r_[1,1,1,1]
S_=[(int(r.uniform(8,W-8)),int(r.uniform(84,H-8))) for _ in range(64)]
for i,(x,y) in enumerate(S_):
    big=i%5==0;c='e8f0ff' if i%3 else '7aa8ff';a[y,x]=hx(c)[0]
    if big:
        for q in(1,2):
            for u,v in((q,0),(-q,0),(0,q),(0,-q)):
                if 0<=y+v<H and 0<=x+u<W:a[y+v,x+u]=hx('7aa8ff' if q==1 else '34549c')[0];g[y+v,x+u]=np.r_[hx('9cc0ff')[0],1]
B_=[S_[i] for i in range(0,64,5)]
for p0,p1 in zip(B_,B_[1:]):
    if np.hypot(p0[0]-p1[0],p0[1]-p1[1])<150:seg(a,*p0,*p1,'34549c',dash=6)
wall(a,R*.85,20,.8,.7);save(a,'floor16');im(g).save(A+'glow16.png',optimize=True)
# 17 widowlight: a candle for each of them
r=seed(117);R=hx('060d0c 0f1c1a 182a27 233b36 325048 48695e');a=plates(R,36,24,riv=False);n=vn(H,W,30,4);a[n>.66]*=.66;g=np.zeros((H,W,4));Q=sorted([(int(x),int(y)) for x,y in sides(24,14,11)]+[(int(r.uniform(50,170)),int(r.uniform(96,440))) for _ in range(9)],key=lambda p:p[1])
for x,y in Q:
    x=min(max(x,3),W-5);h=int(r.integers(5,15));d=np.hypot(bx-x,by-(y-h-3));a[(d<13)&CK]=a[(d<13)&CK]*.6+hx('2c8a66')[0]*.4;a[d<7]=a[d<7]*.65+hx('3fae80')[0]*.35
    m=((bx-x)/5.)**2+((by-y)/2.2)**2<1;edge(a,m);a[m]=hx('b8b496')[0];b=np.zeros((H,W),bool);b[max(0,y-h):y+1,x-1:x+2]=1;edge(a,b);a[b]=hx('d9d4b4')[0];a[max(0,y-h):y+1,x+1]=hx('8f8a6c')[0]
    for q,(w_,c) in enumerate(((0,'eafff2'),(1,'8affc4'),(1,'3fe09a'),(0,'8affc4'))):
        Y=y-h-1-q
        if Y>=0:a[Y,x-w_:x+w_+1]=hx(c)[0];g[Y,x-w_:x+w_+1]=np.r_[hx('d8ffe8')[0],1]
bones(a,6,40,180,90,440);wall(a,R*.85,17,.6);save(a,'floor17');im(g).save(A+'glow17.png',optimize=True)
# 18 crownfire: a throne room that never went out
r=seed(118);R=hx('0c0806 1c120c 2a1b12 3a2617 4e341e 6a4a2a');a=plates(R,40,40,riv=False);lv=cracks(a,64,hx('5a2204 c4660c ffc01e fff8c0'),'5a2c08',1.05)
def crown(x,y):
    rows=["d...d...d","dd.ddd.dd","ddddddddd","crccrccrc","ccccccccc"];b=np.zeros((H,W),bool)
    for j,q in enumerate(rows):
        for i,c in enumerate(q):
            if c!='.':b[y+j,x+i]=1
    edge(a,b)
    for j,q in enumerate(rows):
        for i,c in enumerate(q):
            if c!='.':a[y+j,x+i]=hx({'d':'ffe070','c':'c88a20','r':'c02a1a'}[c])[0]
for x,y in((30,130),(160,100),(96,214),(180,268),(24,306),(140,366),(60,420),(188,434)):crown(x,y)
for _ in range(40):
    x,y=r.integers(4,W-6),r.integers(80,H-6);b=np.zeros((H,W),bool);b[y:y+2,x:x+3]=1;edge(a,b);a[y,x:x+3]=hx('ffe070')[0];a[y+1,x:x+3]=hx('9c6a18')[0]
skulls(a,[(66,120),(20,220),(150,310),(100,440)],[.75,.62,.42],'ffc01e');bones(a,8,10,200,90,440,BONE*[.8,.7,.55]);wall(a,R*.85,19,.6,.1);a[24:27]=hx('c4660c')[0];a[24]=hx('ffe070')[0];foot(a,R*.85);save(a,'floor18');glow(lv,'fff8c0','glow18',2)
# 19 nullstone: what is left of the floor
r=seed(119);R=hx('08070e 1e1d2a 302f40 45445a 605f7a 8f8eac');id_,D=cells(H,W,40,.95);e=D[...,1]-D[...,0];drop=r.random(id_.max()+1)[id_]<.13;v_=(e<7+4*vn(H,W,16))|drop;a=np.zeros((H,W,3))+hx('030208')[0];n=vn(H,W,10,3);i=np.clip(2+(n>.6)-(n<.34),1,4);s_=~v_;a[s_]=R[i][s_]
up=s_&np.pad(v_,((1,0),(0,0)))[:-1];lf=s_&np.pad(v_,((0,0),(1,0)))[:,:-1];a[lf]=R[4];a[up]=hx('f4f2ff')[0];a[np.roll(up,1,0)&s_]=R[5]
for q in range(1,7): # the broken edge below each slab
    m=v_&np.roll(s_,q,0)&~np.roll(up,0,0);m[:q]=0;a[m&(np.roll(s_,1,0)|(vn(H,W,5)>q*.13))]=R[1]*(1-q*.11)
st=v_&(r.random((H,W))<.012);a[st]=hx('8c88b4')[0];g=np.zeros((H,W,4));g[up&(vn(H,W,20)>.5)]=np.r_[hx('ffffff')[0],1];g[st]=np.r_[hx('ffffff')[0],1];g[:74]=0
bones(a,7,20,200,90,440,BONE*[.85,.85,1.]);a[:54]=hx('030208')[0]
for y in range(-4,50,9):
    for x in range(-6+(y//9%2)*6,W,12):
        if r.random()<.86:stamp(a,SK,x,y,skpal(BONE*[.30,.30,.42],hx('f4f2ff')[0] if r.random()<.14 else K_))
foot(a,R*.7);save(a,'floor19');im(g).save(A+'glow19.png',optimize=True)
