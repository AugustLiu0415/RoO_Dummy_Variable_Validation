"""Accuracy tables for the results report, after August's review (audit/audit_review.xlsx; run 07_audit.py score first).
Writes final/audit_summary.json: accuracy as audited, with the copies that predate I.9 counted as correct, and with the
X -> 7304 pairs counted as correct that the professor's answers to questions 1(a) and 1(b) or convention 3 keep at 1, by
code source and by agreement; how the true values compare with the uncertain flag; the DV = 1 share the marks imply.
Review items left unsure have no true value: est leaves them out, lower and upper count them as wrong and as right."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location('a07', BASE / '_work' / '07_audit.py')
a07 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(a07)

PRE_I9 = ('ASEAN_JPN', 'PTA_2_5')                        # copies coded before section I.9 existed
SHOW = ['pair_weighted', 'record_weighted'] + [f'records_{p}' for p in a07.PTAS]


def load():
    r = pd.read_excel(a07.REVIEW, dtype=str).fillna('')
    key = pd.read_csv(a07.CODED / 'audit_key.csv', dtype=str)
    r = r.merge(key[['audit_id', 'master_id', 'stratum']], on='audit_id')
    F = a07.final_codes()
    W, _ = a07.weights(key)
    r['copy_from'] = r.master_id.map(F.copy_from).fillna('')
    r['fdv'] = r.final_DV.astype(float)
    r['review'] = ~r.status.str.startswith('3')
    mark = r.August_dv.map(a07.read_mark).astype(float)
    r['truth'] = mark.where(mark.notna(), r.fdv.where(~r.review))
    return r, W


def table(ok, missing, r, W, keys=SHOW, by_pta=True):
    e = a07.estimate(ok.where(~missing), r, W, by_pta=by_pta)
    lo = a07.estimate(ok.where(~missing, 0.0), r, W, by_pta=by_pta)
    up = a07.estimate(ok.where(~missing, 1.0), r, W, by_pta=by_pta)
    out = {'items': e['items']}
    for k in keys:
        out[k] = {**e[k], 'lower': lo[k]['est'], 'upper': up[k]['est']}
    return out


def main():
    r, W = load()
    missing = r.truth.isna()
    ok = (r.fdv == r.truth).astype(float)
    res = {'review_items': int(r.review.sum()), 'all_agree': int((~r.review).sum()), 'no_true_value': int(missing.sum())}
    res['marks'] = {f'{"red" if s == "1" else "yellow"}_final{d}': r[r.status.str.startswith(s) & r.final_DV.eq(d)]
                    .August_dv.str.strip().str.lower().value_counts().to_dict() for s in '12' for d in '01'}
    res['as_audited'] = table(ok, missing, r, W)
    pre = r.family.eq('exact_copy') & r.copy_from.isin(PRE_I9)
    ok2 = ok.copy()
    ok2[pre] = 1.0
    res['pre_I9_sample_pairs'] = int(pre.sum())
    res['pre_I9_copies_correct'] = table(ok2, missing & ~pre, r, W)
    # first-round X -> 7304 at final 1 on a remelting or material-recovery route. Questions 1(a) and 1(b), answered A on
    # 2026-11-02, cover the Claude 0 / Codex 1 pairs; the questionnaire put the pairs both coders coded 1 outside the
    # question, and they are 1 + uncertain by convention 3
    M = pd.read_csv(a07.FINAL / 'master_coded_final.csv', dtype=str, keep_default_na=False).set_index('master_id')
    v1, v2 = r.master_id.map(M.dv_ai1), r.master_id.map(M.dv_ai2)
    steel = r.family.eq('ai_first') & r.fdv.eq(1) & r.output_hs6.str.startswith('7304') & r.final_route.isin(
        ['recycle_direct', 'ingredient'])
    q1, both = steel & v1.eq('0') & v2.eq('1'), steel & v1.eq('1') & v2.eq('1')
    groups = {'q1_marked_0': q1 & r.truth.eq(0), 'both_marked_0': both & r.truth.eq(0), 'both_unsure': both & missing,
              'both_agreed': both & r.truth.eq(1), 'q1_agreed': q1 & r.truth.eq(1), 'q1_unsure': q1 & missing}
    res['steel_pairs'] = {'all': int(steel.sum())}
    for k, m in groups.items():
        res['steel_pairs'][k] = {'pairs': int(m.sum()), 'audit_id': r.audit_id[m].tolist() if k != 'both_agreed' else None,
                                 'share_of_ARG_MEX_records': a07.estimate(m.astype(float), r, W)['records_ARG_MEX']['est']}
    ok3 = ok.copy()
    ok3[q1] = 1.0
    res['q1_answer_correct'] = table(ok3, missing & ~q1, r, W)
    ok4 = ok.copy()
    ok4[steel] = 1.0
    res['q1_and_convention3_correct'] = table(ok4, missing & ~steel, r, W)
    upper = a07.estimate(ok.where(~missing, 1.0), r, W)
    res['upper_bound_interval'] = {k: upper[k]['ci95'] for k in SHOW}
    # where the reviewers split on final 0: copied codes against newly AI-coded ones
    res['final0_by_source'] = {}
    for fam, m in [('exact_copy', r.family.eq('exact_copy')), ('ai_coded', r.family.isin(['ai_own', 'ai_first', 'ai_concord'])),
                   ('rule_textile', r.family.eq('rule_textile'))]:
        g = r[m & r.fdv.eq(0)]
        res['final0_by_source'][fam] = {'pairs': len(g), 'both_auditors_1': int(g.status.str.startswith('1').sum()),
                                        'auditors_split': int(g.status.str.startswith('2').sum()),
                                        'marks_when_both_1': g[g.status.str.startswith('1')].August_dv.str.strip().str.lower().value_counts().to_dict()}
    # the unresolved pairs, by the question the two rule readers (AI, not blind, reference only) tied them to
    z = pd.concat([pd.read_excel(a07.OUT / 'audit_review_zh.xlsx', sheet_name=n, dtype=str).fillna('') for n in ('红', '黄')])
    ref = r.audit_id.map(z.set_index('audit_id')['依据']).fillna('')
    nat = r.audit_id.map(z.set_index('audit_id')['性质']).fillna('')
    pair_share = lambda m: a07.estimate(m.astype(float), r, W, by_pta=False)['pair_weighted']['est']
    res['unresolved_weight'] = {'all_agree': pair_share(~r.review), 'decided': pair_share(r.review & ~missing), 'unsure': pair_share(missing)}
    wait = missing & nat.eq('待教授定')
    res['unresolved_waiting_for_professor'] = {'pairs': int(wait.sum()), 'pair_weight': pair_share(wait), 'by_question': {}}
    for q in ('1', '2', '5', '7', '8', '9', '11'):
        m = wait & ref.str.contains(rf'问题 {q}(?!\d)')
        if m.any():
            res['unresolved_waiting_for_professor']['by_question'][q] = {'pairs': int(m.sum()), 'pair_weight': pair_share(m)}
    res['by_source'] = {}
    for fam, m in [('new_coded', r.family.ne('exact_copy'))] + [(f, r.family.eq(f)) for f in sorted(r.family.unique())]:
        t = table(ok.where(m), missing & m, r, W, keys=SHOW[:2], by_pta=False)
        res['by_source'][fam] = {'sample': int(m.sum()), 'with_true_value': int((m & ~missing).sum()),
                                 'wrong': int((m & ~missing & ok.eq(0)).sum()), 'unsure': int((m & missing).sum()), **t}
    done = r[~missing]
    wrong = done[done.fdv != done.truth]
    res['wrong'] = wrong[['audit_id', 'family', 'copy_from', 'final_DV', 'final_uncertain', 'final_route', 'input_hs6',
                          'output_hs6']].to_dict('records')
    ones = done[done.fdv == 1]
    res['final_1_by_uncertain'] = {u: {'with_true_value': len(g), 'correct': int((g.truth == 1).sum())}
                                   for u, g in ones.groupby('final_uncertain')}
    # review items marked 0 although the final is 0 and both auditors coded 1: what if they were 1
    held = r.review & r.status.str.startswith('1') & r.fdv.eq(0) & r.truth.eq(0)
    res['red_final0_marked_0'] = r.audit_id[held].tolist()
    o = ok.copy()
    o[held] = 0.0
    res['if_red_final0_marked_0_were_1'] = table(o, missing, r, W)
    # DV = 1 share in the sample. Scenario main_material: the X -> 7304 pairs marked 0 whose input is not mainly steel and whose
    # route is remelting (not inductors or wind generating sets, not the hearing aids on the ingredient route)
    main = r.audit_id.isin(['A017', 'A044', 'A074', 'A075', 'A090', 'A177', 'A053', 'A301'])
    main_wide = main | r.audit_id.isin(['A038', 'A092', 'A141'])    # plus the unsure pairs whose input is not mainly steel
    marks = r.truth.where(~missing, r.fdv)
    res['dv1_share'] = {}
    for name, t in [('final', r.fdv), ('q1_pairs_0', r.fdv.where(~(q1 & r.truth.eq(0)), 0.0)),
                    ('main_material', r.fdv.where(~main, 0.0)), ('main_material_wide', r.fdv.where(~main_wide, 0.0)),
                    ('unsure_as_final', marks), ('steel_unsure_0', marks.where(~(both & missing), 0.0)),
                    ('unsure_as_0', r.truth.where(~missing, 0.0)), ('unsure_as_1', r.truth.where(~missing, 1.0))]:
        e = a07.estimate(t, r, W)
        res['dv1_share'][name] = {k: {'est': e[k]['est'], 'ci95': e[k]['ci95']} for k in SHOW}
    json.dump(res, open(a07.FINAL / 'audit_summary.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
