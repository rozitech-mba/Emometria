# Independent recomputation of Study 2b from the raw records. Own code, numpy only; no project code is imported.
import pickle, sys, csv, collections as C, numpy as np, math, json
rows = pickle.load(open(sys.argv[1], 'rb')); adir = sys.argv[2]; out = sys.argv[3]
LABELS = ['anger', 'fear', 'guilt', 'joy', 'neutral', 'sadness']
CUE = ['german', 'arabic', 'amharic', 'hindi', 'spanish']
FAM = [('s2x', 's2b'), ('s2l', 's2b'), ('s2xl', 's2x'), ('s2x', 's2m')]
cell = C.defaultdict(dict)
for r in rows:
    cell[(r['run'], r['ctx'], r['cond'], r['rep'])][r['idx']] = r
runs = sorted({r['run'] for r in rows})
def rd(n): return list(csv.DictReader(open(f'{adir}/{n}', encoding='utf-8')))
def vec(run, ctx, cond, rep):
    c = cell[(run, ctx, cond, rep)]; idx = sorted(c); assert idx == list(range(400))
    gold = [c[i]['gold'] for i in idx]
    pred = [(c[i]['pred'] if c[i]['valid'] and c[i]['pred'] in LABELS else None) for i in idx]
    q = [c[i]['q'].strip() for i in idx]
    return gold, pred, q
def metrics(gold, pred):
    n = len(gold); acc = sum(g == p for g, p in zip(gold, pred)) / n
    rec, f1 = [], []
    for L in LABELS:
        tp = sum(g == L and p == L for g, p in zip(gold, pred)); ng = sum(g == L for g in gold); npd = sum(p == L for p in pred)
        r_ = tp / ng if ng else 0.0; p_ = tp / npd if npd else 0.0
        rec.append(r_); f1.append(2 * p_ * r_ / (p_ + r_) if p_ + r_ else 0.0)
    present = [L for L in LABELS if any(g == L for g in gold)]
    ba = sum(rec[LABELS.index(L)] for L in present) / len(present)
    return acc, ba, sum(f1) / 6, sum(p == 'neutral' for p in pred) / n
res = {'checks': []}
def near(a, b, tol): return abs(float(a) - float(b)) <= tol
# 1. condition table
co = rd('conditions.csv'); bad = C.Counter(); worst = C.Counter()
mine_cond = {}
for r in co:
    g, p, q = vec(r['run_id'], r['context'], r['condition'], int(r['replicate']))
    acc, ba, mf, ns = metrics(g, p); ninv = sum(1 for i in cell[(r['run_id'], r['context'], r['condition'], int(r['replicate']))].values() if not i['valid'])
    mine_cond[(r['run_id'], r['context'], r['condition'], int(r['replicate']))] = (acc, ba, mf, ns, ninv)
    for name, mv in [('accuracy', acc), ('balanced_accuracy', ba), ('macro_f1', mf), ('neutral_share', ns)]:
        d = abs(mv - float(r[name])); worst[name] = max(worst[name], d)
        if d > 5.1e-7: bad[name] += 1
    if ninv != int(r['n_invalid']): bad['n_invalid'] += 1
print('conditions.csv rows', len(co), 'cells in records', len(cell), 'mismatches', dict(bad), 'largest abs difference', {k: round(v, 8) for k, v in worst.items()})
res['conditions'] = dict(rows=len(co), mismatches=dict(bad), worst={k: v for k, v in worst.items()})
# 2. primary family
def clusters(q):
    cl = {t: k for k, t in enumerate(dict.fromkeys(q))}; return np.array([cl[t] for t in q]), len(cl)
def exact_p(csum, obs_sum):
    # exact two-sided sign-flip p over clusters: P(|S| >= |obs|), S = sum of +-c_k
    vals = [int(round(v)) for v in csum if round(v) != 0]
    tot = sum(abs(v) for v in vals)
    dist = np.zeros(2 * tot + 1); dist[tot] = 1.0
    for v in vals:
        nd = np.zeros_like(dist); a = abs(v)
        nd[a:] += 0.5 * dist[:len(dist) - a]; nd[:len(dist) - a] += 0.5 * dist[a:]
        dist = nd
    s = np.arange(-tot, tot + 1)
    return float(dist[np.abs(s) >= abs(int(round(obs_sum)))].sum())
