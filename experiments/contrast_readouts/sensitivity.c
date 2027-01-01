#include "matched.c"
/* Read alternative presynaptic labels without changing shuffle strata. */
void alt(I n,const I *w,const I *dst,const I *start,I nr,const I *r,I *out,const I *tag){
    for(I j=0;j<nr;j++,r+=7){
        I p=r[1],q=r[2],other=r[3],flags=0;
        I k=start[p+1]-start[p] < start[q+1]-start[q] ? p:q;
        for(int u=start[k];u<start[k+1];u++){
            int t=dst[u], x=w[p*n+t],y=w[q*n+t];
            if(t==p||t==q||t==other||t==r[4]||t==r[5]||t==r[6]||w[other*n+t])continue;
            if(!x||!y||(x&255)!=(y&255))continue;
            flags|=1;
            for(int i=0;i<4;i++)
                if(tag[4*p+i]*tag[4*q+i]<0)flags|=2<<i;
            break;
        }
        out[j]=flags;
    }
}
