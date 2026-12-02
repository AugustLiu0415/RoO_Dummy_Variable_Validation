"""Run 4 (NAFTA, BOL_MEX): _work/codex_sessions.csv (session,file; '\n' line ends) and the session table and run name in
Codex_AI_Coder_2_Prompt.md (copied from PTA_Run3). Sessions R4A, R4B, ... of `per` files each, sample_pairs first.
Run: /usr/local/bin/python3 -I _work/make_codex_sessions.py [files per session, default 24]
"""
import re, string, sys
from pathlib import Path
RUN = Path(__file__).resolve().parents[1]
per = int(sys.argv[1]) if len(sys.argv) > 1 else 24
inp = RUN / 'ai_coders/input'
files = ['sample_pairs'] + sorted(p.stem for p in inp.glob('units_batch_*.csv'))
groups = [files[i:i + per] for i in range(0, len(files), per)]
assert len(groups) <= 26, 'more than 26 sessions: raise per'
names = [f'R4{string.ascii_uppercase[i]}' for i in range(len(groups))]
rows = {f: sum(1 for _ in open(inp / f'{f}.csv', encoding='utf-8')) - 1 for f in files}
with open(RUN / '_work/codex_sessions.csv', 'w', newline='\n') as fh:
    fh.write('session,file\n')
    for n, g in zip(names, groups):
        for f in g: fh.write(f'{n},{f}\n')
table = '\n'.join(f'| {n} | `{g[0]}` … `{g[-1]}` ({len(g)} files) | {sum(rows[f] for f in g):,} rows |' for n, g in zip(names, groups))
P = RUN / 'Codex_AI_Coder_2_Prompt.md'
s = P.read_text(encoding='utf-8')
s, k = re.subn(r'(\| R3A \|.*?\n)(?:\| R3[A-Z] \|.*?\n)+', table + '\n', s, count=1, flags=re.S)
assert k == 1, 'session table not found'
s = s.replace('**SESSION = R3A**', f'**SESSION = {names[0]}**').replace('… R3A, …)', '… R3A, …, R4A, …)')
s = s.replace('Dummy_Variable/PTA_Run3/', 'Dummy_Variable/PTA_Run4/')
assert 'PTA_Run3/`. All paths' not in s and '| R3' not in s
P.write_text(s, encoding='utf-8')
print(len(files), 'files in', len(names), 'sessions', names[0], '…', names[-1], '; rows', sum(rows.values()))
