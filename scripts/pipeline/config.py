"""Shared paths and helpers of a Round 1 run (PTA 11-121, workflow of 2026-11-04). Each run folder (PTA_Run1, PTA_Run2, PTA_Run3)
holds its own copy of _work/; the run is told from the folder name and its agreement list from run_lists.json.

Copy master (workflow step 7a), HS2002 pairs: PTA 1-10 (ASEAN-Japan labels of 2026-10-19, PTA_2_5 master, the pairs PTA 6-10 coded
anew), PTA 11-15 (final/master_coded_final.csv) and every earlier run. Own-vintage pairs: PTA_6_10/final/concord_coded_final.csv
(TUR_SGP, all HS2012, no hs_vintage column), PTA_11_15/final/own_version_coded_final.csv (holds the concord pairs too) and every
earlier run. Copies equal the master pair by pair (asserted); PTA 1-10 codes are never re-judged.
The rule modules (textile.py, conventions.py, policy_base.py, dta_old.py) live in this folder: they started as copies of PTA_2_5/_work and
were changed for Round 1 (see README_step log), so PTA 1-15 can still be reproduced from the untouched originals.
"""
import json
import os
import re
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent                                   # Dummy_Variable/PTA_RunN
DVF = HERE.parents[1]                                # Dummy_Variable
PROJECT = HERE.parents[2]                            # RoO_Project
RUN = BASE.name
RUN_NO = int(RUN.replace('PTA_Run', ''))
if os.environ.get('ROO_TEST_DV'):                    # dry run of the pipeline in a scratch folder: reads the real project, writes only its own folder
    DVF = Path(os.environ['ROO_TEST_DV'])
    PROJECT = DVF.parent
RUN1 = DVF / 'PTA_Run1'
RAW = PROJECT / 'Original Data/All_RoO'
P25, P610, P1115 = DVF / 'PTA_2_5', DVF / 'PTA_6_10', DVF / 'PTA_11_15'
EARLIER_RUNS = [DVF / f'PTA_Run{k}' for k in range(1, RUN_NO) if (DVF / f'PTA_Run{k}/final/master_coded_final.csv').exists() or not os.environ.get('ROO_TEST_DV')]
ML = PROJECT / 'Data_Validation_Through_Machine_Learning'
REF = PROJECT / 'RoO_Step0/reference_hs'
UN_DIR = RUN1 / '_work/concordance'                  # UN_<vintage>_to_HS2002_correlation.csv, H0.json
sys.path.insert(0, str(HERE))

RUN_LISTS = json.load(open(RUN1 / '_work/run_lists.json'))
PTAS = os.environ['ROO_TEST_PTAS'].split(',') if os.environ.get('ROO_TEST_PTAS') else RUN_LISTS.get(RUN, [])
DATE = RUN_LISTS.get('dates', {}).get(RUN, '2026_11_04')
DONE_PTAS = ['ASEAN_JPN', 'BRN_JPN', 'AUS_USA', 'CAFTA', 'BHR_USA', 'TUR_SGP', 'NIC_TWN', 'CHL_KOR', 'OMN_USA', 'CAN_CHL',
             'ALB_EU', 'ARG_MEX', 'ASEAN_CHN', 'ASEAN_KOR', 'AUS_CHL']
LABELS_PTA1 = ML / 'labels_2026_10_19/outputs/PTA_1_labels_2026_10_19.csv'
MASTER_P25 = P25 / 'final/master_coded_final.csv'
MASTER_P610 = P610 / 'final/master_coded_final.csv'
CONCORD_P610 = P610 / 'final/concord_coded_final.csv'    # TUR_SGP pairs coded on their HS2012 codes
ALL_ROO = RAW / 'all_roo.csv'
INTAKE = HERE / 'intake'
CODED = HERE / 'coded'
AI = BASE / 'ai_coders'
FINAL = BASE / 'final'
# fish and other seafood: 0308 exists from HS2012 on, 0309 from HS2022 on (no such code in an earlier vintage)
SEA = ('0301', '0302', '0303', '0304', '0305', '0306', '0307', '0308', '0309', '1604', '1605', '2301')
EDITIONS = {'H0': 'HS1992', 'H1': 'HS1996', 'H2': 'HS2002', 'H3': 'HS2007', 'H4': 'HS2012', 'H5': 'HS2017', 'H6': 'HS2022'}
REF_ED = {v: k for k, v in EDITIONS.items()}             # HS2012 -> H4 (reference text files)
ROO_ED = {'HS0': 'HS1992', 'HS1': 'HS1996', 'HS2': 'HS2002', 'HS3': 'HS2007', 'HS4': 'HS2012', 'HS5': 'HS2017', 'HS6': 'HS2022'}
_CACHE = {}