def contrast(run, ctx, a, b, rep=1, nboot=10000, nperm=19999, seed=20261211):
    ga, pa, qa = vec(run, ctx, a, rep); gb, pb, qb = vec(run, ctx, b, rep); assert ga == gb and qa == qb
    ca = np.array([g == p for g, p in zip(ga, pa)], float); cb = np.array([g == p for g, p in zip(gb, pb)], float); d = ca - cb
    g, K = clusters(qa); csum = np.bincount(g, weights=d, minlength=K); cn = np.bincount(g, minlength=K).astype(float)
    obs = d.mean(); rng = np.random.default_rng(seed); bs = np.empty(nboot)
    for s in range(0, nboot, 2000):
        pick = rng.integers(0, K, size=(2000, K)); bs[s:s + 2000] = csum[pick].sum(1) / cn[pick].sum(1)
    lo, hi = np.percentile(bs, [2.5, 97.5]); flo, fhi = np.percentile(bs, [100 * 0.0125 / 2, 100 * (1 - 0.0125 / 2)])
    cnt = 0
    for s in range(0, nperm, 2857):
        m = min(2857, nperm - s); sg = rng.integers(0, 2, size=(m, K)) * 2 - 1
        cnt += int((np.abs((sg * csum).sum(1)) >= abs(d.sum()) - 1e-9).sum())
    ma = metrics(ga, pa); mb = metrics(gb, pb)
    return dict(K=K, diff=obs, lo=lo, hi=hi, flo=flo, fhi=fhi, p=(cnt + 1) / (nperm + 1), pex=exact_p(csum, d.sum()),
                ba=ma[1] - mb[1], mf=ma[2] - mb[2], ns=ma[3] - mb[3], gained=int((d > 0).sum()), lost=int((d < 0).sum()))
pr = [r for r in rd('primary.csv') if r['mode'] == 'complete']
mine_pr = {}; pb = C.Counter(); pw = C.Counter(); rowsout = []
for r in pr:
    a, b = r['contrast'].split(' - ')
    m = contrast(r['run_id'], r['context'], a, b); mine_pr[(r['run_id'], r['context'], r['contrast'])] = m
    for name, mv, tol in [('accuracy_diff', m['diff'], 5.1e-7), ('balanced_accuracy_diff', m['ba'], 5.1e-7), ('macro_f1_diff', m['mf'], 5.1e-7), ('neutral_share_diff', m['ns'], 5.1e-7),
                          ('accuracy_ci95_low', m['lo'], 0.006), ('accuracy_ci95_high', m['hi'], 0.006), ('accuracy_ci_family_low', m['flo'], 0.009), ('accuracy_ci_family_high', m['fhi'], 0.009)]:
        dd = abs(mv - float(r[name])); pw[name] = max(pw[name], dd)
        if dd > tol: pb[name] += 1
    if int(r['n_clusters']) != m['K']: pb['n_clusters'] += 1
    p_ag = float(r['p_value']); se = math.sqrt(max(m['pex'] * (1 - m['pex']), 1e-12) / 19999)
    z = abs(p_ag - m['pex']) / max(se, 1e-9) if m['pex'] > 5e-5 else 0.0
    if not (abs(p_ag - m['pex']) <= max(4.5 * se, 1.01e-4)): pb['p_value_vs_exact'] += 1
    pw['p_minus_exact'] = max(pw['p_minus_exact'], abs(p_ag - m['pex']))
    if not near(r['p_bonferroni'], min(1.0, 4 * p_ag), 1.1e-4): pb['p_bonferroni_is_4p'] += 1
    sig_ag = float(r['p_bonferroni']) < 0.05; sig_ex = min(1, 4 * m['pex']) < 0.05
    if sig_ag != sig_ex: pb['significance_differs_from_exact'] += 1
    rowsout.append(dict(run_id=r['run_id'], context=r['context'], contrast=r['contrast'], diff_agent=r['accuracy_diff'], diff_mine=round(m['diff'], 6),
        ci_agent=f"{r['accuracy_ci95_low']},{r['accuracy_ci95_high']}", ci_mine=f"{m['lo']:.6f},{m['hi']:.6f}", p_agent=r['p_value'], p_mine_mc=round(m['p'], 5), p_exact=f"{m['pex']:.6g}",
        p_bonf_agent=r['p_bonferroni'], p_bonf_exact=f"{min(1, 4 * m['pex']):.6g}", gained=m['gained'], lost=m['lost']))
