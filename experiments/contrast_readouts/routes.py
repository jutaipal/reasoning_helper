"""Check overlapping direct two-step pathways through other interneurons."""
from dataset import *
import csv
def run(out):
    key='fly'
    g=build(key);w=g['w'].astype('i');s=g['sign'];ids=g['ids']
    find={t:j for j,t in enumerate(ids)}
    rows=[]
    for h in csv.DictReader((out/'fly_hits.tsv').open(),delimiter='\t'):
        a,b,c,p,q,t=[find[h[v]] for v in ['a','b','c','p','q','target']]
        sources=[a,b,c]
        mid=np.flatnonzero((w[sources].sum(0)>0)&(w[:,t]>0))
        assert p in mid and q in mid
        routes=[]
        for v in mid:
            routes.append(dict(id=ids[v],name=g['names'][v],nt=g['nt'][v],confidence=int(g['conf'][v]),
                upstream=w[sources,v].tolist(),first_sign=s[sources,v].tolist(),downstream=int(w[v,t]),
                last_sign=int(s[v,t]),chosen=v in (p,q)))
        vals=w[sources][:,mid]*w[mid,t]
        signed=vals*s[sources][:,mid]*s[mid,t]
        chosen=np.isin(mid,[p,q])
        contrast=signed[:,chosen].sum(1)
        unknown=(vals*(signed==0)).sum(1)
        total=signed.sum(1)
        # Sufficient robustness condition under arbitrary signs on unknown paths.
        # For a chosen global orientation, check all worst-case adjacent margins.
        def lower(u):
            lo=u-unknown;hi=u+unknown
            return int(min(lo.min(),min(lo.sum()-lo[i]-hi[i] for i in range(3))))
        rows.append(dict(index=int(h['index']),target=h['target'],p=h['p'],q=h['q'],
                    input_signs_known=bool(h['same_input_sign']=='1'),routes=routes,
                    direct=w[sources,t].tolist(),pair=contrast.tolist(),known=total.tolist(),
                    unknown_mass=unknown.tolist(),robust_margin=max(lower(total),lower(-total))))
    print('two-step counts',collections.Counter(len(r['routes']) for r in rows),
          'robust',sum(r['robust_margin']>0 for r in rows))
    print([r for r in rows if r['index']==24205])
    (out/'routes.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
