"""Extension (2026-12-22): the option A pairs with the same kind of component claim whose wording was not flagged. Same prompt, batch size and 12 anchors as the main run.
The 400 pilot pairs P3 are judged again, because the pilot used the first version of the prompt."""
import sys
import pandas as pd
from pathlib import Path
D = Path('../../ai_coders/product_check'); SIZE = 388
if any((D / 'claude_ext').glob('*.csv')): sys.exit('outputs exist')
P = pd.read_pickle('pool.pkl'); M = P[P.outside_component]; assert len(M) == 31821 and not M['pool'].any(); print('already settled by rule, left out:', int((M.rule != '').sum())); M = M[M.rule == '']
M = M.sort_values(['i4', 'o4', 'i', 'o', 'vintage']).reset_index()
cols = ['item_id', 'input_hs6', 'input_description', 'output_hs6', 'output_description', 'note_1', 'note_2']
M = pd.DataFrame({'item_id': M.item_id, 'input_hs6': M.i, 'input_description': M.input_description, 'output_hs6': M.o, 'output_description': M.output_description, 'note_1': M.claim_reason, 'note_2': M.reason})
a = pd.read_csv('anchors.csv', dtype=str).item_id
AN = pd.concat([pd.read_csv(D / f'pilot_input/{p}.csv', dtype=str, keep_default_na=False) for p in ('P1', 'P2')]); AN = AN[AN.item_id.isin(a)][cols]; assert len(AN) == 12
n = -(-len(M) // SIZE); seen = 0
for b in range(n):
    own = M.iloc[b * SIZE:(b + 1) * SIZE]; seen += len(own)
    x = pd.concat([own, AN]); x = x.assign(a=x.input_hs6.str[:4], z=x.output_hs6.str[:4]).sort_values(['a', 'z', 'input_hs6', 'output_hs6'])[cols]; assert x.item_id.is_unique
    x.to_csv(D / f'input_ext/pe_{b + 1:03d}.csv', index=False)
print(seen, 'pairs,', n, 'batches; last own rows', len(own)); print(M.input_hs6.str[:2].value_counts().head(8).to_dict(), '| ch.93 rows', int((M.input_hs6.str[:2].eq('93') | M.output_hs6.str[:2].eq('93')).sum()))
