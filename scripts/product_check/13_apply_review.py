"""Second judgement: check, anchors, controls, and the reviewed result. A pair stays certain only if both judges keep it.
Reads result_pairs.csv (unchanged) and claude_rev/; writes score_rev.csv, result_pairs_reviewed.csv, result_summary_reviewed.json. A batch without a valid output leaves its pairs 'certain, not reviewed'."""
import json, subprocess
import pandas as pd
from pathlib import Path
D = Path('../../ai_coders/product_check'); rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
cert = lambda x: (x.real == 'yes') & x.kind.isin(['plain', 'refit_same'])
A = rd('anchors.csv').item_id; role = rd('review_roles.csv').set_index('item_id').role
main = pd.concat([rd(f).set_index('item_id').loc[A].real for f in sorted((D / 'claude').glob('pc_*.csv'))], axis=1); maj = main.mode(axis=1)[0]
rows, parts, miss = [], [], []
for f in sorted((D / 'input_rev').glob('pr_*.csv')):
    o = D / 'claude_rev' / f.name
    ok = o.exists() and subprocess.run(['/usr/local/bin/python3', '-I', str(D / 'check.py'), str(f), str(o)], capture_output=True, text=True).stdout.startswith('OK')
    if not ok: miss.append(f.stem); continue
    x = rd(o).set_index('item_id'); m = int((x.loc[A].real != maj).sum()); x = x.drop(A); x['c'] = cert(x); x['src'] = f.stem; parts.append(x)
    g = role.loc[x.index]; rows.append((f.stem, m, round(x.c[(g == 'kept').values].mean(), 3), round(x.c[(g == 'control').values].mean(), 3)))
S = pd.DataFrame(rows, columns=['batch', 'anchor_miss', 'kept_confirmed', 'control_kept']); S.to_csv('score_rev.csv', index=False)
print(len(S), 'of 28 batches; not passing:', miss)
if not len(S): raise SystemExit
print('anchor misses', S.anchor_miss.value_counts().sort_index().to_dict(), '| confirmed per batch', S.kept_confirmed.min(), '-', S.kept_confirmed.max())
J = pd.concat(parts); g = role.loc[J.index]; k, c = J[(g == 'kept').values], J[(g == 'control').values]
r = rd('result_pairs.csv'); r['review'] = ''; r = r.set_index('item_id'); r.loc[k.index, 'review'] = k.real + '/' + k.kind; r['review_product'] = ''; r.loc[k.index, 'review_product'] = k['product']
was = r.status == 'certain'; k = k.loc[k.index[was[k.index]]]; print('kept by the first judge', int(was.sum()), 'of the 8,936 sent to review; the rest were no/refit_same, corrected')
r.loc[k.index[~k.c], 'status'] = '1+U (review)'; a0 = [i for i in A if i in r.index and was[i]]; print('anchors among the kept pairs, main-run majority:', {i: maj[i] for i in a0})
for i in a0: r.loc[i, 'review'] = 'majority ' + maj[i]; r.loc[i, 'status'] = 'certain' if maj[i] == 'yes' else '1+U (review)'
todo = was & (r.review == ''); r.loc[todo, 'status'] = 'certain, not reviewed'
r.reset_index().to_csv('result_pairs_reviewed.csv', index=False)
rec = pd.to_numeric(r.n_records); part = r.src.str[:2].map({'pe': 'extension'}).fillna('main')
back = int(rec[r.status.str.startswith('1+U')].sum()); T, U, T1, U1 = 2667220, 764724, 17562084, 2658425
out = {'missing': miss, 'kept_before': int(was.sum()), 'confirmed': int((was & (r.status == 'certain')).sum()), 'returned_by_review': int((r.status == '1+U (review)').sum()), 'not_reviewed': int(todo.sum()),
       'by_part': pd.crosstab(part[was], r.status[was]).to_dict('index'), 'controls': len(c), 'controls_kept': int(c.c.sum()), 'records_back_to_1U': back,
       'share_1U_two_agreements': round((U + back) / T, 4), 'share_1U_121': round((U1 + back) / T1, 4)}
json.dump(out, open('result_summary_reviewed.json', 'w'), indent=1); print(json.dumps(out, indent=1))
