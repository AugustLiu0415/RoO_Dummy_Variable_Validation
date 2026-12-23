"""A1 screen of one-sided 1s (decision of 2026-10-28; rules Coding_Rules_2026_11_04.md, I.9, I.10): build, check, combine.

Round 1 version of PTA_11_15/_work/11_screen.py: descriptions in every vintage (config.EDITIONS); one folder ai_coders/screen_a1/ for all vintages (no --own round); the second screener's file omits claim_reason, the reason of the
coder who coded the pair 1 (Prof. Zhang, 3 November); one-sided 1s made by the mainly_material result carry the yes-reason as claim and the no-reason as counter; the rescue pool also holds the other pairs a convention set to 0.
screen_pool.csv also lists the one-sided 1s that convention 3 or P_Q1_1 settled (pool_class settled_*); build screens only pool_class A1, as the workflow says ("a one-sided 1 that no convention
settles is screened"; August, 2026-11-01; Prof. Zhang, 2 November). No calibration items (no audit sample at that point).
The pool is written by 09_apply_policy.py (_work/coded/screen_pool.csv): pairs of PTA 11-15 coded 1 by one AI coder and 0
by the other. A screener reads the claim of the coder who coded 1 and the answer of
the one who coded 0, and says whether the 1 is clearly invalid. A pair turns 0 only when both model families say so:
Claude screens the whole pool; Codex screens the pairs Claude found invalid (blind to Claude's verdicts).

  build     ai_coders/screen_a1/input/screen_batch_NN.csv (whole pool, units kept together, ~400 pairs per batch)
            and screen_calib.csv (the audit items in the pool; their true values stay in _work/coded/screen_calib_key.csv)
  check     <claude|codex> [stem ...]: every output row present, verdict valid/invalid, step 3-6 for invalid, reason
  codex     ai_coders/screen_a1/input_codex/screen_batch_NN.csv: the pairs Claude found invalid, without claim_reason
  combine   _work/coded/screen_final.csv (pairs both families found invalid, read by 09) and screen_report.json
Rescue of the pairs convention 3 set to 0 (_work/coded/rescue_pool.csv, written by 09): is there another specific route?
  rescue_build    ai_coders/screen_a1/input/rescue_batch_NN.csv
  rescue_check    [stem ...]: Claude's output, header item_id,verdict,route,reason (valid needs a route of dv 1)
  rescue_combine  _work/coded/screen_rescue.csv (pairs back to 1 + uncertain, read by 09)

Run: /usr/local/bin/python3 -I _work/11_screen.py build|check|codex|combine, or rescue_build|rescue_add|rescue_check|rescue_combine
     ROO_SCREEN_DIR=<folder name under ai_coders> and ROO_SCREEN_SFX=<suffix> select the folder and the key files of a later screen of the same batch.

Swapped order (Run 2, August 2026-11-06: Claude's weekly usage ran out after 29 batches, Codex screens the rest first). The rule is unchanged: a pair turns 0
only when both families find it invalid, each blind to the other. In the swapped batches the order is reversed, and the rule of 3 November follows the
order: the first screener (Codex) reads the full input file with claim_reason, the second (Claude) reads only Codex's invalids, without claim_reason.
  swap        writes _work/coded/screen_swap.json: the batches with no Claude output yet (Codex screens them first)
  check codex_full <stem>   Codex's output in ai_coders/screen_a1/codex_full/, input ai_coders/screen_a1/input/
  claude2     ai_coders/screen_a1/input_claude2/screen_batch_NN.csv: the pairs Codex found invalid in a finished swapped batch, without claim_reason
  check claude2 <stem>      Claude's output in ai_coders/screen_a1/claude2/
  combine     both orders: pairs invalid for both families

  combine --partial   the batches finished so far, written to _work/coded/partial/ (see _work/Workflow_Rule_2026_12_02.md)
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import AI, CODED, EDITIONS, REF_ED  # noqa: E402

DIR = AI / os.environ.get('ROO_SCREEN_DIR', 'screen_a1')
SFX = os.environ.get('ROO_SCREEN_SFX', '')               # key and result files of a later screen of the same batch
POOL = CODED / 'screen_pool.csv'
BATCH = 400
COLS = ['item_id', 'unit', 'vintage', 'input_hs6', 'input_description', 'output_hs6', 'output_description',
        'claim_route', 'claim_reason', 'counter_reason']
COLS_CODEX = [c for c in COLS if c != 'claim_reason']      # the second screener does not see the reason of the coder who coded the pair 1
OUT_COLS = ['item_id', 'verdict', 'step', 'reason']
RESCUE_POOL = CODED / f'rescue_pool{SFX}.csv'
RESCUE_COLS = ['item_id', 'unit', 'vintage', 'input_hs6', 'input_description', 'output_hs6', 'output_description',
               'excluded_because', 'claim_reason', 'counter_reason']
RESCUE_OUT = ['item_id', 'verdict', 'route', 'reason']
ROUTES1 = {'same_good', 'forward', 'ingredient', 'component', 'reconstitute', 'mixture', 'recycle_waste', 'feed',
           'sibling_intermediate'}


def described(P):
    ctx = importlib_05c()
    text = {}
    for v in sorted(set(P.vintage)):
        assert v in REF_ED, v
        text[v] = lambda code, e=ctx.Context(REF_ED[v]): f"{e.txt.get(code[:4], '')} | {e.describe(code)}".strip(' |')
    P['input_description'] = [text[v](c) for v, c in zip(P.vintage, P.input_hs6)]
    P['output_description'] = [text[v](c) for v, c in zip(P.vintage, P.output_hs6)]
    return P


def importlib_05c():
    import importlib.util
    spec = importlib.util.spec_from_file_location('enrich05c', Path(__file__).with_name('05c_enrich_other_texts.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def build():
    P = pd.read_csv(POOL, dtype=str, keep_default_na=False)
    P = P[P.pool_class == 'A1'].copy()                       # settled one-sided 1s are not screened (workflow)
    if any(f for w in ('claude', 'codex', 'input_codex') for f in (DIR / w).glob('screen_*.csv')):
        sys.exit(f'screen outputs exist in {DIR}: item ids would change; move them away first')
    if not len(P):
        print('no pairs to screen')
        return
    for f in (DIR / 'input').glob('screen_*.csv'):            # no stale batches from an earlier build
        f.unlink()
    one1 = P.dv_ai1 == '1'
    P['claim_route'] = P.route_ai1.where(one1, P.route_ai2)
    P['claim_reason'] = P.why_ai1.where(one1, P.why_ai2)
    P['counter_reason'] = P.why_ai2.where(one1, P.why_ai1)
    # one-sided 1s made by the mainly_material result (4 November): the coders differ on whether the input is mainly of the material
    split = P.policy.str.contains('P_MM_split')
    P.loc[split, 'claim_route'] = 'recycle_direct'
    P.loc[split, 'claim_reason'] = P.mm_claim[split]
    P.loc[split, 'counter_reason'] = P.mm_counter[split]
    # a coder who coded the pair 1 on another route: the screener must see that route too, or the screen could turn a real route to 0 unseen
    r1 = (P.dv_ai1 == '1') & (P.route_ai1 != 'recycle_direct')
    r2 = (P.dv_ai2 == '1') & (P.route_ai2 != 'recycle_direct')
    P.loc[split & r1, 'claim_reason'] = P.claim_reason[split & r1] + ' Route also named by a coder: ' + P.route_ai1[split & r1] + ': ' + P.why_ai1[split & r1]
    P.loc[split & r2, 'claim_reason'] = P.claim_reason[split & r2] + ' Route also named by a coder: ' + P.route_ai2[split & r2] + ': ' + P.why_ai2[split & r2]
    P.loc[split & (r1 | r2), 'claim_route'] = P.route_ai1.where(r1, P.route_ai2)[split & (r1 | r2)]
    # both coders coded 1, one by remelting alone, which does not count: the claim is the other coder's route
    oth = P.policy.str.contains('P_MM_other')
    first = P.route_ai1 != 'recycle_direct'
    P.loc[oth, 'claim_route'] = P.route_ai1.where(first, P.route_ai2)[oth]
    P.loc[oth, 'claim_reason'] = P.why_ai1.where(first, P.why_ai2)[oth]
    P.loc[oth, 'counter_reason'] = 'The other coder named only remelting and both coders answered that the input is not mainly of the material.'
    P = described(P).sort_values(['vintage', 'input_hs6', 'output_hs6']).reset_index(drop=True)
    P['unit'] = P.vintage.str[2:] + ':' + P.input_hs6.str[:4] + '>' + P.output_hs6.str[:4]
    P['item_id'] = [f'S{i:05d}' for i in range(1, len(P) + 1)]
    (DIR / 'input').mkdir(parents=True, exist_ok=True)
    batch, size, b = [], 0, 1
    for _, g in P.groupby('unit', sort=False):
        if size and size + len(g) > BATCH:
            pd.concat(batch)[COLS].to_csv(DIR / 'input' / f'screen_batch_{b:02d}.csv', index=False)
            batch, size, b = [], 0, b + 1
        batch.append(g)
        size += len(g)
    pd.concat(batch)[COLS].to_csv(DIR / 'input' / f'screen_batch_{b:02d}.csv', index=False)
    P[['item_id', 'vintage', 'input_hs6', 'output_hs6', 'n_records', 'dv_ai1', 'dv_ai2', 'pool_class']].to_csv(
        CODED / f'screen_key{SFX}.csv', index=False)
    print(f'{len(P)} pairs, {P.unit.nunique()} units, {b} batches; classes {P.pool_class.value_counts().to_dict()}; vintages {P.vintage.value_counts().to_dict()}')


def problems(inp, out):
    bad = []
    if list(out.columns) != OUT_COLS:
        return [f'header {list(out.columns)}']
    if len(out) != len(inp) or (out.item_id.values != inp.item_id.values).any():
        bad.append('item ids differ from the input (one row per input row, same order)')
    for r in out.itertuples():
        if r.verdict not in ('valid', 'invalid'):
            bad.append(f'{r.item_id}: verdict')
        elif r.verdict == 'invalid' and r.step not in ('3', '4', '5', '6'):
            bad.append(f'{r.item_id}: invalid needs step 3, 4, 5 or 6')
        elif r.verdict == 'valid' and r.step != '':
            bad.append(f'{r.item_id}: step must be empty for valid')
        if len(str(r.reason).strip()) < 15:
            bad.append(f'{r.item_id}: reason too short')
    return bad


SWAP = CODED / f'screen_swap{SFX}.json'
SRC = {'claude': 'input', 'codex': 'input_codex', 'codex_full': 'input', 'claude2': 'input_claude2'}


def swapped():
    return json.load(open(SWAP))['batches'] if SWAP.exists() else []


def check(who, stems):
    src = DIR / SRC[who]
    if stems:
        files = [src / f'{s}.csv' for s in stems]
    elif who == 'codex_full':
        files = [src / f'{s}.csv' for s in swapped()]
    else:
        files = sorted(src.glob('screen_*.csv'))
        if who == 'claude':
            files = [f for f in files if f.stem not in set(swapped())]
    ok = True
    for f in files:
        o = DIR / who / f.name
        if not o.exists():
            print(f'{f.stem}: missing')
            ok = False
            continue
        bad = problems(pd.read_csv(f, dtype=str, keep_default_na=False), pd.read_csv(o, dtype=str,
                                                                                    keep_default_na=False))
        print(f'{f.stem}: ' + ('OK' if not bad else f'{len(bad)} problems: ' + '; '.join(bad[:8])))
        ok &= not bad
    return ok


def verdicts(who):
    rows = [pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted((DIR / who).glob('screen_batch_*.csv'))]
    return pd.concat(rows).set_index('item_id') if rows else pd.DataFrame(columns=OUT_COLS[1:])


def codex_inputs():
    """Codex inputs for every batch Claude has finished (complete output); rerun to add batches as they finish"""
    C = verdicts('claude')
    inv = set(C.index[C.verdict == 'invalid'])
    (DIR / 'input_codex').mkdir(exist_ok=True)
    n, waiting = 0, []
    swap = set(swapped())
    for f in sorted((DIR / 'input').glob('screen_batch_*.csv')):
        if f.stem in swap:
            continue
        d = pd.read_csv(f, dtype=str, keep_default_na=False)
        o = DIR / 'claude' / f.name
        if not o.exists() or len(pd.read_csv(o, dtype=str)) != len(d):
            waiting.append(f.stem)
            continue
        d = d[d.item_id.isin(inv)]
        if len(d) and not (DIR / 'input_codex' / f.name).exists():
            d[COLS_CODEX].to_csv(DIR / 'input_codex' / f.name, index=False)
            n += len(d)
    print(f'{n} pairs Claude found invalid written to {DIR / "input_codex"} (new files only); Claude not finished: '
          f'{len(waiting)} batches; swapped batches (Codex first): {len(swap)}')


def make_swap():
    """the batches with no Claude output yet: Codex screens them first (order swapped)"""
    if SWAP.exists():
        sys.exit(f'{SWAP} exists: {len(swapped())} batches already swapped')
    todo = [f.stem for f in sorted((DIR / 'input').glob('screen_batch_*.csv')) if not (DIR / 'claude' / f.name).exists()]
    json.dump({'batches': todo, 'why': 'Claude weekly usage ran out; Codex screens these batches first (August, 2026-11-06)'}, open(SWAP, 'w'), indent=1)
    print(f'{len(todo)} batches swapped: {todo[0]} ... {todo[-1]}' if todo else 'no batch to swap')


def claude2_inputs():
    """Claude's inputs for every swapped batch Codex has finished: the pairs Codex found invalid, without claim_reason"""
    (DIR / 'input_claude2').mkdir(exist_ok=True)
    n, waiting = 0, []
    for s in swapped():
        d = pd.read_csv(DIR / 'input' / f'{s}.csv', dtype=str, keep_default_na=False)
        o = DIR / 'codex_full' / f'{s}.csv'
        if not o.exists() or problems(d, pd.read_csv(o, dtype=str, keep_default_na=False)):
            waiting.append(s)
            continue
        X = pd.read_csv(o, dtype=str, keep_default_na=False)
        d = d[d.item_id.isin(set(X.item_id[X.verdict == 'invalid']))]
        if len(d) and not (DIR / 'input_claude2' / f'{s}.csv').exists():
            d[COLS_CODEX].to_csv(DIR / 'input_claude2' / f'{s}.csv', index=False)
            n += len(d)
    print(f'{n} pairs Codex found invalid written to {DIR / "input_claude2"} (new files only); Codex not finished: {len(waiting)} batches')


