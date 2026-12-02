"""Build the blind inputs for the two AI coders of a Round 1 run, in one folder (ai_coders/input/).

Queue: the pairs with queue ai_units in coded/master_coded_stage2.csv (HS2002 pairs: hs_vintage HS2002) and coded/own_stage2.csv (pairs on an agreement's own codes).
1. Heading-pair units: every pair of the queue grouped by (hs_vintage, input HS4, output HS4); unit_id U<H2|H3|...>_<in4>_<out4>. A coder gives each unit a default code and may add exceptions.
   Files: units_batch_NNN.csv, numbered across the queue, whole input headings per file, at most 150 units and about 200 KB, and a new file at a new chapter once a file holds half its units.
2. Pair sample: textile rule pairs (both queues), by rule, sqrt-N allocation, floor 5, about 150 in all, coded pair by pair to audit the textile rules. The two-coder result replaces the rule code of a sampled pair (06).
Worked examples (workflow 7c): the 5 most similar coded pairs, certain codes only. Units: the ASEAN-Japan labels (training-eligible rows) and the certain codes PTA 2-5, PTA 6-10, the re-finalised PTA 11-15 and earlier runs coded anew;
own-vintage ones are embedded with their own texts. Pair sample: the ASEAN-Japan labels only, so the coders who audit the textile rules never see a textile-rule code as an example.
Neither file shows the pair's own rule decision or the other coder's answer. Bare "Other" subheadings are enriched (05c.Context).
Output: ai_coders/input/units_batch_NNN.csv, sample_pairs.csv; _work/coded/unit_membership.csv, sample_key.csv (not for coders), coder_inputs.json.

Run: /usr/local/bin/python3 _work/05_build_coder_inputs.py   (scikit-learn is in the user site-packages)
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import normalize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import AI, CODED, EARLIER_RUNS, LABELS_PTA1, MASTER_P25, MASTER_P610, ML, P1115, REF_ED, CONCORD_P610, assert_refinalised, texts  # noqa: E402

sys.path.insert(0, str(ML / 'ml_v1'))
from features import CodeSpace, pair_vectors  # noqa: E402

SEED = 20261104
UNITS_PER_BATCH = 150
BATCH_BYTES = 200_000
SAMPLE_N, SAMPLE_FLOOR = 150, 5
K = 5
_spec = importlib.util.spec_from_file_location('enrich05c', Path(__file__).with_name('05c_enrich_other_texts.py'))
E05C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E05C)
CTX = {}


def ctx(v):
    if v not in CTX:
        CTX[v] = E05C.Context(REF_ED[v])
    return CTX[v]


def embedder(cs):
    """vectors of (vintage, code), in the HS2002 text space of the ML validator; a pair's vector is both codes' side by side, as features.pair_vectors"""
    cache = {}

    def fill(keys):
        new = [k for k in dict.fromkeys(keys) if k not in cache]
        if new:
            docs = []
            for v, c in new:
                t = texts(v)
                docs.append(f'{t.get(c[:2], "")} | {t.get(c[:4], "")} | {t.get(c, "")}')
            E = normalize(cs.svd.transform(cs.tfidf.transform(docs)))
            cache.update({k: e for k, e in zip(new, E)})
        return cache
    return fill


def pair_vecs(fill, vs, ins, outs):
    keys_i, keys_o = list(zip(vs, ins)), list(zip(vs, outs))
    c = fill(keys_i + keys_o)
    return normalize(np.hstack([np.vstack([c[k] for k in keys_i]), np.vstack([c[k] for k in keys_o])]))


def certain_new(path, origin, hs_vintage=None):
    """the certain codes a batch coded anew (not copies, not self-pairs by rule)"""
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    d = d[(d.source != 'exact_copy') & (d.source != 'rule') & (d.uncertain == '0')]
    d = d.assign(label=d.source.map(lambda s: 'textile rule' if s == 'rule_textile' else 'AI coders' if s.startswith('ai_') else 'model or rule'), origin=origin)
    if 'hs_vintage' not in d:
        d['hs_vintage'] = hs_vintage or 'HS2002'
    return d[['hs_vintage', 'input_hs6', 'output_hs6', 'DV', 'route', 'label', 'origin']]


def reference(cs, fill, pta1_only=False):
    """coded pairs used as worked examples, with their example text"""
    L = pd.read_csv(LABELS_PTA1, dtype=str, keep_default_na=False)
    L = L[L.train_eligible == '1'].assign(label=lambda x: x.relation_class, origin='ASEAN-Japan', hs_vintage='HS2002')
    parts = [L[['hs_vintage', 'input_hs6', 'output_hs6', 'DV', 'route', 'label', 'origin']]]
    if not pta1_only:
        parts += [certain_new(MASTER_P25, 'PTA 2-5'), certain_new(MASTER_P610, 'PTA 6-10'), certain_new(CONCORD_P610, 'PTA 6-10', 'HS2012'),
                  certain_new(P1115 / 'final/master_coded_final.csv', 'PTA 11-15'), certain_new(P1115 / 'final/own_version_coded_final.csv', 'PTA 11-15')]
        for r in EARLIER_RUNS:
            name = r.name.replace('PTA_Run', 'Run ')
            parts += [certain_new(r / 'final/master_coded_final.csv', name), certain_new(r / 'final/own_version_coded_final.csv', name)]
    R = pd.concat(parts, ignore_index=True).drop_duplicates(['hs_vintage', 'input_hs6', 'output_hs6'])
    R['DV'] = R.DV.astype(float).astype(int).astype(str)
    h2 = R.hs_vintage == 'HS2002'
    cs.add_codes(set(R.input_hs6[h2]) | set(R.output_hs6[h2]))
    V = np.zeros((len(R), 2 * cs.E.shape[1]), dtype=np.float32)
    V[h2.values] = pair_vectors(cs, R.input_hs6[h2], R.output_hs6[h2]).astype(np.float32)
    if (~h2).any():
        V[(~h2).values] = pair_vecs(fill, R.hs_vintage[~h2].tolist(), R.input_hs6[~h2].tolist(), R.output_hs6[~h2].tolist()).astype(np.float32)
    memo = {}

    def short(v, c):   # the example's text: bare "Other" enriched; a non-leaf code of the old labels takes its parent's text
        if (v, c) not in memo:
            memo[(v, c)] = (cs.sub.get(c, '') if c not in ctx(v).own else ctx(v).describe(c)) or ''
        return memo[(v, c)]
    ver = R.hs_vintage.where(~h2, '').map(lambda v: f' ({v})' if v else '')
    txt = (R.input_hs6 + '>' + R.output_hs6 + ' | ' + R.origin + ver + ': ' + R.label + ' | DV ' + R.DV + ' | ' + R.route + ' | '
           + [short(v, c)[:60] for v, c in zip(R.hs_vintage, R.input_hs6)] + ' -> ' + [short(v, c)[:60] for v, c in zip(R.hs_vintage, R.output_hs6)]).values
    return V, txt


def nearest(V, ref):
    Vr, ref_txt = ref
    out = []
    V = V.astype(np.float32)
    for s in range(0, len(V), 200):
        S = V[s:s + 200] @ Vr.T
        top = np.argpartition(-S, K, axis=1)[:, :K]
        top = np.take_along_axis(top, np.argsort(-np.take_along_axis(S, top, 1), axis=1), 1)
        out.extend([[ref_txt[j] for j in row] for row in top])
    return out


def main():
    assert_refinalised()
    (AI / 'input').mkdir(parents=True, exist_ok=True)
    for d in ('coder1_claude', 'coder2_codex'):
        (AI / d).mkdir(exist_ok=True)
    A = pd.read_csv(CODED / 'master_coded_stage2.csv', dtype=str, keep_default_na=False).assign(hs_vintage='HS2002')
    B = pd.read_csv(CODED / 'own_stage2.csv', dtype=str, keep_default_na=False)
    cols = ['hs_vintage', 'input_hs6', 'output_hs6', 'master_id', 'queue', 'source', 'rule_id', 'DV', 'uncertain', 'route', 'n_records']
    df = pd.concat([A[cols], B[cols]], ignore_index=True)
    cs = CodeSpace()
    fill = embedder(cs)
    q = df[df.queue == 'ai_units'].copy()
    q['in4'], q['out4'] = q.input_hs6.str[:4], q.output_hs6.str[:4]
    assert not q.duplicated(['master_id']).any()
    REFS = {'units': reference(cs, fill), 'sample': reference(cs, fill, pta1_only=True)}

    # ---- 1. heading-pair units
    units = []
    for (v, a, b), g in q.groupby(['hs_vintage', 'in4', 'out4'], sort=True):
        ins, outs = sorted(g.input_hs6.unique()), sorted(g.output_hs6.unique())
        full = len(g) == len(ins) * len(outs)
        units.append({'hs_vintage': v, 'in4': a, 'out4': b, 'n_pairs': len(g), 'ins': ins, 'outs': outs, 'full': full, 'pairs': [] if full else sorted(g.input_hs6 + '>' + g.output_hs6)})
    U = pd.DataFrame(units)
    U['unit_id'] = 'U' + U.hs_vintage.map(REF_ED) + '_' + U.in4 + '_' + U.out4
    V = np.vstack([np.hstack([np.mean([fill([(r.hs_vintage, a)])[(r.hs_vintage, a)] for a in r.ins], axis=0),
                              np.mean([fill([(r.hs_vintage, b)])[(r.hs_vintage, b)] for b in r.outs], axis=0)]) for r in U.itertuples()]) if len(U) else np.zeros((0, 128))
    if len(U):
        V /= np.linalg.norm(V, axis=1, keepdims=True)
    ex = nearest(V, REFS['units'])
    rows = []
    for r, e in zip(U.itertuples(), ex):
        c = ctx(r.hs_vintage)
        rows.append({'unit_id': r.unit_id, 'hs_vintage': r.hs_vintage, 'input_heading': r.in4, 'input_heading_text': c.txt.get(r.in4, ''),
                     'output_heading': r.out4, 'output_heading_text': c.txt.get(r.out4, ''), 'n_pairs': r.n_pairs,
                     'input_codes': ' ; '.join(f'{x}: {c.describe(x)}' for x in r.ins), 'output_codes': ' ; '.join(f'{x}: {c.describe(x)}' for x in r.outs),
                     'pairs_in_unit': 'all input x output combinations' if r.full else ' '.join(r.pairs), **{f'ex{j + 1}': e[j] for j in range(K)}})
    D = pd.DataFrame(rows)
    D['ch'] = D.input_heading.str[:2]
    D['bytes'] = D.drop(columns='ch').apply(lambda r: len(r.to_csv()), axis=1)
    D = D.sort_values(['hs_vintage', 'input_heading', 'output_heading']).reset_index(drop=True)
    b, n, nb, batch, last_ch = 1, 0, 0, [], None
    for _, g in D.groupby(['hs_vintage', 'input_heading'], sort=True):
        ch = g.ch.iloc[0]
        if n and (n + len(g) > UNITS_PER_BATCH or nb + g.bytes.sum() > BATCH_BYTES or (ch != last_ch and n >= UNITS_PER_BATCH / 2)):
            b, n, nb = b + 1, 0, 0
        batch += [b] * len(g)
        n += len(g)
        nb += g.bytes.sum()
        last_ch = ch
    D['batch'] = batch
    D = D.drop(columns='bytes')
    for f in (AI / 'input').glob('units_batch_*.csv'):
        f.unlink()
    for k, g in D.groupby('batch'):
        g.drop(columns=['ch', 'batch']).to_csv(AI / 'input' / f'units_batch_{k:03d}.csv', index=False)
    q = q.merge(U[['hs_vintage', 'in4', 'out4', 'unit_id']], on=['hs_vintage', 'in4', 'out4'])
    q[['master_id', 'hs_vintage', 'input_hs6', 'output_hs6', 'unit_id', 'queue']].to_csv(CODED / 'unit_membership.csv', index=False)

    # ---- 2. pair sample of textile rule pairs
    rt = df[df.source == 'rule_textile']
    desc = lambda v, c: f"{ctx(v).txt.get(c[:4], '')} | {ctx(v).describe(c)}".strip(' |')  # noqa: E731
    if len(rt):
        sizes = np.sqrt(rt.rule_id.value_counts())
        alloc = np.maximum(SAMPLE_FLOOR, np.round(SAMPLE_N * sizes / sizes.sum())).astype(int)
        parts = []
        for rule, k in alloc.items():
            g = rt[rt.rule_id == rule]
            s = g.sample(min(k, len(g)), random_state=SEED)
            parts.append(s.assign(stratum='rule:' + rule, weight=len(g) / len(s)))
        S = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
        S['item_id'] = [f'S{i + 1:04d}' for i in range(len(S))]
        exs = nearest(pair_vecs(fill, S.hs_vintage.tolist(), S.input_hs6.tolist(), S.output_hs6.tolist()), REFS['sample'])
        pd.DataFrame({'item_id': S.item_id, 'hs_vintage': S.hs_vintage, 'input_hs6': S.input_hs6, 'input_description': [desc(v, c) for v, c in zip(S.hs_vintage, S.input_hs6)],
                      'output_hs6': S.output_hs6, 'output_description': [desc(v, c) for v, c in zip(S.hs_vintage, S.output_hs6)],
                      **{f'ex{j + 1}': [e[j] for e in exs] for j in range(K)}}).to_csv(AI / 'input' / 'sample_pairs.csv', index=False)
    else:
        S = pd.DataFrame(columns=['item_id', 'master_id', 'hs_vintage', 'input_hs6', 'output_hs6', 'stratum', 'weight', 'source', 'rule_id', 'DV', 'uncertain', 'route'])
    S[['item_id', 'master_id', 'hs_vintage', 'input_hs6', 'output_hs6', 'stratum', 'weight', 'source', 'rule_id', 'DV', 'uncertain', 'route']].to_csv(CODED / 'sample_key.csv', index=False)
    sz = {f.name: f.stat().st_size for f in sorted((AI / 'input').glob('*.csv'))}
    info = {'units': len(D), 'unit_pairs': int(D.n_pairs.sum()), 'batches': int(D.batch.max()), 'units_by_vintage': U.hs_vintage.value_counts().to_dict(),
            'units_per_batch': D.groupby('batch').size().to_dict(), 'pairs_per_batch': D.groupby('batch').n_pairs.sum().to_dict(),
            'input_chapters_per_batch': D.groupby('batch').ch.agg(lambda s: f'{s.min()}-{s.max()}').to_dict(),
            'sample_items': len(S), 'sample_strata': S.stratum.value_counts().to_dict(), 'reference_pairs_for_examples': {k: len(v[1]) for k, v in REFS.items()},
            'file_bytes': sz, 'total_bytes': sum(sz.values())}
    json.dump(info, open(CODED / 'coder_inputs.json', 'w'), indent=1, default=int)
    print(json.dumps({k: info[k] for k in ('units', 'unit_pairs', 'batches', 'units_by_vintage', 'sample_items', 'reference_pairs_for_examples', 'total_bytes')}, indent=1, default=int))


if __name__ == '__main__':
    main()