def ref_file(ed):
    """the reference text file of an edition (H0 is kept in PTA_Run1/_work/concordance/raw_h0: same UN series as H1-H6)"""
    return UN_DIR / 'raw_h0/H0.json' if ed == 'H0' else REF / f'{ed}.json'


def raw_texts(ed):
    """code -> text as it stands in the reference file"""
    if ed not in _CACHE:
        _CACHE[ed] = {x['id']: x['text'] for x in json.load(open(ref_file(ed)))['results']}
    return _CACHE[ed]


def clean_text(t):
    return re.sub(r'^\d+\s*-\s*', '', t).lstrip('- ').strip()


def assert_refinalised():
    """coder inputs, worked examples and final files may only use the PTA 11-15 files re-finalised in Phase 2"""
    if not os.environ.get('ROO_TEST_DV'):
        old = sorted((P1115 / 'final').glob('*_coded_2026_11_02.csv'))
        assert not old, f'PTA_11_15/final still holds the 2026-11-02 files (Phase 2 not done): {old[:2]}'


def texts(v):
    """code -> cleaned text of a vintage (HS2012 ...), plus the codes of other editions that some file uses in this vintage by mistake: a code that is not
    a leaf of the vintage takes the text of the nearest edition that has it (earlier editions first). Such codes count as changed."""
    if ('clean', v) not in _CACHE:
        eds = list(EDITIONS)
        i = eds.index(REF_ED[v])
        order = sorted(range(len(eds)), key=lambda k: (abs(k - i), k))
        out = {}
        for k in order:
            for c, t in raw_texts(eds[k]).items():
                out.setdefault(c, clean_text(t))
        _CACHE[('clean', v)] = out
    return _CACHE[('clean', v)]


def attr_texts(v):
    """texts the textile and polymer rules read. HS2017 and HS2022 word every code as a whole sentence ('of textile materials (other than wool ...)'), which the
    rules misread (82 of 687 unchanged textile codes get another fibre), so those two vintages read the HS2012 wording of the same number, and their own wording only for
    a number HS2012 does not have."""
    T = texts(v)
    if v in ('HS1992', 'HS1996'):                       # these carry the group text inline: same wording as HS2002 for an unchanged code
        un = code_status([v])
        base = {c: clean_text(t) for c, t in raw_texts('H2').items()}
        same = set(un.code[un.status == 'unchanged'])
        return {**T, **{c: base[c] for c in same if c in base}}
    if v not in ('HS2017', 'HS2022'):
        return T
    base = {c: clean_text(t) for c, t in raw_texts('H4').items()}
    return {**T, **{c: base[c] for c in T if c in base}}


def vintage_rule_data(v):
    """(texts, textile attributes) the rules read for a vintage. Siblings of an 'other textile materials' code are the vintage's own codes; a code of another edition
    used in this vintage gets its attributes from its own text."""
    from textile import attributes
    if ('rule', v) not in _CACHE:
        T = attr_texts(v)
        own = hs_leaves(REF_ED[v])
        strict = {k: t for k, t in T.items() if k in own or not (len(k) == 6 and k.isdigit())}
        A = attributes(own, strict)
        extra = {k for k in T if len(k) == 6 and k.isdigit() and k not in own and '50' <= k[:2] <= '63'}
        if extra:
            A = pd.concat([A, attributes(extra, T)])
        _CACHE[('rule', v)] = (T, A)
    return _CACHE[('rule', v)]


class FastRows:
    """attribute table with the .loc[code].attr access textile.code_pair uses (fast)"""
    def __init__(self, A):
        self.d = {k: types.SimpleNamespace(**v) for k, v in A.to_dict('index').items()}
        self.loc = self

    def __getitem__(self, c):
        return self.d[c]


