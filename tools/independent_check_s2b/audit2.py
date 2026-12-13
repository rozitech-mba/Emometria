import pickle, sys, collections as C, json, glob, os
rows = pickle.load(open(sys.argv[1], 'rb')); root = sys.argv[2]
print('--- invalid records that carry a predicted label or ended normally')
for r in rows:
    if not r['valid'] and r['fin'] not in ('length',):
        print(r['run'][13:], r['ctx'], r['cond'], r['rep'], r['idx'], 'fin', r['fin'], 'pred', r['pred'], 'gold', r['gold'], 'ot', r['ot'], 'rt', r['rt'], 'raw', repr((r['raw'] or '')[:160]))
print('--- finish reason error')
for r in rows:
    if r['fin'] == 'error':
        print(r['run'][13:], r['ctx'], r['cond'], r['rep'], r['idx'], 'valid', r['valid'], 'pred', r['pred'], 'gold', r['gold'], 'it', r['it'], 'ot', r['ot'], 'cost', r['cost'], 'lat', r['lat'], 'rid', r['rid'], 'raw', repr((r['raw'] or '')[:200]), 'ts', r['ts'])
print('--- length stops: output tokens', C.Counter((r['run'][13:], r['ot']) for r in rows if r['fin'] == 'length'))
print('--- length stops with raw text', sum(1 for r in rows if r['fin'] == 'length' and r['raw']))
print('--- valid with empty raw', sum(1 for r in rows if r['valid'] and not r['raw']))
print('--- events')
for ev in sorted(glob.glob(os.path.join(root, 'records/S2B-2026/run-*/events.jsonl'))):
    E = [json.loads(l) for l in open(ev, encoding='utf-8') if l.strip()]
    run = ev.split(os.sep)[-2]
    print('\n', run, len(E), 'events', C.Counter(e.get('event') for e in E))
    for e in E:
        if e.get('event') in ('pause', 'resume', 'start', 'finish', 'run_finished', 'invocation_start', 'budget', 'step_finished'):
            d = {k: v for k, v in e.items() if k not in ('data_files', 'prompt_files', 'manifest', 'argv', 'config')}
            print('   ', json.dumps(d, ensure_ascii=False)[:420])
