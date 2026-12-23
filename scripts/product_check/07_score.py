"""Progress and drift: each finished batch passes the check, and its answers on the 12 anchor rows are compared with the pilot answer (real/kind)."""
import subprocess, sys
from pathlib import Path
import pandas as pd
D = Path('../../ai_coders/product_check'); A = pd.read_csv('anchors.csv', dtype=str).set_index('item_id')
rows = []
MAJ = None
if '--majority' in sys.argv:
    fs = sorted((D / 'claude').glob('pc_*.csv')); al = []
    for f in fs:
        try: al.append(pd.read_csv(f, dtype=str, keep_default_na=False).set_index('item_id').reindex(A.index).real)
        except Exception: pass
    MAJ = pd.concat(al, axis=1).mode(axis=1)[0]
for f in sorted((D / 'claude').glob('pc_*.csv')):
    inp = D / 'input' / f.name
    ok = subprocess.run(['/usr/local/bin/python3', '-I', str(D / 'check.py'), str(inp), str(f)], capture_output=True, text=True).stdout.startswith('OK')
    x = pd.read_csv(f, dtype=str, keep_default_na=False).set_index('item_id') if ok else None
    if x is None: rows.append((f.stem, False, None, None, None)); continue
    a = x.loc[A.index]; got = a.real + '/' + a.kind; miss = int((got != A.ans).sum()); real_miss = int((a.real != A.ans.str.split('/').str[0]).sum())
    if MAJ is not None: real_miss = int((a.real != MAJ.reindex(a.index)).sum())     # against the majority of all finished batches (pilot answers were made with the first prompt)
    own = x.drop(A.index); rows.append((f.stem, True, miss, real_miss, round((own.real == 'yes').mean(), 3)))
S = pd.DataFrame(rows, columns=['batch', 'ok', 'anchor_miss', 'anchor_real_miss', 'yes_share']); S.to_csv('score.csv', index=False)
done = S[S.ok]; print(f'{len(done)} of 505 batches done and checked; failed check: {list(S.batch[~S.ok])}')
if len(done):
    print('anchor misses (real/kind) per batch:', done.anchor_miss.value_counts().sort_index().to_dict(), '| real misses:', done.anchor_real_miss.value_counts().sort_index().to_dict())
    print('batches with 3+ real misses:', list(done.batch[done.anchor_real_miss >= 3])); print('yes share of own rows: mean', round(done.yes_share.mean(), 3), 'range', done.yes_share.min(), '-', done.yes_share.max())
    if '--anchors' in sys.argv:
        al = pd.concat([pd.read_csv(D / 'claude' / f'{b}.csv', dtype=str, keep_default_na=False).set_index('item_id').loc[A.index].assign(b=b) for b in done.batch])
        al['got'] = al.real + '/' + al.kind; print(al.groupby(level=0).got.value_counts().unstack(fill_value=0).join(A.ans).to_string())