def finished(who, src, stems=None):
    """item ids of the batches whose output is complete and passes the check"""
    done = set()
    for f in sorted((DIR / src).glob('screen_batch_*.csv')):
        if stems is not None and f.stem not in stems:
            continue
        o = DIR / who / f.name
        if o.exists():
            d = pd.read_csv(f, dtype=str, keep_default_na=False)
            if not problems(d, pd.read_csv(o, dtype=str, keep_default_na=False)):
                done |= set(d.item_id)
    return done


def combine(partial=False):
    # Run 4 rule of 2026-12-02: see _work/Workflow_Rule_2026_12_02.md (screen_agree.csv for option A; screen_final.csv is only a marker)
    K = pd.read_csv(CODED / f'screen_key{SFX}.csv', dtype=str).set_index('item_id')
    C, X = verdicts('claude'), verdicts('codex')
    swap = set(swapped())
    where = pd.concat([pd.read_csv(f, dtype=str, usecols=['item_id']).assign(batch=f.stem)
                       for f in sorted((DIR / 'input').glob('screen_batch_*.csv'))]).set_index('item_id').batch
    assert set(where.index) == set(K.index), 'input batches and key differ'
    normal, swapped_items = set(where.index[~where.isin(swap)]), set(where.index[where.isin(swap)])
    out_dir = CODED / 'partial' if partial else CODED
    pending = {}
    if partial:   # finished Claude batches only; a Claude invalid without a Codex verdict yet is not marked
        normal = normal & finished('claude', 'input', set(where[~where.isin(swap)]))
        C = C.loc[sorted(normal)]
        X = X[X.index.isin(normal)]
        swapped_items = swapped_items & finished('codex_full', 'input', swap)
        out_dir.mkdir(exist_ok=True)
    # Claude first, Codex second
    assert set(C.index) == normal, 'Claude screen incomplete (batches in Claude-first order)'
    inv_c = set(C.index[C.verdict == 'invalid'])
    if partial:
        pending['claude_invalid_without_codex_verdict'] = len(inv_c - set(X.index))
    else:
        assert inv_c <= set(X.index), 'Codex has not screened every pair Claude found invalid'
    both1 = inv_c & set(X.index[X.verdict == 'invalid'])
    # Codex first, Claude second (swapped batches)
    XF, C2 = verdicts('codex_full'), verdicts('claude2')
    if partial:
        XF = XF[XF.index.isin(swapped_items)]
    assert set(XF.index) == swapped_items, 'Codex screen of the swapped batches incomplete'
    inv_x = set(XF.index[XF.verdict == 'invalid'])
    if partial:
        pending['codex_invalid_without_claude_verdict'] = len(inv_x - set(C2.index))
    else:
        assert inv_x <= set(C2.index), 'Claude has not screened every pair Codex found invalid'
    both2 = inv_x & set(C2.index[C2.verdict == 'invalid'])
    # option A (rule of 2026-12-02): Claude 0 / Codex 1 pairs the Claude screener judged valid (first screener in the normal order, second in the swapped)
    c01 = set(K.index[(K.dv_ai1 == '0') & (K.dv_ai2 == '1')])
    agree = sorted((set(C.index[C.verdict == 'valid']) | set(C2.index[C2.verdict == 'valid'] if len(C2) else [])) & c01)
    K.loc[agree, ['vintage', 'input_hs6', 'output_hs6']].reset_index().rename(columns={'index': 'item_id'}).to_csv(out_dir / f'screen_agree{SFX}.csv', index=False)
    b1, b2 = sorted(both1), sorted(both2)
    out = pd.concat([
        K.loc[b1, ['vintage', 'input_hs6', 'output_hs6']].assign(step=X.loc[b1, 'step'].values, reason_claude=C.loc[b1, 'reason'].values,
                                                                 reason_codex=X.loc[b1, 'reason'].values, order='claude_first'),
        K.loc[b2, ['vintage', 'input_hs6', 'output_hs6']].assign(step=C2.loc[b2, 'step'].values, reason_claude=C2.loc[b2, 'reason'].values,
                                                                 reason_codex=XF.loc[b2, 'reason'].values, order='codex_first')])
    both = b1 + b2
    out.reset_index().rename(columns={'index': 'item_id'}).to_csv(out_dir / f'screen_final{SFX}.csv', index=False)
    rep = {'partial': partial, 'pending': pending, 'pool': len(K), 'screened_pairs': len(normal) + len(swapped_items),
           'screened_records': int(K.loc[sorted(normal | swapped_items), 'n_records'].astype(int).sum()),
           'rule_2026_12_02': {'agree_pairs_claude0_codex1_valid': len(agree), 'agree_records': int(K.loc[agree, 'n_records'].astype(int).sum())},
           'claude_first': {'pairs': len(normal), 'claude_invalid': len(inv_c), 'codex_invalid_of_those': len(both1)},
           'codex_first': {'batches': len(swap), 'pairs': len(swapped_items), 'codex_invalid': len(inv_x), 'claude_invalid_of_those': len(both2)},
           'claude_invalid': len(inv_c), 'codex_invalid_of_those': len(both1), 'codex_valid_of_those': len(inv_c) - len(both1),
           'both_invalid': len(both), 'records_both_invalid': int(K.loc[both, 'n_records'].astype(int).sum()),
           'by_class': {c: {'pool': int((K.pool_class == c).sum()),
                            'both_invalid': int(K.loc[both].pool_class.eq(c).sum())}
                        for c in sorted(K.pool_class.unique())}}
    json.dump(rep, open(out_dir / f'screen_report{SFX}.json', 'w'), indent=1, default=str)
    print(json.dumps(rep, indent=1, default=str))


