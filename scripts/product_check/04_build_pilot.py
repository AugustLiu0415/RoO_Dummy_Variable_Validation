"""Three pilot batches: P1 = groups on which earlier batches contradicted each other, P2 = random pairs of the pool, P3 = random pairs of the same kind of claim outside the pool."""
import pandas as pd
P = pd.read_pickle('pool.pkl'); D = '../../ai_coders/product_check/'
pool = P[P['pool']]
pick = lambda m, n: pool[m].sample(min(n, int(m.sum())), random_state=11)
g = [pick(pool.i4.isin(['9101', '9102']) & (pool.oc == 84), 45), pick((pool.i4 == '9105') & pool.oc.between(84, 90), 35), pick(pool.i.eq('940520'), 35), pick(pool.i4 == '8415', 50), pick(pool.i4 == '9114', 45),
     pick(pool.i4 == '9609', 30), pick(pool.i4.isin(['8423', '8428']), 40), pick(pool.i4 == '9607', 30), pick(pool.i4.isin(['9601', '9602', '9606']), 35), pick(pool.q4, 30), pick(pool.o == '970600', 25)]
P1 = pd.concat(g); P1 = P1[~P1.index.duplicated()]
P2 = pool.drop(P1.index).sample(400, random_state=12)
P3 = P[P.outside_component].sample(400, random_state=13)
for k, d in (('P1', P1), ('P2', P2), ('P3', P3)):
    d = d.sort_values(['i4', 'o4', 'i', 'o']).reset_index()
    x = pd.DataFrame({'item_id': d.item_id, 'input_hs6': d.i, 'input_description': d.input_description, 'output_hs6': d.o, 'output_description': d.output_description, 'note_1': d.claim_reason, 'note_2': d.reason})
    x.to_csv(f'{D}pilot_input/{k}.csv', index=False); print(k, len(x), x.isna().sum().sum())