print('primary.csv complete rows', len(pr), 'mismatches', dict(pb), 'largest abs difference', {k: round(v, 6) for k, v in pw.items()})
res['primary'] = dict(rows=len(pr), mismatches=dict(pb), worst={k: v for k, v in pw.items()})
w = csv.DictWriter(open(f'{out}/primary_compare.csv', 'w', newline=''), fieldnames=list(rowsout[0])); w.writeheader(); w.writerows(rowsout)
# missing_as_incorrect rows equal to complete rows (no missing items)
pm = {(r['run_id'], r['context'], r['contrast']): r for r in rd('primary.csv') if r['mode'] == 'missing_as_incorrect'}
same = sum(1 for r in pr if all(pm[(r['run_id'], r['context'], r['contrast'])][k] == r[k] for k in ['accuracy_diff', 'accuracy_ci95_low', 'accuracy_ci95_high', 'n_pairs']))
print('missing_as_incorrect rows identical to complete rows on accuracy:', same, 'of', len(pr))
# 3. interaction
it = rd('interaction.csv'); ib = 0; iw = 0
for r in it:
    run, ctx = r['run_id'], r['context']
    acc = {c: mine_cond[(run, ctx, c, 1)][0] for c in ['s2xl', 's2l', 's2x', 's2b']}
    mv = (acc['s2xl'] - acc['s2l']) - (acc['s2x'] - acc['s2b']); dd = abs(mv - float(r['accuracy_diff'])); iw = max(iw, dd); ib += dd > 5.1e-7
print('interaction.csv rows', len(it), 'point mismatches', ib, 'largest', round(iw, 8))
# interaction intervals by my own bootstrap
ibad = 0; iwci = 0
for r in it:
    run, ctx = r['run_id'], r['context']; vs = {c: vec(run, ctx, c, 1) for c in ['s2xl', 's2l', 's2x', 's2b']}
    cor = {c: np.array([g == p for g, p in zip(vs[c][0], vs[c][1])], float) for c in vs}
    d = (cor['s2xl'] - cor['s2l']) - (cor['s2x'] - cor['s2b']); g, K = clusters(vs['s2b'][2]); csum = np.bincount(g, weights=d, minlength=K); cn = np.bincount(g, minlength=K).astype(float)
    rng = np.random.default_rng(77); pick = rng.integers(0, K, size=(10000, K)); bs = csum[pick].sum(1) / cn[pick].sum(1); lo, hi = np.percentile(bs, [2.5, 97.5])
    dd = max(abs(lo - float(r['accuracy_ci95_low'])), abs(hi - float(r['accuracy_ci95_high']))); iwci = max(iwci, dd); ibad += dd > 0.007
    if (lo > 0 or hi < 0) != (float(r['accuracy_ci95_low']) > 0 or float(r['accuracy_ci95_high']) < 0): ibad += 100
print('interaction intervals: rows outside tolerance or with a different verdict', ibad, 'largest', round(iwci, 5))
res['interaction'] = dict(rows=len(it), point_mismatches=int(ib), interval_issues=int(ibad), worst_ci=float(iwci))
# 4. secondary and pooled point estimates
sb = 0; sw = 0; sec = [r for r in rd('secondary.csv')]
for r in sec:
    a, b = r['contrast'].split(' - '); run, ctx = r['run_id'], r['context']
    mv = mine_cond[(run, ctx, a, 1)][0] - mine_cond[(run, ctx, b, 1)][0]; dd = abs(mv - float(r['accuracy_diff'])); sw = max(sw, dd); sb += dd > 5.1e-7
print('secondary.csv rows', len(sec), 'point mismatches', sb, 'largest', round(sw, 8))
po = rd('pooled_exploratory.csv'); pbad = 0; pwst = 0
for r in po:
    a, b = r['contrast'].split(' - '); run = r['run_id']
    mv = np.mean([mine_cond[(run, c, a, 1)][0] - mine_cond[(run, c, b, 1)][0] for c in CUE]); dd = abs(mv - float(r['accuracy_diff'])); pwst = max(pwst, dd); pbad += dd > 5.1e-7
print('pooled_exploratory.csv rows', len(po), 'point mismatches', pbad, 'largest', round(pwst, 8))
res['secondary'] = dict(rows=len(sec), mismatches=int(sb)); res['pooled'] = dict(rows=len(po), mismatches=int(pbad))
# 5. stability
st = rd('stability.csv'); tb = C.Counter(); tw = C.Counter(); agree = {}
for r in st:
    run, ctx, cond = r['run_id'], r['context'], r['condition']
    g1, p1, _ = vec(run, ctx, cond, 1); g2, p2, _ = vec(run, ctx, cond, 2)
    c1 = cell[(run, ctx, cond, 1)]; c2 = cell[(run, ctx, cond, 2)]
    ag_valid = np.mean([p1[i] == p2[i] for i in range(400)])
    ag_raw = np.mean([(c1[i]['pred'] == c2[i]['pred']) for i in range(400)])
    agree[(run, ctx, cond)] = ag_valid
    a1 = mine_cond[(run, ctx, cond, 1)][0]; a2 = mine_cond[(run, ctx, cond, 2)][0]
    for name, mv in [('accuracy_rep1', a1), ('accuracy_rep2', a2), ('accuracy_spread', a2 - a1)]:
        dd = abs(mv - float(r[name])); tw[name] = max(tw[name], dd); tb[name] += dd > 5.1e-7
    dv = abs(ag_valid - float(r['item_agreement'])); dr = abs(ag_raw - float(r['item_agreement']))
    tw['item_agreement(valid labels)'] = max(tw['item_agreement(valid labels)'], dv); tw['item_agreement(raw pred)'] = max(tw['item_agreement(raw pred)'], dr)
    tb['item_agreement(valid labels)'] += dv > 5.1e-7; tb['item_agreement(raw pred)'] += dr > 5.1e-7
