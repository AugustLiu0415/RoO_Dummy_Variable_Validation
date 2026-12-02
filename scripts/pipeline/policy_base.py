"""Policy functions of PTA_2_5/_work/09_apply_policy.py (decisions of 2026-10-19), for Round 1: apply, fish_policy, family, synthetic, textile_rule,
finish. Changes of 2026-11-04: SEA includes 0308 (and 0309); FARMED_MAYBE and the feed sets are passed per vintage; finish() computes DV_excl_remelt with
the definition of 3 November and drops DV_strict and DV_max (not computed since 1 November).
"""
import numpy as np
import pandas as pd

from conventions import claims
from textile import FAMILY, code_pair

SEA = ('0301', '0302', '0303', '0304', '0305', '0306', '0307', '0308', '0309', '1604', '1605', '2301')   # fish and other seafood (0308 from HS2012, 0309 from HS2022)
UNC_A = {'T_FORWARD_OTHER_FIBRE', 'T_WASTE_OTHER_FIBRE_MINOR'}     # audit group A: minor constituents in yarn/fabric
RULE_C_D = {'T_THREAD_TO_YARN': 'P_AUD_C', 'T_ACCESSORY_TO_GARMENT': 'P_AUD_D'}
FARMED_MAYBE = {'030611', '030621'}   # rock lobster (HS2002 codes): farmed on trash fish in parts of ASEAN, outside the feed convention


def apply(df, mask, pid, **vals):
    """set values on rows in mask that change; record the policy id; return (rows whose DV changed, rows)"""
    m = mask.copy()
    before = df.loc[m, 'DV'].copy()
    for k, v in vals.items():
        df.loc[m, k] = v if not isinstance(v, pd.Series) else v[m]
    df.loc[m, 'policy'] = np.where(df.loc[m, 'policy'] == '', pid, df.loc[m, 'policy'] + ';' + pid)
    return int((before != df.loc[m, 'DV']).sum()), int(m.sum())


def fish_policy(df, mask, feed_in, farmed, farmed_maybe=FARMED_MAYBE):
    """Prof. Zhang, 2026-10-19: different fish species are 0 unless the input could feed the output. Sibling pairs of seafood become feed (1) when the
    input is a feed-grade good and the output a farmed carnivore under the ASEAN-Japan feed convention, 1 with uncertain for rock lobster, and 0 (step 3) otherwise."""
    sea = mask & df.input_hs6.str[:4].isin(SEA) & df.output_hs6.str[:4].isin(SEA) & (df.route == 'sibling_intermediate')
    fin = df.input_hs6.isin(feed_in)
    out = {'P_FISH_feed': apply(df, sea & fin & df.output_hs6.isin(farmed), 'P_FISH', DV=1, uncertain=0, route='feed', step=''),
           'P_FISH_maybe': apply(df, sea & fin & df.output_hs6.isin(farmed_maybe), 'P_FISH', DV=1, uncertain=1, route='feed', step='')}
    out['P_FISH_0'] = apply(df, sea & (df.route == 'sibling_intermediate'), 'P_FISH', DV=0, uncertain=0, route='none', step='3')
    return out


def family(code):
    """same-material families of intermediate goods (decision 1-1), used for audit group B"""
    x = code.str[:4].astype(int)
    ch = code.str[:2]
    glass = {7001, 7002, 7003, 7004, 7005, 7006, 7011, 7014, 7015, 7016, 7018, 7019}
    return np.select([x.between(4801, 4813), x.between(7206, 7229), x.isin(glass), x.between(2302, 2308),
                      ch.isin(['74', '75', '76', '78', '79', '80'])],
                     ['paper', 'steel', 'glass', 'feed residues', 'metal ch' + ch], '')


def synthetic(f):
    return f == 'syn' or FAMILY.get(f) == 'syn'


class _Rows:
    """dict-of-rows wrapper with the .loc[code].attr access code_pair uses (fast)"""
    def __init__(self, d):
        self.d = d
        self.loc = self

    def __getitem__(self, c):
        return pd.Series(self.d[c], name=c)


def textile_rule(pairs, A):
    """textile rule (dv, route, step, rule id) for (input, output) pairs with both codes in chapters 50-63"""
    out, R, idx = {}, _Rows(A.to_dict('index')), set(A.index)
    for a, b in pairs:
        if a in idx and b in idx and a != b and (a, b) not in out:
            r = code_pair(a, b, R)
            out[(a, b)] = (r[0], r[2], r[3], r[4])
    return out


def finish(df):
    """integer codes, and DV_excl_remelt (Prof. Zhang, 3 November): 0 only where the pair is 1 by remelting alone, that is route recycle_direct and no coder who
    coded it 1 named another route, including pairs set to 1 by the remelting levels when both coders coded 0; otherwise = DV. Exact copies keep the master value."""
    df['DV'] = df.DV.astype(int)
    df['uncertain'] = df.uncertain.astype(int)
    cl = pd.Series(claims(df), index=df.index)
    alone = (df.route == 'recycle_direct') & cl.map(lambda s: s <= {'recycle_direct'})
    v = np.where(alone, 0, df.DV)
    if 'DV_excl_remelt' in df and 'source' in df:
        copy = df.source == 'exact_copy'
        v = np.where(copy, pd.to_numeric(df.DV_excl_remelt, errors='coerce').fillna(df.DV), v)
    df['DV_excl_remelt'] = np.asarray(v, dtype=int)
    return df