def excluded_because(a, b, policy=''):
    """why a convention excludes the route claimed for a -> b"""
    if 'P_MM0' in policy:
        return 'the input does not consist mainly of the material of the output: remelting is no route (I.10 #6)'
    if 'P_REFIT0' in policy:
        return 'two different final goods: re-sewing, cutting down or re-equipping one to resemble the other is not a true refit (I.10 #8)'
    if '4007' <= a[:4] <= '4017' and b[:2] == '40':
        return 'vulcanised rubber cannot be remelted'
    if a[:2] == '39' and b[:2] == '39':
        return 'thermoset or cellulose plastic, or a different polymer: cannot be remelted into the output'
    if a[:2] == '37' and b[:2] == '37':
        return 'film cannot be re-made into other film or chemicals by remelting'
    return 'remelting into a finished product is not an input route'


def rescue_build():
    P = pd.read_csv(RESCUE_POOL, dtype=str, keep_default_na=False)
    if not len(P):
        print('no pairs for the rescue screen')
        pd.DataFrame(columns=['item_id', 'vintage', 'input_hs6', 'output_hs6', 'n_records']).to_csv(CODED / f'rescue_key{SFX}.csv', index=False)
        return
    one1 = P.dv_ai1 == '1'
    P['claim_reason'] = P.why_ai1.where(one1, P.why_ai2)
    both = (P.dv_ai1 == '1') & (P.dv_ai2 == '1')
    P['counter_reason'] = P.why_ai2.where(one1 & ~both, P.why_ai1.where(~one1, ''))
    P.loc[both, 'claim_reason'] = P.why_ai1[both] + ' / ' + P.why_ai2[both]
    P['excluded_because'] = [excluded_because(a, b, c) for a, b, c in zip(P.input_hs6, P.output_hs6, P.policy)]
    P = described(P).sort_values(['vintage', 'input_hs6', 'output_hs6']).reset_index(drop=True)
    P['unit'] = P.vintage.str[2:] + ':' + P.input_hs6.str[:4] + '>' + P.output_hs6.str[:4]
    P['item_id'] = [f'R{i:05d}' for i in range(1, len(P) + 1)]
    (DIR / 'input').mkdir(parents=True, exist_ok=True)
    batch, size, b = [], 0, 1
    for _, g in P.groupby('unit', sort=False):
        if size and size + len(g) > BATCH:
            pd.concat(batch)[RESCUE_COLS].to_csv(DIR / 'input' / f'rescue_batch_{b:02d}.csv', index=False)
            batch, size, b = [], 0, b + 1
        batch.append(g)
        size += len(g)
    pd.concat(batch)[RESCUE_COLS].to_csv(DIR / 'input' / f'rescue_batch_{b:02d}.csv', index=False)
    P[['item_id', 'vintage', 'input_hs6', 'output_hs6', 'n_records']].to_csv(CODED / f'rescue_key{SFX}.csv', index=False)
    print(f'{len(P)} pairs, {P.unit.nunique()} units, {b} rescue batches')


