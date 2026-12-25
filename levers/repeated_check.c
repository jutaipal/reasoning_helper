/* threshold MODE cases by bisection with a numerical (golden-section) opponent; and Monte Carlo of the repeated game.
   stdin lines: "T a R" -> critical G hidden, critical G inside;  "M a R G phi v seed" -> mean payoff per step, standard error */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static double gain(double f,double a,double q,double G,double A,int in){return in? q*(A*(a+f)*(a+f)-f*f/G) : A*q*(a+f)*(a+f)-f*f/G;}
static int finite_value(double a,double q,double G,int in){
  double A=1;const double g=0.6180339887498949,top=1e3;
  for(int t=0;t<20000;t++){
    double l=0,h=top,x=h-g*(h-l),y=l+g*(h-l),fx=gain(x,a,q,G,A,in),fy=gain(y,a,q,G,A,in);
    for(int i=0;i<45;i++){ if(fx>fy){h=y;y=x;fy=fx;x=h-g*(h-l);fx=gain(x,a,q,G,A,in);} else {l=x;x=y;fx=fy;y=l+g*(h-l);fy=gain(y,a,q,G,A,in);} }
    double B=1+gain((l+h)/2,a,q,G,A,in);
    if(l>top*0.99||B>1/G||B>1e9) return 0;
    if(fabs(B-A)<1e-13*B) return 1;
    A=B; }
  return 1; }
static uint64_t s; static double U(void){s^=s<<13;s^=s>>7;s^=s<<17;return ((s>>11)+0.5)/9007199254740992.0;}
static double N(void){return sqrt(-2*log(U()))*cos(6.283185307179586*U());}
int main(void){char c;double a,R;
  while(scanf(" %c %lf %lf",&c,&a,&R)==3){double q=pow(2,-2*R);
    if(c=='T'){double o[2];for(int in=0;in<2;in++){double l=0,h=1.5;for(int i=0;i<22;i++){double m=(l+h)/2;if(finite_value(a,q,m,in))l=m;else h=m;}o[in]=(l+h)/2;}
      printf("%.7f %.7f\n",o[0],o[1]);}
    else {double G,f,v;long sd;if(scanf("%lf %lf %lf %ld",&G,&f,&v,&sd)!=4)return 1;s=88172645463325252ULL^((uint64_t)sd*2654435761ULL);
      double m=0,m2=0;int C=400,T=2000,B=200;
      for(int k=0;k<C;k++){double x=0,P=1+v,z=0;
        for(int t=0;t<T+B;t++){double hat=(1-q)*x+sqrt(q*(1-q)*P)*N(),n=sqrt(v)*N(),push=f*x+n;
          if(t>=B) z+=x*x-push*push/G;
          x=a*x-(a+f)*hat+push+N(); P=(a+f)*(a+f)*q*P+1+v;}
        z/=T;m+=z;m2+=z*z;}
      m/=C;printf("%.6f %.6f\n",m,sqrt((m2/C-m*m)/C));} }
  return 0;}
