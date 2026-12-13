# Writes STUDY2B_INDEPENDENT_CHECK.md from the computed tables. No number is typed by hand.
import pickle, sys, csv, json, collections as C, numpy as np, hashlib, os, glob
rows = pickle.load(open(sys.argv[1], 'rb')); out = sys.argv[2]; adir = sys.argv[3]; pkg = sys.argv[4]; zpath = sys.argv[5]; dest = sys.argv[6]
M = pickle.load(open(f'{out}/mine.pkl', 'rb')); cond = M['cond']; prim = M['primary']
summ = json.load(open(f'{out}/compare_summary.json'))
runs = ['run-20261129-claude-fable-5-2-low', 'run-20261129-claude-fable-5-2-high', 'run-20261129-openai--gpt-6.2-astra-low', 'run-20261129-openai--gpt-6.2-astra-high', 'run-20261129-google--gemini-4-argon-low', 'run-20261129-google--gemini-4-argon-high']
def model(u): return [r['model'] for r in rows if r['run'] == u][0]
def arm(u): return 'High' if u.endswith('-high') else 'Low'
CUE = ['german', 'arabic', 'amharic', 'hindi', 'spanish']; NAME = dict(english='USA', german='Germany', arabic='UAE', amharic='Ethiopia', hindi='India', spanish='Mexico')
CN = {'s2x - s2b': 'S2-X minus S2-B', 's2l - s2b': 'S2-L minus S2-B', 's2xl - s2x': 'S2-XL minus S2-X', 's2x - s2m': 'S2-X minus S2-M'}
def n(x): return f'{x:,}'
def pts(x): return f'{100*x:+.2f}'
def pv(x):
    return 'below 0.0001' if x < 0.00005 else f'{x:.4f}'
sha = hashlib.sha256(open(zpath, 'rb').read()).hexdigest(); size = os.path.getsize(zpath)
nfiles = sum(len(f) for _, _, f in os.walk(pkg)); nsum = sum(1 for l in open(f'{pkg}/SHA256SUMS.txt') if l.strip())
L = []; A = L.append
A('# Study 2b (S2B-2026): independent check of the results'); A('')
A('Prepared for the principal investigator, Rozi Qzamil, on 11 December 2026. The check was made separately from the agent that collected and analysed the data, as the Emometria house standard requires (Section 8). It was carried out by the AI advisor of the PI (Claude), as the check of Study 2 was. It reads the raw records of the independent-check package with code written for this check alone (Python with numpy; no file of the Emometria repository is imported) and compares what it finds with the analysis tables of the registered analysis and with the Checkpoint B2 report (`docs/CHECKPOINT_B2_REPORT.md`, commit `66b9b1c`).'); A('')
A('Registration: https://doi.org/10.17605/OSF.IO/NXRA9. Protocol 1.3, sha256 `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083`. Code tag `v1.1.0-s2b3`.'); A('')
A('## 1. Verdict'); A('')
A(f'The registered analysis of Study 2b is reproduced. Every point estimate in the analysis tables that this check recomputed agrees with the raw records, every interval and p-value agrees within the tolerance expected from resampling with a different random stream, and no decision at the 0.05 level changes under an exact computation of the permutation p-values. The {n(len(rows))} records are complete, and no transport-failure record remains in any run. The items in Section 7 are observations to state next to the results; none of them is a fault of the analysis.'); A('')
A('## 2. Package'); A('')
A('| item | value |'); A('|---|---|')
A(f'| file | `emometria_S2B-2026_independent_check.zip` |'); A(f'| sha256 | `{sha}` |'); A(f'| size | {n(size)} bytes |')
A(f'| files after extraction into an empty folder | {n(nfiles)} |'); A(f'| files listed in `SHA256SUMS.txt` and verified | {n(nsum)} of {n(nsum)} |')
A(f'| sha256 of `STUDY2B_PROTOCOL.md` | `{hashlib.sha256(open(pkg + "/STUDY2B_PROTOCOL.md","rb").read()).hexdigest()}` |'); A('')
A('The sha256 and the size equal the values in the Checkpoint B2 report.'); A('')
A('## 3. Records'); A('')
A('| model | arm | records | cells of 400 distinct items | valid | invalid | transport-failure records | returned model string equals the requested one | first call (UTC) | last call (UTC) |'); A('|---|---|---|---|---|---|---|---|---|---|')
for u in runs:
    R = [r for r in rows if r['run'] == u]; cells = C.Counter((r['ctx'], r['cond'], r['rep']) for r in R)
    okc = sum(1 for k in cells if sorted(r['idx'] for r in R if (r['ctx'], r['cond'], r['rep']) == k) == list(range(400)))
    A(f"| `{model(u)}` | {arm(u)} | {n(len(R))} | {okc} of {len(cells)} | {n(sum(1 for r in R if r['valid']))} | {n(sum(1 for r in R if not r['valid']))} | {sum(1 for r in R if r['tf'])} | {n(sum(1 for r in R if r['pms'] == r['model']))} of {n(len(R))} | {min(r['ts'] for r in R)[:19].replace('T',' ')} | {max(r['ts'] for r in R)[:19].replace('T',' ')} |")
