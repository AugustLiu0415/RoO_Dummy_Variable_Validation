"""Tests of the decisions of 3-4 November on the document's own examples (conventions.py, policy_base.py). No project data is written.
Run: /usr/local/bin/python3 -I _work/tests_conventions.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import conventions as CV  # noqa: E402
import policy_base as PB  # noqa: E402

REM, FWD, ZERO, FEED = ('1', 'recycle_direct', 'possible'), ('1', 'forward', 'known'), ('0', 'none', ''), ('1', 'feed', 'possible')
# name, vintage, input, output, coder 1, coder 2, mainly status, expected (DV, uncertain, route, DV_excl_remelt, policy contains)
CASES = [
    ('dolls: both no, one coder remelts, the other 0', 'HS2002', '950210', '730431', REM, ZERO, 'no', (0, 0, 'none', 0, 'P_MM0')),
    ('both no, both remelt', 'HS2002', '950210', '730431', REM, REM, 'no', (0, 0, 'none', 0, 'P_MM0')),
    ('both no, other coder names forward: follows that route', 'HS2002', '902300', '730431', REM, FWD, 'no', (1, 1, 'forward', 1, 'P_MM_other')),
    ('both no, no remelting claim: nothing changes', 'HS2002', '950210', '730431', FWD, ZERO, 'no', (1, 1, 'forward', 1, '')),
    ('tractor: both yes, both remelt: second level', 'HS2002', '870110', '730421', REM, REM, 'yes', (1, 1, 'recycle_direct', 0, 'P_Q3E_other')),
    ('tractor: both yes, one remelts, one 0', 'HS2002', '870110', '730421', REM, ZERO, 'yes', (1, 1, 'recycle_direct', 0, 'P_Q3E_other')),
    ('both yes, both coded 0: the levels by rule', 'HS2002', '870110', '730421', ZERO, ZERO, 'yes', (1, 1, 'recycle_direct', 0, 'P_Q3E_other')),
    ('both yes, output a primary form: own upstream form', 'HS2002', '870110', '720610', ZERO, ZERO, 'yes', (1, 0, 'recycle_direct', 0, 'P_Q3E_own')),
    ('both yes, coder 2 names another route: DV_excl_remelt keeps DV', 'HS2002', '870110', '730421', FWD, ZERO, 'yes', (1, 1, 'forward', 1, '')),
    ('split, both coded 0: one-sided 1', 'HS2002', '950300', '730431', ZERO, ZERO, 'split', (1, 1, 'recycle_direct', 0, 'P_MM_split')),
    ('split, one remelts', 'HS2002', '950300', '730431', REM, ZERO, 'split', (1, 1, 'recycle_direct', 0, 'P_MM_split')),
    ('aluminium doors -> unwrought aluminium: by rule, certain', 'HS2002', '761010', '760110', REM, ZERO, '', (1, 0, 'recycle_direct', 0, 'P_Q3E_own')),
    ('steel stove -> sheet piling: metal article to semi-finished, by rule, uncertain', 'HS2002', '732111', '730110', REM, ZERO, '', (1, 1, 'recycle_direct', 0, 'P_Q3E_other')),
    ('passenger car -> truck body: finished product', 'HS2002', '870323', '870790', REM, ZERO, '', (0, 0, 'none', 0, 'P_Q3E_0')),
    ('steel wire netting -> tube fittings: convention 2 wins', 'HS2002', '731441', '730711', REM, ZERO, '', (1, 1, 'sibling_intermediate', 1, 'P_Q2C')),
    ('rails -> tube fittings: made into a finished product', 'HS2002', '730210', '730711', REM, ZERO, '', (0, 0, 'none', 0, 'P_Q3E_0')),
    ('live cattle -> live fowls', 'HS2002', '010290', '010594', FEED, ZERO, '', (0, 0, 'none', 0, 'P_LIVE0')),
    ('other meat -> frozen boneless beef', 'HS2002', '020890', '020230', FEED, ZERO, '', (1, 1, 'feed', 1, 'P_MEAT1')),
    ('T-shirt -> shirt: refit claim (pairs coded before 3 Nov)', 'HS2002', '610910', '620520', ('1', 'forward', 'possible'), ZERO, '', (0, 0, 'none', 0, 'P_REFIT0')),
    ('motorcycle -> other engine size: refit claim (pairs coded before 3 Nov)', 'HS2002', '871120', '871130', ('1', 'forward', 'possible'), ('1', 'forward', 'possible'), '', (0, 0, 'none', 0, 'P_REFIT0')),
    ('fishing vessel -> patrol vessel: true refit (pairs coded before 3 Nov)', 'HS2002', '890200', '890690', ('1', 'forward', 'known'), ZERO, '', (1, 1, 'forward', 1, 'P_REFIT1')),
    ('a run: the coders applied I.10 #8, a refit claim stands', 'HS2002', '871120', '871130', ('1', 'forward', 'possible'), ('1', 'forward', 'possible'), '', (1, 1, 'forward', 1, '')),
    ('HS2012: lead tubes now in 7806: semi-finished, not a finished product', 'HS2012', '780110', '780600', REM, ZERO, '', (1, 1, 'recycle_direct', 0, 'P_Q3E')),
    ('HS2002: 7806 stays an article: semi-finished lead tube -> 7806 is made into a finished product, as rails -> fittings', 'HS2002', '780500', '780600', REM, ZERO, '', (0, 0, 'none', 0, 'P_Q3E_0')),
]


fails = 0
for case in CASES:
    name, v, a, b, c1, c2, mm, exp = case
    T, A = C.vintage_rule_data(v)
    agree = c1[0] == c2[0]
    dv = int(c1[0]) if agree else 1
    route = c1[1] if (agree or c1[0] == '1') else c2[1]
    unc = int(not agree or 'possible' in (c1[2], c2[2]))
    F = pd.DataFrame([dict(master_id=f'{v}|{a}>{b}', input_hs6=a, output_hs6=b, DV=dv, uncertain=unc, route=route, step='' if dv else '3', locked=0, policy='', source='ai_units',
                           dv_ai1=c1[0], route_ai1=c1[1], step_ai1='' if c1[0] == '1' else '3', basis_ai1=c1[2], reason_ai1='Cut down and re-sewn or converted into the other good.' if c1[1] == 'forward' else 'x', why_ai1='Cut down and re-sewn or converted into the other good.' if c1[1] == 'forward' else 'x',
                           dv_ai2=c2[0], route_ai2=c2[1], step_ai2='' if c2[0] == '1' else '3', basis_ai2=c2[2], reason_ai2='Cut down and re-sewn or converted into the other good.' if c2[1] == 'forward' else 'x', why_ai2='Cut down and re-sewn or converted into the other good.' if c2[1] == 'forward' else 'x')])
    if a.startswith('87') and b == '730421' and c1[1] == 'forward':     # a real other route, no refit wording
        F['why_ai1'] = F['reason_ai1'] = 'A tractor frame is a component here.'
    if a == '902300':
        F['why_ai2'] = F['reason_ai2'] = 'A specific forward use is named here.'
    if mm:
        MM = pd.DataFrame([{'hs_vintage': v, 'input_hs6': a, 'material': CV.material_name(b, T, v), 'status': mm, 'yes_reason': 'yes', 'no_reason': 'no'}])
    else:
        MM = pd.DataFrame(columns=['hs_vintage', 'input_hs6', 'material', 'status', 'yes_reason', 'no_reason'])
    CV.apply_conventions(F, pd.Series([True]), T, A, PB.apply, v, MM, require_mm=False, legacy_refit=name.endswith('(pairs coded before 3 Nov)'))
    F = PB.finish(F)
    r = F.iloc[0]
    got = (int(r.DV), int(r.uncertain), r.route, int(r.DV_excl_remelt))
    ok = got == exp[:4] and exp[4] in r.policy
    fails += not ok
    print(('ok  ' if ok else 'FAIL'), name, '->', got, r.policy, '' if ok else f'expected {exp}')
# rescue exclusions: the convention's own examples are not reopened
x = CV.rescue_excluded(pd.Series(['950210', '392010', '610910', '871120', '850440']), pd.Series(['730431', '392061', '620520', '871130', '730431']))
assert x.tolist() == [True, True, True, True, False], x.tolist()
print('rescue exclusions ok')
print('FAILED' if fails else 'all passed', fails)
sys.exit(1 if fails else 0)
