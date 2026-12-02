"""Combine the two AI coders of a Round 1 run (one script for the HS2002 queue and the own-vintage queue; it replaces 06 and 06b of PTA 11-15) and audit the textile rules with the pair sample.

1. Units -> pairs: each coder's unit rows are resolved to pairs with the precedence pair > in > out > default.
2. Combining rule (I.9, I.10): both 0 -> DV 0; both 1 -> DV 1, uncertain if either gave basis = possible; they disagree -> DV 1, uncertain 1 (the screen, 11_screen.py, may later turn a clearly invalid 1 to 0).
3. Agreement: Cohen's kappa over unit pairs, unit default rows, by coder file, by input chapter group, and over the pair sample.
4. Audit (workflow 7d): on the textile pair sample, the share of textile-rule codes that match the coders where the coders agree, by rule, plus the weighted total. Sampled pairs take the two-coder result (source ai_sample; the rule's value stays in dv_auto).
5. mainly_material (one file for the whole round, in PTA_Run1): both no -> 'no'; both yes -> 'yes'; split or any unsure -> 'split'. Written to PTA_Run1/_work/coded/mainly_combined.csv, which 09 reads in every run.
Outputs: _work/coded/master_coded_combined.csv, own_coded.csv, sample_audit.csv, final/combine_report.json.

Run after both coders finished: /usr/local/bin/python3 -I _work/06_combine.py [--draft]   (--draft: coder 1 alone where coder 2 has no file yet, source ai1_only; for progress notes only)
                                /usr/local/bin/python3 -I _work/06_combine.py --mainly-only
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import AI, CODED, FINAL, RUN1  # noqa: E402

DEC = ['dv', 'route', 'step', 'basis', 'reason']
GROUPS = [(1, 5, '01-05 animal'), (6, 15, '06-15 plant/fats'), (16, 24, '16-24 food'), (25, 27, '25-27 mineral'), (28, 38, '28-38 chemical'), (39, 40, '39-40 plastic/rubber'), (41, 43, '41-43 leather'),
          (44, 49, '44-49 wood/paper'), (50, 67, '50-67 textile/footwear'), (68, 71, '68-71 stone/glass/jewel'), (72, 83, '72-83 metals'), (84, 85, '84-85 machinery'), (86, 89, '86-89 transport'), (90, 97, '90-97 other')]


def group(ch):
    return next((g for a, b, g in GROUPS if a <= ch <= b), 'other')


def kappa(a, b):
    a, b = np.asarray(a, int), np.asarray(b, int)
    if len(a) == 0:
        return None
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return round(float((po - pe) / (1 - pe)), 4) if pe < 1 else 1.0


def read_units(folder):
    fs = sorted(folder.glob('units_batch_*.csv'))
    if not fs:
        return pd.DataFrame(columns=['unit_id', 'scope', 'file'] + DEC)
    return pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False).assign(file=f.stem) for f in fs], ignore_index=True)


def resolve(mem, dec):
    """pair-level decision of one coder; later layers override earlier ones: default < out < in < pair"""
    res = mem[['master_id', 'unit_id', 'input_hs6', 'output_hs6']].copy()
    for c in DEC + ['scope']:
        res[c] = pd.Series(np.nan, index=res.index, dtype=object)
    sc = dec.scope
    lay = [(dec[sc == 'default'], ['unit_id'])]
    o = dec[sc.str.startswith('out:')].assign(output_hs6=lambda x: x.scope.str[4:])
    lay.append((o, ['unit_id', 'output_hs6']))
    i = dec[sc.str.startswith('in:')].assign(input_hs6=lambda x: x.scope.str[3:])
    lay.append((i, ['unit_id', 'input_hs6']))
    p = dec[sc.str.startswith('pair:')]
    p = p.assign(input_hs6=p.scope.str[5:11], output_hs6=p.scope.str[12:18])
    lay.append((p, ['unit_id', 'input_hs6', 'output_hs6']))
    for L, keys in lay:
        L = L.drop_duplicates(keys, keep='last')[keys + DEC + ['scope']]
        m = res[keys].merge(L, on=keys, how='left')
        hit = m.dv.notna().values
        for c in DEC + ['scope']:
            res.loc[hit, c] = m.loc[hit, c].values
    return res


def combine(d1, d2, r1, r2, s1, s2, b1, b2):
    """two-coder rule; returns DV, uncertain, route, step, uncertain_reason arrays"""
    d1, d2 = np.asarray(d1).astype(int), np.asarray(d2).astype(int)
    r1, r2 = np.asarray(r1), np.asarray(r2)
    b1, b2 = np.asarray(b1).astype(str), np.asarray(b2).astype(str)
    agree = d1 == d2
    dv = np.where(agree, d1, 1)
    possible = agree & (d1 == 1) & ((b1 == 'possible') | (b2 == 'possible'))
    unc = (~agree | possible).astype(int)
    why = np.where(~agree, 'AI coders disagree', np.where(possible, 'AI coder: possible (basis)', ''))
    route = np.where(agree, r1, np.where(d1 == 1, r1, r2))
    st1 = pd.to_numeric(pd.Series(np.asarray(s1)), errors='coerce').values
    st2 = pd.to_numeric(pd.Series(np.asarray(s2)), errors='coerce').values
    step = np.where(dv == 0, np.fmin(st1, st2), np.where(agree & (route == 'same_good'), 2, np.nan))
    return dv, unc, route, step, why


def combine_mainly(draft=False):
    """the two coders' answers on mainly_material, for the whole round"""
    inp = pd.read_csv(RUN1 / 'ai_coders/input/mainly_material.csv', dtype=str, keep_default_na=False)
    a = pd.read_csv(RUN1 / 'ai_coders/coder1_claude/mainly_material.csv', dtype=str, keep_default_na=False)
    f2 = RUN1 / 'ai_coders/coder2_codex/mainly_material.csv'
    if not f2.exists() and not draft:
        sys.exit('coder 2 has no mainly_material.csv yet')
    b = pd.read_csv(f2, dtype=str, keep_default_na=False) if f2.exists() else a.copy()
    assert (a.item_id.values == inp.item_id.values).all() and (b.item_id.values == inp.item_id.values).all(), 'mainly_material items differ from the input'
    d = inp[['item_id', 'hs_vintage', 'input_hs6', 'material']].copy()
    d['mainly_ai1'], d['reason_ai1'], d['mainly_ai2'], d['reason_ai2'] = a.mainly.values, a.reason.values, b.mainly.values, b.reason.values
    d['status'] = np.where((d.mainly_ai1 == 'no') & (d.mainly_ai2 == 'no'), 'no', np.where((d.mainly_ai1 == 'yes') & (d.mainly_ai2 == 'yes'), 'yes', 'split'))
    y1, y2 = d.mainly_ai1 == 'yes', d.mainly_ai2 == 'yes'
    d['yes_reason'] = np.where(y1, d.reason_ai1, np.where(y2, d.reason_ai2, np.where(d.mainly_ai1 == 'unsure', d.reason_ai1, d.reason_ai2)))
    d['no_reason'] = np.where(~y1 & y2, d.reason_ai1, np.where(y1 & ~y2, d.reason_ai2, np.where(d.mainly_ai1 == 'no', d.reason_ai1, np.where(d.mainly_ai2 == 'no', d.reason_ai2, ''))))
    (RUN1 / '_work/coded').mkdir(parents=True, exist_ok=True)
    d.to_csv(RUN1 / '_work/coded/mainly_combined.csv', index=False)
    rep = {'items': len(d), 'status': d.status.value_counts().to_dict(), 'coder1': d.mainly_ai1.value_counts().to_dict(), 'coder2': d.mainly_ai2.value_counts().to_dict(), 'draft': draft}
    print(json.dumps(rep, indent=1))
    return rep


