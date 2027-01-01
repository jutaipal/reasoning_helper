"""Conditional block randomization. Share each network realization across all hits."""
from dataset import *
import ctypes as ct
lib=ct.CDLL(str(BASE/'matched.so'))
I=ct.c_int32;U=ct.c_uint64;A=np.ctypeslib.ndpointer('i',flags='C_CONTIGUOUS')
lib.shuffle_edges.argtypes=[I,A,A,A,I,A,A,A,I,U];lib.shuffle_edges.restype=I
lib.shuffle_weights.argtypes=[I,A,A,A,I,A,A,U];lib.shuffle_weights.restype=None
lib.score.argtypes=[I,A,A,A,I,A,A];lib.score.restype=None
names=['converge','exclusive','equal','opposite','signed','signed_ordered','strong_signed','no_bypass_signed','strong_equal','no_bypass_equal','known_equal','same_equal']
DRAWS=499

def group(keys,mobile):
    f=np.flatnonzero(mobile)
    z=np.lexsort([x[f] for x in keys]); x=f[z]
    change=np.r_[True,np.any(np.diff(np.stack([v[x] for v in keys]),axis=1)!=0,axis=0)]
    indexes=np.r_[np.flatnonzero(change),len(x)]
    k=change.cumsum()-1
    return tuple(v.astype('i') for v in (x,indexes[k],indexes[k+1]))

def bits(mask):
    return (mask[:,None]>>np.arange(len(names)))&1

def analyse(key,out):
    g=build(key);w,sgn=g['w'],g['sign']
    n=len(w);rec=g['records'];u,v=map(lambda x:x.astype('i'),np.nonzero(w))
    start=np.r_[0,np.bincount(u,minlength=n).cumsum()].astype('i')
    packed=np.zeros(w.shape,dtype='i')
    packed[u,v]=w[u,v].astype('i')+256*(sgn[u,v].astype('i')+1)
    sign=sgn[u,v]; source_nt=np.unique(g['nt'],return_inverse=True)[1]
    cls=np.unique(g['labels'],return_inverse=True)[1]
    mobile=~g['frozen'][u,v]
    # Source transmitter grouping ensures a worm sign stub is always
    # reassigned to a sender with the same annotated transmitter profile.
    slots,lo,hi=group([w[u,v],sign,cls[u],cls[v],source_nt[u]],mobile)
    opts,beg,_=group([u,sign,cls[v]],mobile)
    _,pair=np.unique(rec[:,1:3],axis=0,return_inverse=True)
    cuts=np.r_[0,np.flatnonzero(np.diff(rec[:,0]))+1]
    def score(W,dst):
        codes=np.empty(len(rec),'i')
        lib.score(n,W,dst,start,len(rec),rec,codes)
        b=np.bitwise_or.reduceat(codes,cuts)
        pa=np.zeros(pair.max()+1,'i');np.bitwise_or.at(pa,pair,codes)
        return np.array([bits(b).sum(0),bits(pa).sum(0)]),codes
    def switch(W,dst,seed):
        a=lib.shuffle_edges(n,W,u,dst,len(slots),slots,lo,hi,4*len(slots),seed)
        assert a>=0
        return a
    def validate(W,dst,move):
        assert W[u,dst].min()>0 and np.count_nonzero(W)==len(u)
        assert not W.diagonal().any()
        np.testing.assert_array_equal(W[u,dst]//256-1,sign)
        np.testing.assert_array_equal(dst[~mobile],v[~mobile])
        np.testing.assert_array_equal(W[u[~mobile],v[~mobile]],packed[u[~mobile],v[~mobile]])
        np.testing.assert_array_equal(cls[dst],cls[v])
        if move:
            np.testing.assert_array_equal(W[u,dst],packed[u,v])
            for side in (-1,0,1):
                sel=sign==side
                for weights in (None,w[u[sel],v[sel]]):
                    np.testing.assert_array_equal(np.bincount(dst[sel],weights,minlength=n),np.bincount(v[sel],weights,minlength=n))
        else:
            np.testing.assert_array_equal(dst,v)
            np.testing.assert_array_equal(np.sort(W,axis=1),np.sort(packed,axis=1))
        np.testing.assert_array_equal((W&255).sum(1),w.sum(1))

    observed,flags=score(packed,v)
    base=78101 if key=='worm' else 78102
    hub=packed.copy();hd=v.copy();h=switch(hub,hd,base)
    validate(hub,hd,True)
    z=np.zeros((2,DRAWS,*observed.shape),'i')
    changes=np.zeros((2,DRAWS),'i');accepted=[]
    relevant=np.isin(u,np.unique(rec[:,1:3]))
    for d in range(DRAWS):
        W=hub.copy();dst=hd.copy()
        accepted.append(switch(W,dst,base*10000+d))
        if d in (0,1,498): validate(W,dst,True)
        z[0,d],_=score(W,dst)
        changes[0,d]=np.sum((W[u[relevant],v[relevant]]!=packed[u[relevant],v[relevant]]))
        W=packed.copy()
        lib.shuffle_weights(n,W,u,v,len(opts),opts,beg,base*10000+5000+d)
        if d in (0,1,498):validate(W,v,False)
        z[1,d],_=score(W,v)
        changes[1,d]=np.sum(W[u[relevant],v[relevant]]!=packed[u[relevant],v[relevant]])
    prob=((z>=observed).sum(1)+1)/(DRAWS+1)
    save=dict(seed=base,n_blocks=len(g['b']),n_records=len(rec),n_pairs=int(pair.max()+1),
        frozen=int(g['frozen'].sum()),edges=len(u),source_edges=int(relevant.sum()),
        slots=len(slots),accepted_hub=h,mean_accepted=np.mean(accepted),
        mean_changed_relevant=changes.mean(1).tolist(),order=names,units=['block','pair'],
        controls=['switch','weights'],observed=observed.tolist(),means=z.mean(1).tolist(),
        central95=np.quantile(z,[.025,.975],axis=1).tolist(),upper=prob.tolist(),
        adj={names[j]:min(1.,4*prob[:,0,j].max()) for j in [2,4]})
    np.savez_compressed(out/(key+'_draws.npz'),null=z,observed=observed,flags=flags,
                        changes=changes,accepted=np.array(accepted),records=rec,rows=g['rows'])
    (out/(key+'.json')).write_text(json.dumps(save,indent=2)+'\n')
    print(key,save['mean_changed_relevant'],save['adj'])
    for j,k in enumerate(names):
        print(k,observed[:,j],z[:,:,0,j].mean(1).round(2),prob[:,0,j],z[:,:,1,j].mean(1).round(2),prob[:,1,j])
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for k in ['worm','fly']: analyse(k,out)
