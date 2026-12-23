"""Pool of the re-judgement of 2026-12-21: option A pairs (certain 1 today) that one of the six answers can touch. Writes pool.pkl (this folder) only.
Settled by rule, not judged: antiques and collectors' pieces (9705, 9706) -> ch. 84-90 (5 (2) C); paint brushes and rollers (960340) -> ch. 84-90 (6 (1) B)."""
import glob, re
import pandas as pd
R = '<ROO_PROJECT>/Dummy_Variable/PTA_Run4/'
K = pd.read_pickle('<SCRATCH>/K1221.pkl')
A = K[K.A].copy()
h = lambda p: A.reason.str.contains(p, case=False, regex=True)
weak = h(r'conceivabl|could be|can be|could |possible|might|low bar|weak|thin|generous')
real = h(r'real product|exist|known|standard|commonly|typical|routine|are sold|is sold|widely|usually|normally|commercial|established|fitted with|have built-in|built-in|integrated')
both = A.i.str[:2].astype(int).between(84, 97) & A.oc.between(84, 97)
comp = (A.claim_route == 'component') & both
A['uncited'] = ~A.q1 & comp & weak & ~real
A['rule'] = ''
A.loc[A.q5b, 'rule'] = 'old_piece'; A.loc[A.q6a, 'rule'] = 'hand_tool'
flag = A.q1 | A.uncited | A.q2 | A.q2_text | A.q3 | A.q4 | A.q5a_all | A.q6a_all | A.q6b
A['pool'] = flag & (A.rule == '')
A['outside_component'] = ~flag & comp          # same kind of claim, wording not flagged: only sampled
print('option A', len(A), '| settled by rule', int((A.rule != '').sum()), '| to judge', int(A['pool'].sum()), '| outside, same kind of claim', int(A.outside_component.sum()))
o = A[A.outside_component]; w, r = weak[o.index], real[o.index]
print('outside: weak and real wording', int((w & r).sum()), 'real only', int((r & ~w).sum()), 'neither', int((~r & ~w).sum()))
print('distinct codes pairs in pool', A[A['pool']].drop_duplicates(['i', 'o']).shape[0], '| hs4 input headings', A[A['pool']].i4.nunique())
inp = pd.concat([pd.read_csv(f, dtype=str, usecols=['item_id', 'input_description', 'output_description']) for f in glob.glob(R + 'ai_coders/screen_a1/input/screen_batch_*.csv')]).set_index('item_id')
A = A.join(inp)
A = A[['vintage', 'i', 'o', 'i4', 'o4', 'oc', 'n', 'batch', 'claim_route', 'claim_reason', 'reason', 'input_description', 'output_description', 'q1', 'uncited', 'q2', 'q2_text', 'q3', 'q4', 'q5a', 'q5a_all', 'q5b', 'q6a', 'q6a_all', 'q6b', 'rule', 'pool', 'outside_component']]
A.to_pickle('pool.pkl')
