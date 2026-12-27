#pragma once
#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <functional>
#include <thread>
#include <atomic>
#include <string>
struct V{float x,y,z;V(float a=0):x(a),y(a),z(a){}V(float a,float b,float c):x(a),y(b),z(c){}};
inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
inline V operator/(V a,float s){return a*(1/s);}inline V operator-(V a){return{-a.x,-a.y,-a.z};}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline float len(V a){return sqrtf(dot(a,a));}
inline V norm(V a){float l=len(a);return l>1e-9f?a/l:V(0,0,1);}inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;}inline float mix(float a,float b,float t){return a+(b-a)*t;}inline V mix(V a,V b,float t){return a+(b-a)*t;}
inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}inline float fr(float x){return x-floorf(x);}
inline float h1(float n){return fr(sinf(n*127.1f+3.7f)*43758.5453f);}
inline unsigned ih(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
inline float hs(int x,int y,int z=0){return (ih(x,y,z)&0xffffff)/16777215.f;}
inline float noise(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 auto L=[&](int z){return mix(mix(hs(X,Y,z),hs(X+1,Y,z),a),mix(hs(X,Y+1,z),hs(X+1,Y+1,z),a),b);};return mix(L(Z),L(Z+1),c);}
inline float fbm(V p,int o=5){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*noise(p);p=V(p.y*2.03f+7.1f,p.z*2.01f+3.3f,p.x*2.05f+1.7f);a*=.5f;}return s;}
inline float vor(V p,float*e=nullptr){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float a=9,b=9;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){V q(X+i+hs(X+i,Y+j,Z+k),Y+j+hs(X+i,Y+j,Z+k+77),Z+k+hs(X+i+55,Y+j,Z+k));float d=len(q-p);if(d<a){b=a;a=d;}else if(d<b)b=d;}if(e)*e=b-a;return a;}
inline float smin(float a,float b,float k){float h=std::max(k-fabsf(a-b),0.f)/k;return std::min(a,b)-h*h*k*.25f;}inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
inline V rx(V p,float a){float c=cosf(a),s=sinf(a);return{p.x,c*p.y-s*p.z,s*p.y+c*p.z};}inline V ry(V p,float a){float c=cosf(a),s=sinf(a);return{c*p.x+s*p.z,p.y,-s*p.x+c*p.z};}inline V rz(V p,float a){float c=cosf(a),s=sinf(a);return{c*p.x-s*p.y,s*p.x+c*p.y,p.z};}
inline float sph(V p,float r){return len(p)-r;}
inline float ell(V p,V r){float a=len(V(p.x/r.x,p.y/r.y,p.z/r.z)),b=len(V(p.x/r.x/r.x,p.y/r.y/r.y,p.z/r.z/r.z));return b<1e-6f?-std::min({r.x,r.y,r.z}):a*(a-1)/b;}
inline float box(V p,V b,float r=0){V q(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(V(std::max(q.x,0.f),std::max(q.y,0.f),std::max(q.z,0.f)))+std::min(std::max({q.x,q.y,q.z}),0.f)-r;}
inline float cap(V p,V a,V b,float r,float r2=-1){if(r2<0)r2=r;V pa=p-a,ba=b-a;float h=cl(dot(pa,ba)/dot(ba,ba));return len(pa-ba*h)-mix(r,r2,h);}
inline float cyl(V p,float r,float h,float rd=0){float a=hypotf(p.x,p.z)-r+rd,b=fabsf(p.y)-h+rd;return std::min(std::max(a,b),0.f)+hypotf(std::max(a,0.f),std::max(b,0.f))-rd;}
inline float tor(V p,float R,float r){float q=hypotf(p.x,p.y)-R;return hypotf(q,p.z)-r;} // ring faces z
inline float chain(V p,V a,V b,float s){ // links along a-b
 V d=b-a;float L=len(d);d=d/L;V u=norm(cross(d,fabsf(d.z)>.9f?V(1,0,0):V(0,0,1))),w=cross(d,u);V q=p-a;float t=dot(q,d),x=dot(q,u),y=dot(q,w);int n=std::max(1,(int)(L/(s*1.5f)));float st=L/n;float best=9;int k0=(int)floorf(t/st);for(int k=k0-1;k<=k0+1;k++){if(k<0||k>=n)continue;float tt=t-(k+.5f)*st;float A=k&1?x:y,B=k&1?y:x;float l=std::max(fabsf(tt)-s*.45f,0.f);float r=hypotf(hypotf(l,A)-s*.42f,B)-s*.15f;best=std::min(best,r);}
 return best<9?best:cap(p,a,b,s*.5f);}
struct R{float d;int m;};inline R un(R a,R b){return a.d<b.d?a:b;}
inline float skull(V p,float s){p=p/s;p.x=fabsf(p.x);float d=ell(p-V(0,.12f,-.06f),V(.40f,.42f,.48f));d=smin(d,box(p-V(0,-.22f,.17f),V(.2f,.17f,.17f),.09f),.16f);d=smin(d,cap(p,V(.27f,-.03f,.27f),V(.36f,-.06f,.0f),.055f),.08f);
 d=smax(d,-ell(p-V(.165f,.0f,.41f),V(.115f,.105f,.17f)),.05f);d=smax(d,-ell(p-V(.0f,-.155f,.43f),V(.05f,.085f,.12f)),.03f);d=smin(d,cap(p,V(.05f,.125f,.40f),V(.27f,.10f,.31f),.04f),.07f);
 float tx=fr(p.x/.055f)-.5f;if(p.y<-.26f)d+=.012f*ss(.3f,.5f,fabsf(tx));d=smax(d,-box(p-V(0,-.325f,.34f),V(.17f,.008f,.1f)),.01f);d=smin(d,box(p-V(0,-.41f,.15f),V(.17f,.055f,.16f),.05f),.03f);return d*s*.8f;}
struct Mat{V c;float em=0;V ec=V(1,.4f,.1f);};
struct Scene{std::function<R(V)>map;std::function<float(V,int)>bump;std::function<Mat(V,V,int,float)>mat;float cx=0,cy=0,half=1;/*half width*/int w=256,h=256;float zf=2,zb=-2;float ao=.18f;float step=.8f;int ssn=2;float tilt=0;};
inline void wr(const std::string&f,int w,int h,int c,const std::vector<float>&v){std::vector<unsigned char>b(v.size());for(size_t i=0;i<v.size();i++)b[i]=(unsigned char)(cl(v[i])*255+.5f);FILE*o=fopen(f.c_str(),"wb");fwrite(&w,4,1,o);fwrite(&h,4,1,o);fwrite(&c,4,1,o);fwrite(b.data(),1,b.size(),o);fclose(o);}
// writes name.c (rgba albedo*ao), name.n (nx,ny,em), name.z (height)
inline void bake(const Scene&S,const std::string&name,std::vector<float>*oc=nullptr,std::vector<float>*on=nullptr,int ox=0,int oy=0,int W=0,int H=0){
 bool own=!oc;std::vector<float>C,N,Z;if(own){W=S.w;H=S.h;C.assign(W*H*4,0);N.assign(W*H*3,0);Z.assign(W*H,0);oc=&C;on=&N;}
 std::atomic<int>row{0};float px=2*S.half/S.w;auto job=[&]{int y;while((y=row++)<S.h)for(int x=0;x<S.w;x++){V c(0),n(0);float a=0,em=0,z=0;for(int sy=0;sy<S.ssn;sy++)for(int sx=0;sx<S.ssn;sx++){
  V o(S.cx+(x+(sx+.5f)/S.ssn-S.w*.5f)*px,S.cy-(y+(sy+.5f)/S.ssn-S.h*.5f)*px,S.zf),d(0,0,-1);if(S.tilt){d=rx(d,S.tilt);o=V(o.x,0,0)+rx(V(0,o.y,S.zf),S.tilt);}
  float t=0;R r{9,0};bool hit=false;for(int i=0;i<260&&t<S.zf-S.zb;i++){r=S.map(o+d*t);if(r.d<px*.35f){hit=true;break;}t+=std::max(r.d*S.step,px*.3f);}
  if(!hit)continue;V p=o+d*t;float e=px*.9f;auto F=[&](V q){return S.map(q).d-S.bump(q,r.m);};V nn=norm(V(F(p+V(e,0,0))-F(p-V(e,0,0)),F(p+V(0,e,0))-F(p-V(0,e,0)),F(p+V(0,0,e))-F(p-V(0,0,e))));V ng=norm(V(S.map(p+V(e,0,0)).d-S.map(p-V(e,0,0)).d,S.map(p+V(0,e,0)).d-S.map(p-V(0,e,0)).d,S.map(p+V(0,0,e)).d-S.map(p-V(0,0,e)).d));
  float oc_=0,w=1;for(int k=1;k<=5;k++){float q=S.ao*k/5;oc_+=(q-S.map(p+ng*q).d)*w;w*=.72f;}float ao=cl(1-oc_*1.5f/S.ao*.62f);ao=mix(.12f,1,ao);
  Mat m=S.mat(p,nn,r.m,ao);if(S.tilt)nn=rx(nn,-S.tilt);c=c+m.c*(m.em>0?mix(ao,1,cl(m.em)):ao);n=n+nn;em+=m.em;a+=1;z+=p.z;}
  int s2=S.ssn*S.ssn;int i=(y+oy)*W+x+ox;if(a>0){c=c/a;n=norm(n);(*oc)[i*4]=c.x;(*oc)[i*4+1]=c.y;(*oc)[i*4+2]=c.z;(*oc)[i*4+3]=a/s2;(*on)[i*3]=n.x*.5f+.5f;(*on)[i*3+1]=n.y*.5f+.5f;(*on)[i*3+2]=cl(em/a);if(own)Z[i]=(z/a-S.zb)/(S.zf-S.zb);}else{(*on)[i*3]=.5f;(*on)[i*3+1]=.5f;}
 }};std::thread q(job);job();q.join();if(own){wr(name+".c",W,H,4,C);wr(name+".n",W,H,3,N);wr(name+".z",W,H,1,Z);}printf("%s\n",name.c_str());fflush(stdout);}
