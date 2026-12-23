"""Agreement of the independent pilot judges, on `real`, on `kind` and on the outcome (certain or not) that the six answers give."""
import itertools, sys
from pathlib import Path
import pandas as pd
D = Path('../../ai_coders/product_check'); OUT = sys.argv[1] if len(sys.argv) > 1 else 'pilot_out'
def certain(real, kind, cover=False):
    ok = (real == 'yes') & kind.isin(['plain'] + (['cover'] if cover else []))
    return ok | (kind == 'refit_same')
def kappa(a, b):
    po = (a == b).mean(); pe = sum((a == v).mean() * (b == v).mean() for v in set(a) | set(b)); return (po - pe) / (1 - pe) if pe < 1 else float('nan')
for p in ('P1', 'P2', 'P3'):
    I = pd.read_csv(D / f'pilot_input/{p}.csv', dtype=str).set_index('item_id')
    J = {f.stem[-1]: pd.read_csv(f, dtype=str).set_index('item_id') for f in sorted((D / OUT).glob(f'{p}_?.csv'))}
    if not J: continue
    C = pd.DataFrame({j: certain(d.real, d.kind) for j, d in J.items()}); Rl = pd.DataFrame({j: d.real for j, d in J.items()}); Kd = pd.DataFrame({j: d.kind for j, d in J.items()})
    print(f'=== {p}: certain share', C.mean().round(3).to_dict(), '| yes share', (Rl == 'yes').mean().round(3).to_dict())
    for a, b in itertools.combinations(J, 2):
        print(f'  {a}-{b}: real agree {(Rl[a] == Rl[b]).mean():.3f} kappa {kappa(Rl[a], Rl[b]):.2f} | kind agree {(Kd[a] == Kd[b]).mean():.3f} | outcome agree {(C[a] == C[b]).mean():.3f} kappa {kappa(C[a], C[b]):.2f}')
    print('  unanimous outcome', round((C.nunique(axis=1) == 1).mean(), 3)); print('  kinds', {j: d.kind.value_counts().to_dict() for j, d in J.items()})
    X = I.join(pd.DataFrame({f'r_{j}': d.real + '/' + d.kind + ': ' + d['product'] for j, d in J.items()})); X['split'] = C.nunique(axis=1) > 1; X['i4'] = X.input_hs6.str[:4]
    t = X.groupby('i4').agg(n=('split', 'size'), split=('split', 'sum')); t['yes'] = [(Rl.loc[X.index[X.i4 == k]] == 'yes').mean().mean().round(2) for k in t.index]
    print('  most split headings', t[t.split > 0].sort_values('split', ascending=False).head(12).to_dict('index'))
    X.to_pickle(f'pilot_{p}_{OUT}.pkl')
