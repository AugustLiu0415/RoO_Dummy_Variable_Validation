"""Main batches: the pool without the 800 pilot rows, sorted so that one judge sees one input heading, plus the same 12 anchor rows in every batch (pilot rows on which all three judges gave the same answer)."""
import json, sys
import pandas as pd
from pathlib import Path
D = Path('../../ai_coders/product_check'); SIZE = 388
P = pd.read_pickle('pool.pkl'); pool = P[P['pool']]
if any((D / 'claude').glob('*.csv')): sys.exit('outputs exist: item placement would change')
X = pd.concat([pd.read_pickle(f'pilot_{p}_pilot_out.pkl') for p in ('P1', 'P2')])
r = X[['r_a', 'r_b', 'r_c']].apply(lambda c: c.str.split(':').str[0]); same = X[(r.nunique(axis=1) == 1)].assign(ans=r.r_a)
ex = '910111 940520 911490 960110 960920 960711 850211 841510 851821 841320 960719 848140'.split()
same = same[~same.input_hs6.isin(ex) & (same.i4 != '9114') & (same.output_hs6 != '970600')].assign(o4=lambda d: d.output_hs6.str[:4]).drop_duplicates(['ans', 'i4']).drop_duplicates(['ans', 'o4'])
pick = [same[same.ans == a].sample(n, random_state=5) for a, n in (('yes/plain', 5), ('no/plain', 4), ('no/generic_part', 1), ('no/refit_other', 1), ('no/hand_tool', 1))]
AN = pd.concat(pick); assert len(AN) == 12
cols = ['item_id', 'input_hs6', 'input_description', 'output_hs6', 'output_description', 'note_1', 'note_2']
AN = AN.reset_index()
AN[['item_id', 'input_hs6', 'output_hs6', 'ans', 'r_a']].to_csv('anchors.csv', index=False); print(AN[['input_hs6', 'output_hs6', 'r_a']].to_string())
M = pool.drop(X.index).sort_values(['i4', 'o4', 'i', 'o', 'vintage']).reset_index()
M = pd.DataFrame({'item_id': M.item_id, 'input_hs6': M.i, 'input_description': M.input_description, 'output_hs6': M.o, 'output_description': M.output_description, 'note_1': M.claim_reason, 'note_2': M.reason})
n = -(-len(M) // SIZE)
for b in range(n):
    x = pd.concat([M.iloc[b * SIZE:(b + 1) * SIZE], AN[cols]]); x = x.assign(a=x.input_hs6.str[:4], z=x.output_hs6.str[:4]).sort_values(['a', 'z', 'input_hs6', 'output_hs6'])[cols]
    x.to_csv(D / f'input/pc_{b + 1:03d}.csv', index=False)
print(len(M), 'rows,', n, 'batches; last has', len(x))
