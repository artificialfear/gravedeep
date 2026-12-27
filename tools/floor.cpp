#include "sdf.h"
static int VAR=0;
static float flags(V p,float&id,float sc){ // irregular paving: warped voronoi cells, flat topped
 V q(p.x*sc+.35f*fbm(p*1.3f+V(3),3),p.y*sc+.35f*fbm(p*1.3f+V(9),3),0);int X=floorf(q.x),Y=floorf(q.y);float a=9,b=9;V A,B;for(int j=-2;j<3;j++)for(int i=-2;i<3;i++){V c(X+i+.15f+.7f*hs(X+i,Y+j,VAR*7+1),Y+j+.15f+.7f*hs(X+i,Y+j,VAR*7+2),0);float d=std::max(fabsf(c.x-q.x),fabsf(c.y-q.y))*.72f+len(c-q)*.38f;if(d<a){b=a;B=A;a=d;A=c;id=hs(X+i,Y+j,VAR*7+3);}else if(d<b){b=d;B=c;}}
 float e=(b-a)/sc;float h=(id-.5f)*.05f;float t=(p.x*(hs((int)(id*999),1)-.5f)+p.y*(hs((int)(id*999),2)-.5f))*.03f;return p.z-(-.03f+h+t)+.075f*(1-ss(.0f,.045f,e))+.02f*(1-ss(.0f,.11f,e));}
static float bone(V p,V a,V b,float r){V d=norm(b-a);V n(-d.y,d.x,0);return std::min({cap(p,a,b,r),sph(p-a-n*r*.9f,r*1.25f),sph(p-a+n*r*.9f,r*1.25f),sph(p-b-n*r*.9f,r*1.25f),sph(p-b+n*r*.9f,r*1.25f)});}
static R map(V p){float id=0;float big=fbm(p*1.9f+V(VAR*5),4)-.45f;R r{9,0};
 if(VAR==0){r={flags(p,id,3.6f)+big*.07f,0};r=un(r,{p.z+.10f+big*.05f,1});
  // broken places, and a gutter down the middle with a grate
  float hole=len(V(p.x-.62f,p.y+.95f,0))-.24f-.09f*fbm(p*7,3);r.d=smax(r.d,-std::max(hole,-(p.z+.15f)),.04f);if(hole<.03f)r=un(r,{p.z+.13f+.05f*fbm(p*9,3),1});
  for(int i=0;i<16;i++){V c(-1.05f+2.1f*hs(i,3),-2.1f+4.2f*hs(i,4),.0f);if(fabsf(p.x-c.x)>.3f||fabsf(p.y-c.y)>.3f)continue;float a=6.28f*hs(i,5);V d(cosf(a)*.09f,sinf(a)*.09f,0);if(i%3)r=un(r,{bone(p,c-d,c+d,.013f),3});else r=un(r,{skull(rx(rz(p-c-V(0,0,.0f),a),-.5f),.13f),3});}
  for(int s=-1;s<2;s+=2){V q=p-V(.0f,1.25f*s,.0f);float g=std::max(fabsf(q.x)-.17f,fabsf(q.y)-.12f);if(g<.1f){r.d=smax(r.d,-std::max(g,-(q.z+.2f)),.015f);float br=std::max({fabsf(fr(q.x/.068f)-.5f)*.068f-.011f,fabsf(q.y)-.13f,fabsf(q.z+.01f)-.012f});float fm=std::max(fabsf(g)-.018f,fabsf(q.z)-.022f);r=un(r,{std::min(br,fm)*.8f,2});r=un(r,{q.z+.19f,5});}}}
 if(VAR==1){float path=.52f+.16f*sinf(p.y*1.7f)+.2f*fbm(p*2,3);float h=-.05f+.20f*ss(path,path+.45f,fabsf(p.x));r={p.z-h+.09f*(fbm(p*3.4f,5)-.45f),1};
  for(int L=0;L<2;L++){float g=L?.150f:.205f;float jx=p.x/g+L*.37f,jy=p.y/g+L*.71f;int X=floorf(jx),Y=floorf(jy);for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int A=X+i,B=Y+j;V c((A+.2f+.6f*hs(A,B,L+1)-L*.37f)*g,(B+.2f+.6f*hs(A,B,L+3)-L*.71f)*g,0);float e=ss(path-.10f,path+.22f,fabsf(c.x));if(hs(A,B,L+5)>e*(L?.95f:.9f)+.035f)continue;c.z=-.05f+.20f*e+.015f-.02f*L;float a=6.28f*hs(A,B,L+6);V q=p-c;if(len(q)>.22f)continue;if(L==0)r=un(r,{skull(rx(ry(rz(q,a),(hs(A,B,8)-.5f)*1.2f),-.35f-.9f*hs(A,B,9)),.19f),3});else{V d(cosf(a)*.085f,sinf(a)*.085f,.012f);r=un(r,{bone(q,-d,d,.0135f),3});}}}
 }
 if(VAR==2){float e;V w=p+V(fbm(p*1.5f,3),fbm(p*1.5f+V(7),3),0)*.35f;w.z=0;vor(w*2.1f,&e);float h=-.02f+.10f*ss(0,.28f,e)+.05f*sinf(e*40)*ss(.3f,.0f,e)*.3f;r={p.z-h+big*.10f,6};r.m=e<.035f?7:6;r.d*=.8f;for(int i=0;i<9;i++){V c(-.95f+1.9f*hs(i,13),-2.0f+4*hs(i,14),.02f);if(len(V(p.x-c.x,p.y-c.y,0))>.25f)continue;for(int k=0;k<5;k++){float a=k*1.257f+i;V d(cosf(a),sinf(a),0);r=un(r,{smin(cap(p,c+d*.05f,c+d*.13f+V(0,0,.05f),.03f,.004f),sph(p-c,.055f),.05f),3});}}}
 return r;}