def rescue_add():
    """rescue batch for pairs a convention set to 0 that are not screened yet (after a change of the conventions); item ids continue"""
    K = pd.read_csv(CODED / f'rescue_key{SFX}.csv', dtype=str)
    P = pd.read_csv(RESCUE_POOL, dtype=str, keep_default_na=False)
    seen = set(zip(K.vintage, K.input_hs6, K.output_hs6))
    P = P[[k not in seen for k in zip(P.vintage, P.input_hs6, P.output_hs6)]].copy()
    if not len(P):
        print('no new pairs')
        return
    one1 = P.dv_ai1 == '1'
    P['claim_reason'] = P.why_ai1.where(one1, P.why_ai2)
    both = (P.dv_ai1 == '1') & (P.dv_ai2 == '1')
    P['counter_reason'] = P.why_ai2.where(one1 & ~both, P.why_ai1.where(~one1, ''))
    P.loc[both, 'claim_reason'] = P.why_ai1[both] + ' / ' + P.why_ai2[both]
    P['excluded_because'] = [excluded_because(a, b, c) for a, b, c in zip(P.input_hs6, P.output_hs6, P.policy)]
    P = described(P).sort_values(['vintage', 'input_hs6', 'output_hs6']).reset_index(drop=True)
    P['unit'] = P.vintage.str[2:] + ':' + P.input_hs6.str[:4] + '>' + P.output_hs6.str[:4]
    start = int(K.item_id.str[1:].astype(int).max()) + 1
    P['item_id'] = [f'R{i:05d}' for i in range(start, start + len(P))]
    b = len(list((DIR / 'input').glob('rescue_batch_*.csv'))) + 1
    P[RESCUE_COLS].to_csv(DIR / 'input' / f'rescue_batch_{b:02d}.csv', index=False)
    pd.concat([K, P[['item_id', 'vintage', 'input_hs6', 'output_hs6', 'n_records']]]).to_csv(CODED / f'rescue_key{SFX}.csv',
                                                                                             index=False)
    print(f'{len(P)} new pairs -> rescue_batch_{b:02d}.csv')


