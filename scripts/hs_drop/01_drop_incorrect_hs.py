"""Drop pairs with an incorrect HS code (Prof. Zhang, reported by August 2026-12-21): a code that is in no edition of the HS is dropped;
a code that is real but belongs to another HS edition (wrong version year) is kept. Source files are only read.

Incorrect =  (a) not a six-digit code of any edition: UN correlation tables HS1992-HS2022, plus 380999, which is in the 1988 text
                 (UNTS vol. 1503, I-25910, p. 225: 3809.91, 3809.92, 3809.99 "Other") and was later replaced by 380993;
             (b) the 19 subheadings of 2710 in HS1992/HS1996 files, which Comtrade itself labels "LEGACY NON-WCO CODE" (the HS had only 2710.00).
Kept:        four-digit headings (input_type hs4) whose heading exists, e.g. 0406 -> 0406.

Finished agreements (119): writes dta/<PTA>_coded_2026_12_21.dta for every agreement that loses rows. NAFTA and BOL_MEX are being re-judged:
only their drop list is written (dropped_rows/), from the preview of 2026-12-16; apply it when their new codes are written.
Run: /usr/local/bin/python3 -I 01_drop_incorrect_hs.py [n_workers]
"""
import glob, json, os, re, sys
from multiprocessing import Pool
from pathlib import Path
import pandas as pd

DV = Path('<ROO_PROJECT>/Dummy_Variable')
OUT = DV / 'PTA1_121_Delivery/HS_Drop_2026_12_21'
CON = DV / 'PTA_Run1/_work/concordance'
DATE = '2026_12_21'
SRC = [('PTA 1-5', 'PTA1_121_Delivery/_work/src/pta1_5/*_v3.dta'), ('PTA 6-10', 'PTA1_121_Delivery/_work/src/pta6_10/*_coded_*.dta'),
       ('PTA 11-15', 'PTA_11_15/final/*_coded_2026_11_04.dta'), ('Run 1', 'PTA_Run1/final/*_coded_2026_11_04.dta'),
       ('Run 2', 'PTA_Run2/final/*_coded_2026_11_05.dta'), ('Run 3', 'PTA_Run3/final/*_coded_2026_11_10.dta'),
       ('Run 5', 'PTA_Run5/final/*_coded_2026_11_28.dta'), ('Run 4', 'PTA_Run4/_work/coded/preview/*_coded_2026_11_11.csv')]
R4COLS = ['input_hs6', 'output_hs6', 'input_description', 'output_description', 'pta', 'record_no', 'pair_id', 'hs_vintage', 'input_type', 'DV', 'uncertain', 'policy']   # Run 4 is read from the csv of the preview (same rows as its dta, much less memory)
OFFICIAL = {'380999'}
for v in ['HS1992', 'HS1996', 'HS2007', 'HS2012', 'HS2017', 'HS2022']:
    t = pd.read_csv(CON / f'UN_{v}_to_HS2002_correlation.csv', dtype=str)
    OFFICIAL |= set(t.iloc[:, 0]) | set(t.hs2002)
HEADINGS = {c[:4] for c in OFFICIAL}


def why(code, vintage):
    """'' when the code may stay, else the reason it is incorrect"""
    if re.fullmatch(r'\d{4}', code):
        return '' if code in HEADINGS else 'heading in no HS edition'
    if not re.fullmatch(r'\d{6}', code):
        return 'malformed code'
    if code not in OFFICIAL:
        return '2710 legacy non-WCO subheading' if code[:4] == '2710' and vintage in ('HS1992', 'HS1996') else 'in no HS edition'
    if code[:4] == '2710' and code != '271000' and vintage in ('HS1992', 'HS1996'):
        return '2710 legacy non-WCO subheading'
    return ''


