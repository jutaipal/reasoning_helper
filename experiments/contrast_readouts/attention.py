"""Frozen Pythia. Contrast rules take raw margins and counterfactual variants only."""
from dataset import *
import itertools
from behavior import forward, final_weights, fetch
from prompt_test import inputs

def test_runs(weights,v):
    rec={}
    letters=[v['Ġ'+k] for k in 'ACXacx']
    bos=v['<|endoftext|>']
    for prefix in (False,True):
        logits=[]
        for n in range(1,17):
            seq=np.tile(np.array(letters)[:,None],(1,n))
            if prefix: seq=np.column_stack((np.full(len(seq),bos),seq))
            logits.append(forward(seq,weights))
        z=np.stack(logits).astype('d')
        assert np.isfinite(z).all()
        c=z-z.mean(-1,keepdims=True)
        rec['prefix' if prefix else 'plain']=dict(
            letters=letters,max_logit_change=float(abs(z-z[:1]).max()),
            delta_by_length=abs(c-c[:1]).max(axis=2).tolist(),
            max_centered_change=float(abs(c-c[:1]).max()),
            next=z.argmax(2).tolist(),changed_argmax=int((z.argmax(2)!=z[:1].argmax(2)).sum()))
    return rec

def variants(items,pair):
    # H changes by swapping the first two letters, M changes by flipping the tail.
    # Fixed question and fixed order of answer choices throughout.
    assert items[0]!=items[1]
    invert=str.maketrans(pair,pair[::-1])
    rev=items[1::-1]+items[2:]
    return [items,rev,items.translate(invert),rev.translate(invert)]

def labels(n):
    rng=np.random.default_rng([78352,n])
    for pair in ('ab','cd','ef','gh','ij','kl'):
        for m in sorted({n//4}|({(n-4)//2} if n>=8 else set())):
            seen=set()
            for trial in range(1 if m==1 else 2):
                while True:
                    t=''.join(rng.permutation(list(pair[0]*(n-m-1)+pair[1]*(m-1))))
                    if t not in seen:break
                seen.add(t)
                for items in variants(pair+t,pair):
                    yield dict(pair=pair,n=n,m=m,trial=trial,items=items)

def evaluate(w,v):
    rows=[]
    for n in [4,8,12,16]:
        recs=list(labels(n))
        ids=np.array([[v[t] for t in inputs(r,'majority')] for r in recs])
        for j in range(0,len(recs),32):
            z=forward(ids[j:j+32],w)
            for r,seq,logits in zip(recs[j:j+32],ids[j:j+32],z):
                opts=[v['Ġ'+l] for l in r['pair']]
                truth=int(r['items'].count(r['pair'][0])*2<n)
                scores=logits[opts]
                rows.append(dict(**r,truth=truth,tokens=seq.tolist(),scores=scores.tolist(),
                                 choice=int(scores.argmax()),full_id=int(logits.argmax()),
                                 full_correct=int(logits.argmax()==opts[truth])))
    return rows

methods=['raw','average_first_swap','subtract_relabel','both']
def decide(z):
    # columns = original, first swap, relabel, both
    return np.stack([z[:,0],(z[:,0]+z[:,1])/2,(z[:,0]-z[:,2])/2,
                    (z[:,0]+z[:,1]-z[:,2]-z[:,3])/4],axis=1)

def analyze(rows):
    lookup={(r['pair'],r['items']):r['scores'][0]-r['scores'][1] for r in rows}
    assert len(lookup)==len(rows)==264
    z=np.array([[lookup[r['pair'],s] for s in variants(r['items'],r['pair'])] for r in rows])
    estimates=decide(z)
    pair=np.array([r['pair'] for r in rows])
    y=np.array([1-2*r['truth'] for r in rows])
    x=np.array([1 if r['items'][0]==r['pair'][0] else -1 for r in rows])
    assert np.array_equal(y,np.array([1 if 2*r['items'].count(r['pair'][0])>r['n'] else -1 for r in rows]))
    assert np.array_equal(estimates[:,0]<0,[bool(r['choice']) for r in rows])
    # Walsh components (coefficients oriented to the fixed A vs B convention)
    components=z@np.array([[1,1,1,1],[1,-1,-1,1],[1,1,-1,-1],[1,-1,1,-1]]).T/4
    W=components*np.column_stack([np.ones(len(x)),x,y,x*y])
    np.testing.assert_allclose(W[::4].repeat(4,axis=0),W)
    np.testing.assert_allclose(components.sum(1),z[:,0])
    np.testing.assert_allclose(estimates[:,-1],components[:,2])
    good=estimates*y[:,None]>0
    cells=np.array([good[pair==k].sum(0) for k in np.unique(pair)])
    gain=cells-cells[:,:1]
    null=np.asarray(list(itertools.product([-1,1],repeat=len(cells))))@gain
    p=(abs(null)>=abs(gain.sum(0))).mean(0)
    return dict(methods=methods,total=len(rows),full=sum(r['full_correct'] for r in rows),
                correct=good.sum(0).tolist(),ties=(estimates==0).sum(0).tolist(),
                n_conflict=int((x!=y).sum()),correct_conflict=good[x!=y].sum(0).tolist(),
                correct_agree=good[x==y].sum(0).tolist(),
                pairs=np.unique(pair).tolist(),by_pair=cells.tolist(),two_sided_p=p.tolist(),
                bonferroni3=np.minimum(1,p*3).tolist(),
                decomposition=['identity','leading','majority','interaction'],
                mean_absolute=np.mean(abs(W),axis=0).tolist(),
                moment_fraction=(np.sum(W*W,0)/np.sum(W*W)).tolist(),
                orbit_coefficients=W[::4].tolist(),
                corrected_by_length={str(n):good[[r['n']==n for r in rows]].sum(0).tolist() for n in (4,8,12,16)})

def run(out):
    fetch(DATA)
    v=json.loads((DATA/'tokens.json').read_text())['model']['vocab']
    original=json.loads(past('readouts/results/swap.json').read_text())['rows']
    results={'old':analyze(original)}
    print('old',results['old']['correct'],flush=True)
    w={k:addr.astype('f') for k,addr in final_weights(DATA).items()}
    rows=evaluate(w,v)
    assert set(x['pair'] for x in original).isdisjoint(r['pair'] for r in rows)
    results['new']=analyze(rows)
    (out/'fresh.json').write_text(json.dumps(dict(seed=78352,rows=rows),separators=(',',':'))+'\n')
    for k in ('old','new'):
        print(k,{a:b for a,b in results[k].items() if a!='orbit_coefficients'},flush=True)
    results['float32']=test_runs(w,v)
    del w
    weights={k:addr.astype('d') for k,addr in final_weights(DATA).items()}
    results['float64']=test_runs(weights,v)
    for k in ['float32','float64']:
        print(k,[(sub,d['max_centered_change'],d['changed_argmax']) for sub,d in results[k].items()])
    assert results['float64']['plain']['max_centered_change']<1e-7
    assert results['float64']['prefix']['max_centered_change']>1e-3
    (out/'attention.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
if __name__=='__main__':
    run(Path(sys.argv[1]))
