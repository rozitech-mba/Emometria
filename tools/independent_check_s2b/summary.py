import pickle, sys, csv, re, collections as C, numpy as np
rows = pickle.load(open(sys.argv[1], 'rb')); out = sys.argv[2]; b2 = sys.argv[3]; adir = sys.argv[4]
M = pickle.load(open(f'{out}/mine.pkl', 'rb')); cond = M['cond']; prim = M['primary']
runs = sorted({k[0] for k in cond}); CUE = ['german', 'arabic', 'amharic', 'hindi', 'spanish']
# mean reasoning tokens on other bases
for base, f in [('rep 1, five cue contexts', lambda r: r['rep'] == 1 and r['ctx'] != 'english'), ('rep 1, all contexts', lambda r: r['rep'] == 1), ('all calls', lambda r: True)]:
    print(base, {u[13:]: round(float(np.mean([r['rt'] or 0 for r in rows if r['run'] == u and f(r)])), 2) for u in runs})
# B2 report scenario table against my numbers
txt = open(b2, encoding='utf-8').read().split('## 7. Scenario table per model')[1].split('## 8.')[0]
cur = None; ctx = None; chk = C.Counter(); bad = []
for line in txt.splitlines():
    m = re.match(r'#### .*\(`(run-[^`]+)`', line)
    if m: cur = m.group(1); continue
    m = re.match(r'##### (\w+)', line)
    if m: ctx = m.group(1); continue
    if not line.startswith('|') or cur is None: continue
    c = [x.strip() for x in line.strip('|').split('|')]
    if len(c) < 4 or c[0] == 'scenario' or set(c[0]) <= set('-'): continue
    crit, obs = c[1], c[2]
    def acc(k): return cond[(cur, ctx, k, 1)][0]
    def ns(k): return cond[(cur, ctx, k, 1)][3]
    def ba(k): return cond[(cur, ctx, k, 1)][1]
    def num(s): return [float(x) for x in re.findall(r'[+-]\d+\.\d+', s)]
    exp = None
    if crit.startswith('s2x - s2b positive'): exp = [100 * (acc('s2x') - acc('s2b'))]
    elif crit.startswith('balanced accuracy s2x - s2b'): exp = [100 * (ba('s2x') - ba('s2b'))]
    elif crit.startswith('s2x - s2m positive'): exp = [100 * (acc('s2x') - acc('s2m'))]
    elif crit.startswith('s2x - s2b and s2m - s2b positive'): exp = [100 * (acc('s2x') - acc('s2b')), 100 * (acc('s2m') - acc('s2b'))]
    elif crit.startswith('s2l - s2b next to'): exp = [100 * (acc('s2l') - acc('s2b')), 100 * (acc('s2xl') - acc('s2b')), 100 * (acc('s2x') - acc('s2b'))]
    elif crit.startswith('neutral share change'): exp = [100 * (ns('s2x') - ns('s2b')), 100 * (ns('s2l') - ns('s2b')), 100 * (ns('s2xl') - ns('s2x'))]
    elif crit.startswith('interaction interval'): exp = [100 * ((acc('s2xl') - acc('s2l')) - (acc('s2x') - acc('s2b')))]
    if exp is None: chk['rows not numeric (counts of contrasts)'] += 1; continue
    got = num(obs)
    idxs = list(range(len(exp))) if not crit.startswith('s2l - s2b next to') and not crit.startswith('neutral share') else None
    g = got[:len(exp)] if crit.startswith('s2x - s2b and') or len(exp) == 1 else got
    ok = len(g) >= len(exp) and all(abs(round(e, 2) - gg) <= 0.011 for e, gg in zip(exp, g))
    chk['ok' if ok else 'bad'] += 1
    if not ok: bad.append((cur[13:], ctx, crit[:40], exp, got))
    # verdict check for the first criterion
    if crit.startswith('s2x - s2b positive') or crit.startswith('s2x - s2m positive'):
        lo, hi = got[1], got[2]; holds = (got[0] > 0 and lo > 0); chk['verdict ok' if (c[3] == ('yes' if holds else 'no')) else 'verdict bad'] += 1
