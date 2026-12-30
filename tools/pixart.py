# draws every picture in the game at pixel size, into art/
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pixel import *
import json,subprocess
A='art/';T=json.loads(subprocess.check_output(['node','-e','const t=require("./tune.js");console.log(JSON.stringify({o:t.ores.map(x=>[x[2],x[3]]),d:Object.values(t.draughts).map(x=>x.tint)}))']))
def sheet(L,n,w,h,cols):
    W=Image.new('RGBA',(w*cols,h*((len(L)+cols-1)//cols)))
    for i,a in enumerate(L):q=im(a);W.paste(q,((i%cols)*w+(w-q.width)//2,(i//cols)*h+(h-q.height)),q)
    W.save(A+n+'.png',optimize=True);return W
# ---- ore rocks, 32 square: plain, gilded, white flash
def rockf(k,c):
    a=node(k,c)
    if k==2:stamp(a,SK,10,2,skpal(ramp(c),OUT*1.2))
    return a
N=[rockf(k,c) for c,k in T['o']];G=[rockf(k,[1,.70,.16]) for c,k in T['o']];W_=[np.dstack([np.ones(a.shape[:2]+(3,)),a[...,3]]) for a in N];sheet(N+G+W_,'nodes',32,32,len(N))
# ---- familiars, 38 x 34: four wing beats by four masks
M=[(BONE,hx('ffb347')[0]),(hx('3a1014 5e161a 8c2320 de6a2c f29b3c'),hx('fff2b0')[0]),(hx('40270f 6b4418 9c6a22 cf9c35 fbd06a'),hx('e6ece6')[0]),(hx('1d2b24 30483a 4c6f52 7a9c68 b7d28a'),hx('d6ff7a')[0]),(hx('14141e 23253a 343850 4c5270 707896'),hx('ff4a3a')[0])];F=[]
for R,e in M:
    for i in range(4):
        a,_=sprite(f'fam{i}',36);b=np.zeros((34,38,4));h=a.shape[0];cy=np.array([15,17,15,15])[i];put(b,a,0,0 if h<=34 else 0);b=b[:34];ys=np.where(b[...,3]>.5)[0];stamp(b,SK,12,12,skpal(R,e))
        for x,y,c in((18,11,'d9bb93'),(18,10,'d9bb93'),(19,11,'b89272'),(19,10,'f3e3bd'),(18,8,'f29b3c'),(19,8,'fbd06a'),(18,7,'fbd06a'),(19,9,'f29b3c'),(18,9,'fff2b0'),(18,6,'f29b3c')):b[y,x]=np.r_[hx(c)[0],1]
        F.append(b)
sheet(F,'fam',38,34,4);im(np.pad(F[1],((0,0),(0,0),(0,0)))).save(A+'famface.png')
# ---- the pick, eight steps from strike to lift. tip points are written for the game
C=rd('pick.c')[:,::-1];Nn=rd('pick.n')[:,::-1].copy();Nn[...,0]=1-Nn[...,0];hd=np.zeros(C.shape[:2],bool);hd[:285]=1;g_=C[...,:3].mean(-1);hd&=~((abs(np.arange(C.shape[1])-360)<52)[None]&(np.arange(C.shape[0])>232)[:,None]);C=C.copy();C[...,:3][hd]=(g_[...,None]*[1.5,1.62,1.95])[hd];z=1300;h,w=C.shape[:2];ox,oy=(z-w)//2,(z-h)//2;c2=np.zeros((z,z,4),'f4');n2=np.full((z,z,3),.5,'f4');n2[...,2]=0;c2[oy:oy+h,ox:ox+w]=C;n2[oy:oy+h,ox:ox+w]=Nn
def wr(f,a):open(B+f,'wb').write(np.array([a.shape[1],a.shape[0],a.shape[2]],'<i4').tobytes()+(a*255).astype('u1').tobytes())
wr('pk.c',c2);wr('pk.n',n2);PK=[];tips=[];S=124
for k in range(8):
    a=np.degrees(.22+(-.85-.22)*k/7);q,_=sprite('pk',S,a,gain=2.9);PK.append(q);t=np.radians(a);u=360/.92*S/z;tx,ty=-.81*u,.57*u;tips.append([round(S/2+1+tx*np.cos(t)-ty*np.sin(t)),round(S/2+1-(tx*np.sin(t)+ty*np.cos(t)))])
# ---- obelisks: drawn by hand. five kinds, 120 x 150, marks on a second sheet so they can pulse
KIND=[('0e0a14 1c1626 322a40 4c4360 6f6688 9a93b0','f29b3c fff2b0'),('16080c 2c1016 4a1a20 702a2c 9a4438 c87a5a','ff5a3a ffd0a0'),('08120f 122620 1f4034 34604a 578a64 8cba86','a8ff6a f0ffc0'),('0a0c1e 161a3a 262c5c 3c4688 5e6cb4 94a4dc','7ad0ff e8faff'),('1c1206 38240c 5c3e14 8a6420 bc922e ecc85a','c8321e ffd27a')]
def poly(a,P,c):
    y,x=np.mgrid[0:a.shape[0],0:a.shape[1]];m=np.ones(x.shape,bool);n=len(P);s=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
    for i in range(n):(x0,y0),(x1,y1)=P[i],P[(i+1)%n];m&=((x1-x0)*(y+.5-y0)-(y1-y0)*(x+.5-x0))*(1 if s>0 else -1)>=0
    a[m]=np.r_[c,1];return m
def spire(a,g,cx,y0,y1,w0,w1,R,E,seed,tip):
    r=np.random.default_rng(seed);k=cx+round(w1*.28);L0,L1=cx-w0,cx-w1;R0,R1=cx+w0,cx+w1;kt=cx+round(w0*.28)
    lit=poly(a,[(L0,y0),(kt,y0),(k,y1),(L1,y1)],R[3]);drk=poly(a,[(kt,y0),(R0,y0),(R1,y1),(k,y1)],R[1]);tl=poly(a,[(L0,y0),(kt,y0),(cx+1,y0-tip)],R[4]);td=poly(a,[(kt,y0),(R0,y0),(cx+1,y0-tip)],R[2])
    n=vn(*a.shape[:2],7);a[lit&(n>.60)]=np.r_[R[4],1];a[lit&(n<.30)]=np.r_[R[2],1];a[drk&(n>.62)]=np.r_[R[2],1]
    for y in range(y0,y1):
        t=(y-y0)/(y1-y0);xl=round(L0+(L1-L0)*t);xk=round(kt+(k-kt)*t);xr=round(R0+(R1-R0)*t)
        a[y,xl:xl+1]=np.r_[R[5],1];a[y,xk-1]=np.r_[R[5] if y%9 else R[3],1];a[y,xr-1]=np.r_[R[0],1]
    for y in range(y0+7,y1-7,8):
        t=(y-y0)/(y1-y0);xl=L0+(L1-L0)*t;xk=kt+(k-kt)*t;xr=R0+(R1-R0)*t
        for face,(p,q) in enumerate(((xl+3,xk-4),(xk+3,xr-3))):
            nx=int((q-p+1)//6)
            for i in range(nx):
                x=round(p+(q-p-(nx*6-1))/2+i*6)
                if r.random()<.16:continue
                b=r.random((5,3))<.58;b[:,1]|=r.random(5)<.5;b[[0,4],1]=True
                for j in range(5):
                    for u in range(5 if face==0 else 4):
                        v=min(u,4-u)
                        if b[j,v]:X,Y=x+u,y+j;a[Y,X]=np.r_[R[0],1];g[Y,X]=np.r_[E[1] if v==2 and face==0 else E[0],1 if face==0 else .99]
OB=[];OG=[]
for i,(r,e) in enumerate(KIND):
    R,E=hx(r),hx(e);a=np.zeros((150,120,4));g=np.zeros((150,120,4))
    if i in(1,3,4):
        spire(a,g,26,72-6*(i==4),126,8,12,R,E,40+i,12);spire(a,g,94,64+8*(i==4),126,8,12,R,E,50+i,12)
    if i in(2,4):spire(a,g,38,50,126,8,12,R,E,60+i,14);spire(a,g,83,44,126,8,12,R,E,70+i,14)
    spire(a,g,60,34,130,15,25,R,E,80+i,22)
    if i in(0,2,3):
        for x,y in((14,44),(104,40),(10,74),(108,72),(20,96),(101,99)):
            for dx in range(9):
                for dy in range(11):a[y+dy,x+dx]=np.r_[R[4 if dx==0 or dy==0 else 1 if dx==8 or dy==10 else 3],1]
            for d in range(5):a[y+3+d,x+4]=np.r_[R[0],1];g[y+3+d,x+4]=np.r_[E[1],1]
    # the ground it stands in
    br=np.random.default_rng(9+i)
    for q in range(26):
        x=int(8+br.random()*100);y=int(124+br.random()*18-abs(x-60)*.06);s=int(5+br.random()*6)
        if abs(x-60)>50:s=5
        rr=[(x-s,y+s//2),(x-s//2,y-s//2),(x+s//2,y-s//2-1),(x+s,y+s//2),(x+s//2,y+s),(x-s//2,y+s)];poly(a,rr,ROCK[2]);poly(a,rr[:3]+[(x,y+1)],ROCK[3]);poly(a,[rr[3],rr[4],rr[5],(x,y+2)],ROCK[1]);g[max(0,y-s):y+s,max(0,x-s):x+s]=0
    m=a[...,3]>.5;c,m=outline(a[...,:3],m);OB.append(rgba(c,m));OG.append(g)
sheet(OB+OG,'obelisk',120,150,5)
def mini():
    a=np.zeros((40,26,4));R=hx(KIND[0][0]);poly(a,[(7,9),(14,9),(15,34),(4,34)],R[3]);poly(a,[(14,9),(18,9),(22,34),(15,34)],R[1]);poly(a,[(7,9),(14,9),(13,1)],R[4]);poly(a,[(14,9),(18,9),(13,1)],R[2])
    for y in range(9,34):a[y,int(7-3*(y-9)/25)]=np.r_[R[5],1];a[y,14]=np.r_[R[5],1]
    for y in(13,18,23,28):
        for x,w in((8,2),(11,2),(17,2)):a[y:y+3,x:x+w]=np.r_[hx('f29b3c')[0],1];a[y+1,x]=np.r_[hx('fff2b0')[0],1]
    for x,y,w in((1,33,8),(9,34,9),(17,33,8)):a[y:y+5,x:x+w]=np.r_[ROCK[2],1];a[y:y+1,x+1:x+w-1]=np.r_[ROCK[4],1];a[y+4,x:x+w]=np.r_[ROCK[1],1]
    q,m=outline(pad(a)[...,:3],pad(a)[...,3]>.5);im(rgba(q,m)).save(A+'ob.png');return rgba(q,m)[:,1:27]
mini()
# ---- icons
O=[rockf(k,c) for c,k in T['o']];I=[]
for c,k in T['o']:
    C_,N_,A_=small('ingot',30);C_,N_,A_=pad(C_),pad(N_),np.pad(A_,1);m=A_>.45;s,_=shade(N_);i=tidy(np.clip(np.floor(s*5.6-.5),0,4).astype(int),m);q,m=outline(ramp(c)[i],m);I.append(rgba(q,m))
sheet(O+I,'ores',32,32,len(O))
def glass(n,c,w=30):
    C_,N_,A_=small(n,w);C_,N_,A_=pad(C_),pad(N_),np.pad(A_,1);base,_=sprite(n,w,glow=False);g=N_[...,2]>.4;m=A_>.45;s,_=shade(N_);i=np.clip(np.floor(s*5.8-.6),0,4).astype(int);a=base.copy();q=ramp(c)[i];a[...,:3]=np.where((g&m)[...,None],q,a[...,:3]);return a
def chest(R,I,sk):
    a=np.zeros((24,30,4));z=lambda y0,y1,x0,x1,c:a.__setitem__((slice(y0,y1),slice(x0,x1)),np.r_[c,1])
    z(3,11,1,29,R[2]);z(3,5,2,28,R[3]);z(2,3,3,27,R[3]);z(9,11,1,29,R[1]);z(12,23,1,29,R[2]);z(12,13,1,29,R[3]);z(17,18,1,29,R[1]);z(21,23,1,29,R[1]);z(11,12,1,29,R[0])
    for x in(3,23):z(2,23,x,x+4,I[1]);z(2,23,x,x+1,I[2]);z(2,23,x+3,x+4,I[0]);z(3,4,x+1,x+3,I[3]);z(14,15,x+1,x+3,I[3])
    if sk:stamp(a,SK,9,9,skpal(BONE,hx('b93a26')[0]))
    else:z(9,16,12,18,I[1]);z(9,10,12,18,I[3]);z(9,16,12,13,I[2]);z(12,15,14,16,OUT)
    q,m=outline(pad(a)[...,:3],pad(a)[...,3]>.5);return rgba(q,m)
def tome():
    a=np.zeros((28,23,4));z=lambda y0,y1,x0,x1,c:a.__setitem__((slice(y0,y1),slice(x0,x1)),np.r_[c,1]);R=hx('2c1838 4b2760 744394 a873c4');z(1,27,1,22,R[1]);z(1,2,1,22,R[2]);z(1,27,1,4,R[0]);z(24,26,4,22,hx('d9bb93')[0]);z(26,27,1,22,R[0]);z(25,26,4,22,hx('936f58')[0])
    for y,x in((2,18),(20,18),(2,5),(20,5)):z(y,y+3,x,x+3,hx('cf9c35')[0]);z(y,y+1,x,x+3,hx('fbd06a')[0])
    stamp(a,SK,6,6,skpal(BONE,hx('ffb347')[0]));q,m=outline(pad(a)[...,:3],pad(a)[...,3]>.5);return rgba(q,m)
def art(rows,pal):
    h,w=len(rows),max(map(len,rows));a=np.zeros((h,w,4));stamp(a,rows,0,0,{k:hx(v)[0] for k,v in pal.items()});q,m=outline(pad(a)[...,:3],pad(a)[...,3]>.5);return rgba(q,m)
BR={'a':'40270f','b':'6b4418','c':'9c6a22','d':'cf9c35','e':'fbd06a','k':'0e080c','r':'b93a26','w':'fff2b0'}
bell_=["..........edd...........",".........e...c..........",".........d...b..........",".........edcbb..........","........eddccbb.........",".......eddcccbbb........","......eddccccbbba.......","......eddccccbbba.......",".....eeddccccbbbaa......",".....eddcccccbbbaa......",".....eddcckccbbbaa......",".....eddcckkcbbbaa......","....eeddccckcbbbbaa.....","....eddccckkcbbbbaa.....","....eddccckccbbbbaa.....","...eeddcckkccbbbbbaa....","...eddccckcccbbbbbaa....","..eeddcccccccbbbbbbaa...",".wweeeddddddddcccccbbb..","eeeeedddddddccccccbbbba.",".aaaaaaaaaaaaaaaaaaaaa..",".........kccbk..........","..........dcb...........","..........cbb..........."]
bowl_=["......ee....dd..........","....eeddc.eeddc..rr.....","...edddcceddddccrwrr....","..eeedcceeedccccrrrrd...",".cddeeddcdddeecceeddcc..","aabbccddddddccccccbbbaaa","bccccccccccccccccbbbbbba","bcdccccccccccccccbbbbbba",".bcdcccccccccccccbbbbba.",".bccdccccccccccccbbbbba.","..bccdcccccccccbbbbbba..","...bcccccccccccbbbbba...","....bbccccccccbbbbba....","......bbbbbbbbbbaa......","........abbbbbba........",".......abbbbbbbba......."]
n='nail coin shackle candle tooth idol pot chain plenty memory echo jar casket reliq bowl ruby'.split();ic=[glass(x,(.95,.10,.08)) if x=='ruby' else glass(x,(.55,.9,.7)) if x=='jar' else sprite(x,30)[0] for x in n]+[glass('vial',c) for c in T['d']];ic[10],ic[14],ic[12],ic[13],ic[9]=art(bell_,BR),art(bowl_,BR),chest(hx('2a1510 4a2618 6b3a20 93562c'),hx('2a2c3d 5b647a 8490a3 b7c2c9'),0),chest(hx('40270f 6b4418 9c6a22 cf9c35'),hx('6b4418 cf9c35 fbd06a fff2b0'),1),tome();SG={'k':'0e080c','a':'163048','b':'2c5c86','c':'4c9ad0','d':'7ad0ff','e':'e8faff'}
sig=["......dddddd......","....ddccccccdd....","...dccbbbbbbccd...","..dcbbbbeebbbbca..",".dcbbbbbeebbbbbca.",".dcbbbbebbebbbbca.","dcbbbbbebbebbbbbca","dcbbbbebbbbebbbbca","dcbbbbebeebebbbbca","dcbbbebbeebbebbbca","dcbbbebbbbbbebbbca",".dcbeeeeeeeeeebca.",".dcbbbbbbbbbbbbca.","..dcbbbbbbbbbbca..","...caabbbbbbaac...","....ccaaaaaacc....","......cccccc......"]
shd=["......d.......",".....dce......","....dcbde.....","....dcbbd.....","...dcbebbd....","...dcbeebca...","..dcbbebbca...","..dcbbebbbca..","...dcbbbca....","....dcbca.....",".....cca......","......a......."]
ic+=[art(sig,SG),art(shd,SG)]
OG_={'k':'0e080c','a':'4a2c12','b':'8a5a1e','c':'c98d34','d':'f0be5a','e':'fff2b0','p':'d9bb93','q':'b89272','w':'f3e3bd','r':'8c2320','s':'de4a2c','t':'5e161a','i':'725245'}
mrk=["......dddddd......","....ddccccccdd....","...dccccccccccb...","..dcccaaaaaacccb..",".dcccaeeeeeeacccb.",".dccaeeeeeeeeaccb.","dcccaeeeeeeeeacccb","dcccaeaaeeaaeacccb","dcccaeaaeeaaeacccb","dcccaeeeaaeeeacccb","dccccaeeeeeeaccccb",".dcccaeaeaeaacccb.",".dccccaeaeaeacccb.","..dccccaaaaacccb..","...bcccccccccbb...","....bbbccccbbb....","......aaaaaa......"]
oth=["..qqqqqqqqqqqqq...",".qwwwwwwwwwwwwwq..",".qwpppppppppppqq..","..qqwwwwwwwwwpq...","...qwwiiiiiiwpq...","...qwwwwwwwwwpq...","...qwwiiiiwwwpq...","...qwwwwwwwwwpq...","...qwwiiiiiiwpq...","...qwwwwwwwwwpq...","...qwwiiiwrrrpq...","...qwwwwwrsssrq...","...qwwwwwrsesrq...","..qqqqqqqrsssrqq..",".qwwwwwwwwrrrwwwq.",".qpppppppptpptppq.","..qqqqqqqqtqqtqq.."]
ic+=[art(mrk,OG_),art(oth,OG_)];
def new_():a=np.zeros((32,32,4));return a
yy,xx=np.mgrid[0:32,0:32]+.5
def dot(a,x,y,r,c):a[np.hypot(xx-x,yy-y)<r]=np.r_[hx(c)[0],1]
def line(a,x0,y0,x1,y1,w,c):
    dx,dy=x1-x0,y1-y0;t=np.clip(((xx-x0)*dx+(yy-y0)*dy)/(dx*dx+dy*dy+1e-6),0,1);a[np.hypot(xx-x0-t*dx,yy-y0-t*dy)<w/2]=np.r_[hx(c)[0],1]
def fin(a):q,m=outline(a[...,:3],a[...,3]>.5);return rgba(q,m)
def worm(a,P,w=4.4):
    for c,o,k in(('7a3a3c',.9,1.),('c4766a',0,.86),('f0b8a0',-.8,.42)):
        for (x0,y0),(x1,y1) in zip(P,P[1:]):line(a,x0,y0+o,x1,y1+o,w*k,c)
def worms_():
    a=new_()
    for x0,f,h in((7,0,9),(24,2.6,5),(15.5,1.2,3)):
        P=[(x0+3.2*np.sin(f+t*.75),29-t*(29-h)/7) for t in range(8)];worm(a,P);x,y=P[-1];dot(a,x,y,2.2,'f0b8a0');dot(a,x,y-.3,1.1,'5e161a')
    return fin(a)
# the thief, and the thing he prays at
def canvas(w,h):
    a=np.zeros((h,w,4));Y,X=np.mgrid[0:h,0:w]+.5
    def ell(x,y,rx,ry,c,cut=None):
        m=((X-x)/rx)**2+((Y-y)/ry)**2<1
        if cut is not None:m&=cut(X,Y)
        a[m]=np.r_[hx(c)[0],1]
    def bar(x0,y0,x1,y1,w_,c):
        dx,dy=x1-x0,y1-y0;t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy+1e-6),0,1);a[np.hypot(X-x0-t*dx,Y-y0-t*dy)<w_/2]=np.r_[hx(c)[0],1]
    return a,ell,bar
def sackman(f):
    a,ell,bar=canvas(44,40);b=[0,-1,0,-1][f];l=[(-5,4),(0,1),(5,-4),(1,0)][f]
    for dx,c in((l[1],'2a1c20'),(l[0],'4a3432')):bar(27,27+b,27+dx,36,2.8,c);bar(27+dx,36,30+dx,36.4,2.4,c)
    ell(14.5,18+b,12.6,12.4,'5a3d20');ell(13.8,17+b,11.4,11,'8a6234');ell(12.4,15+b,8.6,8,'b0854a');ell(10.6,12.6+b,4.4,3.8,'d0a868')
    bar(8,24+b,18,27+b,1.2,'5a3d20');bar(17,10+b,20,16+b,1.2,'6e4c28')
    for x,y in((5,5+b),(9,3+b),(13,4+b),(17,6+b)):ell(x+2,y+1,2.1,1.9,'c88a20');ell(x+1.6,y+.6,1.1,.9,'ffe070')
    bar(6,8+b,21,7.5+b,2,'5e161a')
    ell(27,24+b,6,7.4,'3a1a28');ell(26,23+b,4.4,5.8,'5a283c');bar(22,18+b,30,15+b,3,'6b4a3c') # the arm over the shoulder
    ell(31,16+b,6.6,6.8,'3a1a28');ell(30,14.6+b,5,5,'5a283c');ell(28.6,12.6+b,2.4,2,'7c3a52');ell(33.4,17.4+b,4,4.4,'0e080c');bar(35,20+b,38.5,21+b,1.8,'9a7a5a')
    for x in(32.6,36):ell(x,16.6+b,1.15,1.35,'ffd24a')
    q,m=outline(a[...,:3],a[...,3]>.5);return rgba(q,m)
sheet([sackman(f) for f in range(4)],'sack',44,40,4)
def shrine_():
    a,ell,bar=canvas(40,48)
    for y,h_,w_,c,l in((41,5,17,'463b41','8e7e70'),(36,5,14,'554a4e','a39383')):
        a[y-1:y+h_-1,20-w_:20+w_]=np.r_[hx(c)[0],1];a[y-1,20-w_:20+w_]=np.r_[hx(l)[0],1];a[y+h_-3:y+h_-1,20-w_:20+w_]*=[.72,.72,.72,1]
    a[16:35,13:27]=np.r_[hx('675a58')[0],1];a[16:35,13:16]=np.r_[hx('9a8b7c')[0],1];a[16:35,24:27]=np.r_[hx('3a3036')[0],1]
    a[12:17,9:31]=np.r_[hx('8e7e70')[0],1];a[12,9:31]=np.r_[hx('c4b49c')[0],1];a[15:17,9:31]=np.r_[hx('554a4e')[0],1];ell(20,11.5,8.6,2.6,'2a232b')
    k=SKm;
    for j,r_ in enumerate(k):
        for i,c in enumerate(r_):
            if c!='.':a[20+j,15+i]=np.r_[hx({'o':'d8c8a4','d':'9a876a','x':'0e080c'}[c])[0],1]
    for x,y in((14,30),(25,22),(12,38),(29,42)):a[y:y+2,x]=np.r_[hx('2a232b')[0],1]
    q,m=outline(a[...,:3],a[...,3]>.5);return rgba(q,m)
SKm=['..oooooo..','.oooooooo.','.oxxooxxo.','.oxxooxxo.','.ddoxxodd.','..dooood..','..xoxxox..','...dooo...']
SH=shrine_();sheet([SH],'shrine',40,48,1)
def fit(a,z=32):
    ys,xs=np.where(a[...,3]>.5);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];h,w=a.shape[:2];k=min(1,z/max(h,w));q=np.asarray(im(a).resize((max(1,round(w*k)),max(1,round(h*k))),0)).astype('f4')/255;o=np.zeros((z,z,4));y=(z-q.shape[0])//2;x=(z-q.shape[1])//2;o[y:y+q.shape[0],x:x+q.shape[1]]=q;return o
def flame_():
    a,ell,bar=canvas(32,32);ell(16,24,8,3.4,'463b41');ell(16,23,6.6,2.2,'8e7e70')
    for r,c in((7.5,'8fa0b8'),(5.4,'cfdcec'),(3,'ffffff')):ell(16,17,r*.86,r,c);bar(16,17,17,17-r*1.7,r*.7,c)
    return fin(a)
ic+=[worms_(),flame_(),fit(sackman(0))];sheet(ic,'small',32,32,len(ic))
# skills: one picture each, in the order of tune.js
def big(a,k=1.):return a
stone_=["......bbbbbb......","....bbccccccbb....","...bcccccccccca...","..bcccccccccccca..","..bccccckkccccca..","..bccccckkccccca..","..bccckkkkkkccca..","..bccckkkkkkccca..","..bccccckkccccca..","..bccccckkccccca..","..bccccckkccccca..","..bcccccccccccca..","..bcccccccccccca..","..bccccccccccaca..","..bcccccccccccaa..",".ggbccccccccccagg.","gGGggGggGGggGggGGg",".gGGGgGGGGgGGGgGg."]
O_=lambda i:rockf(T['o'][i][1],T['o'][i][0]);D_=dict(zip(n,ic));rt=lambda c,k=1:rockf(k,c);iv=lambda c:next(iter([glass('vial',c)]))
def ing(c):
    C_,N_,A_=small('ingot',28);C_,N_,A_=pad(C_),pad(N_),np.pad(A_,1);m=A_>.45;s,_=shade(N_);i=tidy(np.clip(np.floor(s*5.6-.5),0,4).astype(int),m);q,m=outline(ramp(c)[i],m);return rgba(q,m)
def face(e,R):
    a=np.zeros((13,15,4));stamp(a,SK,1,1,skpal(R,hx(e)[0]));return np.kron(a,np.ones((2,2,1)))
def fm(k):a=F[k*4+1][3:33,3:35];return a
pk,_=sprite('pk',46,8,gain=2.9);ys,xs=np.where(pk[...,3]>.5);pk=pk[ys.min():ys.min()+32,max(0,xs.min()-1):][:, :32]
sk_=dict(wake=pk,vein=rt([1,.18,.12]),heat=ing([1,.42,.10]),blast=D_['pot'],deep=D_['tooth'],haste=D_['coin'],store=D_['jar'],arm=D_['nail'],kind=D_['bowl'],auto=D_['chain'],hoard=D_['reliq'],full=D_['candle'],blood=D_['ruby'],ruinous=face('de4a2c',BONE),crowd=O_(0),flock=fm(0),loose=D_['casket'],gilt=rockf(0,[1,.70,.16]),awake=fm(2),ruin=D_['idol'],hallow=rt([.55,.9,1]),mouth=fm(3),rot=mini()[:33],shallow=art(stone_,{'a':'3f4559','b':'b7c2c9','c':'8490a3','k':'2a2c3d','g':'30483a','G':'4c6f52'}),twin=D_['echo'])

def outline_(b):return b
def tally_():
    a=np.array(sprite('warden',23)[0]);b=new_();h,w=a.shape[:2];h=min(h,32);b[32-h:,(32-w)//2:(32-w)//2+w]=a[:h];m=b[...,3]>.5;b[...,:3][m]=np.clip(b[...,:3][m]*1.15+np.array([.10,.03,.05]),0,1);return outline_(b)
def salt_():
    a=new_();dot(a,15,20,9.6,'8a7458');dot(a,13.5,19,8,'b89c74');dot(a,12,17.5,4.5,'d9c29a');line(a,10,10.5,20,10.5,3,'5e161a');line(a,9,6.5,21,6.5,3,'b89c74')
    for x,y in((12,5),(16,3.5),(19,5),(26,27),(23,29),(28,30),(25,24),(29,26)):dot(a,x,y,1.6,'f4f2ff')
    return fin(a)
def smoke_():
    a=new_();line(a,16,2,16,8,1.4,'8490a3')
    for x,y,r,c in((16,25,5.5,'6b4418'),(15,24,4.2,'cf9c35'),(14,23,1.8,'fff2b0')):dot(a,x,y,r,c)
    line(a,10,21,22,21,2,'fbd06a')
    for f,c,w in((0,'4b2760',5.2),(0,'744394',3.6),(0,'c79af0',1.5)):
        for x0,ph in((11,0),(20,2.4)):
            P=[(x0+2.6*np.sin(ph+t*.9),19-t*2.3) for t in range(8)]
            for (p,q_),(u,v) in zip(P,P[1:]):line(a,p,q_,u,v,w*(1-.05*q_/19),c)
    return fin(a)
def second_():
    a=new_();q=pk;b=np.zeros((32,32,4));h,w=min(32,q.shape[0]),min(32,q.shape[1]);b[:h,:w]=q[:h,:w];c=b[:,::-1].copy();c[...,:3]*=[.55,.5,.75];m=c[...,3]>.5;a[m]=c[m];m=b[...,3]>.5;a[m]=b[m];return a
def pit_():
    a=new_();e=lambda x,y,rx,ry,c:a.__setitem__(np.hypot((xx-x)/rx,(yy-y)/ry)<1,np.r_[hx(c)[0],1]);e(16,18,14.5,11,'5b5152');e(16,17.3,14,10,'8e7e70');e(16,18.5,11.5,8,'2a232b');e(16,20,10,6.4,'08050a')
    for y in range(12,27,4):line(a,13,y,19,y,1.3,'b87a4a')
    line(a,12.5,8,12.5,26,1.6,'9c6a22');line(a,19.5,8,19.5,26,1.6,'6b4418');return fin(a)
def murder_():
    a=new_();f=F[1];ys,xs=np.where(f[...,3]>.5);f=f[ys.min():ys.max()+1,xs.min():xs.max()+1];s=np.asarray(im(f).resize((21,round(21*f.shape[0]/f.shape[1])),0)).astype('f4')/255
    for x,y,k in((0,1,.85),(11,7,.95),(2,15,1.1)):t=s.copy();t[...,:3]*=k;put(a,t,x,y)
    return a
sk_.update(grudge=tally_(),salt=salt_(),linger=smoke_(),second=second_(),pit=pit_(),murder=murder_())
# ---- keepers, 112 x 120: the two old figures, dyed in the colour of the ore they stand in
KW,KH=112,120;KP=[]
for i in range(12,20):
    c,sh=T['o'][i];k=i-12;big=100 if k==7 else 92;s,_=sprite(('gaoler','warden')[k%2],big);R=ramp(c);a=np.zeros((KH,KW,4));l=s[...,:3]@np.array([.3,.55,.15]);m=s[...,3]>.5;o=m&(s[...,:3].sum(-1)>.16);q=np.clip(l/.72*4.2,0,3.99)
    j=np.floor(q).astype(int);d=R[j]*.62+R[np.minimum(j+1,4)]*(q-j)[...,None]*.2;red=(s[...,0]>s[...,1]*1.9)&(s[...,0]>(.3 if k%2==0 else .16))&(np.arange(s.shape[0])<s.shape[0]*.56)[:,None];mixk=.78 if k==7 else .56;s[...,:3][o]=(s[...,:3]*(1-mixk)+d*mixk)[o];s[...,:3]=np.where((red&o)[...,None],R[4]*.6+.4*np.array([1,1,1]),s[...,:3]);h,w=s.shape[:2]
    if h>KH-4:s=s[:KH-4];h=KH-4
    for x,y,z in((2,20,40),(70,16,40)):b=node(sh,c,z);put(a,b,x,KH-b.shape[0]-y+8)
    put(a,s,(KW-w)//2,KH-h-2)
    for x,z in((-3,38),(76,38),(20,34),(56,36)):b=node((sh+(x>0))%3 if sh==2 else sh,c,z);put(a,b,x,KH-b.shape[0])
    if k%2==0: # the caged head looks out
        ex=(KW-w)//2+round(w*.49);ey=KH-h-2+round(h*.20)
        for dx in(-5,-4,3,4):
            for dy in(0,1):a[ey+dy,ex+dx]=np.r_[(R[4] if k<6 else hx('fff2b0')[0]),1]
    KP.append(a)
sheet(KP,'keepers',KW,KH,8)
ks=json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify(Object.keys(require("./tune.js").skills.tree)))']));cn=lambda a:np.pad(a,((0,max(0,(32-a.shape[0])//2)),(0,0),(0,0)));sheet([cn(sk_[k]) for k in ks],'skill',32,32,len(ks))
# ---- floors, 220 x 470. the top 60 rows are wall
H,W=470,220
def bones(a,k,x0,x1,y0,y1):
    for _ in range(k):
        x,y=int(rng.uniform(x0,x1)),int(rng.uniform(y0,y1));d=rng.integers(0,4);L=rng.integers(7,12);dx,dy=((1,0),(1,1),(0,1),(1,-1))[d];P=[(x+dx*i,y+dy*i) for i in range(L)];b=np.zeros((H,W),bool)
        for px,py in P+[(x-dy,y+dx),(x+dy,y-dx),(P[-1][0]-dy,P[-1][1]+dx),(P[-1][0]+dy,P[-1][1]-dx)]:
            if 0<=py<H and 0<=px<W:b[py,px]=1
        p=np.pad(b,1);o=(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&~b;a[o]=hx('0e080c')[0];a[b]=BONE[3];s=b&~np.pad(b,((1,0),(0,0)))[:-1];a[s]=BONE[4]*.95
def wall(a,R,sz,sy):
    b,_,_=stones(60,W,sz,R,.25,sy,1.2);a[:60]=b;a[54:60]=R[0]*.6;a[52:54]=R[1];
    for y in range(60,74):a[y]*=(.35+.65*(y-60)/14 if (y%2) else .30+.6*(y-60)/14)
    for x in range(0,W):
        if rng.random()<.35:a[60+rng.integers(0,2),x]=R[1]*.7
R0=hx('120e14 241e26 352d34 473e42 5b5152 71665f');a,_,j=stones(H,W,19,R0,.75)
bl=vn(H,W,46);b=(bl>.80)&~j;a[b]=a[b]*[.95,.30,.30];b=(bl>.865)&~j;a[b]=hx('5e161a')[0]
for y,x in((104,92),(330,96)):
    a[y-1:y+19,x-1:x+31]=hx('0e080c')[0];a[y:y+18,x:x+30]=hx('3f4559')[0];a[y:y+1,x:x+30]=hx('8490a3')[0];a[y+2:y+16,x+2:x+28]=hx('08050a')[0]
    for k in range(4,28,5):a[y+2:y+16,x+k:x+k+2]=hx('5b647a')[0];a[y+2:y+16,x+k]=hx('8490a3')[0]
bones(a,15,6,205,90,440);wall(a,hx('0a080e 1a1620 2a242e 3c343c 50474a 665b57'),15,.62)
def skulls(a,L):
    for x,y in L:stamp(a,SK,x,y,skpal(BONE*[.80,.74,.70],OUT))
for _ in range(4):skulls(a,[(int(rng.uniform(8,195)),int(rng.uniform(95,420)))])
im(a).save(A+'floor0.png',optimize=True)
R1=hx('150e10 2a1d1c 3a2a26 4b3831 5f493d 76604e');n=vn(H,W,30,4);i=np.digitize(n,[.30,.44,.60,.76])+1;a=R1[np.clip(i,1,4)].copy();sp=rng.random((H,W));a[sp<.02]=R1[1];a[sp>.985]=R1[5]
for _ in range(60):
    x,y=rng.integers(20,200),rng.integers(70,460);w=rng.integers(3,6);a[y:y+2,x:x+w]=R1[4];a[y-1,x+1:x+w-1]=R1[5];a[y+2,x:x+w]=R1[0]
bones(a,20,30,190,80,450);L=[]
for y in range(66,470,5):
    e=17+9*np.sin(y*.045)+6*np.sin(y*.13)
    for s in(0,1):
        for _ in range(3):L.append((y,int((rng.uniform(-9,e)) if not s else W-13-rng.uniform(-9,e))))
for y,x in sorted(L):
    if rng.random()<.8:skulls(a,[(x,y+int(rng.integers(-2,3)))])
    else:bones(a,1,max(0,x),max(1,x+2),y,y+2)
wall(a,R1*.7,14,.7);a[:54]=R1[0]
for y in range(-4,50,9):
    for x in range(-6+(y//9%2)*6,W,12):stamp(a,SK,x,y,skpal(BONE*[.62,.56,.54],OUT))
im(a).save(A+'floor2.png',optimize=True)
R2=hx('12070c 24101a 361622 4a202a 612e32 7c4440');id_,D=cells(H,W,40,.95);e=D[...,1]-D[...,0];a,_,_=stones(H,W,13,R2,.9,1.,.8);a=np.where((rng.random((H,W))<.5)[...,None],a,a);n=vn(H,W,26,4);wdt=1.0+3.2*np.clip(n-.35,0,1);lv=np.full((H,W),-1);lv[e<wdt+1.6]=0;lv[e<wdt]=1;lv[e<wdt*.62]=2;lv[e<wdt*.28]=3;gl=(e<wdt+5)&(lv<0);by,bx=np.mgrid[0:H,0:W];a[gl&((bx+by)%2==0)]=hx('6e2320')[0];LV=hx('5e161a b93a26 f29b3c fbd06a')
for q in range(4):a[lv==q]=LV[q]
wall(a,hx('0c060a 1c0c14 2c141c 3e1e24 54302e 6c4238'),17,.8);LVm=lv.copy();LVm[:74]=-1
for x in(38,96,170):
    for y in range(30,62):w=2 if y<52 else 3;a[y,x-w//2:x+w-w//2]=LV[2];a[y,x]=LV[3]
bones(a,8,20,200,90,440);im(a).save(A+'floor10.png',optimize=True);g=np.zeros((H,W,4));m=(LVm>=1)&(np.abs(a-LV[np.clip(LVm,0,3)]).sum(-1)<.01);g[m]=np.r_[hx('fff2b0')[0],1];im(g).save(A+'glow10.png',optimize=True)
# ---- title, 180 x 390
H,W=390,180;y,x=np.mgrid[0:H,0:W];bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.;D=np.tile(bay,(H//4+1,W//4+1))[:H,:W];SKY=hx('0a060c 180a14 2c0e1a 4a1420 701c22 9a2e26 c4522c');n=vn(H,W,44,4);v=np.exp(-(((x-90)/92)**2+((y-190)/150)**2))*6.2*(.45+.95*n);i=np.clip(np.floor(v+D*.9),0,6).astype(int);t=SKY[i]
mx,my,mr=128,92,17;d=np.hypot(x-mx,y-my);t[d<mr]=hx('d9bb93')[0];t[(d<mr)&(np.hypot(x-mx-4,y-my-4)>mr-2)]=hx('f3e3bd')[0];
for cx,cy,r in((122,88,3),(133,97,4),(126,101,2)):t[(np.hypot(x-cx,y-cy)<r)]=hx('b89272')[0]
cl=vn(H,W,60,3);b=(cl-.012*abs(y-104)>.50);t[b]=SKY[1]
hz=262;fl=np.asarray(Image.open(A+'floor10.png').convert('RGB')).astype('f4')/255
for yy in range(hz,H):
    s=.42+.95*(yy-hz)/(H-hz);u=((np.arange(W)-90)/s+110).astype(int)%220;q=90+int((yy-hz)/s*1.05)%370;t[yy]=fl[max(q,80),u]*(.55+.35*np.clip((yy-hz)/50,0,1))
r=np.random.default_rng(3)
for q in range(34): # graves on the skyline
    gx=int(r.random()*180);k=int(4+r.random()*5);gy=hz+int(r.random()*8)
    if abs(gx-90)<38:continue
    if r.random()<.5:t[gy-k*2:gy,gx-k//2:gx+k//2+1]=SKY[0];t[gy-k*2,gx-k//2]=t[gy-k*2,gx+k//2]=SKY[3]
    else:t[gy-k*2-3:gy,gx:gx+2]=SKY[0];t[gy-k*2+1:gy-k*2+3,gx-3:gx+5]=SKY[0]
o=np.asarray(im(OB[0]).resize((180,225),0)).astype('f4')/255;g=np.asarray(im(OG[0]).resize((180,225),0)).astype('f4')/255
o=OB[0];g=OG[0];Z=np.kron(o,np.ones((1,1,1)));t4=np.dstack([t,np.ones((H,W))]);bx0,by0=30,138
glw=np.exp(-(((x-90)/46)**2+((y-215)/80)**2));k=(glw*1.6+D-.95>0)&(y<hz+30);t4[...,:3][k]=np.maximum(t4[...,:3][k],hx('9a2e26')[0]);put(t4,o,bx0,by0);put(t4,g,bx0,by0)
# the one who came to dig
B_=["....##......","...#kk#.....","..#kkkk#....","..#k##k#....","..#kkkk#....",".#kkkkkk#...",".#kkkkkkk##.",".#kkkkkk#YY#","#kkkkkkk#YY#","#kkkkkkkk##.","#kkkkkkkk#..","#kkkkkkkk#..","#kkkkkkkkk#.","#kkkkkkkkk#.",".#########.."]
for j,rw in enumerate(B_):
    for i,c in enumerate(rw):
        if c!='.':t4[294+j,82+i,:3]={'#':OUT,'k':hx('3a1c22')[0],'Y':hx('fbd06a')[0]}[c]
d=np.hypot((x-92),(y-303)*1.5);k=(d<30)&(D<(1-d/30)*.8)&(y>296);sk=np.zeros((H,W),bool)
for j,rw in enumerate(B_):
    for i,c in enumerate(rw):sk[294+j,82+i]=c!='.'
q=k&~sk;t4[...,:3][q]=np.clip(t4[...,:3][q]*1.5+[.22,.12,.03],0,1);im(t4[...,:3]).save(A+'title.png',optimize=True)
t_=im(t4[...,:3]);s=t_.crop((26,136,154,264))
for z in(180,192,512):s.resize((z,z),0).save(A+f'icon-{z}.png',optimize=True)
t_.crop((0,60,180,300)).resize((540,720),0).save(A+'thumb.png',optimize=True)
for i,n in enumerate(os.listdir(A)):
    if n.endswith('.webp') or n=='thumb.jpg':os.remove(A+n)
print(sum(os.path.getsize(A+f) for f in os.listdir(A))//1024,'KB')
