# every sound in the game, made from scratch
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100;r=np.random.default_rng(5);T=lambda s:np.arange(int(s*SR))/SR
def nz(s):return r.normal(0,1,int(s*SR))
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
def dec(s,t,a=.0008):x=T(s);return np.exp(-x/t)*np.minimum(1,x/a)
def modes(s,f,d,a,det=.004):x=T(s);return sum(A*np.sin(2*np.pi*F*(1+r.normal(0,det))*x+r.uniform(0,6))*np.exp(-x/D) for F,D,A in zip(f,d,a))
def add(o,x,t=0,g=1):i=int(t*SR);n=min(len(x),len(o)-i);o[i:i+n]+=x[:n]*g;return o
def room(s,t,lo,hi,pre=.012):x=T(s);n=np.stack([bp(nz(s),lo,hi)*np.exp(-x/t),bp(nz(s),lo,hi)*np.exp(-x/t)]);p=np.zeros((2,int(pre*SR)));q=np.hstack([p,n]);return q/np.sqrt((q**2).sum(1,keepdims=True))
HALL=room(2.6,.55,120,3800);CRYPT=room(4.5,1.15,80,2600,.03)
def wet(x,ir,w,tail=1.5):x=np.append(x,np.zeros(int(tail*SR)));return np.stack([x+w*fftconvolve(x,ir[c])[:len(x)] for c in(0,1)])
def out(n,x,pk=.9,br='96k',drive=1.6):
    if x.ndim==1:x=np.stack([x,x])
    x=x/np.abs(x).max();x=np.tanh(x*drive)/np.tanh(drive);f=min(2000,x.shape[1]//6)
    if n!='amb':x[:,-f:]*=np.linspace(1,0,f)**2
    wavfile.write('/tmp/bake/s.wav',SR,(x.T*pk*32767).astype('i2'));subprocess.check_call(['ffmpeg','-v','error','-y','-i','/tmp/bake/s.wav','-b:a',br,f'snd/{n}.mp3'])
def debris(s,n,t0=.03,sp=.25,lo=500,hi=5200):
    o=np.zeros(int(s*SR))
    for _ in range(n):
        t=t0+r.exponential(sp);d=r.uniform(.004,.022);
        if t<s-.1:f=r.uniform(lo,hi);add(o,bp(nz(.09),f*.7,min(f*1.4,20000))*dec(.09,d),t,r.uniform(.1,.6)*np.exp(-t/sp/2))
    return o
def strike(h=1,ring=1):
    o=np.zeros(int(.75*SR));f=r.uniform(.93,1.07);x=T(.5)
    add(o,np.sin(2*np.pi*(62*f*x+30*.018*(1-np.exp(-x/.018))*f*2))*np.exp(-x/.085),0,1.15*h)       # weight
    add(o,bp(nz(.3),180,1100)*dec(.3,.032),0,.75*h);add(o,bp(nz(.2),1500,7000)*dec(.2,.009),0,.65)   # stone
    b=r.uniform(1450,1800);add(o,modes(.6,b*np.array([1,1.52,2.31,3.17,4.4]),[.13,.09,.06,.04,.02],[.16,.12,.10,.06,.05]),0,ring)  # iron
    return add(o,debris(.7,int(9*h),.03,.13),0,.8)
for i in range(6):out(f'pick{i}',wet(strike(),HALL,.32,.9))
for i in range(2):x=strike(1.7,1.7);y=np.zeros(int(1.3*SR));add(y,x);add(y,debris(1.2,34,.02,.3),0,1);out(f'crit{i}',wet(y,HALL,.4,1.1),.98,drive=2.2)
for i in range(3):out(f'far{i}',wet(lp(strike(.7,.8),2300),CRYPT,.9,1.1),.6)
for i in range(2):
    x=T(.8);o=np.sin(2*np.pi*(44*x+1.6*(1-np.exp(-x/.03))))*np.exp(-x/.16)+.7*bp(nz(.8),70,520)*dec(.8,.06);add(o,debris(.8,14,.03,.2),0,.6);out(f'maul{i}',wet(lp(o,3000),CRYPT,.6,1.2),.8)
for i in range(3): # a layer gives way
    o=np.zeros(int(2.2*SR));x=T(2.2);o+=lp(nz(2.2),170)*np.exp(-x/.5)*np.minimum(1,x/.02)*7;add(o,strike(1.6,.5))
    for _ in range(26):t=abs(r.normal(.12,.28));f=r.uniform(110,620);add(o,bp(nz(.3),f*.6,f*1.7)*dec(.3,r.uniform(.025,.09)),t,r.uniform(.5,1.6)*np.exp(-t))
    add(o,debris(2.1,110,.02,.5,400,6000),0,1.1);out(f'break{i}',wet(o,HALL,.4,1),.95,drive=2.2)
def link(p=1):f=r.uniform(1900,3400)*p;return modes(.22,f*np.array([1,1.41,2.09,2.93]),[.05,.035,.025,.015],[.5,.4,.3,.2])*dec(.22,.06)+.25*bp(nz(.22),2500,9000)*dec(.22,.006)
def rattle(s,n,p=1):
    o=np.zeros(int(s*SR))
    for _ in range(n):add(o,link(p),r.uniform(0,s-.25),r.uniform(.2,1))
    return o
for i in range(3):out(f'chain{i}',wet(rattle(.7,13,.8),HALL,.35,.7),.55)
o=np.zeros(int(2*SR));add(o,strike(1.5,3));add(o,modes(1.4,np.array([620,911,1387,2100,3010]),[.4,.3,.22,.15,.1],[.6,.5,.4,.3,.2]),.0,.9);add(o,rattle(1.2,36,.75),.12,.8);out('unchain',wet(o,CRYPT,.5,1.5))
for i in range(3): # iron and meat, for guardians
    o=strike(1.2,.4);add(o,modes(.7,r.uniform(240,330)*np.array([1,1.47,2.09,2.56,3.4]),[.22,.17,.12,.08,.05],[.5,.4,.35,.25,.2]),0,.8);add(o,bp(nz(.3),90,480)*dec(.3,.05),.004,.9);out(f'guard{i}',wet(o,HALL,.4,1))
def bell(f,s,k=1):h=np.array([.5,1,1.19,1.5,2,2.52,3.01,4.05,5.4]);return modes(s,f*h,np.array([4.6,3.2,2.4,1.9,1.5,.9,.65,.4,.22])*k,[.55,.7,.55,.32,.5,.24,.2,.13,.09],.0025)*np.minimum(1,T(s)/.002)
o=np.zeros(int(7*SR));add(o,bell(98,7),0,1);add(o,bell(98.9,7),0,.5);add(o,strike(1.2,.6),0,1);out('toll',wet(o,CRYPT,.55,1.5),.95,'112k',2)
def throat(s,f0,f1,form,seed=0): # a chest full of cinders
    x=T(s);j=lp(nz(s),7)*26;f=np.linspace(f0,f1,len(x))*(1+.05*j/np.abs(j).max());p=np.cumsum(f)/SR;g=np.maximum(0,np.sin(2*np.pi*p))**5+.5*np.maximum(0,np.sin(2*np.pi*p*.5+1))**7;g*=1+.7*lp(nz(s),45)*6;g=g-g.mean()+.12*nz(s)*(.4+g)
    return sum(bp(g,a*.82,a*1.2)*b for a,b in form)*np.minimum(1,x/.25)*np.minimum(1,(s-x)/.7)
FM=[(190,1.6),(420,1),(880,.55),(2100,.25)]
g=throat(2.9,58,39,FM);c=np.zeros_like(g)
for _ in range(90):add(c,bp(nz(.03),1800,8000)*dec(.03,.003),r.uniform(.1,2.7),r.uniform(.02,.16))
out('gaoler',wet(g/np.abs(g).max()+c,CRYPT,.5,1.5),.9,drive=2.4)
o=np.zeros(int(4.6*SR));g=throat(3.4,64,27,FM);add(o,g/np.abs(g).max(),.1,.9);add(o,bell(61,4.4,.8),.0,.8);add(o,rattle(1.8,40,.6),.8,.5);x=T(3);add(o,lp(nz(3),140)*np.exp(-(x-.9)**2/.5)*6,.9,.9);add(o,debris(3,150,.4,.8,300,4500),.6,.8);out('fall',wet(o,CRYPT,.5,1.6),.97,'112k',2.2)
def shim(fs,s,a=.01,t=1.1):x=T(s);return sum(np.sin(2*np.pi*f*x+r.uniform(0,6))*(1+.3*np.sin(2*np.pi*r.uniform(3,6)*x))*np.exp(-x/(t*r.uniform(.6,1.2)))/(1+i*.35) for i,f in enumerate(fs))*np.minimum(1,x/a)
D=146.83
o=np.zeros(int(1.5*SR));add(o,shim([D*4,D*6,D*8.02],1.5,.004,.35),.0,.5);add(o,link(.6),0,.5);out('drop0',wet(o,CRYPT,.6,1.3),.6)
o=np.zeros(int(2.6*SR))
for i,m in enumerate((4,4.757,6,8,9.514)):add(o,shim([D*m,D*m*2.003],2,.006,.75),.075*i,.45)
add(o,bell(D*2,2.6,.45),0,.35);out('drop1',wet(o,CRYPT,.7,1.6),.8)
o=np.zeros(int(3.6*SR));x=T(3.4);
for m in(1,1.0595,1.4983,2.119):add(o,shim([D/2*m,D*m*1.004,D*2*m],3.4,.35,1.3),0,.4)
w=bp(nz(3.4),500,2600)*np.exp(-((x-.75)/.42)**2)*(.6+.4*np.sin(2*np.pi*11*x));add(o,w,0,.9);g=throat(2,74,60,[(330,1),(700,.8),(1900,.5)]);add(o,g/np.abs(g).max(),.5,.35);add(o,bell(D/2,3.4,.6),.0,.4);out('drop2',wet(o,CRYPT,.7,1.8),.9)
for i in range(2): # an offering: a wet drop, a low skin drum
    o=np.zeros(int(.7*SR));x=T(.6);add(o,np.sin(2*np.pi*(74*x+1.1*(1-np.exp(-x/.03))))*np.exp(-x/.12),0,1);x=T(.12);add(o,np.sin(2*np.pi*(380*x+1900*x*x*(1+i*.2)))*np.exp(-x/.03),.045,.4);add(o,bp(nz(.4),2500,9000)*dec(.4,.09,.02),.05,.12);out(f'offer{i}',wet(o,HALL,.35,.8),.65)
o=bp(nz(.12),500,2400)*dec(.12,.012);out('tap',wet(o,HALL,.25,.4),.3)
# death: the breath out, the stone closing, the choir under it
s=7.5;x=T(s);o=np.zeros(int(s*SR));add(o,strike(1.7,.4));add(o,lp(nz(s),95)*np.minimum(1,x/1.8)*np.exp(-np.maximum(0,x-3.2)/1.1)*9,0,1)
for f in(D/4,D/2,D/2*1.1892,D/2*1.4983,D*1.0595):
    v=np.zeros_like(x)
    for k in range(5):p=np.cumsum(f*(1+r.normal(0,.004)+.004*np.sin(2*np.pi*r.uniform(4,5.5)*x+r.uniform(0,6))-.05*np.maximum(0,x-3)/4))/SR;v+=2*(p%1)-1
    add(o,(bp(v,320,640)+.6*bp(v,900,1250))*np.minimum(1,x/2.2)*np.exp(-np.maximum(0,x-3.4)/1.2),0,.30)
g=bp(nz(1.9),300,1500)*np.sin(np.pi*T(1.9)/1.9)**2;add(o,g,.25,.9);add(o,bell(49,4.5,.9),3.1,1.1);add(o,debris(4,170,.2,1.4,250,3000),1,.7);out('death',wet(o,CRYPT,.55,1.5),.98,'128k',2)
s=4.6;x=T(s);o=np.zeros(int(s*SR));w=bp(nz(s),250,2200)*np.exp(-((x-1.3)/.5)**2);add(o,w,0,1.1)
for i,m in enumerate((1,1.4983,2,2.378,2.9966)):add(o,shim([D*m,D*2*m*1.002],3,.5,1.4),.5+.12*i,.35)
add(o,strike(1,1.4),1.75,.9);out('rise',wet(o,CRYPT,.6,1.6),.85)
# far-off things
for i in range(4):g=throat(r.uniform(2.2,3.4),r.uniform(80,125),r.uniform(55,80),[(300,1.2),(640,.8),(1150,.35)]);out(f'moan{i}',wet(lp(g,900),CRYPT,3.2,3),.5)
for i in range(3):
    x=T(.2);f=r.uniform(900,1700);out(f'drip{i}',wet(np.sin(2*np.pi*(f*x+2600*x*x))*np.exp(-x/.022),CRYPT,1.8,2.4),.35)
# ambience, folded over itself so it loops without a seam
s=52;L=int(s*SR);F=int(6*SR);t=np.arange(L+F)/SR;S=[]
for c in(0,1):
    n=r.normal(0,1,L+F);a=bp(n,38,120)*4.5*(1+.35*np.sin(t*.31+c));b=bp(r.normal(0,1,L+F),260,520)*(.5+.5*np.sin(2*np.pi*t/17+c*1.3))**2*1.1;d=sum(np.sin(2*np.pi*f*t+q)*(.6+.4*np.sin(2*np.pi*t/p+q)) for f,q,p in((36.7,0,13),(55.05,1,19),(58.4,2.2,23),(73.6,.5,29)))*.55;h=bp(r.normal(0,1,L+F),2500,6000)*.05;S.append(a+b+d+h)
S=np.stack(S);k=np.linspace(0,1,F);S[:,:F]=S[:,:F]*np.sqrt(k)+S[:,L:]*np.sqrt(1-k);out('amb',S[:,:L],.55,'80k',1.1)
# ---- added for Gravedeep
for i in range(3): # a rock comes apart
    o=np.zeros(int(.7*SR));add(o,bp(nz(.4),140,900)*dec(.4,.05),0,1.2);add(o,debris(.68,26,.005,.12,600,7000),0,1.1);add(o,link(.9),.01,.12);out(f'rock{i}',wet(o,HALL,.28,.5),.8)
o=np.zeros(int(1.5*SR));x=T(1.4);add(o,bp(nz(1.4),1800,9000)*np.minimum(1,x/.03)*np.exp(-x/.35),0,.7);add(o,lp(nz(1.4),200)*np.exp(-x/.3)*4,0,.8);add(o,modes(1,np.array([830,1290,2110]),[.4,.25,.12],[.4,.3,.2]),.22,.5);out('smelt',wet(o,HALL,.4,.9),.7)
o=np.zeros(int(.8*SR))
for i in range(11):f=r.uniform(3100,5200);add(o,modes(.3,np.array([f,f*1.52,f*2.3]),[.08,.05,.03],[.5,.35,.2]),.028*i+r.uniform(0,.02),r.uniform(.4,1))
out('coins',wet(o,HALL,.3,.5),.5)
o=np.zeros(int(1.9*SR));x=T(1.8);add(o,np.sin(2*np.pi*(38*x+2.6*(1-np.exp(-x/.05))))*np.exp(-x/.33),0,1.3);add(o,lp(nz(1.8),900)*np.exp(-x/.22)*4,0,.9);add(o,bp(nz(1.8),900,6000)*np.exp(-x/.5)*np.minimum(1,x/.02),.01,.35);add(o,debris(1.7,50,.05,.4),0,.6);out('boom',wet(o,CRYPT,.45,1.1),.92,drive=2.2)
o=np.zeros(int(2.4*SR));add(o,shim([D,D*1.4983,D*2,D*2.378],2.2,.12,.8),0,.5);add(o,bell(D,2.2,.5),0,.5);out('level',wet(o,CRYPT,.6,1.4),.7)
for i in range(2): # bone wings
    x=T(.3);w=bp(nz(.3),220,1500)*np.sin(np.pi*x/.3)**2;out(f'wing{i}',w,.3)