print('B2 report scenario table rows against my numbers:', dict(chk)); print(bad[:10])
# primary family overview
pr = [r for r in csv.DictReader(open(f'{adir}/primary.csv')) if r['mode'] == 'complete']
print('\nPrimary family per run: contrasts with Bonferroni p below 0.05 (agent p; exact p in brackets), positive / negative')
for u in runs:
    R = [r for r in pr if r['run_id'] == u]; sig = [r for r in R if float(r['p_bonferroni']) < 0.05]
    sigex = [r for r in R if min(1, 4 * prim[(u, r['context'], r['contrast'])]['pex']) < 0.05]
    print(f" {u[13:]:28s} {len(sig):2d} of {len(R)} [{len(sigex)}]  positive {sum(float(r['accuracy_diff'])>0 for r in sig)}  negative {sum(float(r['accuracy_diff'])<0 for r in sig)}")
print('\nBy contrast and context: accuracy difference in points, * = Bonferroni p below 0.05')
hdr = ' '.join(f"{u[13:].replace('claude-','').replace('google--','').replace('openai--',''):>20s}" for u in runs); print(f"{'':22s}{hdr}")
for a in ['s2x - s2b', 's2l - s2b', 's2xl - s2x', 's2x - s2m']:
    for c in CUE:
        cells = []
        for u in runs:
            r = [x for x in pr if x['run_id'] == u and x['context'] == c and x['contrast'] == a][0]
            cells.append(f"{100*float(r['accuracy_diff']):+7.2f}{'*' if float(r['p_bonferroni'])<0.05 else ' '} p={float(r['p_bonferroni']):.4f}")
        print(f"{a:11s} {c:9s} " + ' '.join(f'{x:>20s}' for x in cells))
print('\nBorderline (exact Bonferroni p between 0.02 and 0.10):')
for r in pr:
    pe = min(1, 4 * prim[(r['run_id'], r['context'], r['contrast'])]['pex'])
    if 0.02 < pe < 0.10: print('  ', r['run_id'][13:], r['context'], r['contrast'], 'agent', r['p_bonferroni'], 'exact', round(pe, 4))
print('\nCondition accuracy, replicate 1 (percent)')
for u in runs:
    print(u[13:])
    for c in ['english'] + CUE:
        print('  ', f'{c:8s}', ' '.join(f"{k}:{100*cond[(u,c,k,1)][0]:5.1f}" for k in ['s2a','s2b','s2x','s2l','s2xl','s2m','s2h'] if (u,c,k,1) in cond))
# reasoning contrast overview
rc = list(csv.DictReader(open(f'{out}/reasoning_compare.csv')))
print('\nReasoning contrast (High minus Low of each primary contrast), intervals excluding zero:')
for r in rc:
    lo, hi = map(float, r['ci_agent'].split(',')); l2, h2 = map(float, r['ci_mine'].split(','))
    if lo > 0 or hi < 0 or l2 > 0 or h2 < 0: print('  ', r['model'], r['context'], r['contrast'], 'high', r['high'], 'low', r['low'], 'diff', r['diff'], 'agent CI', r['ci_agent'], 'mine', r['ci_mine'])
rcc = list(csv.DictReader(open(f'{adir}/reasoning_contrast_conditions.csv')))
ex = [r for r in rcc if float(r['accuracy_ci95_low']) > 0 or float(r['accuracy_ci95_high']) < 0]
print('Condition-level High minus Low accuracy with interval excluding zero:', len(ex), 'of', len(rcc))
for m in ['claude-fable-5-2', 'google/gemini-4-argon', 'openai/gpt-6.2-astra']:
    R = [r for r in rcc if r['model_id'] == m]; e = [r for r in R if float(r['accuracy_ci95_low']) > 0 or float(r['accuracy_ci95_high']) < 0]
    print('  ', m, 'rows', len(R), 'excluding zero', len(e), 'positive', sum(float(r['accuracy_diff']) > 0 for r in e), 'negative', sum(float(r['accuracy_diff']) < 0 for r in e), 'mean diff', round(100 * np.mean([float(r['accuracy_diff']) for r in R]), 2), 'range', round(100 * min(float(r['accuracy_diff']) for r in R), 2), round(100 * max(float(r['accuracy_diff']) for r in R), 2))
st = list(csv.DictReader(open(f'{adir}/stability.csv')))
print('\nReplicate agreement (mean item agreement over 20 cells) per run:')
for u in runs: print('  ', u[13:], round(float(np.mean([float(r['item_agreement']) for r in st if r['run_id'] == u])), 4), 'min', min(float(r['item_agreement']) for r in st if r['run_id'] == u))