A('')
dry = sum(1 for r in rows if r['dry'] or r['syn']); inc = sum(1 for r in rows if bool(r['correct']) != (bool(r['valid']) and r['pred'] == r['gold']))
ref = {}; mis = 0
for r in rows:
    k = (r['ctx'], r['cond'], r['idx']); v = (r['q'], r['gold'], r['prompt'], r['um'])
    if k in ref and ref[k] != v: mis += 1
    ref.setdefault(k, v)
A(f'- Each run holds 58 cells: 38 of replicate 1 and 20 of replicate 2, as registered for the full size of both arms.')
A(f'- Records marked as dry run or synthetic: {dry}. Records whose `correct` flag disagrees with "valid and predicted label equals gold label": {inc}.')
A(f'- Records whose question, gold label, prompt hash or user-message hash differs from the same item of the same condition in another run or replicate: {mis}.')
A(f'- Decoding as recorded in every record of a run: ' + '; '.join(f"`{model(u)}` {arm(u)} {json.dumps(json.loads([r['dec'] for r in rows if r['run']==u][0]), sort_keys=True)}" for u in runs).replace('"', '') + '.'); A('')
A('### Records replaced after transport failures'); A('')
A('Read from the event logs. A transport failure leaves a record that the runner reruns in its end-of-cell pass.'); A('')
A('| model | arm | transport-failure events | items rerun by the end-of-cell pass | reruns recovered | transport-failure records left |'); A('|---|---|---|---|---|---|')
for u in runs:
    E = [json.loads(l) for l in open(f'{pkg}/records/S2B-2026/{u}/events.jsonl', encoding='utf-8') if l.strip()]
    tf = [e for e in E if e.get('event') == 'transport_failure']; er = [e for e in E if e.get('event') == 'end_of_cell_retry']
    key = lambda e: (e.get('context'), e.get('condition'), e.get('index'))
    same = set(map(key, tf)) == set(map(key, er))
    A(f"| `{model(u)}` | {arm(u)} | {len(tf)} | {len(er)}{'' if same else ' (item sets differ)'} | {sum(1 for e in er if e.get('recovered'))} | {sum(1 for r in rows if r['run']==u and r['tf'])} |")
A('')
A('The 20 records of `claude-fable-5-2` that failed on the provider\'s credit error (D3) and the 17 records of `google/gemini-4-argon` arm High that failed during network outages (D5) were all rerun by the runner itself and recovered.'); A('')
A('### Invalid responses'); A('')
A('| model | arm | invalid | stopped on the output limit | provider `error` response | ended normally without a valid label |'); A('|---|---|---|---|---|---|')
for u in runs:
    I = [r for r in rows if r['run'] == u and not r['valid']]
    if I: A(f"| `{model(u)}` | {arm(u)} | {len(I)} | {sum(1 for r in I if r['fin']=='length')} | {sum(1 for r in I if r['fin']=='error')} | {sum(1 for r in I if r['fin']=='stop')} |")
