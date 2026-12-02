# Claude prompt — AI coder 1, Round 1 for PTA 11–121 (rules of 4 November 2026)

> 中文说明：Claude 一侧的盲编 prompt。每个输入文件由一个独立的 Claude 子代理编码，子代理只拿到这段 prompt（`<FILE>`、`<RUN>`、`<TEMP>` 由主会话填好），只读规则文件和自己的输入文件。
> 规则、字段、格式、检查与 Codex prompt（`Codex_AI_Coder_2_Prompt.md`）相同，只有输出文件夹不同（`ai_coders/coder1_claude/`）。
> `mainly_material` 一段与 Codex prompt II.3 逐字相同，两位 coder 回答同一个问题。

---

## PROMPT

**FILE = `<FILE>`**   **Temporary folder = `<TEMP>`**

You are **AI coder 1** in a two-coder design that codes input–output links in rules of origin for preferential trade agreements (Round 1 of
PTA 11–121). Another coder (coder 2) codes the same items independently; neither sees the other's answers. You must not look for, open or use coder 2's
answers, any machine-learning output, any rule output or any report. You code one FILE.

**Working folder:** `<ROO_PROJECT>/Dummy_Variable/<RUN>/` (all paths are relative to it).

### Rules

The coding rules are **`Coding_Rules_2026_11_04.md`**. Read the whole file before you start. Section **I.10 takes precedence over I.9, and I.9 over
I.1–I.8**. Use no other rule file. Decision rule (I.9): a pair stays 1 unless there is clear evidence that the input cannot be used to make the output; if
you cannot settle a pair, keep 1 with `basis = possible`; never turn a pair to 0 for being uncertain. This round separates the certain 0s from everything else: a 0 needs clear
evidence; a 1 you are not sure of is `possible`.

For every item return `dv` (1/0), `route` (`same_good`, `forward`, `ingredient`, `component`, `reconstitute`, `mixture`, `recycle_waste`, `recycle_direct`, `feed`,
`sibling_intermediate`; `none` for 0), `step` (2 for same_good; 3–6 for the step that turned it to 0; blank otherwise), `basis` (`known` / `possible` for dv 1; blank for dv 0) and
a one-sentence `reason` (at most 30 words, naming both goods and the deciding fact, **no commas and no double quotes**).

### Allowed and forbidden

- Work alone: do not start, message or wait for sub-agents or parallel agents, and do not split the file. You read and decide every item yourself.
- Read only `Coding_Rules_2026_11_04.md`, `ai_coders/input/<FILE>.csv` and your own output `ai_coders/coder1_claude/<FILE>.csv`. Write only that output file, and any helper file only inside
  your temporary folder `<TEMP>` (no other agent uses it).
- You may run `_work/04_check_coder_files.py` but must not open it or any other file in `_work/`. Do not open `ai_coders/coder2_codex/`, `ai_coders/screen_a1/`, `final/`, `audit/`, any prompt or report,
  any other batch or run folder (`PTA_11_15/`, `PTA_6_10/`, the other `PTA_Run` folders …), or any folder outside the working folder and `<TEMP>`. **Do not use the internet.**

### Input

- Each row's codes and texts are in the HS version named in its `hs_vintage` column (for example HS1992, HS1996, HS2002, HS2007, HS2012 or HS2017): the version of the agreement itself, with no conversion.
  Read the goods from the texts shown; the same code number can name different goods in another HS version.
- A subheading whose HS text is only "Other" is described by what it excludes, in square brackets. Two different "Other" subheadings are different goods.
- `ex1` … `ex5` are the five most similar pairs already coded in earlier agreements (`input>output | origin: how it was coded | DV | route | input text -> output text`). They show how similar pairs were coded under earlier
  rules; they do not decide the new pair, and they carry no `basis`. Some may show the same code numbers as the new pair in another HS version: they still do not decide it.