static float bump(V p,int m){if(m==2)return .004f*fbm(p*40,3);if(m==3)return .005f*fbm(p*30,3);if(m==1)return .035f*fbm(p*8,5)+.006f*ss(.5f,.7f,noise(p*36));if(m==6)return .03f*fbm(p*7,5)+.012f*ss(.45f,.7f,fbm(p*20,2));if(m==7)return .01f*fbm(p*14,3);
 float e;vor(p*4.5f+V(fbm(p*3,3)*1.6f),&e);return .02f*fbm(p*9,5)-.006f*ss(.33f,.05f,vor(p*24))*ss(.4f,.6f,fbm(p*3,2))-.012f*ss(.03f,0,e)*ss(.45f,.6f,fbm(p*2.2f+V(8),3));}
static Mat mat(V p,V n,int m,float ao){Mat o;float f=fbm(p*5,4),g=fbm(p*17+V(3),3);if(m==2){o.c=mix(V(.16f,.15f,.15f),V(.30f,.14f,.07f),ss(.45f,.6f,f))*(.7f+.6f*g);return o;}if(m==3){o.c=mix(V(.50f,.44f,.34f),V(.22f,.16f,.11f),ss(.35f,.62f,f)*.85f)*(.7f+.5f*g);if(VAR==2)o.c=o.c*V(.55f,.32f,.28f);return o;}if(m==5){o.c=V(.01f);return o;}
 if(m==6){o.c=mix(V(.20f,.085f,.075f),V(.095f,.055f,.06f),ss(.38f,.62f,f))*(.6f+.8f*g);o.c=mix(o.c,V(.30f,.10f,.08f),ss(.55f,.7f,fbm(p*2.6f+V(4),4))*.5f);return o;}if(m==7){o.c=V(.95f,.30f,.05f)*(.35f+1.1f*fbm(p*6,3));return o;}
 if(m==1){o.c=mix(V(.17f,.135f,.105f),V(.09f,.08f,.075f),f)*(.6f+.8f*g);return o;}
 float id=0;flags(p,id,3.6f);V a=mix(V(.29f,.275f,.26f),V(.20f,.195f,.195f),id);a=mix(a,V(.29f,.235f,.17f),ss(.5f,.75f,fbm(p*1.7f+V(6),3))*.6f)*(.6f+.8f*g);a=mix(a,V(.12f,.028f,.02f),ss(.60f,.70f,fbm(p*1.35f+V(11),4))*.8f);o.c=a;return o;}
int main(int c,char**v){int s=atoi(v[1]);for(VAR=0;VAR<3;VAR++){if(c>2&&atoi(v[2])!=VAR)continue;Scene S;S.map=map;S.bump=bump;S.mat=mat;S.w=s*2;S.h=s*4.3f;S.half=1;S.zf=.34f;S.zb=-.34f;S.ao=.12f;S.step=.65f;S.ssn=c>3?atoi(v[3]):1;bake(S,"/tmp/bake/floor"+std::to_string(VAR));}}