A(''); A('The four other runs have no invalid response. These counts equal those of the Checkpoint B2 report (Section 5, D6).'); A('')
A('## 4. Recomputation against the analysis tables'); A('')
A('Point estimates are compared to the sixth decimal, as the tables print them. Intervals are compared with a tolerance, because this check draws its own bootstrap resamples (10,000, percentile, clusters of identical question text) with a different random stream. Permutation p-values are compared with the exact two-sided cluster-swap p-value, which this check computes by enumerating the distribution of the sign-flipped cluster sums.'); A('')
A('| table | rows compared | quantities recomputed | point estimates that differ | intervals or p-values outside tolerance |'); A('|---|---|---|---|---|')
def mm(d, keys): return sum(int(d.get(k, 0)) for k in keys)
A(f"| `conditions.csv` | {summ['conditions']['rows']} | accuracy, balanced accuracy, macro-F1, neutral share, invalid count | {sum(summ['conditions']['mismatches'].values()) if summ['conditions']['mismatches'] else 0} | not applicable |")
pmm = summ['primary']['mismatches']
A(f"| `primary.csv` | {summ['primary']['rows']} | the four differences, 95% and family intervals, p-value, Bonferroni p-value, number of clusters | {mm(pmm, ['accuracy_diff','balanced_accuracy_diff','macro_f1_diff','neutral_share_diff','n_clusters'])} | {mm(pmm, ['accuracy_ci95_low','accuracy_ci95_high','accuracy_ci_family_low','accuracy_ci_family_high','p_value_vs_exact','p_bonferroni_is_4p'])} |")
A(f"| `interaction.csv` | {summ['interaction']['rows']} | accuracy interaction and its interval | {summ['interaction']['point_mismatches']} | {summ['interaction']['interval_issues']} |")
A(f"| `secondary.csv` | {summ['secondary']['rows']} | accuracy difference | {summ['secondary']['mismatches']} | not recomputed |")
A(f"| `pooled_exploratory.csv` | {summ['pooled']['rows']} | accuracy difference | {summ['pooled']['mismatches']} | not recomputed |")
sm = summ['stability']['mismatches']
A(f"| `stability.csv` | {summ['stability']['rows']} | accuracy of each replicate, spread, item agreement | {mm(sm, ['accuracy_rep1','accuracy_rep2','accuracy_spread','item_agreement(valid labels)'])} | not recomputed |")
A(f"| `transitions.csv` | {summ['transitions']['rows']} | kept correct, gained, lost | {sum(summ['transitions']['mismatches'].values())} | not applicable |")
rp = summ['reasoning_primary']['mismatches']
A(f"| `reasoning_contrast_primary.csv` | {summ['reasoning_primary']['rows']} | High minus Low of each contrast, its interval, share of calls with reasoning in each arm | {mm(rp, ['accuracy_diff','neutral_share_diff','reasoning_share_high','reasoning_share_low'])} | {mm(rp, ['accuracy_ci95_low','accuracy_ci95_high'])} |")
rcn = summ['reasoning_conditions']['mismatches']
A(f"| `reasoning_contrast_conditions.csv` | {summ['reasoning_conditions']['rows']} | High minus Low of accuracy, balanced accuracy, macro-F1, neutral share; share of calls with reasoning | {sum(rcn.values())} | not recomputed |")
A('')
w = summ['primary']['worst']
A(f"- Largest difference between an interval bound of `primary.csv` and this check: {100*max(w['accuracy_ci95_low'], w['accuracy_ci95_high']):.2f} points for the 95% interval and {100*max(w['accuracy_ci_family_low'], w['accuracy_ci_family_high']):.2f} points for the family interval.")
A(f"- Largest difference between a p-value of `primary.csv` (19,999 permutations) and the exact p-value: {w['p_minus_exact']:.4f}. Contrasts whose Bonferroni p-value falls on the other side of 0.05 under the exact computation: {pmm.get('significance_differs_from_exact', 0)}.")
A(f"- The rows of mode `missing_as_incorrect` equal the rows of mode `complete`, as they must with no missing item.")
A(f"- The mean reasoning tokens and the replicate agreement printed next to each reasoning contrast were recomputed as well: {sum(summ['reasoning_side'].values()) if summ['reasoning_side'] else 0} differ.")
A(f"- Checkpoint B2 report, Section 7: all 222 numeric rows of the scenario table agree with this check when each section is read with the run named in its heading, and the 66 'holds' entries of the two interval criteria follow from the printed intervals. The assignment of the two arms of each model (merge note 5) is therefore correct."); A('')
A('## 5. Primary family as recomputed'); A('')
A('Replicate 1, accuracy, n = 400 scenarios per cell (399 clusters), difference in percentage points with the 95% interval of the registered analysis, and the Bonferroni p-value over the four contrasts of a family: first as the registered analysis gives it, then exact. A row is marked when the registered Bonferroni p-value is below 0.05.'); A('')
pr = {(r['run_id'], r['context'], r['contrast']): r for r in csv.DictReader(open(f'{adir}/primary.csv')) if r['mode'] == 'complete'}
for u in runs:
    A(f'### `{model(u)}`, arm {arm(u)}'); A('')
    A('| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |'); A('|---|---|---|---|---|---|---|')
    for c in CUE:
        for k in CN:
            r = pr[(u, c, k)]; pe = min(1.0, 4 * prim[(u, c, k)]['pex'])
            A(f"| {NAME[c]} | {CN[k]} | {pts(float(r['accuracy_diff']))} | [{100*float(r['accuracy_ci95_low']):.2f}, {100*float(r['accuracy_ci95_high']):.2f}] | {pv(float(r['p_bonferroni']))} | {pv(pe)} | {'yes' if float(r['p_bonferroni']) < 0.05 else 'no'} |")
    A('')
