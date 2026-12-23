"""Per-agreement effect: reads the interim preview files (2026-12-16) of one agreement, matches option A records to result_pairs.csv by master_id, and counts the records that return to 1 + uncertain. Writes by_agreement_<PTA>.json."""
import json, sys
import pandas as pd
pta = sys.argv[1]; REV = '_reviewed' if len(sys.argv) > 2 and sys.argv[2] == 'reviewed' else ''  # second argument 'reviewed': after the second judgement
R = pd.read_csv(f'result_pairs{REV}.csv', dtype=str, keep_default_na=False)
R['key'] = R.vintage + '|' + R.input_hs6 + '>' + R.output_hs6; st = dict(zip(R.key, R.status))
x = pd.read_csv(f'../coded/preview/{pta}_coded_2026_11_11.csv', dtype=str, usecols=['master_id', 'policy', 'DV', 'uncertain'], keep_default_na=False)
pre = x.master_id.str.split('|').str[0]
k = x.master_id.where(pre != 'M', 'HS2002|' + x.master_id.str.split('|', n=1).str[1])
a = x.policy.str.contains('P_A1_AGREE'); s = k.map(st)
out = {'records': len(x), 'DV1': int((x.DV == '1').sum()), 'uncertain_now': int((x.uncertain == '1').sum()), 'option_A_records': int(a.sum()),
       'prefixes': pre.value_counts().to_dict(), 'A_status': s[a].fillna('unmatched').value_counts().to_dict(),
       'non_A_records_matched': int((~a & s.notna() & (s != '1+U (rule)')).sum())}
back = int((a & s.isin(['1+U', '1+U (rule)', '1+U (August)', '1+U (review)'])).sum()); out['back_to_1U'] = back
out['share_1U'] = [round(out['uncertain_now'] / out['records'], 4), round((out['uncertain_now'] + back) / out['records'], 4)]
json.dump(out, open(f'by_agreement_{pta}{REV}.json', 'w'), indent=1); print(pta, json.dumps(out))