def rescue_check(stems):
    files = [DIR / 'input' / f'{s}.csv' for s in stems] if stems else sorted((DIR / 'input').glob('rescue_batch_*.csv'))
    ok = True
    for f in files:
        o = DIR / 'claude' / f.name
        if not o.exists():
            print(f'{f.stem}: missing')
            ok = False
            continue
        inp, out = pd.read_csv(f, dtype=str, keep_default_na=False), pd.read_csv(o, dtype=str, keep_default_na=False)
        bad = []
        if list(out.columns) != RESCUE_OUT:
            bad.append(f'header {list(out.columns)}')
        elif len(out) != len(inp) or (out.item_id.values != inp.item_id.values).any():
            bad.append('item ids differ from the input')
        else:
            for r in out.itertuples():
                if r.verdict == 'valid' and r.route not in ROUTES1:
                    bad.append(f'{r.item_id}: valid needs a route of dv 1 (not recycle_direct)')
                elif r.verdict == 'invalid' and r.route != 'none':
                    bad.append(f'{r.item_id}: invalid needs route none')
                elif r.verdict not in ('valid', 'invalid'):
                    bad.append(f'{r.item_id}: verdict')
                if len(str(r.reason).strip()) < 15:
                    bad.append(f'{r.item_id}: reason too short')
        print(f'{f.stem}: ' + ('OK' if not bad else f'{len(bad)} problems: ' + '; '.join(bad[:8])))
        ok &= not bad
    return ok


