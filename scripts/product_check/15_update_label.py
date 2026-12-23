"""Brings the label "both model families judged the 1 clearly invalid" in the interim copies of 2026-12-22 up to date (2026-12-22). The copies carried the state of the A1 screen of
2026-12-16 23:02; the Codex re-check ended on 2026-12-17 00:45. Run after 14_write_copies.py (which writes the copies with the old label).
Pairs: invalid for the Claude screener and for the Codex screener (ai_coders/screen_a1/claude, codex), as in 11_screen.py combine. Changed rows: only pairs not yet marked; uncertain_reason = KEEP_REASON and policy + P_A1_KEEP,
as 09_apply_policy.py writes them. DV, uncertain and every other cell must equal the old copy (read back and compared). The new file is written next to the old one as *.new.<ext>; it is moved over the old one by hand after the checks.
Run: /usr/local/bin/python3 -I 15_update_label.py <RoO_NAFTA|BOL_MEX> <csv|dta>"""
import re, sys
import pandas as pd
from pathlib import Path
p, ext = sys.argv[1:3]; H = Path(__file__).resolve().parent; W = H.parent; S = W.parent / 'ai_coders/screen_a1'
f = W / f'coded/rejudged_2026_12_22/{p}_coded_2026_12_22_interim.{ext}'; new = f.with_name(f.stem + f'.new.{ext}')
KEEP = re.search(r"^KEEP_REASON = '(.*)'$", (W / '09_apply_policy.py').read_text(encoding='utf-8'), re.M).group(1); TAG = 'P_A1_KEEP'; OLD = 'AI coders, or the model and the textile rules, disagree'
kw = dict(dtype=str, keep_default_na=False)
inv = {}
for who in ('claude', 'codex'):
    v = pd.concat([pd.read_csv(x, usecols=['item_id', 'verdict'], **kw) for x in sorted((S / who).glob('screen_batch_*.csv'))]); assert v.item_id.is_unique and v.verdict.isin(['valid', 'invalid']).all()
    inv[who] = set(v.item_id[v.verdict == 'invalid']); inv[who + '_all'] = set(v.item_id)
K = pd.read_csv(W / 'coded/screen_key.csv', **kw).set_index('item_id')
assert inv['claude_all'] == set(K.index) and inv['claude'] <= inv['codex_all'], 'a screen is incomplete'
k = K.loc[sorted(inv['claude'] & inv['codex'])]; pairs = set(k.vintage + '|' + k.input_hs6 + '>' + k.output_hs6); assert len(pairs) == len(k)
def change(x):
    key = x.master_id.where(~x.master_id.str.startswith('M|'), 'HS2002|' + x.master_id.str[2:]); hit = key.isin(pairs); had = x.uncertain_reason == KEEP
    assert (hit | ~had).all() and (x.policy.str.contains(TAG, regex=False) == had).all(), 'an old label is not in the full list'
    m = hit & ~had; g = x[m]
    assert (g.uncertain_reason == OLD).all() and (g.DV.astype(int) == 1).all() and (g.uncertain.astype(int) == 1).all() and g.source.str.startswith('ai').all() and not g.policy.str.contains('P_A1_AGREE|P_PC_1U').any()
    y = x.copy(); y.loc[m, 'uncertain_reason'] = KEEP; y.loc[m, 'policy'] = [q + ';' + TAG if q else TAG for q in g.policy]
    return y, m, had
def verify(a, b, m):
    assert list(a.columns) == list(b.columns) and len(a) == len(b) and (a.dtypes.astype(str) == b.dtypes.astype(str)).all()
    for c in a.columns:
        d = ~((a[c] == b[c]) | (a[c].isna() & b[c].isna())); assert (d.values == (m.values if c in ('uncertain_reason', 'policy') else False)).all(), (c, int(d.sum()))
if ext == 'csv':
    x = pd.read_csv(f, **kw); y, m, had = change(x)
    if m.any(): y.to_csv(new, index=False); verify(x, pd.read_csv(new, **kw), m)
else:
    with pd.io.stata.StataReader(f) as R: x = R.read(); lab = R.variable_labels(); dl = R.data_label
    y, m, had = change(x)
    if m.any():
        y.to_stata(new, write_index=False, version=118, convert_strl=['input_description', 'output_description', 'why_ai1', 'why_ai2', 'uncertain_reason', 'policy'], variable_labels=lab, data_label=dl)
        with pd.io.stata.StataReader(new) as R: b = R.read(); assert R.variable_labels() == lab and R.data_label == dl
        verify(x, b, m)
print(p, ext, 'pairs both invalid', len(pairs), 'records already marked', int(had.sum()), 'newly marked', int(m.sum()), '->', new.name if m.any() else 'no change needed')
