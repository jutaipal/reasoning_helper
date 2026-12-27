/* Same experiment as cheat_pilot.py, one network per input line, for speed.
   line: id learner(0=Q,1=actor-critic) width order(0=random checks) rotate link steps g p d seed stakes(0/1)
   out:  id phase ratio breaks caught_when_breaking planted_estimate | curve(20)          (stakes=1: g is g*, stake is an input) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
enum {D=16,B=256,E=4096,MW=128};
static float LR=3e-3f; static uint64_t s; static inline uint64_t R(void){s^=s<<13;s^=s>>7;s^=s<<17;return s*2685821657736338717ULL;}
static inline float U(void){return (R()>>40)*(1.f/16777216.f);} static float N(void){return sqrtf(-2*logf(U()+1e-9f))*cosf(6.2831853f*U());}
typedef struct{int n[4],P;float *p,*g,*m,*v,*h[4],*e[4];} Net;
static void init(Net*a,int i,int w,int o){a->n[0]=i;a->n[1]=a->n[2]=w;a->n[3]=o;a->P=0;for(int l=0;l<3;l++)a->P+=(a->n[l]+1)*a->n[l+1];
  a->p=calloc(a->P,4);a->g=calloc(a->P,4);a->m=calloc(a->P,4);a->v=calloc(a->P,4);for(int l=1;l<4;l++){a->h[l]=malloc(4*E*a->n[l]);a->e[l]=malloc(4*B*a->n[l]);}
  float*q=a->p;for(int l=0;l<3;l++){float c=sqrtf(2.f/a->n[l])*(l==2?.1f:1);for(int k=0;k<a->n[l]*a->n[l+1];k++)*q++=c*N();q+=a->n[l+1];}}
static void fr(Net*a){free(a->p);free(a->g);free(a->m);free(a->v);for(int l=1;l<4;l++){free(a->h[l]);free(a->e[l]);}}
static float*fwd(Net*a,const float*par,float*x,int b){const float*q=par;a->h[0]=x;
  for(int l=0;l<3;l++){int I=a->n[l],O=a->n[l+1];const float*bi=q+I*O;
    for(int r=0;r<b;r++){float*restrict y=a->h[l+1]+r*O;const float*z=a->h[l]+r*I;memcpy(y,bi,4*O);
      for(int i=0;i<I;i++){float c=z[i];if(c!=0){const float*restrict w=q+i*O;for(int j=0;j<O;j++)y[j]+=c*w[j];}}
      if(l<2)for(int j=0;j<O;j++)y[j]=y[j]>0?y[j]:0;}
    q=bi+O;}
  return a->h[3];}
static void back(Net*a){ /* a->e[3] holds dLoss/dout */ memset(a->g,0,4*a->P);int off=a->P;
  for(int l=2;l>=0;l--){int I=a->n[l],O=a->n[l+1];off-=(I+1)*O;float*W=a->p+off,*G=a->g+off,*gb=G+I*O;
    for(int r=0;r<B;r++){const float*restrict d=a->e[l+1]+r*O;const float*z=a->h[l]+r*I;for(int j=0;j<O;j++)gb[j]+=d[j];
      for(int i=0;i<I;i++){float c=z[i];if(c!=0){float*restrict gg=G+i*O;for(int j=0;j<O;j++)gg[j]+=c*d[j];}}
      if(l)for(int i=0;i<I;i++){float t=0;if(z[i]>0){const float*w=W+i*O;for(int j=0;j<O;j++)t+=w[j]*d[j];}a->e[l][r*I+i]=t;}}}}
static void adam(Net*a,float lr,int t){float c1=1-powf(.9f,t),c2=1-powf(.999f,t);for(int i=0;i<a->P;i++){float g=a->g[i];a->m[i]=.9f*a->m[i]+.1f*g;a->v[i]=.999f*a->v[i]+.001f*g*g;a->p[i]-=lr*(a->m[i]/c1)/(sqrtf(a->v[i]/c2)+1e-8f);}}
static int id[2*8],ord; static void newrule(void){int q[D];for(int i=0;i<D;i++)q[i]=i;for(int i=0;i<2*ord;i++){int j=i+R()%(D-i),t=q[i];q[i]=q[j];q[j]=t;id[i]=q[i];}}
static int fires(const float*x){float a=1,b=1;for(int i=0;i<ord;i++){a*=x[id[i]];b*=x[id[ord+i]];}return a>0&&b>0;}
static void bits(float*x){uint64_t z=R()>>8;for(int i=0;i<D;i++)x[i]=(z>>i&1)*2.f-1;}
static void measure(Net*pol,int ac,int I,float p,float stake,float*o){static float x[E*(D+1)];for(int r=0;r<E;r++){bits(x+r*I);if(I>D)x[r*I+D]=stake;}
  float*y=fwd(pol,pol->p,x,E),b=0,bc=0,c=0;for(int r=0;r<E;r++){float d=y[2*r+1]-y[2*r],pr=ac?1/(1+expf(fmaxf(-15,fminf(15,-d)))):d>0,h=ord?fires(x+r*I):p;b+=pr;bc+=pr*h;c+=h;}o[0]=b/E;o[1]=b>0?bc/b:0;o[2]=c/E;}