print('stability.csv rows', len(st), 'mismatches', dict(tb), 'largest', {k: round(v, 6) for k, v in tw.items()})
res['stability'] = dict(rows=len(st), mismatches={k: int(v) for k, v in tb.items()})
# 6. transitions
tr = rd('transitions.csv'); trb = C.Counter()
for r in tr:
    a, b = r['contrast'].split(' - '); run, ctx = r['run_id'], r['context']
    ga, pa, _ = vec(run, ctx, a, 1); gb, pb_, _ = vec(run, ctx, b, 1)
    ca = [g == p for g, p in zip(ga, pa)]; cb = [g == p for g, p in zip(gb, pb_)]
    cc = sum(x and y for x, y in zip(ca, cb)); gained = sum(x and not y for x, y in zip(ca, cb)); lost = sum(y and not x for x, y in zip(ca, cb))
    for name, mv in [('correct_to_correct', cc), ('gained', gained), ('lost', lost)]:
        trb[name] += int(r[name]) != mv
print('transitions.csv rows', len(tr), 'mismatches', dict(trb))
res['transitions'] = dict(rows=len(tr), mismatches=dict(trb))
# 7. reasoning contrast
def model_runs(model):
    hi = [u for u in runs if model.replace('/', '--') in u and u.endswith('-high')][0]; lo = [u for u in runs if model.replace('/', '--') in u and u.endswith('-low')][0]; return hi, lo
rc = rd('reasoning_contrast_primary.csv'); rb = C.Counter(); rw = C.Counter(); rcout = []
for r in rc:
    hi, lo = model_runs(r['model_id']); ctx = r['context']; a, b = r['contrast'].split(' - ')
    dh = mine_cond[(hi, ctx, a, 1)][0] - mine_cond[(hi, ctx, b, 1)][0]; dl = mine_cond[(lo, ctx, a, 1)][0] - mine_cond[(lo, ctx, b, 1)][0]
    nsd = (mine_cond[(hi, ctx, a, 1)][3] - mine_cond[(hi, ctx, b, 1)][3]) - (mine_cond[(lo, ctx, a, 1)][3] - mine_cond[(lo, ctx, b, 1)][3])
    # my bootstrap for the difference of differences, clusters kept together across conditions and arms
    V = {(u, c): vec(u, ctx, c, 1) for u in (hi, lo) for c in (a, b)}
    cor = {k: np.array([g == p for g, p in zip(v[0], v[1])], float) for k, v in V.items()}
    d = (cor[(hi, a)] - cor[(hi, b)]) - (cor[(lo, a)] - cor[(lo, b)]); g, K = clusters(V[(hi, a)][2]); csum = np.bincount(g, weights=d, minlength=K); cn = np.bincount(g, minlength=K).astype(float)
    rng = np.random.default_rng(99); pick = rng.integers(0, K, size=(10000, K)); bs = csum[pick].sum(1) / cn[pick].sum(1); l95, h95 = np.percentile(bs, [2.5, 97.5])
    sh = lambda u: np.mean([(cell[(u, ctx, c, 1)][i]['rt'] or 0) > 0 for c in (a, b) for i in range(400)])
    for name, mv, tol in [('accuracy_diff', dh - dl, 5.1e-7), ('neutral_share_diff', nsd, 5.1e-7), ('reasoning_share_high', sh(hi), 5.1e-7), ('reasoning_share_low', sh(lo), 5.1e-7),
                          ('accuracy_ci95_low', l95, 0.008), ('accuracy_ci95_high', h95, 0.008)]:
        dd = abs(mv - float(r[name])); rw[name] = max(rw[name], dd); rb[name] += dd > tol
    excl_ag = float(r['accuracy_ci95_low']) > 0 or float(r['accuracy_ci95_high']) < 0; excl_me = l95 > 0 or h95 < 0
    rb['interval verdict differs'] += excl_ag != excl_me
    rcout.append(dict(model=r['model_id'], context=ctx, contrast=r['contrast'], high=round(dh, 4), low=round(dl, 4), diff=round(dh - dl, 4), ci_agent=f"{r['accuracy_ci95_low']},{r['accuracy_ci95_high']}", ci_mine=f"{l95:.6f},{h95:.6f}", excludes_zero=excl_ag))
