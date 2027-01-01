#include <stdint.h>
typedef int32_t I;
typedef uint64_t U;
static U draw(U *s) {
    U x=(*s+=UINT64_C(0x9e3779b97f4a7c15));
    x=(x^(x>>30))*UINT64_C(0xbf58476d1ce4e5b9);
    x=(x^(x>>27))*UINT64_C(0x94d049bb133111eb);
    return x^(x>>31);
}
static I uniform(U *seed,I size) {
    U n=(U)size, limit=(0-n)%n, r;
    do {r=draw(seed);} while (r<limit);
    return (I)(r%n);
}
/* A proposal and its reverse have identical probability. Fixed slots
   are never proposed and a collision with any occupied slot is rejected.
   W encodes (1+sign)*256+contacts for existing edges, or zero. */
I shuffle_edges(I n,I *w,const I *src,I *dst,I m,const I *slots,
                const I *lo,const I *hi,I attempts,U seed) {
    I accepted=0;
    for(I i=0;i<attempts;i++){
        I x=uniform(&seed,m);
        I u=slots[x],v=slots[lo[x]+uniform(&seed,hi[x]-lo[x])];
        I a=src[u]*n,b=src[v]*n,p=dst[u],q=dst[v];
        if(a==b||p==q||src[u]==q||src[v]==p||w[a+q]||w[b+p]) continue;
        if(w[a+p]!=w[b+q]||!w[a+p]) return -1;
        w[a+q]=w[a+p];w[a+p]=0;w[b+p]=w[b+q];w[b+q]=0;
        dst[u]=q;dst[v]=p;
        accepted++;
    }
    return accepted;
}
void shuffle_weights(I n,I *w,const I *src,const I *dst,I m,const I *slots,
                     const I *lo,U seed){
    for(I i=m-1;i>0;i--){
        I u=slots[i],v=slots[lo[i]+uniform(&seed,i-lo[i]+1)];
        I a=src[u]*n+dst[u],b=src[v]*n+dst[v],t=w[a];
        w[a]=w[b];w[b]=t;
    }
}
static I countable(I a,I b,I c){
    if(a<0){a=-a;b=-b;c=-c;}
    return a>0 && a+b>c && a+c>b && b+c>a;
}
/* bits: shared, clean, clean equal, clean opposite, clean signed equal,
   signed ordered, signed equal and strong, signed equal without direct bypass,
   equal and strong, equal without bypass, equal and resolved, equal same sign. */
void score(I n,const I *w,const I *dst,const I *start,I nr,const I *r,I *out){
    for(I j=0;j<nr;j++,r+=7){
        I p=r[1],q=r[2],other=r[3],a=r[4],b=r[5],c=r[6],mask=0;
        I k=start[p+1]-start[p] < start[q+1]-start[q] ? p:q;
        for(I u=start[k];u<start[k+1];u++){
            I t=dst[u];
            if(t==a||t==b||t==c||t==p||t==q||t==other) continue;
            I x=w[p*n+t],y=w[q*n+t];
            if(!x||!y) continue;
            mask|=1;
            if(w[other*n+t]) continue;
            mask|=2;
            I sx=(x>>8)-1,sy=(y>>8)-1;
            x&=255;y&=255;
            if(sx*sy<0){
                mask|=8;
                if(countable(x*(w[a*n+p]&255)-y*(w[a*n+q]&255),
                             x*(w[b*n+p]&255)-y*(w[b*n+q]&255),
                             x*(w[c*n+p]&255)-y*(w[c*n+q]&255))) mask|=32;
            }
            if(x!=y) continue;
            I strong=x>=2, clean=!w[a*n+t]&&!w[b*n+t]&&!w[c*n+t];
            mask|=4|(strong<<8)|(clean<<9)|((sx*sy!=0)<<10)|((sx*sy>0)<<11);
            if(sx*sy<0) mask|=16|(strong<<6)|(clean<<7);
        }
        out[j]=mask;
    }
}
