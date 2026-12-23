"""Writes the re-judged result into COPIES of the interim files of 2026-12-16 (2026-12-22). DV never changes; sources, 09_apply_policy.py, conventions.py and final/ are not touched.
Changed rows: option A records whose pair returned to 1 + uncertain in result_pairs_reviewed.csv: uncertain 0 -> 1, uncertain_reason = cause, policy + ';P_PC_1U'. Every other cell must equal the source (checked after writing, csv and dta).
Then the rows with an incorrect HS code are left out (rule of 2026-12-21, list PTA1_121_Delivery/HS_Drop_2026_12_21/dropped_rows/, made to be applied after the re-judgement); record_no keeps its numbering.
Run: /usr/local/bin/python3 -I 14_write_copies.py <RoO_NAFTA|BOL_MEX>"""
import json, sys
import numpy as np, pandas as pd
from pathlib import Path
p = sys.argv[1]; SRC = Path('../coded/preview'); OUT = Path('../coded/rejudged_2026_12_22'); OUT.mkdir(exist_ok=True); TAG = 'P_PC_1U'
r = pd.read_csv('result_pairs_reviewed.csv', dtype=str, keep_default_na=False)
Q = {'plain': 'no real product found', 'generic_part': 'only as a generic part such as a knob, handle or trim', 'long_chain': 'only over more than two steps',
     'refit_other': 'refit into a different kind of product', 'refit_same': 'no such refitted product found', 'ageing': 'only by ageing into an antique',
     'old_piece': 'antique or collectors\' piece as a part', 'hand_tool': 'hand tool mounted on a machine', 'cover': 'cover or case supplied with the good'}
def cause(x):
    if x.status == '1+U (rule)': return Q[x.rule]
    if x.status == '1+U (August)': return 'batch not judged, set to uncertain on 2026-12-22'
    if x.status == '1+U (review)': return 'only one of two judges found a real product'
    return Q[x.kind]
u = r[r.status.str.startswith('1+U')].copy(); assert not (r.status == 'certain, not reviewed').any()
u['why'] = ['A1-valid one-sided 1, uncertain after the product check of 2026-12-22: ' + cause(x) for x in u.itertuples()]
why = dict(zip(u.vintage + '|' + u.input_hs6 + '>' + u.output_hs6, u.why)); assert len(why) == len(u)
key = lambda m: m.where(~m.str.startswith('M|'), 'HS2002|' + m.str[2:])
CH = ['uncertain', 'uncertain_reason', 'policy']
def change(x, one):
    m = x.policy.str.contains('P_A1_AGREE', regex=False) & key(x.master_id).isin(why)
    assert (x.uncertain[m].astype(int) == 0).all() and (x.DV[m].astype(int) == 1).all() and (x.uncertain_reason[m] == '').all()
    y = x.copy(); y.loc[m, 'uncertain'] = one; y.loc[m, 'uncertain_reason'] = key(x.master_id[m]).map(why); y.loc[m, 'policy'] = x.policy[m] + ';' + TAG
    return y, m
dl = pd.read_csv(f'../../../PTA1_121_Delivery/HS_Drop_2026_12_21/dropped_rows/{p}_dropped_2026_12_21.csv', dtype=str, keep_default_na=False).pair_id; assert dl.is_unique
def drop(x):
    g = x.pair_id.isin(dl); assert g.sum() == len(dl) and x.pair_id.is_unique
    return ~g
def verify(a, b, m, what):
    assert list(a.columns) == list(b.columns) and len(a) == len(b) and (a.dtypes.astype(str) == b.dtypes.astype(str)).all(), what
    for c in a.columns:
        d = ~((a[c] == b[c]) | (a[c].isna() & b[c].isna()))
        assert (d.values == (m.values if c in CH else False)).all(), (what, c, int(d.sum()))
f = OUT / f'{p}_coded_2026_12_22_interim'
kw = dict(dtype=str, keep_default_na=False)
x = pd.read_csv(SRC / f'{p}_coded_2026_11_11.csv', **kw); y, m = change(x, '1'); full = {'records': len(y), 'DV1': int((y.DV == '1').sum()), 'uncertain_before': int((x.uncertain == '1').sum()), 'uncertain': int((y.uncertain == '1').sum()), 'changed': int(m.sum())}
g = drop(x); x, y, m = (v[g].reset_index(drop=True) for v in (x, y, m)); y.to_csv(f'{f}.csv', index=False); verify(x, pd.read_csv(f'{f}.csv', **kw), m, 'csv')
rep = {'pta': p, 'before_the_drop': full, 'dropped_incorrect_HS_codes': len(dl), 'records': len(x), 'DV1': int((y.DV == '1').sum()), 'uncertain_before': int((x.uncertain == '1').sum()), 'uncertain': int((y.uncertain == '1').sum()), 'changed': int(m.sum()),
       'uncertain_by_reason': y.uncertain_reason[y.uncertain == '1'].value_counts().to_dict()}
ids = x.pair_id[m].tolist(); del x, y
R = pd.io.stata.StataReader(SRC / f'{p}_coded_2026_11_11.dta')
with R: s = R.read(); lab = R.variable_labels()
t, n = change(s, np.int8(1)); g = drop(s); s, t, n = (v[g].reset_index(drop=True) for v in (s, t, n)); t['uncertain'] = t.uncertain.astype('int8'); assert s.pair_id[n].tolist() == ids, 'csv and dta changed rows differ'
t.to_stata(f'{f}.dta', write_index=False, version=118, convert_strl=['input_description', 'output_description', 'why_ai1', 'why_ai2', 'uncertain_reason', 'policy'], variable_labels=lab, data_label=f'{p}: RoO input-output pairs, interim 2026_12_22 (product check)'[:80])
del t
with pd.io.stata.StataReader(f'{f}.dta') as R2: b = R2.read(); assert R2.variable_labels() == lab
verify(s, b, n, 'dta'); rep['checked'] = 'csv and dta: only uncertain, uncertain_reason and policy of the changed rows differ from the source'
json.dump(rep, open(OUT / f'report_{p}.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(rep, indent=1))