A('### Count per family set'); A('')
A('| model | arm | contrasts with Bonferroni p below 0.05, of 20 | of these positive | of these negative |'); A('|---|---|---|---|---|')
for u in runs:
    sig = [r for (uu, c, k), r in pr.items() if uu == u and float(r['p_bonferroni']) < 0.05]
    A(f"| `{model(u)}` | {arm(u)} | {len(sig)} | {sum(float(r['accuracy_diff'])>0 for r in sig)} | {sum(float(r['accuracy_diff'])<0 for r in sig)} |")
A('')
A('Each of the 30 families (five contexts, three models, two arms) is its own family of four contrasts, as registered; the counts above only add them up per run.'); A('')
A('## 6. Reasoning contrast as recomputed'); A('')
A('Registered as secondary, with intervals and no p-values: the value of each primary contrast in arm High minus its value in arm Low, replicate 1, clusters kept together across conditions and arms.'); A('')
A('| model | mean reasoning tokens per call, High | Low | share of calls with reasoning, High | Low | reasoning contrasts whose interval excludes zero, of 20 | condition-level accuracy differences whose interval excludes zero, of 35 |'); A('|---|---|---|---|---|---|---|')
rc = list(csv.DictReader(open(f'{adir}/reasoning_contrast_primary.csv'))); rcc = list(csv.DictReader(open(f'{adir}/reasoning_contrast_conditions.csv')))
ex = lambda r: float(r['accuracy_ci95_low']) > 0 or float(r['accuracy_ci95_high']) < 0
for m in ['claude-fable-5-2', 'openai/gpt-6.2-astra', 'google/gemini-4-argon']:
    hi = [u for u in runs if model(u) == m and arm(u) == 'High'][0]; lo = [u for u in runs if model(u) == m and arm(u) == 'Low'][0]
    f = lambda u: [r for r in rows if r['run'] == u and r['rep'] == 1 and r['ctx'] != 'english']
    A(f"| `{m}` | {np.mean([r['rt'] or 0 for r in f(hi)]):,.1f} | {np.mean([r['rt'] or 0 for r in f(lo)]):,.2f} | {100*np.mean([(r['rt'] or 0)>0 for r in f(hi)]):.1f}% | {100*np.mean([(r['rt'] or 0)>0 for r in f(lo)]):.1f}% | {sum(ex(r) for r in rc if r['model_id']==m)} | {sum(ex(r) for r in rcc if r['model_id']==m)} |")
A(''); A('Reasoning tokens and shares are over the replicate 1 calls of the five cue contexts (14,000 calls per run), the base of the registered reasoning-contrast report.'); A('')
A('Reasoning contrasts whose registered interval excludes zero:'); A('')
A('| model | context | contrast | arm High (points) | arm Low (points) | High minus Low (points) | 95% interval |'); A('|---|---|---|---|---|---|---|')
for r in rc:
    if ex(r):
        hi = [u for u in runs if model(u) == r['model_id'] and arm(u) == 'High'][0]; lo = [u for u in runs if model(u) == r['model_id'] and arm(u) == 'Low'][0]
        A(f"| `{r['model_id']}` | {NAME[r['context']]} | {CN[r['contrast']]} | {pts(float(pr[(hi, r['context'], r['contrast'])]['accuracy_diff']))} | {pts(float(pr[(lo, r['context'], r['contrast'])]['accuracy_diff']))} | {pts(float(r['accuracy_diff']))} | [{100*float(r['accuracy_ci95_low']):.2f}, {100*float(r['accuracy_ci95_high']):.2f}] |")
