# Independent loader written for the PI's check. Does not import any project code.
import json, glob, os, sys, pickle, collections
root = sys.argv[1]
rows = []
files = sorted(glob.glob(os.path.join(root, 'study2_runs/S2-2026/run-*/*/*.json')))
for f in files:
    recs = json.load(open(f, encoding='utf-8'))
    parts = f.split(os.sep)
    run, mdir, base = parts[-3], parts[-2], parts[-1][:-5]
    for r in recs:
        u = r.get('usage') or {}
        rb = r.get('request_body_redacted') or {}
        rows.append(dict(file=base, run=run, mdir=mdir, model=r.get('model_id'), ctx=r.get('culture_key'), cond=r.get('condition_code'),
            rep=r.get('replicate'), idx=int(r.get('index')), q=r.get('question'), gold=r.get('gold_emotion'), pred=r.get('predicted_emotion'),
            valid=r.get('valid'), correct=r.get('correct'), raw=r.get('raw_response_text'), fin=r.get('finish_reason'),
            tf=r.get('transport_failure'), retry=r.get('retry_count'), dry=r.get('dry_run'), syn=r.get('synthetic'),
            pms=r.get('provider_model_string'), rev=r.get('code_revision'), study=r.get('study_id'), prompt=r.get('prompt_sha256'),
            um=r.get('user_message_sha256'), maxtok=(rb.get('max_tokens') if isinstance(rb, dict) else None), temp=(rb.get('temperature') if isinstance(rb, dict) else 'n/a'),
            reqkeys=tuple(sorted(rb.keys())) if isinstance(rb, dict) else None,
            it=u.get('input_tokens') or u.get('prompt_tokens'), ot=u.get('output_tokens') or u.get('completion_tokens'), rt=u.get('reasoning_tokens'), ts=r.get('timestamp_utc')))
pickle.dump(rows, open(os.path.join(os.path.dirname(__file__), 'rows.pkl'), 'wb'))
print(len(files), 'files', len(rows), 'records')
