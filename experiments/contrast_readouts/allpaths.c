#include "matched.c"
static int ordered(const int *v) {return countable(v[0],v[1],v[2]);}
static int gain(int x){return ((x>>8)-1)*(x&255);}
void fullscore(I n,const I *w,const I *dst,const I *start,I nr,const I *r,I *out){
    for(I j=0;j<nr;j++,r+=7){
        I p=r[1],q=r[2],other=r[3],mask=0;
        int sign=(w[r[4]*n+p]>>8)-1;
        int same=sign!=0;
        for(int i=4;i<7;i++) same&=(w[r[i]*n+p]>>8)==sign+1 && (w[r[i]*n+q]>>8)==sign+1;
        if(!same){out[j]=0;continue;}
        I k=start[p+1]-start[p] < start[q+1]-start[q] ? p:q;
        for(I u=start[k];u<start[k+1];u++){
            I t=dst[u];
            if(t==p||t==q||t==other||w[other*n+t])continue;
            int bad=0;
            for(int i=4;i<7;i++)bad|=t==r[i]||w[r[i]*n+t]!=0;
            if(bad)continue;
            int l=gain(w[p*n+t]),b=gain(w[q*n+t]);
            if(l==0||l!=-b)continue;
            mask|=1;
            int full[3]={0},drop1[3]={0},drop2[3]={0},reverse[3]={0};
            int extra=0,unresolved=0;
            for(int i=0;i<3;i++){
                int src=r[i+4];
                for(int x=start[src];x<start[src+1];x++){
                    int via=dst[x],y=w[via*n+t];
                    if(!y)continue;
                    int z=gain(y)*gain(w[src*n+via]);
                    extra|=via!=p&&via!=q;
                    unresolved|=z==0;
                    full[i]+=z;
                    if(via!=p)drop1[i]+=z;
                    if(via!=q)drop2[i]+=z;
                    reverse[i]+=(via==p||via==q)&&gain(y)<0?-z:z;
                }
            }
            if(!extra) mask|=2;
            if(!unresolved&&ordered(full)){
                mask|=4;
                if(!ordered(drop1)&&!ordered(drop2)) {
                    mask|=8;
                    if(!ordered(reverse))mask|=16;
                }
            }
        }
        out[j]=mask;
    }
}
