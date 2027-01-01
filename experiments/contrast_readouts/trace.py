"""Independently enumerate every target. Keep evidence at block, pair, edge levels."""
from dataset import *
import csv
from match import names as criteria
def scan(key,out):
    g=build(key);w=g['w'].astype('i');ids=g['ids'];s=g['sign']
    records=g['records']
    ref=np.load(out/(key+'_draws.npz'))
    flags=ref['flags']
    rows=[];hits=[];block_flags=np.zeros(len(g['b']),'i')
    counts=collections.defaultdict(set)
    up=np.array(sorted(__import__('itertools').product([0,1],repeat=3),key=sum))
    def separates(d):
        vals=up@d
        if vals[-1]<0:vals=-vals
        return bool(vals[1:4].min()>0 and vals[4:7].min()>vals[1:4].max() and vals[7]>vals[4:7].max())
    def add(tag): counts[tag].add(int(i))
    glus={}
    for j,rec in enumerate(records):
        i,p,q,h,*a=rec
        orig=int(g['rows'][i])
        u=w[a,p];v=w[a,q]
        assert separates(u-v)
        assert not any(separates(w[a,k]) for k in (p,q,h))
        src=np.r_[a,p,q,h]
        valid=(w[p]>0)&(w[q]>0);valid[src]=False
        targets=np.flatnonzero(valid)
        mask=0
        target_data=[]
        for t in targets:
            l=int(w[p,t]);r=int(w[q,t]);sg=[int(s[p,t]),int(s[q,t])]
            target_data.append([str(ids[t]),l,r,*sg,int(w[h,t]),int(w[a,t].sum())])
            eq=l==r;opp=sg[0]*sg[1]==-1
            if eq and opp: add('signed_including_third')
            mask|=1
            if w[h,t]:continue
            by=not w[a,t].any()
            full=s[a,p].tolist()+s[a,q].tolist()
            upstream_known=all(full)
            same=len(set(full))==1 and upstream_known
            sep=separates(l*u-r*v)
            indicators=[1,1,eq,opp,eq and opp,opp and sep,eq and opp and l>=2,
                        eq and opp and by,eq and l>=2,eq and by,eq and all(sg),eq and sg[0]*sg[1]==1]
            mask|=sum(1<<idx for idx,x in enumerate(indicators) if x)
            if eq and not all(sg): add('unresolved_equal')
            if eq and key=='fly':
                for glu in (-1,1):
                    signs=[glu if g['nt'][k]=='glutamate' else int(s[k,t]) for k in (p,q)]
                    if signs[0]*signs[1]<0:add('glu_'+str(glu))
            if opp and sep and not separates(l*u+r*v):add('opposite_only_ordered')
            if eq and opp:
                if not separates(u+v):add('signed_sum_fails')
                if np.ptp(u-v)==0:add('uniform_step')
                if same:add('signed_and_uniform_input_sign')
                if upstream_known:
                    add('all_inputs_known')
                    if separates(s[a,p]*u-s[a,q]*v):add('all_signed_ordered')
                if key=='worm' or min(g['conf'][p],g['conf'][q])>=4:
                    add('high_confidence')
                    if l>=2 and by: add('high_strong_no_bypass')
                    if same and l>=2 and by:add('high_strong_no_bypass_input_sign')
                hits.append([orig,*ids[a],ids[p],ids[q],ids[h],ids[t],
                    g['names'][p],g['names'][q],g['names'][t],g['labels'][t],
                    g['nt'][p],g['nt'][q],*sg,l,int(w[a,t].sum()),
                    int((w[:,t]>0).sum()),int(w[:,t].sum()),int(same),
                    *g['conf'][[p,q]],*(u-v).tolist()])
        assert mask==flags[j],(j,rec,mask,flags[j])
        block_flags[i]|=mask
        rows.append([orig,*ids[src],','.join(map(str,u)),','.join(map(str,v)),int(mask),
                     json.dumps(target_data,separators=(',',':'))])
    np.testing.assert_array_equal(((block_flags[:,None]>>np.arange(12))&1).sum(0),ref['observed'][0])
    for title,headers,items in [
        ('trace','index a b c p q third inputs_p inputs_q flag targets',rows),
        ('hits','index a b c p q third target name_p name_q name_target class_target NT_p NT_q sign_p sign_q contacts_each direct_bypass target_senders target_contacts same_input_sign confidence_p confidence_q delta_a delta_b delta_c',hits)]:
        with open(out/(key+'_'+title+'.tsv'),'w',newline='') as f:
            writer=csv.writer(f,delimiter='\t',lineterminator='\n')
            writer.writerow(headers.split()); writer.writerows(items)
    extra={k:len(v) for k,v in sorted(counts.items())}
    extra.update(hit_rows=len(hits),targets=len(set(row[7] for row in hits)),triplets=len(set((r[4],r[5],r[7]) for r in hits)),
                 hit_blocks=len(set(row[0] for row in hits)),any_known_equal=int(np.sum(block_flags&1024!=0)),
                 equal_only_unassigned=int(np.sum(((block_flags&4)>0)&((block_flags&1024)==0))))
    print(key,extra)
    return extra
if __name__=='__main__':
    out=Path(sys.argv[1])
    (out/'trace.json').write_text(json.dumps({k:scan(k,out) for k in ('worm','fly')},indent=2)+'\n')