def hs_leaves(ed):
    """six-digit leaf codes of an HS edition (H0 = HS1992 ... H6 = HS2022)"""
    return {k for k in raw_texts(ed) if len(k) == 6 and k.isdigit()}


def un_table(v):
    """UN correlation rows of a vintage against HS2002 (columns code, hs2002, relationship)"""
    return pd.read_csv(UN_DIR / f'UN_{v}_to_HS2002_correlation.csv', dtype=str).rename(columns={v.lower(): 'code'})


def code_status(vintages=None):
    """status of every code against HS2002 from the UN correlation tables (workflow step 1; 3 November): unchanged (one row, 1 to 1,
    same number), renumbered (one row, 1 to 1, another number), changed (anything else, including a code that keeps number and text but
    is not one-to-one). HS2002 codes are unchanged by definition. A leaf of the vintage in no table row is changed."""
    rows = []
    for v in vintages or EDITIONS.values():
        if v == 'HS2002':
            rows += [{'hs_vintage': v, 'code': c, 'status': 'unchanged', 'hs2002': c, 'relationship': 'HS2002'} for c in sorted(hs_leaves('H2'))]
            continue
        t = un_table(v)
        seen = set()
        for code, g in t.groupby('code'):
            rel = ';'.join(sorted(set(g.relationship)))
            one = len(g) == 1 and rel == '1 to 1'
            st = ('unchanged' if g.hs2002.iloc[0] == code else 'renumbered') if one else 'changed'
            rows.append({'hs_vintage': v, 'code': code, 'status': st, 'hs2002': ';'.join(sorted(set(g.hs2002))), 'relationship': rel})
            seen.add(code)
        rows += [{'hs_vintage': v, 'code': c, 'status': 'changed', 'hs2002': '', 'relationship': 'leaf in no UN table row'}
                 for c in sorted(hs_leaves(REF_ED[v]) - seen)]
    return pd.DataFrame(rows)


def pta1_uncertain_reason(L):
    """uncertain_reason of the ASEAN-Japan labels, as written by PTA_2_5/_work/09_apply_policy.py"""
    return np.where(L.uncertain == 1, np.where(L.route == 'unresolved', 'open case in the ASEAN-Japan labels',
                                               np.where(L.policy.str.contains('P_AUD_A'),
                                                        'minor constituent of a yarn or fabric: other fibre',
                                                        np.where(L.policy.str.contains('P_FISH'),
                                                                 'possible feed (rock lobster)', 'other'))), '')


COPY_COLS = ['input_hs6', 'output_hs6', 'DV', 'DV_excl_remelt', 'uncertain', 'uncertain_reason', 'route', 'step', 'locked', 'policy',
             'copy_from', 'copy_origin', 'dv_ai1', 'dv_ai2', 'why_ai1', 'why_ai2']


def _ints(d):
    for c in ('DV', 'uncertain', 'locked', 'DV_excl_remelt'):
        d[c] = d[c].astype(float).astype(int)
    return d


def load_master_1_10():
    """Coded HS2002 pairs of PTA 1-10, one row per (input_hs6, output_hs6). As PTA_11_15/_work/config.py: the ASEAN-Japan labels win over
    PTA 2-5 (identical where both exist); PTA 6-10 adds the pairs its final master did not copy, and its copies must agree."""
    L = _ints(pd.read_csv(LABELS_PTA1, dtype=str, keep_default_na=False))
    L['uncertain_reason'] = pta1_uncertain_reason(L)
    L['step'] = L.step.replace({'<NA>': ''})
    L['copy_from'], L['copy_origin'] = 'ASEAN_JPN', 'pta1_label'
    for c in ('dv_ai1', 'dv_ai2', 'why_ai1', 'why_ai2'):
        L[c] = ''
    F = _ints(pd.read_csv(MASTER_P25, dtype=str, keep_default_na=False))
    F['copy_from'], F['copy_origin'] = 'PTA_2_5', F.source
    F = F[~F.set_index(['input_hs6', 'output_hs6']).index.isin(L.set_index(['input_hs6', 'output_hs6']).index)]
    M = pd.concat([L[COPY_COLS], F[COPY_COLS]], ignore_index=True)
    S = _ints(pd.read_csv(MASTER_P610, dtype=str, keep_default_na=False))
    ex = S[S.source == 'exact_copy'].merge(M[['input_hs6', 'output_hs6', 'DV']], on=['input_hs6', 'output_hs6'], suffixes=('', '_m'))
    assert len(ex) == (S.source == 'exact_copy').sum() and (ex.DV == ex.DV_m).all(), 'PTA 6-10 copies differ'
    N = S[S.source != 'exact_copy'].copy()
    N['copy_from'], N['copy_origin'] = 'PTA_6_10', N.source
    assert not N.set_index(['input_hs6', 'output_hs6']).index.isin(M.set_index(['input_hs6', 'output_hs6']).index).any()
    M = pd.concat([M, N[COPY_COLS]], ignore_index=True)
    assert not M.duplicated(['input_hs6', 'output_hs6']).any()
    return M


