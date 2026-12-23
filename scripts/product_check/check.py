"""check.py <input csv> <output csv>: prints OK, or the problems."""
import csv, sys
KINDS = {'plain', 'generic_part', 'long_chain', 'refit_same', 'refit_other', 'ageing', 'old_piece', 'hand_tool', 'cover'}
a = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
f = open(sys.argv[2], encoding='utf-8'); r = csv.DictReader(f); b = list(r); bad = []
if r.fieldnames != ['item_id', 'real', 'kind', 'product']: bad.append(f'header {r.fieldnames}')
elif [x['item_id'] for x in a] != [x['item_id'] for x in b]: bad.append(f'item ids differ from the input: {len(a)} rows in, {len(b)} rows out (one row per input row, same order)')
else:
    for x in b:
        if x['real'] not in ('yes', 'no'): bad.append(f"{x['item_id']}: real")
        if x['kind'] not in KINDS: bad.append(f"{x['item_id']}: kind {x['kind']}")
        if not (x['product'] or '').strip(): bad.append(f"{x['item_id']}: product is empty")
        if None in x: bad.append(f"{x['item_id']}: too many fields (quote commas)")
print('\n'.join(bad[:20]) if bad else f"OK rows {len(b)} yes {sum(x['real'] == 'yes' for x in b)} no {sum(x['real'] == 'no' for x in b)}")
