"""Workflow steps 2 and 7 for the HS2002 pairs of a Round 1 run: exact copies, textile rules, AI-coder queue.

For every unique HS2002 pair in intake/master_pairs.csv (a record whose two codes are unchanged or renumbered relative to HS2002):
  7(a) the pair is coded in the master (PTA 1-10, PTA 11-15, earlier runs; config.load_coded_master) -> copy DV, DV_excl_remelt, uncertain,
       uncertain_reason, route, step, locked, policy and the AI coders' codes; source = exact_copy. Asserted identical pair by pair.
  7(e) both codes in chapters 50-63 -> textile rules (textile.py); source = rule_textile. Rules in UNCERTAIN_RULES give DV 1, uncertain 1.
  7(c) every other pair -> the two AI coders (queue ai_units). The model bands are not used to code pairs in Round 1, and the ML probability of earlier batches is no
       longer computed (it is not a final column of Round 1).
Self-records never reach this file (01_intake.py; locked at 1 in 09). Output: _work/coded/master_coded_stage2.csv, stage2.json.

Run: /usr/local/bin/python3 -I _work/02_copy_and_rules.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import CODED, INTAKE, FastRows, assert_refinalised, load_coded_master, vintage_rule_data  # noqa: E402
from textile import UNCERTAIN_RULES, code_pair  # noqa: E402

COPY = ['DV', 'DV_excl_remelt', 'uncertain', 'uncertain_reason', 'route', 'step', 'locked', 'policy', 'copy_from', 'copy_origin', 'dv_ai1', 'dv_ai2', 'why_ai1', 'why_ai2']


def stage2(df, M):
    """copies, textile rules and the queue on a table of HS2002 pairs"""
    M = M.astype(str).set_index(['input_hs6', 'output_hs6'])
    key = pd.MultiIndex.from_arrays([df.input_hs6, df.output_hs6])
    exact = key.isin(M.index)
    C = M.reindex(key)[COPY]
    for c in COPY:
        df[c] = pd.Series(C[c].values, index=df.index).where(exact, '')
    df['source'] = np.where(exact, 'exact_copy', '')
    df['rule_id'], df['queue'] = '', ''
    assert (df.input_hs6 != df.output_hs6).all(), 'a self-pair in the pair table'
    T, A = vintage_rule_data('HS2002')
    tex = ~exact & df.input_hs6.isin(A.index) & df.output_hs6.isin(A.index)
    R = FastRows(A)
    res = [code_pair(a, b, R) for a, b in zip(df.input_hs6[tex], df.output_hs6[tex])]
    r = pd.DataFrame(res, columns=['dv', 'dv_strict', 'route', 'step', 'rule'], index=df.index[tex])
    unc = r.rule.isin(UNCERTAIN_RULES).astype(int)
    df.loc[tex, 'DV'] = r.dv.astype(int).values
    df.loc[tex, 'uncertain'] = (unc * r.dv.astype(int)).values
    df.loc[tex, 'route'] = r.route.values
    df.loc[tex, 'step'] = r.step.map(lambda x: '' if x is None or pd.isna(x) else int(x)).values
    df.loc[tex, 'locked'] = (r.route == 'same_good').astype(int).values
    df.loc[tex, 'rule_id'] = r.rule.values
    df.loc[tex, 'source'] = 'rule_textile'
    df.loc[df.source == '', 'queue'] = 'ai_units'
    return df, exact


def main():
    assert_refinalised()
    CODED.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(INTAKE / 'master_pairs.csv', dtype=str, keep_default_na=False)
    M = load_coded_master()
    df, exact = stage2(df, M)
    # copies equal the master pair by pair
    m = M.set_index(['input_hs6', 'output_hs6']).loc[list(zip(df.input_hs6[exact], df.output_hs6[exact]))]
    for c in ('DV', 'uncertain', 'route', 'DV_excl_remelt'):
        assert (df.loc[exact, c].astype(str).values == m[c].astype(str).values).all(), f'copies differ in {c}'
    df.to_csv(CODED / 'master_coded_stage2.csv', index=False)
    rt, q = df[df.source == 'rule_textile'], df[df.queue == 'ai_units']
    summary = {'master_pairs': len(df), 'source': df.source.replace('', 'ai_units (pending)').value_counts().to_dict(),
               'exact_copy_from': df.copy_from[exact].value_counts().to_dict(),
               'textile_rules': {'pairs': len(rt), 'DV1': int(pd.to_numeric(rt.DV).sum()), 'uncertain': int(pd.to_numeric(rt.uncertain).sum()),
                                 'by_rule': rt.rule_id.value_counts().to_dict()},
               'ai_units_queue': {'pairs': len(q), 'heading_pairs': int(q.groupby([q.input_hs6.str[:4], q.output_hs6.str[:4]]).ngroups)}}
    json.dump(summary, open(CODED / 'stage2.json', 'w'), indent=1, default=int)
    print(json.dumps(summary, indent=1, default=int))


if __name__ == '__main__':
    main()
