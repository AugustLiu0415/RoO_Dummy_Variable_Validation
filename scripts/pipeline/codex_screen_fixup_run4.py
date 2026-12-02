"""Run 4 A1 screen: catch pairs Claude marked invalid AFTER `11_screen.py codex` had already written that batch's
input_codex file (a Claude screener can revise its file after its checker first passes; 11_screen.py writes new files only).
For each batch, missing = Claude's invalid item_ids minus every item_id already in input_codex/<stem>.csv and
input_codex/<stem>r<k>.csv. Missing pairs go to a new add-on file input_codex/<stem>r<k>.csv (same columns, no claim_reason),
which Codex screens like any other file (`11_screen.py check codex <stem>r<k>`); combine() reads codex/screen_batch_*.csv,
so the add-on verdicts count. Pairs Claude later turned valid stay in the Codex files and are simply unused.
Only batches whose Claude file is older than MIN_AGE minutes are touched (a screener may still be revising).
Never writes or edits anything in codex/. Run after `11_screen.py codex`, before make_codex_screen_sessions_run4.py.
Run: /usr/local/bin/python3 -I _work/codex_screen_fixup_run4.py [min_age_minutes, default 15]
"""
import csv, re, sys, time
from pathlib import Path
DIR = Path(__file__).resolve().parents[1] / 'ai_coders/screen_a1'
MIN_AGE = float(sys.argv[1]) if len(sys.argv) > 1 else 15
now = time.time()
made, young = [], []
for ic in sorted((DIR / 'input_codex').glob('screen_batch_*.csv')):
    if not re.fullmatch(r'screen_batch_\d+', ic.stem):
        continue
    cl = DIR / 'claude' / ic.name
    if not cl.exists():
        continue
    if now - cl.stat().st_mtime < MIN_AGE * 60:
        young.append(ic.stem)
        continue
    with open(cl, encoding='utf-8') as fh:
        inv = {r['item_id'] for r in csv.DictReader(fh) if r['verdict'].strip().lower() == 'invalid'}
    have, addons = set(), sorted((DIR / 'input_codex').glob(f'{ic.stem}r*.csv'))
    for f in [ic] + addons:
        with open(f, encoding='utf-8') as fh:
            have |= {r['item_id'] for r in csv.DictReader(fh)}
    miss = inv - have
    if not miss:
        continue
    with open(ic, encoding='utf-8') as fh:
        cols = next(csv.reader(fh))
    with open(DIR / 'input' / ic.name, encoding='utf-8') as fh:
        rows = [r for r in csv.DictReader(fh) if r['item_id'] in miss]
    assert len(rows) == len(miss), f'{ic.stem}: {len(miss) - len(rows)} missing item_ids not in the input file'
    out = DIR / 'input_codex' / f'{ic.stem}r{len(addons) + 1}.csv'
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    made.append(f'{out.stem} ({len(rows)} pairs)')
print('add-on Codex inputs written:', ', '.join(made) if made else 'none',
      f'| skipped (Claude file < {MIN_AGE:g} min old): {len(young)}')
