"""Step 3.7 of a Round 1 run: the list of 1 + uncertain pairs for Round 2 and the measure of the run.

final/round2_uncertain_pairs_<DATE>.csv: every distinct pair with DV = 1 and uncertain = 1 in the run's final files, exact copies included, with hs_vintage, master_id, source, copy_from, both descriptions,
uncertain_reason, route, the two coders' codes and reasons, the policy that set it, and the agreements and records it appears in.
final/run_summary_<DATE>.md: shares of certain 0, certain 1 and 1 + uncertain, by agreement and for the run, by pairs and by records, by uncertain_reason, route and chapter, separating (a) pairs coded in this
round (AI coders, textile rules, self-pairs by rule), (b) copies from PTA 11-15 and earlier runs, (c) copies from PTA 1-10 (listed for information only, never re-judged; the Round 2 queue is (a) + (b)).
Run after the last 09: /usr/local/bin/python3 -I _work/13_run_report.py "<meters before and after, free text>"
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import DATE, FINAL, PTAS, RUN  # noqa: E402

OLD = {'ASEAN_JPN', 'PTA_2_5', 'PTA_6_10'}


def group(source, copy_from):
    return 'a coded now' if source != 'exact_copy' else ('c copy PTA 1-10' if copy_from in OLD else 'b copy PTA 11-15 or earlier run')


def cls(dv, unc):
    return 'certain 0' if dv == 0 else ('1 + uncertain' if unc == 1 else 'certain 1')


def shares(d, w=None):
    w = d.assign(n=1) if w is None else d.assign(n=d[w])
    t = w.groupby('class').n.sum()
    return {c: f'{int(t.get(c, 0)):,} ({t.get(c, 0) / max(t.sum(), 1):.1%})' for c in ('certain 0', 'certain 1', '1 + uncertain')}


def main():
    meters = sys.argv[1] if len(sys.argv) > 1 else '(not given)'
    cols = ['master_id', 'pta', 'hs_vintage', 'input_hs6', 'input_description', 'output_hs6', 'output_description', 'DV', 'uncertain', 'uncertain_reason', 'route', 'source', 'copy_from', 'policy',
            'dv_ai1', 'dv_ai2', 'why_ai1', 'why_ai2']
    R = pd.concat([pd.read_csv(FINAL / f'{p}_coded_{DATE}.csv', dtype=str, keep_default_na=False, usecols=cols) for p in PTAS if (FINAL / f'{p}_coded_{DATE}.csv').exists()],
                  ignore_index=True)
    R['DV'], R['uncertain'] = R.DV.astype(int), R.uncertain.astype(int)
    R['class'] = [cls(a, b) for a, b in zip(R.DV, R.uncertain)]
    R['group'] = [group(a, b) for a, b in zip(R.source, R.copy_from)]
    P = (R.groupby('master_id').agg(n_records=('pta', 'size'), ptas=('pta', lambda s: ';'.join(sorted(set(s)))), **{c: (c, 'first') for c in cols if c not in ('master_id', 'pta')},
                                    cls_=('class', 'first'), group=('group', 'first')).reset_index().rename(columns={'cls_': 'class'}))
    U = P[P['class'] == '1 + uncertain'].drop(columns=['class', 'DV', 'uncertain']).sort_values(['group', 'hs_vintage', 'input_hs6', 'output_hs6'])
    U.to_csv(FINAL / f'round2_uncertain_pairs_{DATE}.csv', index=False)
    rep = json.load(open(FINAL / 'combine_report.json'))
    pol = json.load(open(FINAL / 'policy_report.json'))
    L = [f'# {RUN}: measure of the 1 + uncertain group ({DATE})', '',
         f'Agreements with a final file: {R.pta.nunique()} of {len(PTAS)}. Records: {len(R):,}. Distinct pairs: {len(P):,}.', '',
         "**This run's shares do not stand for the whole of Round 1.** Most of its records are exact copies of pairs coded earlier; the shares of later runs, with more pairs coded anew, can differ.", '',
         '## The three classes', '', '| scope | weight | certain 0 | certain 1 | 1 + uncertain |', '|---|---|---|---|---|']
    for name, d in [('all', R)] + [(g, R[R.group == g]) for g in sorted(R.group.unique())]:
        L.append(f'| {name} | records | ' + ' | '.join(shares(d).values()) + ' |')
    for name, d in [('all', P)] + [(g, P[P.group == g]) for g in sorted(P.group.unique())]:
        L.append(f'| {name} | pairs | ' + ' | '.join(shares(d).values()) + ' |')
    L += ['', f'Round 2 queue = (a) + (b): {int(((P["class"] == "1 + uncertain") & ~P.group.str.startswith("c")).sum()):,} pairs '
              f'({int(R[(R["class"] == "1 + uncertain") & ~R.group.str.startswith("c")].shape[0]):,} records); (c) {int(((P["class"] == "1 + uncertain") & P.group.str.startswith("c")).sum()):,} pairs listed for information only.', '',
          '## By agreement (records)', '', '| agreement | records | certain 0 | certain 1 | 1 + uncertain | coded now | copies 11-15 / runs | copies 1-10 |', '|---|---:|---|---|---|---:|---:|---:|']
    for p, d in R.groupby('pta'):
        g = d.group.value_counts()
        L.append(f'| {p} | {len(d):,} | ' + ' | '.join(shares(d).values()) + f' | {g.get("a coded now", 0):,} | {g.get("b copy PTA 11-15 or earlier run", 0):,} | {g.get("c copy PTA 1-10", 0):,} |')
    a = P[P.group == 'a coded now']
    L += ['', '## Pairs coded in this round', '', f'Source: {a.source.value_counts().to_dict()}', '',
          '| uncertain_reason (pairs coded now) | pairs | records |', '|---|---:|---:|']
    ua = a[a['class'] == '1 + uncertain']
    for k, n in ua.uncertain_reason.value_counts().items():
        L.append(f'| {k or "(none)"} | {n:,} | {int(ua.n_records[ua.uncertain_reason == k].sum()):,} |')
    L += ['', '| route (pairs coded now) | certain 1 | 1 + uncertain |', '|---|---:|---:|']
    for k in a[a.DV == 1].route.value_counts().index:
        L.append(f'| {k} | {int(((a.route == k) & (a["class"] == "certain 1")).sum()):,} | {int(((a.route == k) & (a["class"] == "1 + uncertain")).sum()):,} |')
    L += ['', '| input chapter group (pairs coded now) | certain 0 | certain 1 | 1 + uncertain |', '|---|---:|---:|---:|']
    grp = a.input_hs6.str[:2].astype(int).map(lambda c: next(g for lo, hi, g in [(1, 24, '01-24 food'), (25, 38, '25-38 mineral/chemical'), (39, 49, '39-49 plastic/leather/wood/paper'),
                                                                                       (50, 67, '50-67 textile/footwear'), (68, 83, '68-83 stone/glass/metals'), (84, 97, '84-97 machines/other')] if lo <= c <= hi))
    for g_, d in a.groupby(grp):
        L.append(f'| {g_} | ' + ' | '.join(str(int((d["class"] == c).sum())) for c in ('certain 0', 'certain 1', '1 + uncertain')) + ' |')
    u = rep.get('units', {})
    L += ['', '## Coders, screen and usage', '', f"- Two coders on unit pairs: agreement {u.get('agreement_pairs')}, Cohen's kappa {u.get('kappa_pairs')}; pair sample kappa {rep.get('sample', {}).get('kappa')}; "
          f"textile rules against agreeing coders (weighted) {rep.get('textile_rule_audit_weighted')}.",
          f"- Screen pool {pol['screen_pool']['pairs']:,} pairs; set to 0 by both families {pol['screen_pool']['set_to_0_by_screen']:,}; rescue pool {pol['screen_pool']['rescue_pool']:,}.",
          f'- Usage meters: {meters}.', '', 'Files: `round2_uncertain_pairs_' + DATE + '.csv` (one row per pair), the record files `<PTA>_coded_' + DATE + '.csv/.dta`, `policy_report.json`, `combine_report.json`.']
    (FINAL / f'run_summary_{DATE}.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print('\n'.join(L[:30]))
    print(f'round 2 list: {len(U):,} pairs')


if __name__ == '__main__':
    main()
