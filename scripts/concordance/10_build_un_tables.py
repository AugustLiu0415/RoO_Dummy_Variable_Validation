"""UN correlation tables against HS2002 for every vintage of Round 1, in one layout (written 2026-11-04).

Sources (unstats.un.org/unsd/classifications/Econ/tables, downloaded 2026-11-04, kept in raw_un/):
  HS2017  HS2017toHS2002ConversionAndCorrelationTables.xlsx      direct table, no chain needed
  HS2022  HS2022toHS2002ConversionAndCorrelationTables.xlsx      direct table
  HS1996  HS2002 to HS1996 - Correlation and conversion tables.xls   read in reverse
  HS1992  HS2002 to HS1992 - Correlation and conversion tables.xls   read in reverse
  HS2007, HS2012  the tables already used for PTA 11-15 (PTA_11_15/_work/concordance/UN_*.csv), copied unchanged.
A correlation row links one code to one code with a relationship (1:1, 1:n, n:1, n:n). Read in reverse, 1:n becomes n:1;
1:1 stays 1:1. The status test of 12_own_version_queue.py ("one row, relationship 1 to 1") is symmetric, so the reverse
reading does not change which codes pass it.

Output: UN_<vintage>_to_HS2002_correlation.csv with columns <vintage in lower case>, hs2002, relationship ('1 to 1' ...), and
concordance_source.json. Also compares the 1:1 test with the package tables (information only: they are not used).

The downloaded files are data from outside the project: run with -I from another folder; the user site is added only to
reach xlrd and openpyxl.
Run: /usr/local/bin/python3 -I _work/concordance/10_build_un_tables.py
"""
import datetime
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.append(str(Path.home() / 'Library/Python/3.12/lib/python/site-packages'))
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE / 'raw_un'
P1115 = HERE.parents[2] / 'PTA_11_15/_work/concordance'
URL = 'https://unstats.un.org/unsd/classifications/Econ/tables/'
SRC = {'HS2017': ('HS2017toHS2002ConversionAndCorrelationTables.xlsx', 'Correlation HS17-HS02', False,
                  'HS2017toHS2002ConversionAndCorrelationTables.xlsx'),
       'HS2022': ('HS2022toHS2002ConversionAndCorrelationTables.xlsx', 'HS2022-HS2002 Correlations', False,
                  'HS2022toHS2002ConversionAndCorrelationTables.xlsx'),
       'HS1996': ('HS2002_to_HS1996_-_Correlation_and_conversion_tables.xls', 'Correlation table', True,
                  'HS2002 to HS1996 - Correlation and conversion tables.xls'),
       'HS1992': ('HS2002_to_HS1992_-_Correlation_and_conversion_tables.xls', 'Correlation Table', True,
                  'HS2002 to HS1992 - Correlation and conversion tables.xls')}
REV = {'1:1': '1 to 1', '1:n': 'n to 1', 'n:1': '1 to n', 'n:n': 'n to n'}
FWD = {'1:1': '1 to 1', '1:n': '1 to n', 'n:1': 'n to 1', 'n:n': 'n to n'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def norm(s):
    s = str(s).strip().lstrip("'").lower().replace(' ', '')
    assert s in FWD, s
    return s


def table(v):
    f, sheet, reverse, _ = SRC[v]
    d = pd.read_excel(RAW / f, sheet_name=sheet, header=None, dtype=str)
    # the header row holds the two edition names; data rows hold six-digit codes
    is_code = d.apply(lambda c: c.astype(str).str.fullmatch(r'\d{6}').mean())
    a, b = [c for c in d.columns if is_code[c] > .9]
    rel = next(c for c in reversed(d.columns) if d[c].astype(str).str.contains(r'[1n]\s*:\s*[1n]').mean() > .9)
    d = d[d[a].astype(str).str.fullmatch(r'\d{6}') & d[b].astype(str).str.fullmatch(r'\d{6}')]
    r = d[rel].map(norm)
    if reverse:
        return pd.DataFrame({v.lower(): d[b].values, 'hs2002': d[a].values, 'relationship': r.map(REV).values})
    return pd.DataFrame({v.lower(): d[a].values, 'hs2002': d[b].values, 'relationship': r.map(FWD).values})


def one_to_one(t, v):
    g = t.groupby(v.lower()).agg(n=('hs2002', 'size'), rel=('relationship', lambda s: ';'.join(sorted(set(s)))),
                                 h=('hs2002', 'first'))
    g['ok'] = (g.n == 1) & (g.rel == '1 to 1')
    return g


def main():
    info = {'retrieved': str(datetime.date(2026, 11, 4)), 'index': 'https://unstats.un.org/unsd/classifications/Econ', 'tables': {}}
    for v in SRC:
        t = table(v).drop_duplicates()
        t.to_csv(HERE / f'UN_{v}_to_HS2002_correlation.csv', index=False)
        g = one_to_one(t, v)
        pk = pd.read_csv(P1115 / f"pkg_{ {'HS1992': 'HS0', 'HS1996': 'HS1', 'HS2017': 'HS5', 'HS2022': 'HS6'}[v]}_to_HS2.csv", dtype=str)
        pkg1 = pk.groupby('origin_code').hs2002.nunique()
        back = pk.groupby('hs2002').origin_code.nunique()
        pok = {c for c in pkg1.index if pkg1[c] == 1 and back[pk.set_index('origin_code').hs2002[c]] == 1} \
            if pk.origin_code.is_unique else {c for c in pkg1.index if pkg1[c] == 1}
        info['tables'][v] = {'file': SRC[v][0], 'url': URL + SRC[v][3].replace(' ', '%20'), 'sheet': SRC[v][1], 'reversed': SRC[v][2],
                             'sha256': sha(RAW / SRC[v][0]), 'links': len(t), 'codes': int(t[v.lower()].nunique()),
                             'relationship': t.relationship.value_counts().to_dict(),
                             'codes_1_to_1': int(g.ok.sum()), 'same_number_1_to_1': int((g.ok & (g.h == g.index)).sum()),
                             'renumbered_1_to_1': int((g.ok & (g.h != g.index)).sum()),
                             'package_1_to_1_codes_for_comparison': len(pok), 'both_1_to_1': len(pok & set(g.index[g.ok]))}
    for v in ('HS2007', 'HS2012'):
        src = P1115 / f'UN_{v}_to_HS2002_correlation.csv'
        shutil.copy(src, HERE / src.name)
        t = pd.read_csv(src, dtype=str)
        g = one_to_one(t, v)
        info['tables'][v] = {'file': str(src.relative_to(HERE.parents[2])), 'sha256': sha(src), 'links': len(t),
                             'codes': int(t[v.lower()].nunique()), 'relationship': t.relationship.value_counts().to_dict(),
                             'codes_1_to_1': int(g.ok.sum()), 'same_number_1_to_1': int((g.ok & (g.h == g.index)).sum()),
                             'renumbered_1_to_1': int((g.ok & (g.h != g.index)).sum())}
    h0 = HERE / 'raw_h0' / 'H0.json'
    d = json.load(open(h0))
    leaves = [x['id'] for x in d['results'] if re.fullmatch(r'\d{6}', x['id'])]
    info['HS1992_texts'] = {'file': str(h0.relative_to(HERE.parents[2])), 'url': 'https://comtradeapi.un.org/files/v1/app/reference/H0.json',
                            'note': 'the same UN Comtrade reference series as RoO_Step0/reference_hs/H1-H6.json',
                            'sha256': sha(h0), 'class': d['className'], 'leaves': len(leaves)}
    json.dump(info, open(HERE / 'concordance_source.json', 'w'), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == '__main__':
    main()
