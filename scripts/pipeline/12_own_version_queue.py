"""Own-vintage pairs of a Round 1 run (Prof. Zhang, 2026-11-02 and 3 November): a record with a changed code is coded on the agreement's own codes and descriptions.

For every unique own pair in intake/own_pairs.csv (key hs_vintage, input_hs6, output_hs6):
  7(a) the same pair in the same vintage is in the own-vintage master (TUR_SGP HS2012 pairs, PTA 11-15, earlier runs; config.load_own_master) -> exact copy, excluded from the
       coder queue, asserted identical pair by pair. (Implemented 2026-11-04; PTA 11-15 only asserted there were none.)
  7(e) both codes in chapters 50-63 -> textile rules, attributes read through config.vintage_rule_data (each vintage's texts; HS2017 and HS2022 read the HS2012 wording).
  7(c) every other pair -> the two AI coders (queue ai_units).
The coder files themselves are built with the HS2002 queue by 05_build_coder_inputs.py, in one input folder. Output: _work/coded/own_stage2.csv, own_stage2.json.

Run: /usr/local/bin/python3 -I _work/12_own_version_queue.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import CODED, INTAKE, FastRows, assert_refinalised, load_own_master, vintage_rule_data  # noqa: E402
from textile import UNCERTAIN_RULES, code_pair  # noqa: E402

COPY = ['DV', 'DV_excl_remelt', 'uncertain', 'uncertain_reason', 'route', 'step', 'locked', 'policy', 'copy_from', 'copy_origin', 'dv_ai1', 'dv_ai2', 'why_ai1', 'why_ai2']


def own_stage2(Q, M):
    """copies, textile rules and queue on a table of own pairs"""
    M = M.astype(str).set_index(['hs_vintage', 'input_hs6', 'output_hs6'])
    key = pd.MultiIndex.from_arrays([Q.hs_vintage, Q.input_hs6, Q.output_hs6])
    exact = key.isin(M.index)
    C = M.reindex(key)[COPY]
    for c in COPY:
        Q[c] = pd.Series(C[c].values, index=Q.index).where(exact, '')
    Q['source'] = np.where(exact, 'exact_copy', '')
    Q['rule_id'], Q['queue'] = '', ''
    for v in sorted(Q.hs_vintage.unique()):
        T, A = vintage_rule_data(v)
        tex = (Q.hs_vintage == v) & ~exact & Q.input_hs6.isin(A.index) & Q.output_hs6.isin(A.index)
        if not tex.any():
            continue
        R = FastRows(A)
        res = [code_pair(a, b, R) for a, b in zip(Q.input_hs6[tex], Q.output_hs6[tex])]
        r = pd.DataFrame(res, columns=['dv', 'dv_strict', 'route', 'step', 'rule'], index=Q.index[tex])
        unc = r.rule.isin(UNCERTAIN_RULES).astype(int)
        Q.loc[tex, 'DV'] = r.dv.astype(int).values
        Q.loc[tex, 'uncertain'] = (unc * r.dv.astype(int)).values
        Q.loc[tex, 'route'] = r.route.values
        Q.loc[tex, 'step'] = r.step.map(lambda x: '' if x is None or pd.isna(x) else int(x)).values
        Q.loc[tex, 'locked'] = (r.route == 'same_good').astype(int).values
        Q.loc[tex, 'rule_id'] = r.rule.values
        Q.loc[tex, 'source'] = 'rule_textile'
    Q.loc[Q.source == '', 'queue'] = 'ai_units'
    return Q, exact


def main():
    assert_refinalised()
    CODED.mkdir(parents=True, exist_ok=True)
    Q = pd.read_csv(INTAKE / 'own_pairs.csv', dtype=str, keep_default_na=False).drop(columns='records', errors='ignore')
    M = load_own_master()
    Q, exact = own_stage2(Q, M)
    m = M.set_index(['hs_vintage', 'input_hs6', 'output_hs6']).loc[list(zip(Q.hs_vintage[exact], Q.input_hs6[exact], Q.output_hs6[exact]))]
    for c in ('DV', 'uncertain', 'route', 'DV_excl_remelt'):
        assert (Q.loc[exact, c].astype(str).values == m[c].astype(str).values).all(), f'own copies differ in {c}'
    Q.to_csv(CODED / 'own_stage2.csv', index=False)
    rt, q = Q[Q.source == 'rule_textile'], Q[Q.queue == 'ai_units']
    info = {'own_pairs': len(Q), 'by_vintage': Q.hs_vintage.value_counts().to_dict(), 'source': Q.source.replace('', 'ai_units (pending)').value_counts().to_dict(),
            'exact_copy_from': Q.copy_from[exact].value_counts().to_dict(),
            'textile_rules': {'pairs': len(rt), 'by_rule': rt.rule_id.value_counts().to_dict()},
            'ai_units_queue': {'pairs': len(q), 'units': int(q.groupby(['hs_vintage', q.input_hs6.str[:4], q.output_hs6.str[:4]]).ngroups)}}
    json.dump(info, open(CODED / 'own_stage2.json', 'w'), indent=1, default=int)
    print(json.dumps(info, indent=1, default=int))


if __name__ == '__main__':
    main()
