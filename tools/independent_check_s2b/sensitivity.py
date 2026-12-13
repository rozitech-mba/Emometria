# Exploratory, not registered: google/gemini-4-argon arm High contrasts on the items that are valid in both conditions.
import pickle, sys, csv, collections as C, numpy as np
rows = pickle.load(open(sys.argv[1], 'rb')); out = sys.argv[2]
U = 'run-20261129-google--gemini-4-argon-high'; CUE = ['german', 'arabic', 'amharic', 'hindi', 'spanish']; FAM = [('s2x', 's2b'), ('s2l', 's2b'), ('s2xl', 's2x'), ('s2x', 's2m')]
cell = C.defaultdict(dict)
for r in rows:
    if r['run'] == U: cell[(r['ctx'], r['cond'], r['rep'])][r['idx']] = r
print('invalid per cell, replicate 1 (of 400):')
for c in ['english'] + CUE:
    print('  ', f'{c:8s}', ' '.join(f"{k}:{sum(1 for x in cell[(c,k,1)].values() if not x['valid']):3d}" for k in ['s2a', 's2b', 's2x', 's2l', 's2xl', 's2m', 's2h'] if (c, k, 1) in cell))
print('invalid by condition, all cells:', dict(C.Counter(r['cond'] for r in rows if r['run'] == U and not r['valid'])))
print('invalid by context, all cells:', dict(C.Counter(r['ctx'] for r in rows if r['run'] == U and not r['valid'])))
tot = C.Counter(r['cond'] for r in rows if r['run'] == U)
print('invalid share by condition:', {k: round(100 * v / tot[k], 2) for k, v in C.Counter(r['cond'] for r in rows if r['run'] == U and not r['valid']).items()})
res = []
for a, b in FAM:
    for c in CUE:
        A = cell[(c, a, 1)]; B = cell[(c, b, 1)]
        d_all = np.array([int(A[i]['valid'] and A[i]['pred'] == A[i]['gold']) - int(B[i]['valid'] and B[i]['pred'] == B[i]['gold']) for i in range(400)], float)
        keep = [i for i in range(400) if A[i]['valid'] and B[i]['valid']]
        d = np.array([int(A[i]['pred'] == A[i]['gold']) - int(B[i]['pred'] == B[i]['gold']) for i in keep], float)
        q = [A[i]['q'].strip() for i in keep]; cl = {t: k for k, t in enumerate(dict.fromkeys(q))}; g = np.array([cl[t] for t in q]); K = len(cl)
        cs = np.bincount(g, weights=d, minlength=K); cn = np.bincount(g, minlength=K).astype(float)
        rng = np.random.default_rng(5); pick = rng.integers(0, K, size=(10000, K)); bs = cs[pick].sum(1) / cn[pick].sum(1); lo, hi = np.percentile(bs, [2.5, 97.5])
        res.append(dict(contrast=f'{a} - {b}', context=c, registered_diff=round(100 * d_all.mean(), 2), n_valid_pairs=len(keep), valid_pairs_diff=round(100 * d.mean(), 2), ci_low=round(100 * lo, 2), ci_high=round(100 * hi, 2),
                        invalid_a=400 - sum(1 for i in range(400) if A[i]['valid']), invalid_b=400 - sum(1 for i in range(400) if B[i]['valid'])))
        r = res[-1]; print(f"{r['contrast']:11s} {c:8s} registered {r['registered_diff']:+7.2f}  valid pairs n={r['n_valid_pairs']} {r['valid_pairs_diff']:+7.2f} [{r['ci_low']:+.2f}, {r['ci_high']:+.2f}]  invalid a/b {r['invalid_a']}/{r['invalid_b']}")
w = csv.DictWriter(open(f'{out}/argon_high_valid_pairs_exploratory.csv', 'w', newline=''), fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