def to_frame(F, Ui, Sb, sres):
    """write the units' and the sample's two-coder result on a pair table"""
    for c in ['DV', 'uncertain', 'locked']:
        F[c] = pd.to_numeric(F[c], errors='coerce')
    F['step'] = pd.to_numeric(F.step, errors='coerce')
    um = F.master_id.isin(Ui.index)
    for c in ['DV', 'uncertain', 'route', 'step', 'source', 'uncertain_reason']:
        F.loc[um, c] = F.loc[um, 'master_id'].map(Ui[c]).values
    F.loc[um, 'locked'] = 0
    F['unit_id'] = F.master_id.map(Ui.unit_id).fillna('')
    for c in DEC + ['scope']:
        for s in ('ai1', 'ai2'):
            v = F.master_id.map(Ui[f'{c}_{s}'])
            if c == 'dv' and f'dv_{s}' in F:                       # exact copies keep the AI codes copied from their master
                F[f'dv_{s}'] = np.where(um, v.fillna(''), F[f'dv_{s}'])
            elif c == 'reason' and f'why_{s}' in F:
                F[f'reason_{s}'] = np.where(um, v.fillna(''), F[f'why_{s}'])
            else:
                F[f'{c}_{s}'] = v.fillna('')
    F['dv_auto'] = np.nan
    sm = F.master_id.isin(Sb.index)
    F.loc[sm, 'dv_auto'] = F.loc[sm, 'DV']
    for c in DEC:
        for s in ('ai1', 'ai2'):
            F.loc[sm, f'{c}_{s}'] = F.loc[sm, 'master_id'].map(Sb[f'{c}_{s}']).values
    if len(Sb):
        for c in sres:
            F.loc[sm, c] = F.loc[sm, 'master_id'].map(sres[c]).values
    F.loc[sm, 'source'] = 'ai_sample'
    F.loc[sm, 'locked'] = (F.loc[sm, 'route'].eq('same_good') & F.loc[sm, 'uncertain'].astype(int).eq(0)).astype(int)
    left = F.DV.isna()
    if left.any():
        sys.exit(f'{int(left.sum())} pairs still without DV, e.g. {F.master_id[left].head().tolist()}')
    for c in ['DV', 'uncertain', 'locked']:
        F[c] = F[c].astype(int)
    F['step'] = pd.to_numeric(F.step, errors='coerce').astype('Int64')
    return F.drop(columns=[c for c in ('why_ai1', 'why_ai2') if c in F])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--coder1', default='coder1_claude')
    ap.add_argument('--coder2', default='coder2_codex')
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--mainly-only', action='store_true')
    args = ap.parse_args()
    if args.mainly_only:
        combine_mainly(args.draft)
        return
    FINAL.mkdir(parents=True, exist_ok=True)
    c1, c2 = AI / args.coder1, AI / args.coder2
    rep = {'run': datetime.datetime.now().isoformat(timespec='seconds'), 'coder1': str(c1), 'coder2': str(c2), 'draft': args.draft}
    H = pd.read_csv(CODED / 'master_coded_stage2.csv', dtype=str, keep_default_na=False)
    O = pd.read_csv(CODED / 'own_stage2.csv', dtype=str, keep_default_na=False)
    mem = pd.read_csv(CODED / 'unit_membership.csv', dtype=str, keep_default_na=False)
    key = pd.read_csv(CODED / 'sample_key.csv', dtype=str, keep_default_na=False)

    # ---- units -> pairs, combine, kappa
    u1, u2 = read_units(c1), read_units(c2)
    p1, p2 = resolve(mem, u1), resolve(mem, u2)
    have1, have2 = p1.dv.notna(), p2.dv.notna()
    rep['unit_pairs'] = len(mem)
    rep['unit_pairs_coded'] = {'coder1': int(have1.sum()), 'coder2': int(have2.sum())}
    if not have1.all():
        sys.exit(f'coder 1 has no decision for {int((~have1).sum())} unit pairs')
    if not have2.all() and not args.draft:
        sys.exit(f'coder 2 has no decision for {int((~have2).sum())} unit pairs; run with --draft for a preview')
    both = (have1 & have2).values
    U = mem[['master_id', 'unit_id', 'input_hs6']].copy()
    for c in DEC + ['scope']:
        U[c + '_ai1'] = p1[c].values
        U[c + '_ai2'] = p2[c].values
    U['DV'], U['uncertain'], U['route'], U['step'], U['uncertain_reason'] = np.nan, np.nan, '', np.nan, ''
    if both.any():
        dv, unc, route, step, why = combine(p1.dv[both], p2.dv[both], p1.route[both], p2.route[both], p1.step[both], p2.step[both], p1.basis[both], p2.basis[both])
        U.loc[both, 'DV'], U.loc[both, 'uncertain'], U.loc[both, 'route'], U.loc[both, 'step'] = dv, unc, route, step
        U.loc[both, 'uncertain_reason'] = why
    U['source'] = np.where(both, 'ai_units', 'ai1_only')
    one = ~both
    U.loc[one, 'DV'] = p1.dv[one].astype(int).values
    U.loc[one, 'uncertain'] = 0
    U.loc[one, 'route'] = p1.route[one].values
    U.loc[one, 'step'] = pd.to_numeric(p1.step[one], errors='coerce').values
    b1, b2 = p1.dv[both].astype(int), p2.dv[both].astype(int)
    d1, d2 = u1[u1.scope == 'default'].set_index('unit_id').dv, u2[u2.scope == 'default'].set_index('unit_id').dv
    ud = pd.concat([d1.rename('a'), d2.rename('b')], axis=1).dropna()
    fmap = u1.drop_duplicates('unit_id').set_index('unit_id').file
    rep['units'] = {'pairs_both_coders': int(both.sum()), 'kappa_pairs': kappa(b1, b2), 'agreement_pairs': round(float((b1.values == b2.values).mean()), 4) if both.any() else None,
                    'kappa_unit_defaults': kappa(ud.a, ud.b), 'units_both_coders': len(ud), 'DV1_coder1': int(p1.dv[have1].astype(int).sum()), 'DV1_coder2': int(p2.dv[have2].astype(int).sum()),
                    'coder1_1_coder2_0': int(((b1 == 1) & (b2.values == 0)).sum()), 'coder1_0_coder2_1': int(((b1 == 0) & (b2.values == 1)).sum()),
                    'DV1': int((U.DV == 1).sum()), 'DV0': int((U.DV == 0).sum()), 'uncertain': int(U.uncertain.sum()), 'uncertain_reason': U.uncertain_reason.value_counts().to_dict(),
                    'exceptions_ai1': int((u1.scope != 'default').sum()), 'exceptions_ai2': int((u2.scope != 'default').sum())}
    if both.any():
        grp = mem.input_hs6.str[:2].astype(int).map(group)
        stat = lambda m: {'pairs': int(m.sum()), 'kappa': kappa(p1.dv[m], p2.dv[m]), 'agree': round(float((p1.dv[m] == p2.dv[m]).mean()), 4),  # noqa: E731
                          'coder1_DV1': round(float(p1.dv[m].astype(int).mean()), 4), 'coder2_DV1': round(float(p2.dv[m].astype(int).mean()), 4)}
        rep['units']['kappa_by_input_group'] = {g: stat(m) for g in sorted(grp.unique()) for m in [both & (grp == g).values] if m.any()}
        ch = mem.input_hs6.str[:2]
        rep['units']['kappa_by_input_chapter'] = {g: stat(m) for g in sorted(ch.unique()) for m in [both & (ch == g).values] if m.any()}
        fl = mem.unit_id.map(fmap)
        rep['units']['kappa_by_file'] = {g: stat(m) for g in sorted(fl.dropna().unique()) for m in [both & (fl == g).values] if m.any()}

    # ---- textile pair sample: coders vs the textile rules
    f1, f2 = c1 / 'sample_pairs.csv', c2 / 'sample_pairs.csv'
    s1 = pd.read_csv(f1, dtype=str, keep_default_na=False) if f1.exists() else pd.DataFrame(columns=['item_id'] + DEC)
    s2 = pd.read_csv(f2, dtype=str, keep_default_na=False) if f2.exists() else pd.DataFrame(columns=['item_id'] + DEC)
    S = key.merge(s1.add_suffix('_ai1').rename(columns={'item_id_ai1': 'item_id'}), on='item_id', how='left')
    S = S.merge(s2.add_suffix('_ai2').rename(columns={'item_id_ai2': 'item_id'}), on='item_id', how='left')
    S['dv_rule'] = S.DV.astype(int)
    sb = S.dv_ai1.fillna('').ne('') & S.dv_ai2.fillna('').ne('')
    if not args.draft and not sb.all():
        sys.exit(f'{int((~sb).sum())} sample items lack a code from both coders; run with --draft for a preview')
    S['n_both'] = sb
    S['agree'] = sb & (S.dv_ai1 == S.dv_ai2)
    S['dv_cons'] = np.where(S.agree, pd.to_numeric(S.dv_ai1, errors='coerce'), np.nan)
    S['DV_ai'] = np.where(sb, np.where(S.agree, S.dv_cons, 1), np.nan)
    S['weight'] = S.weight.astype(float)
    rep['sample'] = {'items': len(S), 'both_coders': int(sb.sum()), 'kappa': kappa(S.dv_ai1[sb], S.dv_ai2[sb]), 'agreement': round(float(S.agree[sb].mean()), 4) if sb.any() else None}
    a = S[S.agree]
    rep['textile_rule_audit'] = {r: {'n': len(g), 'coders_agree': int(g.agree.sum()), 'rule_acc_vs_agreed': round(float((g[g.agree].dv_rule == g[g.agree].dv_cons).mean()), 4) if g.agree.any() else None,
                                     'rule_DV1': int(g.dv_rule.sum()), 'coders_DV1_agreed': int((g.dv_cons == 1).sum())} for r, g in S.groupby('rule_id')}
    rep['textile_rule_audit_weighted'] = round(float(np.average(a.dv_rule == a.dv_cons, weights=a.weight)), 4) if len(a) else None
    S.to_csv(CODED / 'sample_audit.csv', index=False)

    # ---- pair tables
    Ui = U.set_index('master_id')
    Sb = S[sb].set_index('master_id')
    sres = pd.DataFrame(columns=['DV', 'uncertain', 'route', 'step', 'uncertain_reason'])
    if len(Sb):
        dv, unc, route, step, why = combine(Sb.dv_ai1, Sb.dv_ai2, Sb.route_ai1, Sb.route_ai2, Sb.step_ai1, Sb.step_ai2, Sb.basis_ai1, Sb.basis_ai2)
        sres = pd.DataFrame({'DV': dv, 'uncertain': unc, 'route': route, 'step': step, 'uncertain_reason': why}, index=Sb.index)
    F = to_frame(H, Ui, Sb, sres)
    F.to_csv(CODED / 'master_coded_combined.csv', index=False)
    G = to_frame(O, Ui, Sb, sres)
    G.drop(columns='queue').to_csv(CODED / 'own_coded.csv', index=False)
    rep['dv0_without_step'] = int(((F.DV == 0) & F.step.isna()).sum() + ((G.DV == 0) & G.step.isna()).sum())
    rep['pairs'] = {'hs2002': len(F), 'own': len(G), 'source_hs2002': F.source.value_counts().to_dict(), 'source_own': G.source.value_counts().to_dict()}
    json.dump(rep, open(FINAL / ('combine_report_draft.json' if args.draft else 'combine_report.json'), 'w'), indent=1, default=str)
    print(json.dumps({k: rep.get(k) for k in ['unit_pairs_coded', 'sample', 'textile_rule_audit_weighted', 'dv0_without_step', 'pairs']}, indent=1, default=str))
    print(json.dumps({k: v for k, v in rep['units'].items() if not k.startswith('kappa_by')}, indent=1, default=str))


if __name__ == '__main__':
    main()