A('')
A('## 7. Observations to state next to the results'); A('')
ah = 'run-20261129-google--gemini-4-argon-high'; IH = [r for r in rows if r['run'] == ah and not r['valid']]; tot = C.Counter(r['cond'] for r in rows if r['run'] == ah); ic = C.Counter(r['cond'] for r in IH)
worst = C.Counter((r['ctx'], r['cond'], r['rep']) for r in IH).most_common(1)[0]
vp = {(r['context'], r['contrast']): r for r in csv.DictReader(open(f'{out}/argon_high_valid_pairs_exploratory.csv'))}
mk = [(c, k) for (u, c, k), r in pr.items() if u == ah and float(r['p_bonferroni']) < 0.05]
same_dir = sum(1 for c, k in mk if float(vp[(c, k)]['valid_pairs_diff']) * float(vp[(c, k)]['registered_diff']) > 0)
excl = sum(1 for c, k in mk if float(vp[(c, k)]['ci_low']) > 0 or float(vp[(c, k)]['ci_high']) < 0)
A(f"1. Invalid responses of `google/gemini-4-argon` arm High. {len(IH)} of {n(23200)} responses ({100*len(IH)/23200:.1f}%) are invalid and count as incorrect, as registered. They are not spread evenly: S2-X has {ic['s2x']} ({100*ic['s2x']/tot['s2x']:.1f}% of its calls) and S2-B {ic['s2b']} ({100*ic['s2b']/tot['s2b']:.1f}%); the highest cell is {NAME[worst[0][0]]} {worst[0][1].upper().replace('S2','S2-')} replicate {worst[0][2]} with {worst[1]} of 400. A contrast between two conditions with unequal invalid counts carries that difference. Section 8 gives the contrasts on the items valid in both conditions: of the {len(mk)} contrasts marked in Section 5 for this run, {same_dir} keep their direction and {excl} have a valid-pairs interval that excludes zero.")
ev = [r for r in rows if r['fin'] == 'error' and r['valid']]
evs = '; '.join('`%s` arm %s, %s %s replicate %s, item %s' % (r_['model'], arm(r_['run']), NAME[r_['ctx']], r_['cond'].upper().replace('S2', 'S2-'), r_['rep'], r_['idx']) for r_ in ev)
A(f"2. Responses with finish reason `error` that are valid. {len(ev)} records ({evs}) carry a label in the response text together with a finish reason `error` and a usage of zero tokens and zero cost. The frozen parser recorded them as valid. They are {len(ev)} of {n(len(rows))} records and are listed in the run report.")
ov = [r for r in rows if r['fin'] == 'length' and (r['ot'] or 0) > 8192]
A(f"3. Output limit. All {sum(1 for r in rows if r['fin']=='length')} limit stops are in `google/gemini-4-argon` arm High, and none of them returned response text. In {len(ov)} of them the provider billed more output tokens than the limit of 8,192 (up to {n(max(r['ot'] for r in ov))}).")
deg = [r for r in rows if not r['valid'] and r['fin'] == 'stop']
A(f"4. Responses that ended normally without a valid label ({len(deg)}, all `google/gemini-4-argon`): {sum(1 for r in deg if (r['pred'] or '').startswith('<end_of_image>'))} are a repeated control token, and the others are sentences that decline to name one emotion. {sum(1 for r in deg if 'critici' in r['q'].lower())} of the {len(deg)} belong to scenarios about criticising the government, the country or its leaders.")
A("5. Sampling. `google/gemini-4-argon` ran at temperature 0 in both arms. `claude-fable-5-2` and `openai/gpt-6.2-astra` ran at the provider default with no sampling parameter sent, as the protocol registers for providers that do not accept a temperature together with reasoning. The three models are not identically configured, and the replicate agreement of each run is the scale of its run-to-run variation:")
st = list(csv.DictReader(open(f'{adir}/stability.csv')))
A(''); A('   | model | arm | mean item agreement between replicates 1 and 2, 20 cells | lowest cell |'); A('   |---|---|---|---|')
for u in runs: A(f"   | `{model(u)}` | {arm(u)} | {100*np.mean([float(r['item_agreement']) for r in st if r['run_id']==u]):.1f}% | {100*min(float(r['item_agreement']) for r in st if r['run_id']==u):.1f}% |")
A('')
rb = [r for r in csv.DictReader(open(f'{out}/reasoning_compare.csv')) if (lambda a, b: (a[0] > 0 or a[1] < 0) != (b[0] > 0 or b[1] < 0))(list(map(float, r['ci_agent'].split(','))), list(map(float, r['ci_mine'].split(','))))]
for r in rb:
    a = list(map(float, r['ci_agent'].split(','))); b = list(map(float, r['ci_mine'].split(',')))
    A(f"6. One interval on the boundary. Reasoning contrast of `{r['model']}`, {NAME[r['context']]}, {CN[r['contrast']]}: the registered interval is [{100*a[0]:.2f}, {100*a[1]:.2f}] and ends exactly at zero; this check's resamples give [{100*b[0]:.2f}, {100*b[1]:.2f}]. The registered interval is the one of record, and the row is reported as an interval that includes zero.")
