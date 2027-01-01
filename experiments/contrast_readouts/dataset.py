"""Reuse the exact fixed cohort and input orientation of the readout study."""
from pathlib import Path
import numpy as np
import json, os, sys, hashlib, collections
from urllib.request import urlopen

BASE=Path(__file__).resolve().parent
AG=Path(os.environ['AUTOSEED'])/'benchmarks/neural_forms/larger'
DATA=Path(os.environ['INPUTS'])
sys.path[:0]=[str(AG),str(AG.parent/'whole'),str(AG/'readouts')]
from connectivity import load
HASH={
'results/worm.npz':'0f5cb438990f448494261fb8c8fd65f6723c0b32a69131d75793c4b763117cb4',
'results/fly.npz':'aff6b4340428b68c8035a80b89c1804ffa365ac95e3b27d73fd812143c1eb188',
'readouts/results/counts.json':'5a7a1fd60b3b1013ac477a51e7193858b556d24771084319f87d419b7ca5e3b2',
'readouts/results/swap.json':'9a488ca895270f0cefc316bfbaf36e516bd3bc7f00f5258cdfc442d4897226a8'}
SOURCES={
'meta.csv':('https://raw.githubusercontent.com/neurodata/bilateral-connectome/0ff9bbe0515504b88ac827c6a31481db47a92ad2/data/processed-elife/unmatched_full_nodes.csv','d430f9bcb61e76e1bf681539382bced179d273ed8192f668a46c254b48dccadb'),
'gt_data.csv':('https://raw.githubusercontent.com/flyconnectome/drosophila_neurotransmitters/a9417412c8a70fcc9f80a65ca5bc6064eba07be3/gt_data.csv','3608fd604ae37b113c3751f6085d6ede9c832b6148a451c69f09a2a28dccb94e'),
'S5.xlsx':('https://linkgroup.hu/docs/S5_Data.xlsx','09b094f3486eaf00b5b8611c4f3444b9784e8c36012c1ff38e01e43edf2ed9e6')}

def check(p,digest):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError('checksum mismatch: '+str(p))
    return p

def past(p):
    return check(AG/p,HASH[p])

def extra(name):
    p=Path(os.environ['ANNOTATIONS'])/name
    url,digest=SOURCES[name]
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with urlopen(url,timeout=60) as stream:
            raw=stream.read()
        if hashlib.sha256(raw).hexdigest()!=digest: raise ValueError(name)
        p.write_bytes(raw)
    return check(p,digest)

def sign_labels(key,ids,w):
    import pandas as pd
    n=len(ids)
    signs=np.zeros(w.shape,np.int8)
    conf=np.zeros(n,np.int32)
    nt=np.array(['?']*n,dtype='<U32')
    names=ids.copy().astype('<U100')
    if key=='fly':
        meta=pd.read_csv(extra('meta.csv'),index_col=0)
        assert meta.index.is_unique
        f=pd.read_csv(extra('gt_data.csv'))
        f=f[f.species=='larval_drosophila_melanogaster']
        known={}
        for name,df in f.groupby('cell_type'):
            found=df.loc[:,'acetylcholine':].eq(1).any()
            if found.sum()==1:
                known[name]=(found.idxmax(),int(df.neurotransmitter_verified_confidence.max()))
        count=collections.Counter(meta.name)
        for i,k in enumerate(ids):
            if int(k) not in meta.index: continue
            name=meta.loc[int(k),'name'];names[i]=name
            if count[name]!=1 or name not in known: continue
            nt[i],conf[i]=known[name]
            signs[i,w[i]>0]={'acetylcholine':1,'gaba':-1}.get(nt[i],0)
    else:
        import openpyxl
        table=openpyxl.load_workbook(extra('S5.xlsx'),read_only=True,data_only=True)
        rows=table['5. Sign prediction (Varshney)']
        lut={v:i for i,v in enumerate(ids)}
        agg=np.zeros_like(w,dtype=np.int32)
        for r in rows.iter_rows(min_row=3,values_only=True):
            if r[5]!='chemical': continue
            i=lut[r[0]];j=lut[r[3]]
            sign={'+':1,'-':-1}.get(r[16],0)
            if agg[i,j]:assert sign==signs[i,j]
            agg[i,j]+=int(r[4])
            s=str(r[1])+'/'+str(r[2])
            assert nt[i]=='?' or s==nt[i]
            nt[i]=s;signs[i,j]=sign
        np.testing.assert_array_equal(agg,w)
        table.close()
    return signs,conf,nt,names

def ordered(x):
    # Works also for negative differences, with a single sign convention.
    u=x*np.sign(x.sum(-1,keepdims=True))
    return (u.min(-1)>0)&(2*u.max(-1)<u.sum(-1))

def build(key):
    w,ids,classes,_=load(DATA,key)
    ids=ids.astype(str)
    with np.load(past('results/'+key+'.npz')) as f:
        np.testing.assert_array_equal(ids,f['node_ids'])
        np.testing.assert_array_equal(classes.astype(str),f['labels'])
        b=f['blocks']
    flags=np.array(json.loads(past('readouts/results/counts.json').read_text())[key]['readout_flags'])
    m=w[b[:,:3,None],b[:,None,3:]].astype(np.int64).transpose(0,2,1)
    u,v=np.triu_indices(3,k=1)
    elig=ordered(m[:,u]-m[:,v])
    take=elig.any(1)&~ordered(m).any(1)
    np.testing.assert_array_equal(take,(flags&10)==8)
    assert take.sum()==(938 if key=='fly' else 246)
    rows=np.flatnonzero(take)
    b=b[take]
    bi,idx=np.nonzero(elig[take])
    p=b[bi,3+u[idx]];q=b[bi,3+v[idx]];third=b[bi,6-u[idx]-v[idx]]
    records=np.ascontiguousarray(np.column_stack((bi,p,q,third,b[bi,:3])),dtype="i")
    freeze=np.zeros_like(w,bool)
    freeze[b[:,:3,None],b[:,None,3:]]=True
    assert w[freeze].min()>0
    sign,conf,nt,names=sign_labels(key,ids,w)
    return dict(w=w,ids=ids,labels=classes.astype(str),b=b,rows=rows,records=records,
                frozen=freeze,sign=sign,conf=conf,nt=nt,names=names)

if __name__=='__main__':
    for k in ('worm','fly'):
        a=build(k)
        r=a['records']
        print(k,len(a['b']),len(r),'pairs',len(np.unique(r[:,1:3],axis=0)),collections.Counter(a['nt'][np.unique(r[:,1:3])]))