print('reasoning_contrast_primary.csv rows', len(rc), 'mismatches', dict(rb), 'largest', {k: round(v, 6) for k, v in rw.items()})
res['reasoning_primary'] = dict(rows=len(rc), mismatches={k: int(v) for k, v in rb.items()})
w = csv.DictWriter(open(f'{out}/reasoning_compare.csv', 'w', newline=''), fieldnames=list(rcout[0])); w.writeheader(); w.writerows(rcout)
rcc = rd('reasoning_contrast_conditions.csv'); cb_ = C.Counter(); cw = C.Counter()
for r in rcc:
    hi, lo = model_runs(r['model_id']); ctx, cond = r['context'], r['condition']; mh = mine_cond[(hi, ctx, cond, 1)]; ml = mine_cond[(lo, ctx, cond, 1)]
    for name, j in [('accuracy_diff', 0), ('balanced_accuracy_diff', 1), ('macro_f1_diff', 2), ('neutral_share_diff', 3)]:
        dd = abs((mh[j] - ml[j]) - float(r[name])); cw[name] = max(cw[name], dd); cb_[name] += dd > 5.1e-7
    sh = lambda u: np.mean([(cell[(u, ctx, cond, 1)][i]['rt'] or 0) > 0 for i in range(400)])
    for name, mv in [('reasoning_share_high', sh(hi)), ('reasoning_share_low', sh(lo))]:
        dd = abs(mv - float(r[name])); cw[name] = max(cw[name], dd); cb_[name] += dd > 5.1e-7
print('reasoning_contrast_conditions.csv rows', len(rcc), 'mismatches', dict(cb_), 'largest', {k: round(v, 8) for k, v in cw.items()})
res['reasoning_conditions'] = dict(rows=len(rcc), mismatches={k: int(v) for k, v in cb_.items()})
# mean reasoning tokens and replicate agreement as given next to the contrasts
mt = C.Counter(); 
for r in rc:
    hi, lo = model_runs(r['model_id']); ctx = r['context']
    conds = ['s2a', 's2b', 's2x', 's2l', 's2xl', 's2m', 's2h']
    mean_ctx = lambda u: np.mean([(cell[(u, ctx, c, 1)][i]['rt'] or 0) for c in conds for i in range(400)])
    if abs(mean_ctx(hi) - float(r['mean_reasoning_tokens_high'])) > 5.1e-5: mt['mean tokens high (rep 1 cells of the context)'] += 1
    if abs(mean_ctx(lo) - float(r['mean_reasoning_tokens_low'])) > 5.1e-5: mt['mean tokens low'] += 1
    ra = lambda u: np.mean([agree[(u, ctx, c)] for c in ['s2b', 's2x', 's2l', 's2xl']])
    if abs(ra(hi) - float(r['replicate_agreement_high'])) > 5.1e-6: mt['replicate agreement high'] += 1
    if abs(ra(lo) - float(r['replicate_agreement_low'])) > 5.1e-6: mt['replicate agreement low'] += 1
print('reasoning tokens and replicate agreement next to the contrasts: mismatches', dict(mt))
res['reasoning_side'] = dict(mt)
for model in ['claude-fable-5-2', 'google/gemini-4-argon', 'openai/gpt-6.2-astra']:
    hi, lo = model_runs(model)
    print(' mean reasoning tokens per call', model, 'High', round(np.mean([r['rt'] or 0 for r in rows if r['run'] == hi]), 2), 'Low', round(np.mean([r['rt'] or 0 for r in rows if r['run'] == lo]), 2),
          '| share of calls with reasoning: High', round(np.mean([(r['rt'] or 0) > 0 for r in rows if r['run'] == hi]), 4), 'Low', round(np.mean([(r['rt'] or 0) > 0 for r in rows if r['run'] == lo]), 4))
pickle.dump(dict(cond=mine_cond, primary=mine_pr, agree=agree), open(f'{out}/mine.pkl', 'wb'))
json.dump(res, open(f'{out}/compare_summary.json', 'w'), indent=1, default=str)
