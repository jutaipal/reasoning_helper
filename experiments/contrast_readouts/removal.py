"""For the observed candidates, remove both downstream contacts as a pair."""
from dataset import *
from itertools import product
def margin(y,m):
    # Minimum oriented gap over all unknown path sign choices
    # via independent bounds per input. Return the larger of the two
    # minima over fixed orientations. No local recalibration per state.
    def gap(y):
        low=y-m;high=y+m
        return int(min(low.min(),(low.sum()-low-high).min()))
    return max(gap(y),gap(-y))
def score(r,remove,high):
    y=np.zeros(3,int);m=np.zeros(3,int)
    for t in r['routes']:
        if remove and t['chosen']: continue
        weight=np.array(t['upstream'])*t['downstream']
        sg=np.array(t['first_sign'])*t['last_sign']
        if high and t['confidence']<4:sg=0*sg
        y+=weight*sg
        m+=weight*(sg==0)
    # Check bound with all corner choices, allow no sign change mid-trial.
    def separation(d):
        return min(min(d),d.sum()-2*max(d))
    chk=max(min(separation(sign*y+m*np.array(x)) for x in product([-1,1],repeat=3)) for sign in (-1,1))
    assert chk==margin(y,m)
    return dict(known=y.tolist(),unknown=m.tolist(),margin=margin(y,m))
if __name__=='__main__':
    out=Path(sys.argv[1]); rows=json.loads((out/'routes.json').read_text())
    result=[]
    for r in rows:
        tests={k:score(r,a,b) for k,a,b in [('intact',False,False),('deleted',True,False),('strict_last_sign',False,True),('strict_deleted',True,True)]}
        assert tests['intact']['margin']==r['robust_margin']
        result.append(dict(index=r['index'],p=r['p'],q=r['q'],target=r['target'],direct=r['direct'],**tests))
    print('intact robust',[(r['index'],r['target'],r['intact']['margin'],r['deleted']['margin'],r['strict_last_sign']['margin']) for r in result if r['intact']['margin']>0])
    print('unique blocks',len(set(r['index'] for r in result if r['intact']['margin']>0)))
    print([r for r in result if r['index']==24205])
    (out/'removal.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
