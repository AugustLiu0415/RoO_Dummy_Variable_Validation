"""Which screened pairs each of the six answers of 2026-12-21 touches. Counts only: writes to this folder, changes no coding file."""
import glob, re
import pandas as pd
R = '<ROO_PROJECT>/Dummy_Variable/PTA_Run4/'
K = pd.read_csv(R + '_work/coded/screen_key.csv', dtype=str).set_index('item_id')
C = pd.concat([pd.read_csv(f, dtype=str).assign(batch=int(re.search(r'_(\d+)\.csv$', f).group(1))) for f in glob.glob(R + 'ai_coders/screen_a1/claude/screen_batch_*.csv')]).set_index('item_id')
I = pd.concat([pd.read_csv(f, dtype=str, usecols=['item_id', 'claim_route', 'claim_reason']) for f in glob.glob(R + 'ai_coders/screen_a1/input/screen_batch_*.csv')]).set_index('item_id')
K = K.join(C[['verdict', 'step', 'reason', 'batch']]).join(I)
assert len(K) == 780936 and K.verdict.notna().all()
K['reason'] = K.reason.fillna(''); K['claim_reason'] = K.claim_reason.fillna(''); K['n'] = K.n_records.astype(int)
K['i'], K['o'] = K.input_hs6.str.zfill(6), K.output_hs6.str.zfill(6)
K['i4'], K['o4'], K['oc'] = K.i.str[:4], K.o.str[:4], K.o.str[:2].astype(int)
K['valid'] = K.verdict == 'valid'
K['A'] = K.valid & (K.dv_ai1 == '0') & (K.dv_ai2 == '1')          # certain 1 today through option A
mach = K.oc.between(84, 90)
has = lambda p, c='reason': K[c].str.contains(p, case=False, regex=True)
K['q1'] = has(r'conceivabl|I\.9 ?#?\(?4\b|convention 4\b|conv\.? ?4\b|I\.9 \(4\)')
K['q2'] = (K.i4.isin(['9601', '9602']) & mach) | ((K.i4 == '9606') & (K.i != '960610'))
K['q2_text'] = has(r'\bknobs?\b|\bhandles?\b|\bgrips?\b|\binlays?\b|\btrims?\b|\bbuttons?\b')
K['q3'] = K.i4.isin(['9114', '9609']) & mach
K['q4'] = has(r'I\.10 ?#? ?8\b|\brefit')
K['q5a'] = (K.o == '970600') & (has(r'100 years|hundred years|century|ages? into|by ageing|by aging|over 100') )
K['q5a_all'] = K.o == '970600'
K['q5b'] = K.i4.isin(['9705', '9706']) & mach
K['q6a'] = (K.i == '960340') & mach
K['q6a_all'] = K.i.isin(['960310', '960321', '960329', '960330', '960340']) & mach
K['q6b'] = (K.i4 == '9607') & mach
K['q6b_text'] = K.q6b & (has(r'cover|case|bag|pouch') | has(r'cover|case|bag|pouch', 'claim_reason'))
rows = []
for q in [c for c in K.columns if re.match(r'q\d', c)]:
    d = K[K[q]]; rows.append((q, len(d), int(d.valid.sum()), int(d.A.sum()), int(d.n[d.A].sum()), int((~d.valid).sum())))
print(pd.DataFrame(rows, columns=['set', 'pairs', 'valid', 'certain_now(A)', 'records', 'invalid']).to_string(index=False))
print('A pairs', int(K.A.sum()), 'records', int(K.n[K.A].sum()))
K.to_pickle('<SCRATCH>/K1221.pkl')
