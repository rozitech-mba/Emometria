import pickle, sys, collections as C, json
rows = pickle.load(open(sys.argv[1], 'rb'))
runs = sorted({r['run'] for r in rows})
print('runs', runs)
LAB = None
for run in runs:
    R = [r for r in rows if r['run'] == run]
    cells = C.Counter((r['ctx'], r['cond'], r['rep']) for r in R)
    print('\n==', run, 'records', len(R), 'cells', len(cells), 'cell sizes', sorted(set(cells.values())))
    print(' rep1 cells', sum(1 for k in cells if k[2] == 1), 'rep2 cells', sum(1 for k in cells if k[2] == 2))
    # per cell index completeness
    bad = 0
    for k in cells:
        idx = sorted(r['idx'] for r in R if (r['ctx'], r['cond'], r['rep']) == k)
        if idx != list(range(400)): bad += 1
    print(' cells whose indices are not 0..399:', bad)
    print(' file name matches fields:', all(r['file'] == f"{r['ctx']}_{r['cond']}_rep{r['rep']}" for r in R))
    print(' model', C.Counter(r['model'] for r in R), 'pms', C.Counter(r['pms'] for r in R))
    print(' study', C.Counter(r['study'] for r in R), 'runid ok', all(r['runid'] == run for r in R))
    print(' valid', C.Counter(r['valid'] for r in R), 'tf', C.Counter(r['tf'] for r in R), 'dry', C.Counter(r['dry'] for r in R), 'syn', C.Counter(r['syn'] for r in R))
    print(' finish', C.Counter(r['fin'] for r in R))
    print(' err', C.Counter(r['err'] for r in R), 'parser', C.Counter(r['parser'] for r in R))
    print(' decoding', C.Counter(r['dec'] for r in R))
    print(' reqkeys', C.Counter(r['reqkeys'] for r in R))
    print(' code_revision', C.Counter(r['rev'] for r in R))
    print(' retry', C.Counter(r['retry'] for r in R))
    # correct flag consistent with pred==gold and valid
    inc = sum(1 for r in R if bool(r['correct']) != (bool(r['valid']) and r['pred'] == r['gold']))
    print(' correct flag inconsistent with valid and pred==gold:', inc)
    print(' valid but pred None:', sum(1 for r in R if r['valid'] and r['pred'] is None), ' invalid with pred:', sum(1 for r in R if not r['valid'] and r['pred'] is not None))
    print(' preds', C.Counter(r['pred'] for r in R if r['valid']).most_common())
    print(' invalid by finish', C.Counter(r['fin'] for r in R if not r['valid']))
    print(' invalid by cell top', C.Counter((r['ctx'], r['cond'], r['rep']) for r in R if not r['valid']).most_common(8))
    print(' tokens in', sum(r['it'] or 0 for r in R), 'out', sum(r['ot'] or 0 for r in R), 'reason', sum(r['rt'] or 0 for r in R))
    cost = [r['cost'] for r in R if r['cost'] is not None]
    print(' billed sum', round(sum(cost), 2), 'n with cost', len(cost))
    print(' first', min(r['ts'] for r in R), 'last', max(r['ts'] for r in R))
    print(' errors', [(r['ctx'], r['cond'], r['rep'], r['idx'], r['valid'], r['it'], r['ot'], r['cost']) for r in R if r['fin'] == 'error'])
    print(' missing_fields', C.Counter(r['miss'] for r in R))
# cross-run consistency: same question, gold, prompt hash, user message hash per (ctx,cond,rep,idx)
ref = {}
mis = C.Counter()
for r in rows:
    k = (r['ctx'], r['cond'], r['idx'])
    v = (r['q'], r['gold'], r['prompt'], r['um'])
    if k in ref:
        for i, name in enumerate(['q', 'gold', 'prompt', 'um']):
            if ref[k][i] != v[i]: mis[name] += 1
    else: ref[k] = v
print('\ncross-run and cross-replicate mismatches (question, gold, prompt hash, user message hash):', dict(mis))
# gold and question identical across conditions within a context
g = {}
m2 = 0
for r in rows:
    k = (r['ctx'], r['idx'])
    if k in g and g[k] != (r['q'], r['gold']): m2 += 1
    g.setdefault(k, (r['q'], r['gold']))
print('question or gold differing across conditions of a context:', m2)
print('prompt hashes distinct', len({r['prompt'] for r in rows}), 'per (ctx,cond)', len({(r['ctx'], r['cond'], r['prompt']) for r in rows}), 'cells (ctx,cond)', len({(r['ctx'], r['cond']) for r in rows}))
print('gold labels', C.Counter(r['gold'] for r in rows if r['run'] == runs[0] and r['cond'] == 's2b' and r['rep'] == 1))
for ctx in ['english', 'german', 'arabic', 'amharic', 'hindi', 'spanish']:
    c = C.Counter(r['gold'] for r in rows if r['run'] == runs[0] and r['cond'] == 's2b' and r['rep'] == 1 and r['ctx'] == ctx)
    print(' ', ctx, dict(c), 'distinct questions', len({r['q'] for r in rows if r['run'] == runs[0] and r['cond'] == 's2b' and r['rep'] == 1 and r['ctx'] == ctx}))
