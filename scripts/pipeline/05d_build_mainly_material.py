"""Phase 1 of Round 1: the mainly_material file, one for the whole round (rules I.10 #4-#7; decision of 4 November).

One row per (vintage, input code, material) where the input is not a semi-finished good or article of the output's material and the output is a primary or semi-finished form of that material (steel tubes, ingots,
sheet piling, unwrought aluminium, glass in the mass, pulp ...), over the AI queue of all three runs, the set-aside lists (BOL_MEX, RoO_NAFTA) and the pairs PTA 11-15 coded anew (the ARG_MEX inputs among them). TUR_EC is left out until August says which
agreement it is. The queue comes from _work/scale/queue_ai.csv.gz (02_scale.py); which pairs are queued does not depend on how PTA 11-15 are re-finalised, only on which pairs they coded.
Coders answer yes / no / unsure for each row. 06_combine.py --mainly-only combines the two; 09_apply_policy.py reads the result in every run and in PTA 11-15.

Output: ai_coders/input/mainly_material.csv (item_id, hs_vintage, input_hs6, input_description, material), _work/scale/mainly_size.json, _work/scale/mainly_items.csv.gz.
Run: /usr/local/bin/python3 -I _work/05d_build_mainly_material.py
"""
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import conventions as CV  # noqa: E402

_spec = importlib.util.spec_from_file_location('enrich05c', Path(__file__).with_name('05c_enrich_other_texts.py'))
E05C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E05C)
SCALE = Path(__file__).resolve().parent / 'scale'


def items(q):
    """(vintage, input, material) of the pairs in q whose output is a primary or semi-finished form of a material the input does not belong to by rule"""
    out = set()
    for v, g in q.groupby('hs_vintage'):
        T = C.vintage_rule_data(v)[0]
        names = {c: CV.material_name(c, T, v) for c in g.output_hs6.unique()}
        mats = {c: CV.material(c) for c in set(g.input_hs6) | set(g.output_hs6)}
        for a, b in zip(g.input_hs6, g.output_hs6):
            if names[b] and mats[a] != mats[b]:
                out.add((v, a, names[b]))
    return out


def main():
    Q = pd.read_csv(SCALE / 'queue_ai.csv.gz', dtype=str, keep_default_na=False)
    L = C.RUN_LISTS
    F11 = pd.read_csv(C.P1115 / 'final/master_coded_final.csv', dtype=str, keep_default_na=False, usecols=['input_hs6', 'output_hs6', 'source', 'ptas'])
    F11 = F11[F11.source.isin(['ai_units', 'ai_sample'])].assign(hs_vintage='HS2002')
    O11 = pd.read_csv(C.P1115 / 'final/own_version_coded_final.csv', dtype=str, keep_default_na=False, usecols=['hs_vintage', 'input_hs6', 'output_hs6', 'source'])
    O11 = O11[O11.source != 'rule_textile']
    by_run = {k: items(Q[Q.pta.isin(L[k])]) for k in ('PTA_Run1', 'PTA_Run2', 'PTA_Run3')}
    aside = items(Q[Q.pta.isin(L['set_aside'])])
    p1115 = items(pd.concat([F11, O11], ignore_index=True))
    arg = items(F11[F11.ptas.str.contains('ARG_MEX')])
    every = set().union(*by_run.values()) | aside | p1115
    A = pd.DataFrame(sorted(every), columns=['hs_vintage', 'input_hs6', 'material'])
    A.to_csv(SCALE / 'mainly_items.csv.gz', index=False)
    ctx = {v: E05C.Context(C.REF_ED[v]) for v in A.hs_vintage.unique()}
    A['input_description'] = [f"{ctx[v].txt.get(c[:4], '')} | {ctx[v].describe(c)}".strip(' |') for v, c in zip(A.hs_vintage, A.input_hs6)]
    A['item_id'] = [f'M{i:05d}' for i in range(1, len(A) + 1)]
    (C.AI / 'input').mkdir(parents=True, exist_ok=True)
    for d in ('coder1_claude', 'coder2_codex'):
        (C.AI / d).mkdir(exist_ok=True)
    A[['item_id', 'hs_vintage', 'input_hs6', 'input_description', 'material']].to_csv(C.AI / 'input/mainly_material.csv', index=False)
    mm = {'items_total': len(every), 'by_run': {k: len(v) for k, v in by_run.items()}, 'set_aside_lists': len(aside), 'pta_11_15_new_pairs': len(p1115), 'arg_mex': len(arg),
          'by_material': A.material.value_counts().to_dict(), 'by_vintage': A.hs_vintage.value_counts().to_dict(), 'distinct_inputs': int(A.drop_duplicates(['hs_vintage', 'input_hs6']).shape[0])}
    json.dump(mm, open(SCALE / 'mainly_size.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in mm.items() if k != 'by_material'}))
    print(mm['by_material'])


if __name__ == '__main__':
    main()
