"""Apply Prof. Zhang's coding decisions to the pairs coded in a Round 1 run and write the final files.

Same policies, in the same order, as PTA 6-15: policy_base.py (decisions of 2026-10-19) and conventions.py (conventions of 28-30 October and the decisions of 1-4 November), applied only to pairs coded in this round (textile rules,
AI units, AI pair sample). Exact copies keep the code of the master, so a pair has the same code in every PTA (asserted pair by pair, HS2002 and own-vintage). The screens (_work/coded/screen_final.csv) and the rescue screen (screen_rescue.csv)
are read when they exist; the one-sided 1s left after the policies go to _work/coded/screen_pool.csv, the pairs a convention turned to 0 to _work/coded/rescue_pool.csv.
Every vintage: policies run per vintage with that vintage's texts and textile attributes (config.vintage_rule_data), the feed sets of the seafood policy read through the UN correlation table.
Records: a self-record is locked at 1; an hs2002 record takes its M| pair; an own record takes its pair in hs_vintage|. Records whose input is not an HS code (WO, any, 999999) are deleted. An agreement with pending rows gets no final file
and is reported as pending; a final file never holds a blank DV. All other original columns are kept with their own types.
Outputs: final/<PTA>_coded_<DATE>.dta and .csv, final/master_coded_final.csv (HS2002 pairs), final/own_version_coded_final.csv (keyed by vintage|input>output), final/policy_report.json, _work/coded/screen_pool.csv, rescue_pool.csv.

Run after 06_combine.py: /usr/local/bin/python3 -I _work/09_apply_policy.py [--preview]
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as CF  # noqa: E402
from config import CODED, DATE, FINAL, INTAKE, LABELS_PTA1, PTAS, RUN1, SEA, assert_refinalised, code_status, load_coded_master, load_own_master, texts, vintage_rule_data  # noqa: E402
from textile import COMMON_RULES, UNCERTAIN_RULES  # noqa: E402
import conventions as CV  # noqa: E402
import policy_base as P25  # noqa: E402

apply, fish_policy, family, synthetic, textile_rule = P25.apply, P25.fish_policy, P25.family, P25.synthetic, P25.textile_rule
PREVIEW = '--preview' in sys.argv                        # before coder 2 or the screens: written apart, never to final/
if PREVIEW:
    FINAL = CODED / 'preview'
POOLS = FINAL if PREVIEW else CODED
POSSIBLE = 'AI coder: possible (basis)'                  # written by 06_combine.py
# Rule of 2026-12-02 (meeting with Prof. Zhang; options A and B1 adopted by August for NAFTA and BOL_MEX only):
# no delivered DV=1 (1 + uncertain included) turns 0; the A1 screen keeps both-invalid pairs at 1 + uncertain (P_A1_KEEP);
# A: Claude 0 / Codex 1 pair the Claude screener judged valid -> certain 1 (P_A1_AGREE); B1: both coders 1, one basis known and one
# possible -> certain 1 (P_B1). Only for these two agreements; the other 119 keep their delivered values. Copies keep their source code.
RULE_1202_PTAS = {'RoO_NAFTA', 'BOL_MEX'}
RULE_1202 = bool(PTAS) and set(PTAS) <= RULE_1202_PTAS
if set(PTAS) & RULE_1202_PTAS and not RULE_1202:
    sys.exit(f'the rule of 2026-12-02 applies only to {sorted(RULE_1202_PTAS)}: run them apart from {sorted(set(PTAS) - RULE_1202_PTAS)}')
PARTIAL_SCREEN = '--partial-screen' in sys.argv           # interim: screen results of the finished batches (11_screen.py combine --partial)
SCREEN_DIR = CODED / 'partial' if PARTIAL_SCREEN else CODED
SCREENS = [SCREEN_DIR / 'screen_final.csv']              # A1 screen: pairs both families judged clearly invalid
AGREE = SCREEN_DIR / 'screen_agree.csv'                  # A1 screen: Claude 0 / Codex 1 pairs the Claude screener judged valid (option A)
KEEP_REASON = 'AI coders disagree; both model families judged the 1 clearly invalid in the A1 screen (kept at 1, rule of 2026-12-02)'
POSSIBLE_REASON = 'AI coders: technically possible, no known route (basis possible)'
RESCUE = CODED / 'screen_rescue.csv'                     # pairs a convention set to 0 with another specific route (rescue screen)
REVIEW = CODED / 'reviewer_undecided.csv'                # hs_vintage,input_hs6,output_hs6: rules do not settle and the reviewer cannot decide (3-4 November)
MAINLY = Path(os.environ.get('ROO_TEST_MAINLY', RUN1 / '_work/coded/mainly_combined.csv'))
SPECIES_NOT_FEED = r'swordfish|toothfish|bluefin|shark fin'   # named large or wild species of a split code: not feed-grade
SPECIES_NOT_FARMED = r'swordfish|toothfish'                  # and not farmed (bluefin tuna is ranched)
SCREEN_SETTLED = False                                   # pairs settled by a convention are not screened (August, 1 Nov; Prof. Zhang, 2 Nov)
REVIEW_REASON = 'rules do not settle, reviewer cannot decide (3-4 November)'
MM_YES = 'remelting: input mainly of the material (mainly_material, both coders yes)'
ST = {}


def own_fish_sets(codes, vintage, T, not_re):
    """the feed sets of the seafood policy (ASEAN-Japan labels) are HS2002 codes: a code of another version belongs to a set when a code it correlates with does, so that a code number reused for other goods does not count"""
    if vintage not in ST:
        S = code_status([vintage])
        ST[vintage] = {r.code: set(r.hs2002.split(';')) for r in S.itertuples()}
    low = lambda c: T.get(c, '').lower()                     # noqa: E731
    return {c for c, h in ST[vintage].items() if h & codes and not re.search(not_re, low(c))} if not_re else {c for c, h in ST[vintage].items() if h & codes}


def read_screens():
    parts = [pd.read_csv(f, dtype=str, keep_default_na=False) for f in SCREENS if f.exists()]
    return pd.concat(parts, ignore_index=True) if parts else None


def read_agree():
    return pd.read_csv(AGREE, dtype=str, keep_default_na=False) if RULE_1202 and AGREE.exists() else None


def read_mainly():
    if not MAINLY.exists():
        return None
    return pd.read_csv(MAINLY, dtype=str, keep_default_na=False)


def policies(F, A, L, T, vintage='HS2002'):
    """the policies, in their order, then the conventions and the screens, on the pairs coded in this round; returns {policy: (DV changed, rows)}"""
    prev = F.uncertain_reason.copy()
    sea_feed = (L.route == 'feed') & L.input_hs6.str[:4].isin(SEA) & L.output_hs6.str[:4].isin(SEA)
    FEED_IN, FARMED, MAYBE = set(L.input_hs6[sea_feed]), set(L.output_hs6[sea_feed]), P25.FARMED_MAYBE
    if vintage != 'HS2002':
        FEED_IN, FARMED, MAYBE = (own_fish_sets(FEED_IN, vintage, T, SPECIES_NOT_FEED), own_fish_sets(FARMED, vintage, T, SPECIES_NOT_FARMED), own_fish_sets(MAYBE, vintage, T, ''))
    nc = (F.source != 'exact_copy') & (F.input_hs6 != F.output_hs6) & (F.locked != 1)
    pol = {'P_Q4': apply(F, nc & (F.route == 'recycle_direct'), 'P_Q4', DV=1)}
    new = F.source != 'exact_copy'                       # rule ids for every new pair (reasons); masks use nc
    rules = textile_rule(zip(F.input_hs6[new], F.output_hs6[new]), A)
    get = lambda i, d: pd.Series([rules.get((a, b), (None, '', None, ''))[i] if n else d for a, b, n in zip(F.input_hs6, F.output_hs6, new)], index=F.index)  # noqa: E731
    rd, rr, rid = get(0, None), get(1, ''), get(3, '')
    F['rule_id_now'] = rid
    fi, fo = F.input_hs6.map(A.fibre), F.output_hs6.map(A.fibre)
    syn = (fi.map(synthetic, na_action='ignore').eq(True) & fo.map(synthetic, na_action='ignore').eq(True))
    pol['P_Q1_2'] = apply(F, nc & (F.source == 'ai_sample') & syn & (F.DV == 0) & (rd == 1), 'P_Q1_2', DV=1, uncertain=0, route=rr, step='')
    both = (F.dv_ai1 != '') & (F.dv_ai2 != '')
    dis = nc & both & (F.dv_ai1 != F.dv_ai2)
    st1, st2 = pd.to_numeric(F.step_ai1, errors='coerce'), pd.to_numeric(F.step_ai2, errors='coerce')
    sib1 = (F.route_ai1 == 'sibling_intermediate') & (st2 != 5)
    sib2 = (F.route_ai2 == 'sibling_intermediate') & (st1 != 5)
    pol['P_Q1_1'] = apply(F, dis & (sib1 | sib2), 'P_Q1_1', DV=1, uncertain=0, route='sibling_intermediate', step='')
    for r_id, pid in P25.RULE_C_D.items():
        pol[pid] = apply(F, nc & (rid == r_id) & (rd == 1) & (F.DV == 0), pid, DV=1, uncertain=0, route=rr, step='')
    pol['P_AUD_A'] = apply(F, nc & rid.isin(P25.UNC_A) & (rd == 1) & (F.DV == 0), 'P_AUD_A', DV=1, uncertain=1, route=rr, step='')
    pol['P_OPT2'] = apply(F, nc & rid.isin(COMMON_RULES) & (rd == 1) & (F.DV == 0), 'P_OPT2', DV=1, uncertain=0, route=rr, step='')
    # convention 10 extended into the textile rules (T_BLEND_MINOR): a rule value of 0 from before the extension (PTA 11-15) follows the rule; both coders' 0 on a sampled pair stands
    pol['P_BLEND'] = apply(F, nc & (F.source == 'rule_textile') & (rid == 'T_BLEND_MINOR') & (F.DV == 0), 'P_BLEND', DV=1, uncertain=1, route=rr, step='')
    by_rule = nc & rid.isin(UNCERTAIN_RULES) & (F.DV == 1) & (F.uncertain == 0) & (F.source == 'rule_textile')
    pol['uncertain_rule_category'] = apply(F, by_rule, 'P_UNC', uncertain=1)
    fi_, fo_ = family(F.input_hs6), family(F.output_hs6)
    agree0 = (F.dv_ai1 == '0') & (F.dv_ai2 == '0') & (F.DV == 0)
    bmask = nc & both & agree0 & (fi_ != '') & (fi_ == fo_) & (st1 != 5) & (st2 != 5)
    pol['P_AUD_B'] = apply(F, bmask, 'P_AUD_B', DV=1, uncertain=0, route='sibling_intermediate', step='')
    chem = nc & F.input_hs6.str[:2].between('28', '38') & (F.output_hs6.str[:4] == '3825')
    pol['P_Q2_1'] = apply(F, chem, 'P_Q2_1', DV=1, uncertain=0, route='recycle_waste', step='')
    mine = nc & (F.input_hs6.str[:2] == '25') & (F.input_hs6.str[:4] != '2523') & (F.output_hs6.str[:4] == '2523')
    pol['P_Q2_2'] = apply(F, mine, 'P_Q2_2', DV=1, uncertain=0, route='ingredient', step='')
    pol.update(fish_policy(F, nc, FEED_IN, FARMED, MAYBE))
    pol.update(CV.apply_conventions(F, nc, T, A, apply, vintage, read_mainly(), require_mm=not PREVIEW))
    R = pd.read_csv(RESCUE, dtype=str, keep_default_na=False) if RESCUE.exists() else None
    pol.update(CV.apply_rescue(F, nc, R, apply, vintage))
    pool = CV.screen_pool(F, nc)
    split1 = nc & (F.dv_ai1 != '') & (F.dv_ai2 != '') & (F.dv_ai1 != F.dv_ai2) & (F.DV == 1)
    settled = split1 & ~pool & F.policy.str.contains('P_Q3E_other|P_Q1_1')
    F['screen_pool'] = np.where(pool, 1, np.where(settled, 2, 0))
    F['pool_class'] = np.where(pool, 'A1', np.where(settled, np.where(F.policy.str.contains('P_Q3E_other'), 'settled_P_Q3E_other', 'settled_P_Q1_1'), ''))
    pol.update(CV.apply_screen(F, pool | (settled & SCREEN_SETTLED), read_screens(), apply, vintage, agree=read_agree(), keep_ones=RULE_1202))
    # the rules do not settle and the reviewer cannot decide: 1 + uncertain (Prof. Zhang, 3 and 4 November)
    if REVIEW.exists():
        Rv = pd.read_csv(REVIEW, dtype=str, keep_default_na=False)
        k = set(zip(Rv.hs_vintage, Rv.input_hs6, Rv.output_hs6))
        hit = new & pd.Series([(vintage, a, b) in k for a, b in zip(F.input_hs6, F.output_hs6)], index=F.index)
        pol['P_REVIEW'] = apply(F, hit, 'P_REVIEW', DV=1, uncertain=1, step='')
    # uncertain_reason of the new pairs: the categories of PTA 6-15, plus the decisions of 3-4 November
    dis = new & both & (F.dv_ai1 != F.dv_ai2)
    cat = np.select(
        [F.uncertain == 0, F.policy.str.contains('P_REVIEW'), F.policy.str.contains('P_A1_KEEP'), rid == 'T_BLEND_MINOR', rid == 'T_CONSTITUENT', rid.isin(P25.UNC_A), F.policy.str.contains('P_FISH'), F.policy.str.contains('P_MEAT1'),
         F.policy.str.contains('P_MM_split'), F.policy.str.contains('P_MM_other'),
         F.policy.str.contains('P_Q3E_other'), F.policy.str.contains('P_Q2C') | F.policy.str.contains('P_2CFLAG'), F.policy.str.contains('P_RESCUE'),
         dis & ((F.route_ai1 == 'sibling_intermediate') | (F.route_ai2 == 'sibling_intermediate')), dis, prev == POSSIBLE],
        ['', REVIEW_REASON, KEEP_REASON, 'fabrics of different main fibres sharing a minor fibre (convention of 2026-10-30)', 'minor constituent of a garment or made-up: other fibre or construction',
         'minor constituent of a yarn or fabric: other fibre', 'possible feed (rock lobster)', 'other meat or offal rendered into feed for beef (3 November)',
         'the coders differ on whether the input is mainly of the material (4 November)', 'remelting is no route (input not mainly of the material), one coder named another route (4 November)',
         'remelting into another primary or semi-finished form (convention of 2026-10-30)', 'same-material intermediate of another heading, or another compound (convention of 2026-10-30)',
         'route excluded by a convention, another route possible (rescue screen)', 'AI coders disagree: sibling or backward', 'AI coders, or the model and the textile rules, disagree', POSSIBLE_REASON],
        'other')
    F['uncertain_reason'] = np.where(new, cat, F.uncertain_reason)
    if RULE_1202:   # option B1 (2026-12-02): both coders 1, one basis known and one possible, no other reason -> certain 1
        kp = ((F.basis_ai1 == 'known') & (F.basis_ai2 == 'possible')) | ((F.basis_ai1 == 'possible') & (F.basis_ai2 == 'known'))
        b1 = nc & (F.dv_ai1 == '1') & (F.dv_ai2 == '1') & (F.DV == 1) & (F.uncertain == 1) & (F.uncertain_reason == POSSIBLE_REASON) & kp
        pol['P_B1'] = apply(F, b1, 'P_B1', uncertain=0, uncertain_reason='')
    return pol


def finish_frame(F):
    F = P25.finish(F)
    new = F.source != 'exact_copy'
    F.loc[F.DV == 1, 'step'] = np.where(F.loc[F.DV == 1, 'route'] == 'same_good', F.loc[F.DV == 1, 'step'], '')
    F.loc[new & (F.DV == 0), 'uncertain'] = 0
    F.loc[new & (F.uncertain == 0), 'uncertain_reason'] = ''
    F['why_ai1'], F['why_ai2'] = F.reason_ai1, F.reason_ai2
    return F


def assert_copies(ex, m, name):
    """a pair has the same code in every PTA"""
    out = {'exact_copies': len(ex)}
    for c in ('DV', 'uncertain', 'route', 'DV_excl_remelt'):
        out[f'{c}_differs'] = int((ex[c].astype(str).values != m[c].astype(str).values).sum())
    assert not any(v for k, v in out.items() if k.endswith('_differs')), (name, out)
    return out


def typed(P, cols):
    """original columns with their own types: integers stay integers, other numbers stay numbers, text stays text"""
    for c in cols:
        v = pd.to_numeric(P[c].replace('', np.nan).infer_objects(), errors='coerce')
        if v.notna().sum() == (P[c] != '').sum():
            if (v.dropna() % 1 == 0).all():
                P[c] = v.astype('Int8' if v.dropna().abs().le(100).all() else 'Int32')
            else:
                P[c] = v.astype('float64')
    return P


def main():
    if not PREVIEW:
        assert_refinalised()
    FINAL.mkdir(parents=True, exist_ok=True)
    L = pd.read_csv(LABELS_PTA1, dtype=str, keep_default_na=False)
    rep = {'decisions': 'Prof. Zhang 2026-10-19; conventions of 2026-10-30, 2026-11-01; answers of 2026-11-02, 11-03; meeting of 2026-11-04 (Coding_Rules_2026_11_04.md I.9, I.10)',
           'date': DATE, 'mainly_material': MAINLY.exists(), 'screen_files': [str(f) for f in SCREENS if f.exists()], 'rescue_file': RESCUE.exists(),
           'rule_2026_12_02': {'applied': RULE_1202, 'ptas': sorted(RULE_1202_PTAS), 'partial_screen': PARTIAL_SCREEN, 'agree_file': str(AGREE) if RULE_1202 and AGREE.exists() else ''}}

    # ---- HS2002 pairs
    F = pd.read_csv(CODED / 'master_coded_combined.csv', dtype=str, keep_default_na=False)
    for c in ('DV', 'uncertain', 'locked'):
        F[c] = F[c].astype(int)
    F['policy'] = F.policy.fillna('')
    F['hs_vintage'] = 'HS2002'
    T, A = vintage_rule_data('HS2002')
    before = F[['DV', 'uncertain']].copy()
    pol = policies(F, A, L, T)
    F = finish_frame(F)
    M = load_coded_master().set_index(['input_hs6', 'output_hs6'])
    ex = F[F.source == 'exact_copy']
    rep['copies_hs2002'] = assert_copies(ex, M.loc[list(zip(ex.input_hs6, ex.output_hs6))], 'HS2002')
    rep['policies_hs2002'] = {k: {'rows_matched': v[1], 'DV_changed': v[0]} for k, v in pol.items() if v[1]}

    # ---- own-vintage pairs, per vintage
    C0 = pd.read_csv(CODED / 'own_coded.csv', dtype=str, keep_default_na=False)
    assert not C0.duplicated(['hs_vintage', 'input_hs6', 'output_hs6']).any()
    if not PREVIEW and C0.source.eq('ai1_only').any():
        sys.exit('own_coded.csv holds coder 1 alone: run 06 without --draft, or use --preview')
    if len(C0):
        C0['DV'], C0['uncertain'], C0['locked'] = C0.DV.astype(int), C0.uncertain.astype(int), pd.to_numeric(C0.locked).fillna(0).astype(int)
        C0['policy'] = C0.policy.fillna('')
    parts, rep['policies_own'] = [], {}
    for v, C in C0.groupby('hs_vintage'):
        C = C.copy()
        Tv, Av = vintage_rule_data(v)
        polv = policies(C, Av, L, Tv, v)
        parts.append(finish_frame(C))
        rep['policies_own'][v] = {k: {'rows_matched': x[1], 'DV_changed': x[0]} for k, x in polv.items() if x[1]}
    C = pd.concat(parts, ignore_index=True) if parts else C0
    O = load_own_master().set_index(['hs_vintage', 'input_hs6', 'output_hs6'])
    ex = C[C.source == 'exact_copy']
    rep['copies_own'] = assert_copies(ex, O.loc[list(zip(ex.hs_vintage, ex.input_hs6, ex.output_hs6))], 'own') if len(ex) else {'exact_copies': 0}

    # ---- pools
    PC = ['input_hs6', 'output_hs6', 'DV', 'uncertain', 'route', 'policy', 'source', 'n_records', 'dv_ai1', 'route_ai1', 'why_ai1', 'dv_ai2', 'route_ai2', 'why_ai2', 'pool_class', 'mm_claim', 'mm_counter']
    allp = pd.concat([F.assign(vintage='HS2002'), C.assign(vintage=C.hs_vintage)], ignore_index=True)
    allp['pool_class'] = allp.pool_class.fillna('') if 'pool_class' in allp else ''
    pool = allp[pd.to_numeric(allp.screen_pool, errors='coerce').fillna(0) > 0][PC + ['vintage']]
    pool.to_csv(POOLS / 'screen_pool.csv', index=False)
    conv0 = allp.policy.str.contains(CV.RESCUE_POLICIES) & (allp.source != 'exact_copy') & ~CV.rescue_excluded(allp.input_hs6, allp.output_hs6)
    allp[conv0][PC + ['vintage']].to_csv(POOLS / 'rescue_pool.csv', index=False)
    rep['screen_pool'] = {'pairs': len(pool), 'by_vintage': pool.vintage.value_counts().to_dict(), 'by_class': pool.pool_class.value_counts().to_dict(), 'screen_settled': SCREEN_SETTLED,
                          'set_to_0_by_screen': int(pool.policy.str.contains('P_A1').sum()), 'rescue_pool': int(conv0.sum())}
    rep['needs_professor'] = {'both_coders_yes_mainly_by_rule_when_both_coded_0': int((allp.policy.str.contains('P_Q3E') & allp.get('mm_status', pd.Series('', index=allp.index)).eq('yes') & (allp.dv_ai1 == '0') & (allp.dv_ai2 == '0')).sum()),
                              'both_coders_yes_mainly_all': int((allp.policy.str.contains('P_Q3E') & allp.get('mm_status', pd.Series('', index=allp.index)).eq('yes')).sum()),
                              'fresh_fish_meat_0304_one_sided': int((allp.input_hs6.str[:4].eq('0304') & allp.output_hs6.str[:2].isin(['03', '16', '23']) & (allp.source != 'exact_copy') & (allp.dv_ai1 != allp.dv_ai2)).sum()),
                              'split_mainly_with_both_coders_known_on_another_route': int((allp.policy.str.contains('P_MM_split') & (allp.dv_ai1 == '1') & (allp.dv_ai2 == '1') & (allp.route_ai1 != 'recycle_direct') & (allp.route_ai2 != 'recycle_direct')).sum())}

    # ---- per-PTA record files
    drop = ['reason_ai1', 'reason_ai2']
    pv = ['DV', 'DV_excl_remelt', 'uncertain', 'uncertain_reason', 'locked', 'step', 'route', 'source', 'copy_from', 'policy', 'dv_ai1', 'dv_ai2', 'why_ai1', 'why_ai2']
    Pi = pd.concat([F.set_index('master_id')[pv], C.set_index('master_id')[pv]])
    assert Pi.index.is_unique, 'a master_id in both pair tables'
    labels = {'output_hs6': "output: HS6 code in the agreement's HS vintage (original output_str)", 'output_description': 'output: heading | subheading text (HS vintage of the agreement)',
              'input_hs6': "input: HS6 code in the agreement's HS vintage (original input_str)", 'input_description': 'input: heading | subheading text (HS vintage of the agreement)',
              'pta': 'agreement', 'record_no': 'row number in the original file', 'pair_id': 'unique row id (pta|input>output|record_no)', 'hs_vintage': 'HS version of the codes, as in the agreement (no conversion)',
              'input_type': 'hs6; hs4 = code not at 6-digit level, locked as same good', 'own_coded': '1 = a code changed since HS2002; 0 = both unchanged or renumbered 1:1',
              'input_status': 'input code against HS2002: unchanged, renumbered (1:1) or changed (UN table)', 'output_status': 'output code against HS2002: unchanged, renumbered (1:1) or changed (UN table)',
              'DV': '1 = input can be used to make output (main)', 'DV_excl_remelt': '0 where the pair is 1 by direct remelting alone; otherwise DV', 'uncertain': '1 = kept at 1 but uncertain (see uncertain_reason)',
              'uncertain_reason': 'why uncertain = 1', 'locked': '1 = input and output are the same good (step 2)', 'step': 'workflow step that set DV = 0 (2 = same good)', 'route': 'why DV = 1 (forward, component, ...) or none',
              'source': 'how the code was reached (copy, rule, AI coders)', 'copy_from': 'coded list an exact copy comes from', 'policy': 'decision, convention or screen that changed the pair',
              'dv_ai1': 'DV of AI coder 1 (Claude), where coded', 'dv_ai2': 'DV of AI coder 2 (Codex), where coded', 'why_ai1': 'reason of AI coder 1 (Claude)', 'why_ai2': 'reason of AI coder 2 (Codex)',
              'master_id': 'pair id: M|in>out = HS2002 pair used; HS2007|..., HS2012|... = own pair'}
    BYTE = ['DV', 'DV_excl_remelt', 'uncertain', 'locked', 'own_coded']
    DOUBLE = ['step', 'dv_ai1', 'dv_ai2']
    head = ['output_hs6', 'output_description', 'input_hs6', 'input_description']
    tail = ['pta', 'record_no', 'pair_id', 'hs_vintage', 'input_type', 'own_coded', 'input_status', 'output_status'] + pv + ['master_id']
    rep['pta'], rep['pending_agreements'] = {}, {}
    used, use = set(), []
    for p in PTAS:
        R0 = pd.read_csv(INTAKE / f'records_{p}.csv', dtype=str, keep_default_na=False)
        R0['record_no'] = R0.record_no.astype(int)
        pend = R0[R0.input_type == 'pending']
        if len(pend):
            rep['pending_agreements'][p] = {'records': len(R0), 'pending_rows': pend[['record_no', 'input_hs6', 'output_hs6']].to_dict('records')}
            print(f'{p}: {len(pend)} pending row(s): no final file')
            continue
        st = pd.read_csv(INTAKE / f'record_status_{p}.csv', dtype=str, keep_default_na=False)
        st['record_no'] = st.record_no.astype(int)
        orig = [c for c in R0.columns if c not in ('input_str', 'output_str', 'input_hs6', 'output_hs6', 'input_type', 'pta', 'record_no', 'pair_id', 'hs_vintage')]
        P = R0[R0.input_type.isin(['hs6', 'hs4'])].merge(st[['record_no', 'input_status', 'output_status', 'own_status', 'master_id']], on='record_no', validate='1:1')
        selfp = P.own_status == 'self'
        J = P[~selfp].join(Pi, on='master_id')
        assert J.DV.notna().all(), f'{p}: a record without a pair code'
        S = P[selfp].copy()
        for c, x in {'DV': 1, 'DV_excl_remelt': 1, 'uncertain': 0, 'uncertain_reason': '', 'locked': 1, 'step': '2', 'route': 'same_good', 'source': 'rule', 'copy_from': '', 'policy': '', 'dv_ai1': '', 'dv_ai2': '', 'why_ai1': '', 'why_ai2': ''}.items():
            S[c] = x
        P = pd.concat([J, S]).sort_values('record_no')
        assert len(P) == R0.input_type.isin(['hs6', 'hs4']).sum() and P.DV.notna().all(), p
        P['own_coded'] = (P.input_status.eq('changed') | P.output_status.eq('changed')).astype(int)
        used |= set(P.master_id[P.own_status != 'self'])
        use.append(P.loc[P.own_status != 'self', ['master_id', 'pta']])
        vint = P.hs_vintage.iloc[0]
        tx = texts(vint)
        desc = lambda c: f'{tx.get(c[:4], "")} | {tx.get(c, "")}'.strip(' |')  # noqa: E731
        P['output_description'], P['input_description'] = P.output_hs6.map(desc), P.input_hs6.map(desc)
        status_counts = P.own_status.value_counts().to_dict()
        P = P[head + orig + tail]
        Pd = typed(P.copy(), orig)
        for c in BYTE:
            v = pd.to_numeric(Pd[c].replace('', np.nan).infer_objects(), errors='raise')
            assert v.notna().all() and v.isin([0, 1]).all(), (p, c)
            Pd[c] = v.astype('int8')
        for c in DOUBLE:
            Pd[c] = pd.to_numeric(Pd[c].replace('', np.nan).infer_objects(), errors='raise').astype('float64')
        Pd['record_no'] = Pd.record_no.astype('int32')
        for c in Pd.columns:
            if Pd[c].dtype == object:
                Pd[c] = Pd[c].fillna('').astype(str)
        Pd.to_csv(FINAL / f'{p}_coded_{DATE}.csv', index=False)
        lab = {c: labels.get(c, 'copied unchanged from the original file')[:80] for c in Pd.columns}   # Stata: at most 80 characters
        Pd.to_stata(FINAL / f'{p}_coded_{DATE}.dta', write_index=False, version=118, convert_strl=['input_description', 'output_description', 'why_ai1', 'why_ai2', 'uncertain_reason', 'policy'],
                    variable_labels=lab, data_label=f'{p}: RoO input-output pairs coded {DATE}'[:80])
        dv, unc = P.DV.astype(int), P.uncertain.astype(int)
        rep['pta'][p] = {'records_in_original_file': len(R0), 'records': len(P), 'hs_vintage': vint, 'records_deleted_not_hs_input': int((R0.input_type == 'not_hs').sum()), 'DV1': int(dv.sum()), 'DV1_share': round(float(dv.mean()), 4),
                         'uncertain': int(unc.sum()), 'records_by_status': status_counts, 'source': P.source.value_counts().to_dict(), 'copy_from': P.copy_from[P.copy_from != ''].value_counts().to_dict(),
                         'uncertain_by_reason': P.uncertain_reason[unc == 1].value_counts().to_dict()}
    UR = pd.concat(use, ignore_index=True).groupby('master_id').pta if use else None
    for name, X, fn in (('hs2002', F, 'master_coded_final.csv'), ('own', C, 'own_version_coded_final.csv')):
        Y = X[X.master_id.isin(used)].drop(columns=drop, errors='ignore').copy()
        if UR is not None:
            Y['n_records'] = Y.master_id.map(UR.size())
            Y['ptas'] = Y.master_id.map(UR.agg(lambda x: ';'.join(sorted(set(x)))))
            Y['n_ptas'] = Y.ptas.str.count(';') + 1
        Y.to_csv(FINAL / fn, index=False)
        rep[f'pairs_{name}'] = {'pairs': len(Y), 'source': Y.source.value_counts().to_dict(), 'DV1': int(Y.DV.sum()), 'uncertain': int(Y.uncertain.sum()), 'uncertain_by_reason': Y.uncertain_reason[Y.uncertain == 1].value_counts().to_dict()}
    json.dump(rep, open(FINAL / 'policy_report.json', 'w'), indent=1, default=int)
    print(json.dumps({k: rep[k] for k in ('copies_hs2002', 'copies_own', 'screen_pool', 'needs_professor', 'pairs_hs2002', 'pairs_own', 'pending_agreements')}, indent=1, default=int))
    print(json.dumps({k: {'records': v['records'], 'DV1_share': v['DV1_share'], 'uncertain': v['uncertain']} for k, v in rep['pta'].items()}, indent=1, default=int))


if __name__ == '__main__':
    main()
