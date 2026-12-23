"""Extension batches: check, and anchor answers against the majority of the main run."""
import subprocess
from pathlib import Path
import pandas as pd
D = Path('../../ai_coders/product_check'); A = pd.read_csv('anchors.csv', dtype=str).item_id
rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False).set_index('item_id')
maj = pd.concat([rd(f).loc[A].real for f in sorted((D / 'claude').glob('pc_*.csv'))], axis=1).mode(axis=1)[0]
rows = []
for f in sorted((D / 'claude_ext').glob('pe_*.csv')):
    ok = subprocess.run(['/usr/local/bin/python3', '-I', str(D / 'check.py'), str(D / 'input_ext' / f.name), str(f)], capture_output=True, text=True).stdout.startswith('OK')
    if not ok: rows.append((f.stem, False, None, None)); continue
    x = rd(f); rows.append((f.stem, True, int((x.loc[A].real != maj).sum()), round((x.drop(A).real == 'yes').mean(), 3)))
S = pd.DataFrame(rows, columns=['batch', 'ok', 'real_miss', 'yes_share']); S.to_csv('score_ext.csv', index=False); d = S[S.ok]
print(f'{len(d)} of 82 done and checked; not passing: {list(S.batch[~S.ok])}')
if len(d): print('anchor misses', d.real_miss.value_counts().sort_index().to_dict(), '| 3+:', list(d.batch[d.real_miss >= 3]), '| yes share mean', round(d.yes_share.mean(), 3), 'range', d.yes_share.min(), d.yes_share.max())