def one(a):
    batch, f = a
    pta = re.sub(r'_coded_.*$', '', os.path.basename(f))
    r4 = batch == 'Run 4'
    cols = {} if r4 else pd.io.stata.StataReader(f).variable_labels()
    k = pd.read_csv(f, usecols=R4COLS, dtype={'input_hs6': str, 'output_hs6': str, 'hs_vintage': str, 'policy': str, 'input_type': str}) if r4 else pd.read_stata(f, convert_categoricals=False, columns=['input_hs6', 'output_hs6', 'DV', 'uncertain'] + [c for c in ['hs_vintage'] if c in cols])
    vint = k.hs_vintage.iloc[0] if 'hs_vintage' in k else 'HS2002'
    if 'hs_vintage' in k: assert k.hs_vintage.nunique() == 1, pta
    wi = k.input_hs6.astype(str).map({c: why(c, vint) for c in k.input_hs6.astype(str).unique()})
    wo = k.output_hs6.astype(str).map({c: why(c, vint) for c in k.output_hs6.astype(str).unique()})
    bad = (wi != '') | (wo != '')
    r = dict(batch=batch, pta=pta, hs_vintage=vint, source=str(Path(f).relative_to(DV)), records=len(k), DV1=int((k.DV == 1).sum()), unc=int(((k.DV == 1) & (k.uncertain == 1)).sum()),
             dropped=int(bad.sum()), dropped_DV1=int((k.DV[bad] == 1).sum()), dropped_unc=int(((k.DV == 1) & (k.uncertain == 1) & bad).sum()), file='')
    if not bad.any():
        return r, None
    if r4:
        d = k
    else:
        rd = pd.io.stata.StataReader(f)
        d = rd.read(convert_categoricals=False)
        labels, title, vl = rd.variable_labels(), rd.data_label, rd.value_labels()
        strl = [n for n, t in zip(rd._varlist, rd._typlist) if t == 'Q']
        rd.close()
        assert not vl and len(d) == len(k)
    x = d[bad].copy()
    x.insert(0, 'drop_reason_input', wi[bad]); x.insert(1, 'drop_reason_output', wo[bad]); x.insert(2, 'source_row', x.index)
    if 'pta' not in x: x.insert(3, 'pta', pta)
    legacy = (wi[bad] == '2710 legacy non-WCO subheading') & x.input_description.astype(str).str.contains('LEGACY NON-WCO CODE') | (wo[bad] == '2710 legacy non-WCO subheading') & x.output_description.astype(str).str.contains('LEGACY NON-WCO CODE')
    r['legacy_rows'] = int(((wi[bad] == '2710 legacy non-WCO subheading') | (wo[bad] == '2710 legacy non-WCO subheading')).sum()); r['legacy_label_seen'] = int(legacy.sum())
    x.to_csv(OUT / f'dropped_rows/{pta}_dropped_{DATE}.csv', index=False)
    s = x[['drop_reason_input', 'drop_reason_output', 'input_hs6', 'output_hs6', 'DV', 'uncertain']].assign(pta=pta, hs_vintage=vint)
    if r4:
        return r, s
    e = d[~bad.values].reset_index(drop=True)
    out = OUT / f'dta/{pta}_coded_{DATE}.dta'
    label = f'{title}; HS drop 2026-12-21'[:80]
    e.to_stata(out, write_index=False, version=118, data_label=label, convert_strl=strl, variable_labels=labels)
    rb = pd.io.stata.StataReader(out); b = rb.read(convert_categoricals=False)
    assert list(b.columns) == list(d.columns) and b.dtypes.equals(e.dtypes) and b.equals(e), pta
    assert rb.variable_labels() == labels; rb.close()
    assert len(b) + len(x) == len(d)
    r['file'] = out.name
    return r, s


if __name__ == '__main__':
    jobs = [(b, f) for b, p in SRC for f in sorted(glob.glob(str(DV / p)))]
    assert len(jobs) == 121, len(jobs)
    jobs.sort(key=lambda j: -os.path.getsize(j[1]))
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        res = []
        for r, s in p.imap_unordered(one, jobs):
            res.append((r, s)); print(r['pta'], r['records'], 'dropped', r['dropped'], r['file'], flush=True)
    T = pd.DataFrame([r for r, _ in res]).sort_values(['batch', 'pta']); T.to_csv(OUT / 'drop_by_pta.csv', index=False)
    S = pd.concat([s for _, s in res if s is not None], ignore_index=True)
    L = pd.concat([S[S[f'drop_reason_{k}'] != ''].rename(columns={f'{k}_hs6': 'code', f'drop_reason_{k}': 'reason'}).assign(side=k)[['reason', 'code', 'side', 'pta', 'hs_vintage']] for k in ('input', 'output')])
    L.groupby(['reason', 'code', 'side', 'pta', 'hs_vintage']).size().rename('records').reset_index().to_csv(OUT / 'dropped_codes.csv', index=False)
    print('DONE', json.dumps({k: int(T[k].sum()) for k in ('records', 'DV1', 'unc', 'dropped', 'dropped_DV1', 'dropped_unc')}), 'PTAs hit', int((T.dropped > 0).sum()))