def _add_batch(M, folder, name):
    """add the pairs a later batch coded anew; its exact copies must equal the master pair by pair (DV, uncertain, route)"""
    f = _ints(pd.read_csv(folder / 'final/master_coded_final.csv', dtype=str, keep_default_na=False))
    ex = f[f.source == 'exact_copy'].merge(M[['input_hs6', 'output_hs6', 'DV', 'uncertain', 'route']], on=['input_hs6', 'output_hs6'],
                                           how='left', suffixes=('', '_m'))
    assert ex.DV_m.notna().all(), f'{name}: an exact copy is not in the master'
    assert (ex.DV == ex.DV_m.astype(int)).all() and (ex.uncertain == ex.uncertain_m.astype(int)).all() and (ex.route == ex.route_m).all(), \
        f'{name}: exact copies differ from the master'
    n = f[f.source != 'exact_copy'].copy()
    n['copy_from'], n['copy_origin'] = name, n.source
    key = n.set_index(['input_hs6', 'output_hs6']).index
    assert not key.isin(M.set_index(['input_hs6', 'output_hs6']).index).any(), f'{name}: a new pair is already in the master'
    return pd.concat([M, n[COPY_COLS]], ignore_index=True)


def load_coded_master():
    """HS2002 copy master of this run: PTA 1-10, PTA 11-15, earlier runs"""
    M = _add_batch(load_master_1_10(), P1115, 'PTA_11_15')
    for r in EARLIER_RUNS:
        M = _add_batch(M, r, r.name)
    assert not M.duplicated(['input_hs6', 'output_hs6']).any()
    return M


OWN_COLS = ['hs_vintage'] + COPY_COLS


def load_own_master():
    """own-vintage copy master of this run, keyed by (hs_vintage, input_hs6, output_hs6)"""
    C = _ints(pd.read_csv(CONCORD_P610, dtype=str, keep_default_na=False))
    C['hs_vintage'], C['copy_from'], C['copy_origin'] = 'HS2012', 'PTA_6_10', C.source
    C['why_ai1'], C['why_ai2'] = C.why_ai1.fillna(''), C.why_ai2.fillna('')
    parts = [C[OWN_COLS]]
    for folder in [P1115] + EARLIER_RUNS:
        f = _ints(pd.read_csv(folder / 'final/own_version_coded_final.csv', dtype=str, keep_default_na=False))
        ex = f[f.source == 'exact_copy']
        n = f[f.source != 'exact_copy'].copy()
        n['copy_from'], n['copy_origin'] = folder.name, n.source
        parts.append(n[OWN_COLS])
        if len(ex):
            m = pd.concat(parts[:-1], ignore_index=True).merge(ex, on=['hs_vintage', 'input_hs6', 'output_hs6'], suffixes=('_m', ''))
            assert len(m) == len(ex) and (m.DV == m.DV_m).all() and (m.uncertain == m.uncertain_m).all(), f'{folder.name}: own copies differ'
    M = pd.concat(parts, ignore_index=True)
    assert not M.duplicated(['hs_vintage', 'input_hs6', 'output_hs6']).any(), 'a pair twice in the own-vintage master'
    return M
