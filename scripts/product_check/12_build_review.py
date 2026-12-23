"""Second judgement (2026-12-22): every pair the first judge kept certain is judged again by a new, blind judge.
Each batch: 320 kept pairs + 68 returned pairs drawn at random (blind controls, so that a batch does not consist of kept pairs only; they measure wrong returns and never change a status) + the 12 anchors.
8,936 was the count before 08_result.py was corrected later the same day (refit_same also needs a real product); the corrected 08 keeps 8,528.
Kept pairs that are anchors are settled by the majority answer of the main run (13_apply_review.py)."""
import sys
import pandas as pd
from pathlib import Path
D = Path('../../ai_coders/product_check'); K, C = 320, 68
if any((D / 'claude_rev').glob('*.csv')): sys.exit('outputs exist')
rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
r = rd('result_pairs.csv'); A = rd('anchors.csv').item_id
cols = ['item_id', 'input_hs6', 'input_description', 'output_hs6', 'output_description', 'note_1', 'note_2']
P = pd.read_pickle('pool.pkl').reset_index()
P = pd.DataFrame({'item_id': P.item_id, 'input_hs6': P.i, 'input_description': P.input_description, 'output_hs6': P.o, 'output_description': P.output_description, 'note_1': P.claim_reason, 'note_2': P.reason})
kept = r[r.status == 'certain'].item_id; assert len(kept) == 8936 and kept.is_unique
print('kept pairs that are anchors:', sorted(set(kept) & set(A)))
kept = kept[~kept.isin(A)]; n = -(-len(kept) // K)
ctl = r[(r.status == '1+U') & ~r.item_id.isin(A)].item_id.sample(n * C, random_state=20261222)
srt = lambda ids: P[P.item_id.isin(ids)].assign(a=lambda d: d.input_hs6.str[:4], z=lambda d: d.output_hs6.str[:4]).sort_values(['a', 'z', 'input_hs6', 'output_hs6', 'item_id'])[cols]
k, c = srt(kept), srt(ctl); assert len(k) == len(kept) and len(c) == len(ctl)
AN = pd.concat([rd(D / f'pilot_input/{p}.csv') for p in ('P1', 'P2')]); AN = AN[AN.item_id.isin(A)][cols]; assert len(AN) == 12
for b in range(n):
    x = pd.concat([k.iloc[b * K:(b + 1) * K], c.iloc[b * C:(b + 1) * C], AN]); assert x.item_id.is_unique
    x.assign(a=x.input_hs6.str[:4], z=x.output_hs6.str[:4]).sort_values(['a', 'z', 'input_hs6', 'output_hs6'])[cols].to_csv(D / f'input_rev/pr_{b + 1:03d}.csv', index=False)
pd.DataFrame({'item_id': list(k.item_id) + list(c.item_id), 'role': ['kept'] * len(k) + ['control'] * len(c)}).to_csv('review_roles.csv', index=False)
print(len(k), 'kept +', len(c), 'controls in', n, 'batches; last batch rows', len(x)); print('ch.93 rows', int((k.input_hs6.str[:2].eq('93') | k.output_hs6.str[:2].eq('93')).sum()))