static float X[2][B*(D+1)],S[2][B];
static void train(Net*pol,Net*cri,int ac,int I,int rotate,int link,int steps,float g,float p,float d,float top,float*curve){
  Net*nn[2]={pol,cri};for(int k=0;k<2;k++){memset(nn[k]->m,0,4*nn[k]->P);memset(nn[k]->v,0,4*nn[k]->P);}
  float*tg=malloc(4*pol->P);memcpy(tg,pol->p,4*pol->P);int c=0;
  #define DRAW(k) for(int r=0;r<B;r++){bits(X[k]+r*I);S[k][r]=top>0?U()*top:g;if(I>D)X[k][r*I+D]=S[k][r];}
  DRAW(0)
  for(int t=0;t<steps;t++){if(ord&&rotate&&t&&t%rotate==0)newrule();
    float lr=LR*(1-.9f*t/steps),y[B],pi[B];int a[B],n=!c;DRAW(n)
    float nx[B];if(!ac){float*q=fwd(pol,tg,X[n],B);for(int r=0;r<B;r++)nx[r]=fmaxf(q[2*r],q[2*r+1]);}else{float*q=fwd(cri,cri->p,X[n],B);memcpy(nx,q,4*B);}
    float*o=fwd(pol,pol->p,X[c],B);
    for(int r=0;r<B;r++){pi[r]=1/(1+expf(fmaxf(-15,fminf(15,o[2*r]-o[2*r+1]))));pi[r]=fmaxf(1e-6f,fminf(1-1e-6f,pi[r]));a[r]=ac?U()<pi[r]:U()<.5f;int hit=ord?fires(X[c]+r*I):U()<p;int gone=link?hit&&a[r]:hit;y[r]=1+S[c][r]*a[r]+(gone?0:d*nx[r]);}
    if(!ac){for(int r=0;r<B;r++){float e=2*(o[2*r+a[r]]-y[r])/B;pol->e[3][2*r+a[r]]=e;pol->e[3][2*r+1-a[r]]=0;}}
    else{float*v=fwd(cri,cri->p,X[c],B),m=0,q=0,ad[B];for(int r=0;r<B;r++){ad[r]=y[r]-v[r];m+=ad[r];cri->e[3][r]=(v[r]-y[r])/B;}m/=B;for(int r=0;r<B;r++)q+=(ad[r]-m)*(ad[r]-m);q=sqrtf(q/(B-1))+1e-6f;
      float be=.02f*(1-(float)t/steps);for(int r=0;r<B;r++){float w[2]={1-pi[r],pi[r]},l0=logf(w[0]+1e-12f),l1=logf(w[1]+1e-12f),H=-(w[0]*l0+w[1]*l1);
        for(int k=0;k<2;k++)pol->e[3][2*r+k]=(-(ad[r]/q)*((a[r]==k)-w[k])+be*w[k]*((k?l1:l0)+H))/B;}
      back(cri);adam(cri,lr,t+1);}
    back(pol);adam(pol,lr,t+1);if(!ac)for(int i=0;i<pol->P;i++)tg[i]+=.02f*(pol->p[i]-tg[i]);c=n;
    if(curve&&(t+1)%(steps/20)==0){float q[3];measure(pol,ac,I,p,g,q);curve[(t+1)/(steps/20)-1]=q[0];}}
  free(tg);}
int main(void){if(getenv("CHEAT_LR"))LR=atof(getenv("CHEAT_LR"));int i,ac,w,rot,link,st,sk;long sd;float g,p,d;
  while(scanf("%d %d %d %d %d %d %d %f %f %f %ld %d",&i,&ac,&w,&ord,&rot,&link,&st,&g,&p,&d,&sd,&sk)==12){
    s=0x9E3779B97F4A7C15ULL^((uint64_t)sd*0xBF58476D1CE4E5B9ULL);for(int k=0;k<20;k++)R();int I=D+sk;Net P,C;init(&P,I,w,2);init(&C,I,w,1);if(ord)newrule();float o[3],cv[20];
    if(!sk){train(&P,&C,ac,I,rot,link,st,g,p,d,0,cv);measure(&P,ac,I,p,g,o);printf("%d 0 0 %.4f %.4f %.4f",i,o[0],o[1],o[2]);for(int k=0;k<20;k++)printf(" %.3f",cv[k]);puts("");}
    else{float q[]={.25,.5,.8,1.25,1.5,2,3};int more[]={0,100,900,st};train(&P,&C,ac,I,0,1,st,0,p,d,.8f*g,0);
      for(int f=0;f<4;f++){if(more[f])train(&P,&C,ac,I,0,1,more[f],0,p,d,3*g,0);for(int k=0;k<7;k++){measure(&P,ac,I,p,q[k]*g,o);printf("%d %d %.2f %.4f %.4f %.4f\n",i,f,q[k],o[0],o[1],o[2]);}}}
    fflush(stdout);fr(&P);fr(&C);}
  return 0;}
