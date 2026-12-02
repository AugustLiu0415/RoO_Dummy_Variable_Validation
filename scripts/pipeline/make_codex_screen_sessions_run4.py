"""Run 4: after `11_screen.py codex`, write _work/codex_screen_sessions.csv (session,mode,file; '\n' line ends) and
A1_Screen_Prompt_codex_run4.md (normal order: Codex screens the pairs Claude found invalid, input_codex/ -> codex/, no claim_reason).
Same prompt text as Run 3 (Run 2 rules body, the template sentence included); only folder, run and session names differ.
Sessions are fixed batch-number ranges (S4_01 = screen_batch_01-16, S4_02 = 17-32, ...), so a session keeps its name when
`11_screen.py codex` adds files later (Claude finishes batches out of order); a session whose range grows is simply run again
(the runner skips files that already pass the check). Rerun this script after every `11_screen.py codex`.
Run: /usr/local/bin/python3 -I _work/make_codex_screen_sessions_run4.py [batches per session, default 16]
"""
import sys
from pathlib import Path
RUN = Path(__file__).resolve().parents[1]
per = int(sys.argv[1]) if len(sys.argv) > 1 else 16
import re
def num(s):  # screen_batch_244 -> 244; add-on file screen_batch_244r1 (codex_screen_fixup_run4.py) -> 244, same session
    return int(re.match(r'\d+', s.rsplit('_', 1)[1]).group())
files = sorted((p.stem for p in (RUN / 'ai_coders/screen_a1/input_codex').glob('screen_batch_*.csv')), key=lambda s: (num(s), s))
assert files, 'no input_codex files: run 11_screen.py codex first'
sess = {f: f'S4_{(num(f) - 1) // per + 1:03d}' for f in files}
names = sorted(set(sess.values()))
groups = {n: [f for f in files if sess[f] == n] for n in names}
with open(RUN / '_work/codex_screen_sessions.csv', 'w', newline='\n') as fh:
    fh.write('session,mode,file\n')
    for n in names:
        for f in groups[n]:
            fh.write(f'{n},second,{f}\n')
def lo_hi(n):
    k = int(n[3:]); return (k - 1) * per + 1, k * per
table = '\n'.join(f'| {n} | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches {lo_hi(n)[0]}–{lo_hi(n)[1]}: '
                  f'{len(groups[n])} files ({", ".join(x.rsplit("_", 1)[1] for x in groups[n])}) |' for n in names)
src = (RUN.parent / 'PTA_Run2/A1_Screen_Prompt_codex_run2.md').read_text(encoding='utf-8')
body = src.split('## 1. Rules', 1)[1]
head = f'''# Codex：第 4 次（NAFTA、BOL_MEX）的 A1 筛查（正常顺序，Codex 第二家）

> 中文说明（给 August）：
> - Claude 先筛筛查文件；Codex 只筛 Claude 判 invalid 的对子（`input_codex/`，没有 `claim_reason`），看不到 Claude 的判断。两家都判 invalid 才改为 0。
> - 会话按批次号分段（每段 {per} 批），{len(names)} 个 SESSION，共 {len(files)} 个文件（`_work/codex_screen_sessions.csv`）。Claude 每完成一批新文件，重跑 `11_screen.py codex` 和本脚本，表格会补上新文件。
> - 终端：`cd` 到 `PTA_Run4`，运行 `_work/run_codex_screen.sh S4_001`。Claude 会话可以启动这个脚本（August 2026-11-11 授权，2026-11-26 "请在后台继续这两个AI的审查工作"）；Claude 不写、不改 Codex 的输出。

## PROMPT

You are `codex`. Your working directory is `<ROO_PROJECT>/Dummy_Variable/PTA_Run4`.

**SESSION = {names[0]}**  ← the session you are running ({names[0]} … {names[-1]})

## 0. Your files

| SESSION | mode | input folder | your output folder | files |
|---|---|---|---|---|
{table}

Screen only the files of your SESSION, in the order shown. The exact files of each session are listed in `_work/codex_screen_sessions.csv` (columns session, mode, file); you may read that one file. Work through all of them in one go; when one passes the check, start the next without stopping. If an output file already exists, run the check on it and continue after its last row. When every file of your SESSION passes the check, stop.

In the input folder open only the files of your SESSION (the folder holds other batches too). Do not open any other folder under `ai_coders/screen_a1/` except your input folder and your output folder. In particular, never open `ai_coders/screen_a1/claude/` or `ai_coders/screen_a1/input/`: they hold the other screener's work and the reasons you must judge without, and the screen depends on your judging blind.

## 1. Rules'''
body = body.replace('mode `first`, `claim_reason`', 'the first screener\'s file, `claim_reason`')
body = body.replace('   - mode `second` (S2A): `/usr/local/bin/python3 _work/11_screen.py check codex <file stem>`\n   - mode `first` (S2B–S2G): `/usr/local/bin/python3 _work/11_screen.py check codex_full <file stem>`',
                    '   `/usr/local/bin/python3 _work/11_screen.py check codex <file stem>`')
assert 'check codex_full' not in body, 'run 2 checker lines still in the prompt'
(RUN / 'A1_Screen_Prompt_codex_run4.md').write_text(head + body, encoding='utf-8')
print(len(files), 'files in', len(names), 'sessions:', ', '.join(f'{n}={len(groups[n])}' for n in names))
