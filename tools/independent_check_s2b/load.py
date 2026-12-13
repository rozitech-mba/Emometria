# Independent loader for Study 2b, written for the PI's check. Does not import any project code.
import json, glob, os, sys, pickle, hashlib
root, out = sys.argv[1], sys.argv[2]
rows = []
files = sorted(glob.glob(os.path.join(root, 'records/S2B-2026/run-*/*/*.json')))
for f in files:
    recs = json.load(open(f, encoding='utf-8'))
    parts = f.split(os.sep)
    run, mdir, base = parts[-3], parts[-2], parts[-1][:-5]
    for r in recs:
        u = r.get('usage') or {}
        rb = r.get('request_body_redacted') or {}
        dec = r.get('decoding') or {}
        sysmsg = None
        if isinstance(rb, dict):
            ms = rb.get('messages') or []
            sysmsg = rb.get('system') if rb.get('system') is not None else next((m.get('content') for m in ms if m.get('role') == 'system'), None)
        rows.append(dict(file=base, run=run, mdir=mdir, model=r.get('model_id'), ctx=r.get('culture_key'), cond=r.get('condition_code'),
            rep=r.get('replicate'), idx=int(r.get('index')), q=r.get('question'), gold=r.get('gold_emotion'), pred=r.get('predicted_emotion'),
            valid=r.get('valid'), correct=r.get('correct'), raw=r.get('raw_response_text'), fin=r.get('finish_reason'),
            tf=r.get('transport_failure'), retry=r.get('retry_count'), dry=r.get('dry_run'), syn=r.get('synthetic'),
            pms=r.get('provider_model_string'), rev=r.get('code_revision'), study=r.get('study_id'), runid=r.get('run_id'),
            prompt=r.get('prompt_sha256'), um=r.get('user_message_sha256'), req=r.get('request_sha256'),
            dec=json.dumps(dec, sort_keys=True), reqkeys=tuple(sorted(rb.keys())) if isinstance(rb, dict) else None,
            sys_sha=hashlib.sha256(json.dumps(sysmsg, sort_keys=True, ensure_ascii=False).encode()).hexdigest() if sysmsg is not None else None,
            it=u.get('input_tokens'), ot=u.get('output_tokens'), rt=u.get('reasoning_tokens'), cost=u.get('provider_cost_usd'),
            ts=r.get('timestamp_utc'), lat=r.get('latency_ms'), err=r.get('error_class'), rid=r.get('provider_response_id'),
            parser=r.get('parser_version'), miss=tuple(r.get('missing_fields') or ())))
pickle.dump(rows, open(out, 'wb'))
print(len(files), 'files', len(rows), 'records')
