"""Result of the re-judgement (answers of 2026-12-21): which option A pairs stay certain 1 and which return to 1 + uncertain. Writes result_pairs.csv and result_summary.json here; changes no coding file and not final/.
Certain stays only for real = yes with kind plain or refit_same (questions 1 C and 4 B). All other kinds return to 1 + uncertain (questions 1 C, 2 C, 3 B, 5 B/C, 6 B/B).
Pilot rows: the two judges with the final instructions; where they differ, the majority of the three pilot judges. Rule-settled pairs: 1 + uncertain. Batches without output: listed, left as they are."""
import json
from pathlib import Path
import pandas as pd
D = Path('../../ai_coders/product_check'); P = pd.read_pickle('pool.pkl'); A = pd.read_csv('anchors.csv', dtype=str)
cert = lambda x: (x.real == 'yes') & x.kind.isin(['plain', 'refit_same'])  # corrected 2026-12-22: refit_same also needs a real product (questions 1 C and 4 B)
rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False).set_index('item_id')
parts, missing = [], []
for f in sorted((D / 'input').glob('pc_*.csv')):
    o = D / 'claude' / f.name
    if not o.exists(): missing.append(f.stem); continue
    x = rd(o).drop(A.item_id, errors='ignore'); parts.append(x.assign(src=f.stem))
for f in sorted((D / 'input_ext').glob('pe_*.csv')):          # extension of 2026-12-22 (10_build_ext.py)
    o = D / 'claude_ext' / f.name
    if not o.exists(): missing.append(f.stem); continue
    parts.append(rd(o).drop(A.item_id, errors='ignore').assign(src=f.stem))
J = pd.concat(parts); J['certain'] = cert(J)
pil = []
for p in ('P1', 'P2'):
    d, e = rd(D / f'pilot_out_v2/{p}_d.csv'), rd(D / f'pilot_out_v2/{p}_e.csv'); v1 = [rd(D / f'pilot_out/{p}_{j}.csv') for j in 'abc']
    c = cert(d).where(cert(d) == cert(e), sum(cert(v) for v in v1) >= 2)
    pil.append(d.assign(certain=c, src=f'pilot_{p}'))
J = pd.concat([J] + pil); assert J.index.is_unique
P['ext'] = P.outside_component & (P.rule == ''); P['judge'] = P['pool'] | P.ext
P['status'] = 'certain'
P.loc[P.rule != '', 'status'] = '1+U (rule)'
j = J.reindex(P.index); m = P.judge & j.certain.notna()
P.loc[m, 'status'] = j.certain[m].map({True: 'certain', False: '1+U'})
P.loc[P.judge & j.certain.isna(), 'status'] = 'not judged'
# Decided by August, 2026-12-22: batch pc_236, which the model's safety filter stopped, returns to 1 + uncertain without a judgement
b236 = pd.read_csv(D / 'input/pc_236.csv', dtype=str).item_id
P.loc[P.index.isin(b236) & (P.status == 'not judged'), 'status'] = '1+U (August)'
for c in ('real', 'kind', 'product', 'src'): P[c] = j[c]
P.loc[P.judge | (P.rule != ''), ['vintage', 'i', 'o', 'n', 'status', 'real', 'kind', 'product', 'src', 'rule']].rename(columns={'i': 'input_hs6', 'o': 'output_hs6', 'n': 'n_records'}).to_csv('result_pairs.csv')
t = P.groupby('status').agg(pairs=('n', 'size'), records=('n', 'sum'))
k = P[P.judge & j.certain.notna()].groupby('kind').agg(pairs=('n', 'size'), real_yes=('real', lambda s: int((s == 'yes').sum())))
TOT, UNC, T121, U121 = 2667220, 764724, 17562084, 2658425      # interim preview 2026-12-16; 121 agreements
back = int(P.n[P.status.isin(['1+U', '1+U (rule)', '1+U (August)'])].sum())
S = {'missing_batches': missing, 'judged_certain': {'main': int((P['pool'] & (P.status == 'certain')).sum()), 'extension': int((P.ext & (P.status == 'certain')).sum())}, 'judged_back': {'main': int((P['pool'] & (P.status == '1+U')).sum()), 'extension': int((P.ext & (P.status == '1+U')).sum())}, 'by_status': t.to_dict('index'), 'by_kind': k.to_dict('index'),
     'records_back_to_1U': back, 'share_1U_two_agreements': [round(UNC / TOT, 4), round((UNC + back) / TOT, 4)], 'share_1U_121': [round(U121 / T121, 4), round((U121 + back) / T121, 4)]}
json.dump(S, open('result_summary.json', 'w'), indent=1); print(json.dumps(S, indent=1))