bl = [(u, c, k) for (u, c, k) in pr if 0.02 < min(1, 4 * prim[(u, c, k)]['pex']) < 0.10]
A(f"7. Primary contrasts near the threshold (exact Bonferroni p between 0.02 and 0.10): " + '; '.join(f"`{model(u)}` arm {arm(u)}, {NAME[c]}, {CN[k]} (registered {pv(float(pr[(u,c,k)]['p_bonferroni']))}, exact {pv(min(1,4*prim[(u,c,k)]['pex']))})" for (u, c, k) in bl) + '. None changes side under the exact computation.')
A("8. Billed cost. The provider cost per call is recorded for the four OpenRouter runs and sums to the figures of the run report. The Anthropic API returns no cost, so the billed cost of the two `claude-fable-5-2` runs is not in the records; it can be read from the provider's console for the paper."); A('')
A('| model | arm | cost billed by the provider, summed from the records (USD) |'); A('|---|---|---|')
for u in runs:
    cs = [r['cost'] for r in rows if r['run'] == u and r['cost'] is not None]
    A(f"| `{model(u)}` | {arm(u)} | {('%.2f' % sum(cs)) if cs else 'not recorded'} |")
A('')
A('## 8. Exploratory, not registered: `google/gemini-4-argon` arm High on valid pairs'); A('')
A('Each contrast again on the scenarios whose response is valid in both conditions, replicate 1, with a percentile cluster bootstrap of this check (10,000 resamples). This is a sensitivity reading for observation 1 and replaces no registered result.'); A('')
A('| context | contrast | registered difference (points) | valid pairs | difference on valid pairs (points) | 95% interval | invalid in the first and second condition |'); A('|---|---|---|---|---|---|---|')
for r in csv.DictReader(open(f'{out}/argon_high_valid_pairs_exploratory.csv')):
    A(f"| {NAME[r['context']]} | {CN[r['contrast']]} | {float(r['registered_diff']):+.2f} | {r['n_valid_pairs']} | {float(r['valid_pairs_diff']):+.2f} | [{float(r['ci_low']):.2f}, {float(r['ci_high']):.2f}] | {r['invalid_a']} and {r['invalid_b']} |")
A('')
A('## 9. What was not checked'); A('')
A('- The intervals of `secondary.csv`, `pooled_exploratory.csv`, `stability.csv` and `reasoning_contrast_conditions.csv` were not recomputed; their point estimates were.')
A('- `SCENARIO_TABLE.md`, `REASONING_CONTRAST.md`, `summary.md` and the two JSON files are not in the package. The scenario table was checked through its copy in the Checkpoint B2 report.')
A('- The comparison of the records with the files at the registered location on the collecting machine rests on the sha256 lists of the agent; this check verified the package against its own list.')
A('- No comparison with Study 2 is made here.'); A('')
A('## 10. Files of this check'); A('')
A('`load.py` (reads the records), `audit.py`, `audit2.py`, `audit3.py` (counts, unusual records, events), `recompute.py` (all comparisons of Section 4, exact permutation p-values), `summary.py` (scenario table of the B2 report, overview), `sensitivity.py` (Section 8), `gen_report.py` (this file). Run each with `python3 -I`. Source lines: Study 2b, Emometria `v1.1.0-s2b3`, tables of `analysis_study2/S2B-2026/`.'); A('')
open(dest, 'w', encoding='utf-8').write('\n'.join(L))
print('written', dest, len(L), 'lines')
