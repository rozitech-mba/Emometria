import pickle, sys, collections as C, json, glob, os
rows = pickle.load(open(sys.argv[1], 'rb')); root = sys.argv[2]
inv = [r for r in rows if not r['valid'] and r['fin'] == 'stop']
print('invalid, ended normally:', C.Counter(r['run'][13:] for r in inv))
print(' by item (ctx idx):', C.Counter((r['run'][13:], r['idx']) for r in inv).most_common(12))
print(' questions:', C.Counter((r['q'][:90]) for r in inv).most_common(8))
print(' first word', C.Counter((r['run'][13:], (r['pred'] or '')[:14]) for r in inv).most_common())
for ev in sorted(glob.glob(os.path.join(root, 'records/S2B-2026/run-*/events.jsonl'))):
    E = [json.loads(l) for l in open(ev, encoding='utf-8') if l.strip()]
    run = ev.split(os.sep)[-2]
    print('\n', run[13:], len(E), 'events', dict(C.Counter(e.get('event') for e in E)))
    for e in E:
        if e.get('event') in ('pause', 'resume', 'finish'):
            d = {k: (str(v)[:150]) for k, v in e.items() if k not in ('args',)}
            print('   ', json.dumps(d, ensure_ascii=False)[:330])
    tf = [e for e in E if e.get('event') == 'transport_failure']
    er = [e for e in E if e.get('event') == 'end_of_cell_retry']
    print('  transport_failure events', len(tf), 'end_of_cell_retry', len(er))
    if tf: print('   tf sample', json.dumps(tf[0])[:300])
    if er: print('   er sample', json.dumps(er[0])[:300])
    key = lambda e: (e.get('context'), e.get('condition'), e.get('replicate'), e.get('index'))
    print('  tf items', sorted(C.Counter(key(e) for e in tf).items())[:30])
    print('  er items', sorted(C.Counter((key(e), e.get('outcome') or e.get('result') or e.get('status')) for e in er).items())[:30])
