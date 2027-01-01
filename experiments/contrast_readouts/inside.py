"""Read each branch of the frozen residual stream at the observed final scale."""
from attention import *
from behavior import causal,norm
from scipy.special import ndtr

def contributions(tokens,w,choices):
    h=w['gpt_neox.embed_in.weight'][tokens]
    n,t=tokens.shape
    parts=[h[:,-1]]
    for layer in range(6):
        pref=f'gpt_neox.layers.{layer}.'
        def project(k,x):
            return x@w[pref+k+'.weight'].T+w[pref+k+'.bias']
        def ln(k):
            return norm(h)*w[pref+k+'.weight']+w[pref+k+'.bias']
        qkv=project('attention.query_key_value',ln('input_layernorm')).reshape(n,t,8,3,64)
        q,k,v=qkv.transpose(3,0,2,1,4)
        th=np.arange(t,dtype=h.dtype)[:,None]*w[pref+'attention.rotary_emb.inv_freq']
        def pos(x):
            a,b=x[...,:8],x[...,8:16]
            return np.concatenate((a*np.cos(th)-b*np.sin(th),b*np.cos(th)+a*np.sin(th),x[...,16:]),axis=3)
        o=causal(pos(q),pos(k),v,False).transpose(0,2,1,3).reshape(n,t,512)
        u=project('attention.dense',o)
        z=project('mlp.dense_h_to_4h',ln('post_attention_layernorm'))
        m=project('mlp.dense_4h_to_h',z*ndtr(z))
        parts.extend([u[:,-1],m[:,-1]])
        h=h+u+m
    r=h[:,-1].astype('d')
    scale=np.sqrt(np.mean((r-r.mean(1,keepdims=True))**2,axis=1)+1e-5)
    diff=w['embed_out.weight'][choices].astype('d')
    diff=diff[:,0,:]-diff[:,1,:]
    bias=diff@w['gpt_neox.final_layer_norm.bias']
    direction=diff*w['gpt_neox.final_layer_norm.weight']
    direction-=direction.mean(1,keepdims=True)
    x=np.stack(parts,axis=1).astype('d')
    z=(x*direction[:,None,:]).sum(2)/scale[:,None]
    return np.column_stack((bias,z))

def analyze_stream(w,v,rows,word):
    results=[]
    for n in (4,8,12,16):
        subset=[r for r in rows if r['n']==n]
        for j in range(0,len(subset),32):
            batch=subset[j:j+32]
            opts=np.array([[v['Ġ'+c] for c in r['pair']] for r in batch])
            ids=np.array([[v[t] for t in inputs(r,'majority')] for r in batch])
            ids[:,2]=v['Ġ'+word]
            results.extend(contributions(ids,w,opts))
    x=np.array(results)
    raw=np.array([r['scores'][0]-r['scores'][1] for r in rows])
    assert np.max(abs(x.sum(1)-raw))<.01
    return x,raw

def transform(a):
    return a.reshape(-1,4,*a.shape[1:]).transpose(1,0,*range(2,a.ndim+1))

def contrast(x):
    a,b,c,d=transform(x)
    return (a+b-c-d)/4

def run(out):
    fetch(DATA)
    v=json.loads((DATA/'tokens.json').read_text())['model']['vocab']
    w={k:addr.astype('f') for k,addr in final_weights(DATA).items()}
    more=json.loads((out/'fresh.json').read_text())['rows']
    less=json.loads((out/'falsify.json').read_text())['less']
    for j in range(0,len(more),4):
        assert [r['items'] for r in more[j:j+4]]==variants(more[j]['items'],more[j]['pair'])
        assert more[j]['truth']==0
    assert [r['items'] for r in less]==[r['items'] for r in more]
    x,z=analyze_stream(w,v,more,'more')
    y,t=analyze_stream(w,v,less,'less')
    r,s=contrast(x),contrast(y)
    a,b=contrast(z),contrast(t)
    joint=(a-b)/2
    def stats(q):
        return dict(mean=float(q.mean()),median=float(np.median(q)),pos=int((q>0).sum()),
                    neg=int((q<0).sum()),near_zero=int((abs(q)<.005).sum()))
    def group(q):
        return dict(embedding_and_bias=stats(q[:,:2].sum(1)),attn=stats(q[:,2::2].sum(1)),
                    mlp=stats(q[:,3::2].sum(1)),per_layer=q.mean(0).tolist())
    result=dict(layout=['bias','embedding']+[name+str(i+1) for i in range(6) for name in ['attn','mlp']],
                orbits=len(a),more=stats(a),less=stats(b),directional=stats(joint),
                max_error=float(max(abs(x.sum(1)-z).max(),abs(y.sum(1)-t).max())),
                more_projection=group(r),less_projection=group(s),
                query_independent=stats((a+b)/2),odd_projection=group((r-s)/2))
    np.savez_compressed(out/'projection.npz',more=x,less=y,z=z,t=t)
    (out/'projection.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__': run(Path(sys.argv[1]))
