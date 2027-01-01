"""Test comparator reversal and near ties, keeping model and rule fixed."""
from attention import *
def traces(recs,word,w,v):
    def tokenize(r):
        tokens=inputs(r,'majority')
        assert tokens[2]=='Ġmore'
        tokens[2]='Ġ'+word
        return [v[t] for t in tokens]
    for n in sorted(set(r['n'] for r in recs)):
        group=[r for r in recs if r['n']==n]
        for i in range(0,len(group),32):
            batch=group[i:i+32]
            vals=forward(np.array([tokenize(r) for r in batch]),w)
            for r,z in zip(batch,vals):
                scores=z[[v['Ġ'+s] for s in r['pair']]]
                r.update(scores=scores.tolist(),choice=int(scores.argmax()),full_id=int(z.argmax()))
    return recs

def pred(rows):
    lookup={(r['pair'],r['items']):float(r['scores'][0])-float(r['scores'][1]) for r in rows}
    return decide(np.array([[lookup[r['pair'],s] for s in variants(r['items'],r['pair'])] for r in rows]))

def transfer(w,v):
    # Repeat the same first 2 letters, and cross the majority with a 3-letter suffix.
    seed=78353
    rng=np.random.default_rng(seed)
    trial=[]
    for pair in ('mn','op','qr','st','uv','wx'):
        for agree in (True,False):
            last=pair[int(not agree)]*3
            mid=pair[0]*(8-last.count(pair[0]))+pair[1]*(6-last.count(pair[1]))
            assert len(mid)==11
            t=''.join(rng.permutation(list(mid)))
            for items in variants(pair+t+last,pair):
                assert sorted([items.count(l) for l in pair])==[7,9]
                trial.append(dict(pair=pair,items=items,n=16,agree=agree))
    traces(trial,'more',w,v)
    assert len(set(r['items'] for r in trial))==len(trial)
    z=pred(trial)
    # Take four orderings without changing the list composition or the suffix.
    extra=[]
    for r in trial:
        s=r['items']
        for _ in range(3):
            perm=''.join(rng.permutation(list(s[:13])))+s[13:]
            extra.append(dict(pair=r['pair'],items=perm,n=16))
    traces(extra,'more',w,v)
    alt=np.array([r['scores'][0]-r['scores'][1] for r in extra]).reshape(-1,3)
    score=np.column_stack((z,(z[:,0]+alt.sum(1))/4))
    truth=np.array([1 if r['items'].count(r['pair'][0])==9 else -1 for r in trial])
    right=truth[:,None]*score>0
    agree=np.array([r['agree'] for r in trial])
    return dict(seed=seed,total=len(trial),methods=methods+['mean_four_orderings'],
                correct=right.sum(0).tolist(),suffix_aligned=right[agree].sum(0).tolist(),
                suffix_conflict=right[~agree].sum(0).tolist(),ties=(score==0).sum(0).tolist(),
                trial=trial,extra=extra)
def run(out):
    fetch(DATA)
    v=json.loads((DATA/'tokens.json').read_text())['model']['vocab']
    w={k:addr.astype('f') for k,addr in final_weights(DATA).items()}
    rows=json.loads((out/'fresh.json').read_text())['rows']
    old=pred(rows)
    y=np.array([1-2*r['truth'] for r in rows])[:,None]
    less=[{k:r[k] for k in ('pair','items','n')} for r in rows]
    traces(less,'less',w,v)
    new=pred(less)
    assert np.array_equal((old*y>0).sum(0),[155,172,148,252])
    answer=dict(methods=methods,more_correct=(old*y>0).sum(0).tolist(),
                less_correct=(new*y<0).sum(0).tolist(),reversed=(old*new<0).sum(0).tolist(),
                both_correct=((old*y>0)&(new*y<0)).sum(0).tolist(),less_ties=(new==0).sum(0).tolist())
    print(answer,flush=True)
    stress=transfer(w,v)
    print({k:a for k,a in stress.items() if k not in ('trial','extra')},flush=True)
    (out/'falsify.json').write_text(json.dumps(dict(direction=answer,less=less,stress=stress),separators=(',',':'))+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
