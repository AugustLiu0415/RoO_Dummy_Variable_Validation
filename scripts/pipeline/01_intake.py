"""Workflow step 1 for Round 1 (PTA 11-121): read each agreement's pair list, determine its HS vintage from the codes, read the status of
every code from the UN correlation table, and list the pairs to code. No conversion (Prof. Zhang, 2026-11-02; status test 2026-11-03).

Input  : Original Data/All_RoO/<PTA>.dta (read-only). The code columns are input_str / output_str in all files; 21 files store them as
         Stata value labels (decoded), format 110 files go through dta_old.py. RoO_NAFTA's InputHS6 / outputHS6 are numeric with the leading
         zeros lost: never used as codes, kept as original columns.
Vintage: the edition whose code list (H0 ... H6) holds the most of the file's HS6 codes. A tie goes to the edition listed in all_roo.csv if it is
         among the tied ones, else to the earliest tied edition; HS1992 is chosen over a listed HS1996 when it fits at least as well.
Row classes (input_type): hs6; hs4 (a code not at 6-digit level, locked at 1 as the same good: heading-level records such as 3301 > 3301, and GTM_TWN record 14168, 21033 a > 21033 a,
         same_product = 1, August at C0, 2026-11-04); not_hs (WO, any, 999999 as input: deleted, workflow step 1, 28 Oct / 2 Nov; 999999 as output with an HS input: deleted, August at C0, 2026-11-04);
         pending (any other non-HS value: counted and reported, not coded, not deleted, until August decides; none is left in the 106 files).
Records: self    input = output, the same good (step 2), including heading-level records such as 3301 > 3301
         hs2002  both codes unchanged or renumbered relative to HS2002: the record takes the corresponding HS2002 pair (master_id M|a>b)
         own     a code is changed or is not a code of the vintage: the pair is coded on the agreement's own codes (master_id HS2012|a>b ...)
         (A heading-level input with another output would be expanded to its subheadings, taking the highest DV. None exists in the 106 files;
         the script stops if one appears.)
Output : _work/intake/records_<PTA>.csv (one row per original record), code_status.csv, record_status_<PTA>.csv, master_pairs.csv (HS2002 pairs
         with ptas, n_records), own_pairs.csv (own pairs, with records), vintage_check.csv, intake.json.

Run: /usr/local/bin/python3 -I _work/01_intake.py
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import ALL_ROO, EDITIONS, INTAKE, PTAS, RAW, REF_ED, ROO_ED, code_status, hs_leaves  # noqa: E402
from dta_old import read_any_dta  # noqa: E402

NOT_HS = {'WO', 'any', '999999'}          # decided: rows deleted
SAME_GOOD_TEXT = {'21033 a'}              # GTM_TWN 14168: same_product = 1; locked at 1 (August, C0, 2026-11-04)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def read_raw(f):
    """the agreement file with its codes as strings; value-labelled codes are decoded"""
    fmt = open(f, 'rb').read(1)[0]
    if fmt == ord('<'):                                       # xml format 117+
        labels = pd.io.stata.StataReader(f).value_labels()
        if labels:
            d = pd.read_stata(f, convert_categoricals=True)
            for c in labels:
                d[c] = d[c].astype(str)
            return d, {'format': 'xml (117+)', 'value_labels_decoded': sorted(labels)}
    return read_any_dta(f)


def row_type(i, o):
    """class of a row from its stripped input and output strings"""
    if i in NOT_HS or o in NOT_HS:                            # output 999999 with an HS input: deleted too (August, C0, 2026-11-04)
        return 'not_hs'
    if i == o and i in SAME_GOOD_TEXT:
        return 'hs4'
    a, b = bool(re.fullmatch(r'\d{6}', i)), bool(re.fullmatch(r'\d{6}', o))
    if a and b:
        return 'hs6'
    if re.fullmatch(r'\d{4}', i) and (b or re.fullmatch(r'\d{4}', o)):
        return 'hs4'
    if a and re.fullmatch(r'\d{4}', o):
        return 'hs6'
    return 'pending'


def pick_vintage(six, listed, leaves):
    share = {EDITIONS[e]: len(six & leaves[e]) / max(len(six), 1) for e in EDITIONS}
    best = max(share.values())
    tied = [v for v in EDITIONS.values() if share[v] == best]
    if share['HS1992'] == best and listed in ('HS1992', 'HS1996', ''):
        v = 'HS1992'
    else:
        v = listed if listed in tied else tied[0]
    return v, share, tied


def read_records(pta, leaves, roo):
    """one agreement: records with type, vintage and pair id; returns (records, vintage row, metadata)"""
    f = RAW / f'{pta}.dta'
    raw, meta = read_raw(f)
    cols = list(raw.columns)
    assert {'input_str', 'output_str'} <= set(cols), (pta, cols)
    d = raw.copy()
    d['input_hs6'] = d.input_str.astype(str).str.strip()
    d['output_hs6'] = d.output_str.astype(str).str.strip()
    pair = pd.DataFrame({'i': d.input_hs6, 'o': d.output_hs6}).drop_duplicates()
    ty = {(a, b): row_type(a, b) for a, b in zip(pair.i, pair.o)}
    d['input_type'] = [ty[k] for k in zip(d.input_hs6, d.output_hs6)]
    keep = d.input_type.isin(['hs6', 'hs4'])
    codes = set(d.input_hs6[keep]) | set(d.output_hs6[keep])
    six = {c for c in codes if len(c) == 6}
    hs_roo = roo.hs_roo.get(pta, '') if pta in roo.index else ''
    listed = ROO_ED.get(hs_roo, '')
    v, share, tied = pick_vintage(six, listed, leaves)
    bad = sorted(c for c in six if c not in leaves[REF_ED[v]])
    vrow = {'pta': pta, 'records': len(d), 'hs_codes': len(six), 'vintage': v, 'all_roo_hs_roo': hs_roo, 'all_roo_vintage': listed,
            'tied': ';'.join(tied), 'invalid_codes': len(bad), 'invalid_list': ';'.join(bad[:40]),
            **{f'share_{x}': round(share[x], 4) for x in share}}
    d['pta'] = pta
    d['record_no'] = range(1, len(d) + 1)
    d['pair_id'] = pta + '|' + d.input_hs6 + '>' + d.output_hs6 + '|' + d.record_no.astype(str)
    d['hs_vintage'] = v
    meta = {**meta, 'columns': cols, 'sha256': sha(f)}
    return d, vrow, meta


def status_map(S):
    st = {(r.hs_vintage, r.code): (r.status, r.hs2002) for r in S.itertuples()}
    return st


def record_status(d, st):
    """status of the codes and of each record of one agreement (hs6 and hs4 rows)"""
    v = d.hs_vintage.iloc[0]
    r = d[d.input_type.isin(['hs6', 'hs4'])][['pta', 'record_no', 'hs_vintage', 'input_type', 'input_hs6', 'output_hs6']].copy()
    pairs = r[['input_hs6', 'output_hs6']].drop_duplicates()
    code_st = {c: st.get((v, c), ('changed', '')) for c in set(pairs.input_hs6) | set(pairs.output_hs6)}
    r['input_status'] = r.input_hs6.map(lambda c: code_st[c][0])
    r['output_status'] = r.output_hs6.map(lambda c: code_st[c][0])
    selfp = r.input_hs6 == r.output_hs6
    bad = r[(r.input_hs6.str.len() != 6) & ~selfp]
    if len(bad) or ((r.output_hs6.str.len() != 6) & ~selfp).any():
        sys.exit(f'{d.pta.iloc[0]}: heading-level code with another good: expand it first {bad.head().to_dict("records")}')
    both = (r.input_status != 'changed') & (r.output_status != 'changed')
    r['own_status'] = np.where(selfp, 'self', np.where(both, 'hs2002', 'own'))
    m2 = lambda c: code_st[c][1]                               # noqa: E731
    # a self-record whose code is unchanged or renumbered carries its HS2002 id, as in PTA 11-15; it is in no pair file (locked at 1)
    plain = (r.own_status == 'hs2002') | (selfp & both)
    r['master_id'] = np.where(plain, 'M|' + r.input_hs6.map(m2) + '>' + r.output_hs6.map(m2), v + '|' + r.input_hs6 + '>' + r.output_hs6)
    r['input_h2'] = np.where(r.own_status == 'hs2002', r.input_hs6.map(m2), '')
    r['output_h2'] = np.where(r.own_status == 'hs2002', r.output_hs6.map(m2), '')
    return r


def pair_tables(status):
    """unique HS2002 pairs and own pairs from the record status of all agreements"""
    R = pd.concat(status, ignore_index=True)
    h = R[R.own_status == 'hs2002']
    M = (h.groupby(['input_h2', 'output_h2']).agg(n_records=('pta', 'size'), ptas=('pta', lambda s: ';'.join(sorted(set(s))))).reset_index()
         .rename(columns={'input_h2': 'input_hs6', 'output_h2': 'output_hs6'}))
    M['n_ptas'] = M.ptas.str.count(';') + 1
    M['master_id'] = 'M|' + M.input_hs6 + '>' + M.output_hs6
    o = R[R.own_status == 'own']
    O = (o.assign(record=o.pta + ':' + o.record_no.astype(str))
         .groupby(['hs_vintage', 'input_hs6', 'output_hs6'])
         .agg(n_records=('record', 'size'), records=('record', ';'.join), ptas=('pta', lambda s: ';'.join(sorted(set(s))))).reset_index())
    O['master_id'] = O.hs_vintage + '|' + O.input_hs6 + '>' + O.output_hs6
    return M, O


def main():
    INTAKE.mkdir(parents=True, exist_ok=True)
    leaves = {e: hs_leaves(e) for e in EDITIONS}
    roo = pd.read_csv(ALL_ROO, dtype=str, encoding='utf-8-sig').set_index('pta')
    S = code_status()
    S.to_csv(INTAKE / 'code_status.csv', index=False)
    st = status_map(S)
    info, vint, status = {}, [], []
    for pta in PTAS:
        d, vrow, meta = read_records(pta, leaves, roo)
        vint.append(vrow)
        d.to_csv(INTAKE / f'records_{pta}.csv', index=False)
        r = record_status(d, st)
        r.to_csv(INTAKE / f'record_status_{pta}.csv', index=False)
        status.append(r)
        info[pta] = {**{k: meta.get(k) for k in ('format', 'value_labels_decoded', 'sha256', 'columns')}, 'records': len(d), 'hs_vintage': vrow['vintage'],
                     'input_type': d.input_type.value_counts().to_dict(),
                     'deleted_by_value': d.input_hs6[d.input_type == 'not_hs'].value_counts().to_dict(),
                     'pending_rows': d.loc[d.input_type == 'pending', ['record_no', 'input_hs6', 'output_hs6']].to_dict('records'),
                     'own_status': r.own_status.value_counts().to_dict(), 'invalid_codes': vrow['invalid_list']}
    M, O = pair_tables(status)
    M.to_csv(INTAKE / 'master_pairs.csv', index=False)
    O.to_csv(INTAKE / 'own_pairs.csv', index=False)
    pd.DataFrame(vint).to_csv(INTAKE / 'vintage_check.csv', index=False)
    info['pairs'] = {'hs2002': len(M), 'own': len(O)}
    json.dump(info, open(INTAKE / 'intake.json', 'w'), indent=1, default=int)
    print(json.dumps({'agreements': len(PTAS), 'records': int(sum(v['records'] for v in vint)), **info['pairs'],
                      'vintages': pd.DataFrame(vint).vintage.value_counts().to_dict()}, indent=1))


if __name__ == '__main__':
    main()
