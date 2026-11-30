# Independent recomputation of the primary confirmatory family (protocol 4.3). Own code, numpy only.
import pickle, numpy as np, csv, collections as C, sys
rows=pickle.load(open('rows.pkl','rb'))
cell=C.defaultdict(dict)
for r in rows:
    cell[(r['model'],r['ctx'],r['cond'],r['rep'])][r['idx']]=(r['q'].strip(), int(bool(r['valid']) and r['pred']==r['gold']))
def contrast(model,ctx,a,b,rep=1,nboot=10000,nperm=19999,seed=20261130):
    A=cell[(model,ctx,a,rep)]; B=cell[(model,ctx,b,rep)]
    idx=sorted(A); assert idx==sorted(B) and len(idx)==400
    d=np.array([A[i][1]-B[i][1] for i in idx],float)
    qs=[A[i][0] for i in idx]; assert qs==[B[i][0] for i in idx]
    cl={q:k for k,q in enumerate(dict.fromkeys(qs))}; g=np.array([cl[q] for q in qs]); K=len(cl)
    csum=np.bincount(g,weights=d,minlength=K); cn=np.bincount(g,minlength=K).astype(float)
    obs=d.mean()
    rng=np.random.default_rng(seed)
    bs=np.empty(nboot)
    for s in range(0,nboot,2000):
        pick=rng.integers(0,K,size=(2000,K))
        bs[s:s+2000]=csum[pick].sum(1)/cn[pick].sum(1)
    lo,hi=np.percentile(bs,[2.5,97.5]); flo,fhi=np.percentile(bs,[100*0.0125/2,100*(1-0.0125/2)])
    cnt=0
    for s in range(0,nperm,2857):
        m=min(2857,nperm-s); sg=rng.integers(0,2,size=(m,K))*2-1
        st=(sg*csum).sum(1)/400.0
        cnt+=int((np.abs(st)>=abs(obs)-1e-12).sum())
    p=(cnt+1)/(nperm+1)
    return dict(n=400,K=K,diff=obs,lo=lo,hi=hi,flo=flo,fhi=fhi,p=p,pb=min(1,4*p), gains=int((d>0).sum()), losses=int((d<0).sum()),accA=np.mean([A[i][1] for i in idx]),accB=np.mean([B[i][1] for i in idx]))
if __name__=='__main__':
    fam=[('s2x','s2b'),('s2l','s2b'),('s2xl','s2x'),('s2x','s2m')]
    out=[]
    for model in ['claude-sonnet-4-6','google/gemini-4-neon']:
        for ctx in ['german','arabic','amharic','hindi','spanish']:
            for a,b in fam:
                r=contrast(model,ctx,a,b); r.update(model=model,ctx=ctx,contrast=f'{a} - {b}'); out.append(r)
    pickle.dump(out,open('primary_mine.pkl','wb'))
    for r in out: print(f"{r['model']:22s} {r['ctx']:8s} {r['contrast']:11s} diff {100*r['diff']:+7.2f} [{100*r['lo']:+6.2f},{100*r['hi']:+6.2f}] p {r['p']:.5f} pb {r['pb']:.4f} gains {r['gains']:3d} losses {r['losses']:3d} K {r['K']}")
