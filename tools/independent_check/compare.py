import pickle, csv, numpy as np, collections as C
from fractions import Fraction
mine=pickle.load(open('primary_mine.pkl','rb'))
rows=pickle.load(open('rows.pkl','rb'))
cell=C.defaultdict(dict)
for r in rows: cell[(r['model'],r['ctx'],r['cond'],r['rep'])][r['idx']]=(r['q'].strip(), int(bool(r['valid']) and r['pred']==r['gold']))
def exact_p(model,ctx,a,b):
    A=cell[(model,ctx,a,1)]; B=cell[(model,ctx,b,1)]
    cs=C.defaultdict(int)
    for i in A: cs[A[i][0]]+=A[i][1]-B[i][1]
    vals=[v for v in cs.values() if v!=0]; obs=abs(sum(cs.values()))
    dist={0:1}
    for v in vals:
        nd=C.defaultdict(int)
        for s,c in dist.items(): nd[s+v]+=c; nd[s-v]+=c
        dist=nd
    tot=sum(dist.values()); ext=sum(c for s,c in dist.items() if abs(s)>=obs)
    return float(Fraction(ext,tot))
ag={}
for r in csv.DictReader(open('../check_zip/analysis_study2/S2-2026/primary.csv')):
    if r['mode']=='complete' and r['estimand']=='primary family': ag[(r['model_id'],r['context'],r['contrast'])]=r
print(len(ag),'agent rows (complete, primary family)'); 
print('roles', C.Counter((r['role'],r['estimand'],r['mode']) for r in csv.DictReader(open('../check_zip/analysis_study2/S2-2026/primary.csv'))))
mx=dict(diff=0,lo=0,hi=0); flips=[]
print(f"{'model':21s}{'ctx':8s}{'contrast':11s} mine_diff ag_diff | mine CI | agent CI | p mine / agent / exact | pb mine / agent / exact")
for r in mine:
    a=ag[(r['model'],r['ctx'],r['contrast'])]
    ex=exact_p(r['model'],r['ctx'],*r['contrast'].split(' - '))
    dd=abs(r['diff']-float(a['accuracy_diff'])); mx['diff']=max(mx['diff'],dd)
    mx['lo']=max(mx['lo'],abs(r['lo']-float(a['accuracy_ci95_low']))); mx['hi']=max(mx['hi'],abs(r['hi']-float(a['accuracy_ci95_high'])))
    pa=float(a['p_value']); pba=float(a['p_bonferroni'])
    sig=(r['pb']<0.05, pba<0.05, min(1,4*ex)<0.05)
    flag='' if len(set(sig))==1 else '  <<< DECISION DIFFERS'
    if 0.02<min(1,4*ex)<0.10 or flag: flag+='  (borderline)'
    print(f"{r['model']:21s}{r['ctx']:8s}{r['contrast']:11s} {100*r['diff']:+6.2f} {100*float(a['accuracy_diff']):+6.2f} | [{100*r['lo']:+6.2f},{100*r['hi']:+6.2f}] | [{100*float(a['accuracy_ci95_low']):+6.2f},{100*float(a['accuracy_ci95_high']):+6.2f}] | {r['p']:.5f} {pa:.5f} {ex:.5f} | {r['pb']:.4f} {pba:.4f} {min(1,4*ex):.4f}{flag}")
print('max abs difference: point', mx['diff'], 'CI low', round(100*mx['lo'],3),'pp  CI high', round(100*mx['hi'],3),'pp')
print('n_clusters agent', C.Counter(a['n_clusters'] for a in ag.values()), 'n_pairs', C.Counter(a['n_pairs'] for a in ag.values()), 'nboot', C.Counter(a['n_boot'] for a in ag.values()), 'nperm', C.Counter(a['n_perm'] for a in ag.values()))