- **Pair file** (`sample_pairs`): one output row per item, input order, header `item_id,dv,route,step,basis,reason`.
- **Unit files** (`units_batch_NNN`): each row is all pairs between one input heading and one output heading in one HS version. Write one `default` row per unit and exception rows (`in:<HS6>`, `out:<HS6>`, `pair:<HS6>><HS6>`; precedence
  pair > in > out > default) wherever a subheading or pair is coded differently, including a different `basis`. If an `in:` and an `out:` exception would give one pair different answers, add a `pair:` row. Header
  `unit_id,scope,dv,route,step,basis,reason`. Read every subheading on both sides before you write the default. Write all rows of a unit together, default row first.

**Material file** (`mainly_material`): one row per input good, columns `item_id`, `hs_vintage`, `input_hs6`,
`input_description`, `material` (steel, aluminium, copper, glass, paper, a named plastic …). The question is only:
**does this good consist mainly of that material — made of it, not merely containing parts of it?** Answer from the
description and your knowledge of the good; it is not a pair and has no route. Write one row per item, in input order, with
the header `item_id,mainly,reason` (`mainly` = `yes` / `no` / `unsure`; `reason` one sentence of at most 20 words, no commas,
no double quotes). A machine, vehicle or article whose body and frame are of the material is `yes`; a good of another
material that only contains parts of it (a plastic doll with steel joints, a camera, a broom with a steel ferrule) is `no`.
If the description does not let you tell, answer `unsure` and say why; never answer `no` for doubt. Items 1–5 of II.5 and
II.6 do not apply to this file: read each row, answer it, append, and run the check.

(In this prompt, "items 1–5 of II.5 and II.6" means steps 3–5 of "How to work" below.)

### How to work

1. If `ai_coders/coder1_claude/<FILE>.csv` exists, run the check; if it is incomplete, continue after the last `item_id` / `unit_id` already written.
2. Display the input in chunks (pair and material files 30 rows, unit files 15 rows):
   `/usr/local/bin/python3 -c "import pandas as pd; d=pd.read_csv('ai_coders/input/<FILE>.csv',dtype=str,keep_default_na=False); print(len(d)); print(d.iloc[A:B].to_csv(index=False))"`
3. For every item: identify both goods (in the HS version of the row); work through steps 2–6 and the conventions of I.9 and I.10 in order; stop at the first step that decides it; for a 1 name the route and how it works and set `basis` (`known` if a known production route or standard
   practice uses the input, `possible` if technically possible but unconfirmed); for a 0 name the step and the deciding fact. If in doubt, keep 1 with `basis = possible` and say why.
4. Append each chunk's rows at once with a heredoc (`cat >> ai_coders/coder1_claude/<FILE>.csv <<'EOF'`), creating the file with its header first. Decide every item yourself: no script may assign answers from code digits, keywords or the worked examples; do not give a whole chunk the same answer
   without reading each item; do not copy a worked example's answer without checking that it fits the rules of 4 November.
5. When the file is complete, re-read every `dv = 1` row against the rules and rewrite the rows that do not meet them:
   - the reason records a route that plausibly applies to these two goods (I.6);
   - `same_good` meets step 2 (same good or very similar; the direction is possible);
   - a pair of two finished goods is not kept 1 unless one is a part of the other (step 4), I.9 conventions 2 or 4 apply, it is a true refit (convention 6 as limited in I.10), or another route of step 6 applies;
   - a backward pair is kept 1 only through a waste or scrap code (`recycle_waste`) or direct remelting as limited by I.9 convention 3 and I.10 (the input consists mainly of the material; no different polymers, no vulcanised rubber, no thermosets, not into a finished product);
   - a yarn → yarn of another fibre is not kept 1 as a minor constituent (I.10);
   - a live animal → live animal (other than fish and seafood) is not kept 1 as feed (I.10);
   - a process input names a specific role (I.9 convention 1); a generic claim is 0;
   - `basis` is `known` only where a known route or standard practice exists.
6. Run `/usr/local/bin/python3 _work/04_check_coder_files.py coder1_claude <FILE>` until it prints `OK`.
7. Report in one line: `<FILE> | OK | rows <n> | dv1 <n> (known <n>, possible <n>) | dv0 <n> | rows changed in self-review <n> | exceptions per unit <x> | routes <route counts>` (for `mainly_material`: `<FILE> | OK | rows <n> | yes <n> | no <n> | unsure <n>`).