def rescue_combine():
    K = pd.read_csv(CODED / f'rescue_key{SFX}.csv', dtype=str).set_index('item_id')
    V = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False)
                   for f in sorted((DIR / 'claude').glob('rescue_batch_*.csv'))]).set_index('item_id')
    assert set(K.index) <= set(V.index), 'rescue screen incomplete'
    v = V[V.verdict == 'valid']
    K.loc[v.index, ['vintage', 'input_hs6', 'output_hs6']].assign(route=v.route, reason=v.reason).reset_index().to_csv(
        CODED / f'screen_rescue{SFX}.csv', index=False)
    print(f'{len(v)} of {len(K)} pairs back to 1 + uncertain; routes {v.route.value_counts().to_dict()}')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'build':
        build()
    elif cmd == 'check':
        sys.exit(0 if check(sys.argv[2], sys.argv[3:]) else 1)
    elif cmd == 'codex':
        codex_inputs()
    elif cmd == 'swap':
        make_swap()
    elif cmd == 'claude2':
        claude2_inputs()
    elif cmd == 'combine':
        combine(partial='--partial' in sys.argv[2:])
    elif cmd == 'rescue_build':
        rescue_build()
    elif cmd == 'rescue_add':
        rescue_add()
    elif cmd == 'rescue_check':
        sys.exit(0 if rescue_check(sys.argv[2:]) else 1)
    elif cmd == 'rescue_combine':
        rescue_combine()
