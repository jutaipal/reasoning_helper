"""Check the stored experiment, controls and toy discriminating cases."""
import csv,itertools
from match import *
from attention import analyze,decide
from removal import margin

def verify(k):
    raw=json.loads((out/(k+'.json')).read_text())
    names=raw['order']
    z=np.load(out/(k+'_draws.npz'))
    for root in [out,out/'paths']+([out/'signs'] if k=='fly' else []):
        c=np.load(root/(k+'_draws.npz'));d=json.loads((root/(k+'.json')).read_text())
        np.testing.assert_array_equal(c['changes'],z['changes'])
        np.testing.assert_array_equal(c['accepted'],z['accepted'])
        np.testing.assert_array_equal((1+(c['null']>=c['observed']).sum(1))/500,d['upper'])
        np.testing.assert_array_equal(c['null'].mean(1),d['means'])
        assert c['null'].shape[:2]==(2,499)
    g=build(k)
    r=g['records']
    np.testing.assert_array_equal(r,z['records'])
    np.testing.assert_array_equal(g['rows'],z['rows'])
    with (out/(k+'_trace.tsv')).open() as f:
        trace=list(csv.DictReader(f,delimiter='\t'))
    assert len(trace)==len(r)
    np.testing.assert_array_equal(z['flags'],[int(t['flag']) for t in trace])
    assert len({t['index'] for t in trace})==raw['n_blocks']
    # Independent full-route test from saved edge lists with all eight states.
    target_ids=set()
    if k=='fly':
        rows=json.loads((out/'routes.json').read_text())
        patterns=np.array(sorted(itertools.product([0,1],repeat=3),key=sum))
        def sep(m):
            vals=patterns@m
            if vals[-1]<0:vals=-vals
            return min(vals[1:4])>0 and max(vals[1:4])<min(vals[4:7]) and max(vals[4:7])<vals[7]
        for row in rows:
            if not row['input_signs_known'] or any(row['direct']):continue
            if len(row['routes'])!=2:continue
            a,b=[np.array(t['upstream'])*np.array(t['first_sign'])*t['downstream']*t['last_sign'] for t in row['routes']]
            assert sep(a+b) and not sep(a-b) and not sep(a) and not sep(b)
            target_ids.add((row['index'],row['target']))
        assert target_ids=={(43,'3913629'),(1810,'17913199')}
    print(k,raw['n_blocks'],'blocks verified')

def toy():
    # all gains determined, one target. Changing the third arm must disqualify it.
    W=np.zeros((7,7),dtype='i')
    W[:3,3:6]=np.array([[1,5,1],[3,14,2],[5,19,5]])+512
    W[3,6]=1;W[4,6]=513
    rec=np.array([[0,3,4,5,0,1,2]],'i')
    def call(a):
        src,dst=np.nonzero(a);dst=dst.astype('i')
        start=np.r_[0,np.bincount(src,minlength=7).cumsum()].astype('i')
        mask=np.zeros(1,'i')
        lib.score(7,a,dst,start,1,rec,mask)
        return mask[0]
    assert call(W)&16
    W[5,6]=1
    assert call(W)==1
    W[5,6]=0;W[3,6]=513
    assert call(W)&2048 and not call(W)&16
    W[3,6]=257
    assert call(W)&4 and not call(W)&16
    W[3,6]=2
    assert call(W)&8 and not call(W)&16
    # Contrast cancels fixed response, first item, and interaction, including null M.
    for b,h,m,x in itertools.product([-5,0,4],repeat=4):
        z=np.array([[b+h+m+x,b-h+m-x,b-h-m+x,b+h-m-x]])
        assert decide(z)[0,-1]==m
    assert margin(np.array([4,11,14]),np.zeros(3,int))==1
    assert margin(np.array([6,17,24]),np.zeros(3,int))<0

if __name__=='__main__':
    out=Path(sys.argv[1]);toy()
    for key in ('worm','fly'):verify(key)
    model=json.loads((out/'attention.json').read_text())
    assert analyze(json.loads((out/'fresh.json').read_text())['rows'])==model['new']
    assert analyze(json.loads(past('readouts/results/swap.json').read_text())['rows'])==model['old']
    z=np.load(out/'projection.npz')
    for term,key in [('more','z'),('less','t')]:
        np.testing.assert_allclose(z[term].sum(1),z[key],atol=.001,rtol=0)
    assert model['float64']['plain']['max_centered_change']<1e-7
    print('toy controls, all saved null summaries, matched variants and final projections passed')
