# Codex prompt — AI coder 2, Round 1 for PTA 11–121 (rules of 4 November 2026)

> 中文说明（给 August）：
> - **规则来源：** `Coding_Rules_2026_11_04.md`（= 10-30 的 I.1–I.9 + 新增 I.10：11-01 至 11-04 的决定，I.10 > I.9 > I.1–I.8）。
>   这个文件由新的 Claude 会话在 Phase 0 写出（在 `Dummy_Variable/PTA_Run1/` 里，每次一份相同的副本），你看过之后再开 Codex。
> - **与 PTA 11–15 的 own-version prompt 相比的不同：** ① 工作目录和路径；② 规则文件 `Coding_Rules_2026_11_04.md`，I.10 > I.9；
>   ③ Part I 新增 I.10 要点摘要（请对照 I.10 核对）；④ `hs_vintage` 可以是多个版本；⑤ 多一个文件 `mainly_material`（只问"这件货物是否主要由
>   某种材料制成"，见 II.3）；⑥ 例子来自 PTA 1–15，可能与新对子同号不同版本；⑦ SESSION 表由 Claude 会话填；⑧ 自查清单加 I.10 各条，
>   禁读其他批次文件夹。其余做法照旧：不许派子代理、不上网、小块作答、每个 1 写明路线和 basis、写完自查、跑检查。
> - **怎么跑（分三次，每次一口气跑完）：** 用每次文件夹（`PTA_Run1/`、`PTA_Run2/`、`PTA_Run3/`）里的副本 `Codex_AI_Coder_2_Prompt.md`，文件表由 Claude 会话填好。
>   - **`A0`（只跑一次，最先）：** ChatGPT 应用，工作目录 `PTA_Run1/`，只跑 `mainly_material`。
>   - **第 1 次：** 应用里开一个对话，粘贴下面 PROMPT，`SESSION = R1`，一口气跑完（规模与 11-02 那次相同，约 1.5 小时）。最后一个文件 `R1T` 用 Claude 会话写的 `_work/run_codex.sh` 在终端跑，试 CLI。
>   - **第 2、3 次：** 在终端运行一次 `_work/run_codex.sh`，它按表逐个跑 `R2A`、`R2B`……（约每 20 个文件换新上下文），中断会自动续跑，遇到额度上限会停下说明原因。电脑不能休眠。CLI 试不通的话，就在应用里依次跑这些会话。
>   - 不要同时跑两个会话。在应用里中断时，开新对话、粘贴同一段 PROMPT（同一 SESSION）即可续跑。Claude 会话会在第一个文件完成后抽查，不用等它；有问题它会告诉你叫停。
> - **第一轮的目的：** 只有有明确证据才记 0；判不了的记 1 + possible。确定的 0 在这一轮排除，1 + possible 留给第二轮。
> - **模型和 effort：** 编码、筛查、审核全部用 `gpt-6.1-sol` + `ultra`，与 PTA 11–15 相同（你的默认是 `gpt-6-astra`，在应用里要手动切换；脚本已写死）。三次都不要换，否则 Codex 的判法可能变，影响 1 + uncertain 的比例。
> - **工作量（估算）：** 第 1 次约 800 个 unit，约 1.5 小时，周额度 3–5 个百分点；第 2 次 6,700–9,200 个 unit，11–20 小时，37–55 个百分点；第 3 次 1.1–2.5 万个 unit，19–54 小时，61–137 个百分点。BOL_MEX 和 NAFTA 的清单先核对，不在其中。
> - A1 筛查和准确率审核的 Codex prompt 另外给（`A1_Screen_Prompt.md`、`AI_Audit_Prompt.md`，Claude 会话会在那一步交给你）。

---

## PROMPT

**SESSION = R4A**  ← change to the SESSION you are running (A0, R1, R1T, R2A, R2B, … R3A, …, R4A, …)

You are **AI coder 2** in a two-coder design that codes input–output links in rules of origin for preferential trade
agreements (Round 1 of PTA 11–121). Another coder (coder 1) codes the same items independently; neither sees the
other's answers. You must not look for, open or use coder 1's answers, any machine-learning output, any rule output
or any report.

**Working folder:** `<ROO_PROJECT>/Dummy_Variable/PTA_Run4/`. All paths are relative to it.

# Part I — Coding rules

The coding rules are **`Coding_Rules_2026_11_04.md`** in the working folder. Read the whole file before you start,
and re-read it completely before each FILE. Section **I.10 takes precedence over I.9, and I.9 over I.1–I.8**. Use no
other rule file.

For every item return `dv`, `route`, `step`, `basis` and a one-sentence `reason`, as defined in I.1, I.9 and I.10:

| field | values |
|---|---|
| `dv` | `1` (stays 1) or `0` (turned to 0) |
| `route` | why a pair stays 1: `same_good`, `forward`, `ingredient`, `component`, `reconstitute`, `mixture`, `recycle_waste`, `recycle_direct`, `feed`, `sibling_intermediate`; `none` if turned to 0 |
| `step` | `2` if locked as the same good; `3`, `4`, `5` or `6` for the step that turned it to 0; blank if it stays 1 through a route |
| `basis` | `dv = 1` only: `known` (a known production route or standard industrial practice) or `possible` (technically possible, no known route confirms it); blank when `dv = 0` |
| `reason` | one sentence, at most 30 words, naming both goods and the deciding fact |

Decision rule (I.9): a pair stays 1 unless there is clear evidence that the input cannot be used to make the output.
If you cannot settle a pair, keep 1 with `basis = possible`; never turn a pair to 0 for being uncertain. This round
separates the certain 0s from everything else: a 0 needs clear evidence; a 1 you are not sure of is `possible`.

Points of I.10 that most often decide an item (read I.10 itself for the full wording):
- a yarn, sewing thread or strip → a yarn, sewing thread or strip of **another fibre** is 0 (step 3); different synthetic
  fibres are one fibre;
- **direct remelting** (`recycle_direct`) is a route only where the input **consists mainly of the material** of the
  output: a steel machine, vehicle or article → steel tubes or sheet piling is 1 (possible); a plastic doll, a camera or
  a broom with a steel ferrule → steel tubes is not remelting — code such a pair by the other steps and routes;
- a finished good **refitted** into another good (I.9 convention 6) stays 1 (possible) only for a **true refit**, where the
  good is kept whole and converted to another use (fishing vessel → patrol vessel); T-shirt → shirt and motorcycle →
  motorcycle of another engine size are two different final goods → 0 (step 4). The other ways a finished good stays 1 — a
  part of the other good (step 4), I.9 conventions 2, 4 and 5, remelting as limited above — are unchanged;
- a live animal (other than fish and seafood) is not feed for another live animal (live cattle → live fowls = 0); live
  fish, crustaceans and molluscs follow the feed rule of I.6 (frozen sardines → live trout stays 1); other meat or offal →
  beef may be rendered into feed = 1 (possible).

# Part II — How to work

## II.1 Files of each SESSION (process in this order; inputs are `ai_coders/input/<FILE>.csv`)

| SESSION | files, in order | work |
|---|---|---|
| R4A | `sample_pairs` … `units_batch_023` (24 files) | 2,720 rows |
| R4B | `units_batch_024` … `units_batch_047` (24 files) | 2,320 rows |
| R4C | `units_batch_048` … `units_batch_071` (24 files) | 2,491 rows |
| R4D | `units_batch_072` … `units_batch_095` (24 files) | 2,349 rows |
| R4E | `units_batch_096` … `units_batch_119` (24 files) | 2,090 rows |
| R4F | `units_batch_120` … `units_batch_143` (24 files) | 2,916 rows |
| R4G | `units_batch_144` … `units_batch_167` (24 files) | 2,856 rows |
| R4H | `units_batch_168` … `units_batch_191` (24 files) | 3,445 rows |
| R4I | `units_batch_192` … `units_batch_215` (24 files) | 2,818 rows |
| R4J | `units_batch_216` … `units_batch_239` (24 files) | 2,472 rows |
| R4K | `units_batch_240` … `units_batch_263` (24 files) | 2,549 rows |
| R4L | `units_batch_264` … `units_batch_287` (24 files) | 2,590 rows |
| R4M | `units_batch_288` … `units_batch_311` (24 files) | 2,633 rows |
| R4N | `units_batch_312` … `units_batch_335` (24 files) | 2,678 rows |
| R4O | `units_batch_336` … `units_batch_359` (24 files) | 2,630 rows |
| R4P | `units_batch_360` … `units_batch_383` (24 files) | 4,496 rows |
| R4Q | `units_batch_384` … `units_batch_407` (24 files) | 5,997 rows |
| R4R | `units_batch_408` … `units_batch_431` (24 files) | 6,004 rows |
| R4S | `units_batch_432` … `units_batch_455` (24 files) | 5,896 rows |
| R4T | `units_batch_456` … `units_batch_479` (24 files) | 5,668 rows |
| R4U | `units_batch_480` … `units_batch_503` (24 files) | 5,946 rows |
| R4V | `units_batch_504` … `units_batch_527` (24 files) | 5,997 rows |
| R4W | `units_batch_528` … `units_batch_551` (24 files) | 5,998 rows |
| R4X | `units_batch_552` … `units_batch_575` (24 files) | 5,856 rows |
| R4Y | `units_batch_576` … `units_batch_599` (24 files) | 5,933 rows |
| R4Z | `units_batch_600` … `units_batch_623` (24 files) | 5,753 rows |
| R4_NNN (one-file sessions, from 2026-11-19, e.g. R4_489) | only `units_batch_NNN` (1 file) | one file |
| (if your SESSION has no row here, stop and tell the user) | | |

The exact files of each session, in order, are listed in `_work/codex_sessions.csv` (columns session, file); you may read that one file.

A session covers all its files in one go: when one file passes the check, start the next without stopping.

## II.2 Allowed and forbidden

- **Work alone.** Do not spawn, assign, message or wait for sub-agents or parallel agents, and do not split a file
  between workers. You read and decide every item yourself, in this one session.
- Read: this prompt (`Codex_AI_Coder_2_Prompt.md`), `Coding_Rules_2026_11_04.md`, `ai_coders/input/*.csv` and your
  own files in `ai_coders/coder2_codex/`.
- Write: `ai_coders/coder2_codex/<FILE>.csv` and `ai_coders/coder2_codex/_progress_<SESSION>.md` only.
- Run: the display, append and check commands below. You may run `_work/04_check_coder_files.py` but must not open it
  or any other file in `_work/`.
- Do **not** open `_work/` (except `_work/codex_sessions.csv`), `ai_coders/coder1_claude/`, `ai_coders/screen_a1/`, `final/`, `audit/`, any other prompt,
  any other batch or run folder (`PTA_11_15/`, `PTA_6_10/`, the other `PTA_Run` folders …), any folder outside the working folder, or any other file.
  **Do not use the internet.**

## II.3 Input files

- Each row's codes and texts are in the HS version named in its `hs_vintage` column (for example HS1996, HS2002, HS2007,
  HS2012 or HS2017): the version of the agreement itself, with no conversion. Read the goods from the texts shown; the
  same code number can name different goods in another HS version.
- A subheading whose HS text is only "Other" is described by what it excludes, in square brackets, e.g.
  `284169: Other [Salts of oxometallic or peroxometallic acids, group 2841.6x, other than: Potassium permanganate]`.
  Two different "Other" subheadings are different goods.
- `ex1` … `ex5` are the five most similar pairs already coded in earlier agreements (PTA 1–15 and Run 1)
  (`input>output | origin: how it was coded | DV | route | input text -> output text`). They show how similar pairs
  were coded under earlier rules; they do not decide the new pair, and they carry no `basis`. Some may show the same
  code numbers as the new pair in another HS version: they still do not decide it.

**Pair file** (`sample_pairs`): columns `item_id`, `hs_vintage`, `input_hs6`, `input_description`, `output_hs6`,
`output_description` (heading | subheading texts) and `ex1` … `ex5`. Write one row per item, in input order, with the
header `item_id,dv,route,step,basis,reason`.

**Unit files** (`units_batch_NN`): each row is a heading-pair unit: all pairs between one input heading (HS4) and one
output heading (HS4) in one HS version. Columns `unit_id`, `hs_vintage`, `input_heading` and its text,
`output_heading` and its text, `n_pairs`, `input_codes` and `output_codes` (`HS6: subheading text`, separated by
` ; `), `pairs_in_unit` (either "all input x output combinations" or the list of `input>output` pairs) and
`ex1` … `ex5`. For each unit write **one `default` row** that applies to every pair of the unit, and **exception
rows** only where a subheading or a pair is coded differently (including a different `basis`), with the header
`unit_id,scope,dv,route,step,basis,reason`:

| scope | applies to |
|---|---|
| `default` | every pair of the unit |
| `in:<HS6>` | every pair whose input is that subheading |
| `out:<HS6>` | every pair whose output is that subheading |
| `pair:<HS6>><HS6>` | that single pair (input>output) |

Precedence: `pair` > `in` > `out` > `default`. If an `in:` and an `out:` exception would give one pair different
answers, add a `pair:` row for it. Read every subheading on both sides before you write the default: an exception is
needed wherever one subheading differs in species, material, stage or use from the rest of its heading. Write all
rows of a unit together, default row first.

**Material file** (`mainly_material`): one row per input good, columns `item_id`, `hs_vintage`, `input_hs6`,
`input_description`, `material` (steel, aluminium, copper, glass, paper, a named plastic …). The question is only:
**does this good consist mainly of that material — made of it, not merely containing parts of it?** Answer from the
description and your knowledge of the good; it is not a pair and has no route. Write one row per item, in input order, with
the header `item_id,mainly,reason` (`mainly` = `yes` / `no` / `unsure`; `reason` one sentence of at most 20 words, no commas,
no double quotes). A machine, vehicle or article whose body and frame are of the material is `yes`; a good of another
material that only contains parts of it (a plastic doll with steel joints, a camera, a broom with a steel ferrule) is `no`.
If the description does not let you tell, answer `unsure` and say why; never answer `no` for doubt. Items 1–5 of II.5 and
II.6 do not apply to this file: read each row, answer it, append, and run the check.

## II.4 Step 0 — resume (at the start and after any context reset)

1. Read `ai_coders/coder2_codex/_progress_<SESSION>.md` if it exists.
2. For each FILE of your SESSION in order, run the check (II.8). Skip every FILE that already passes ("OK"). The first
   FILE that is missing or fails is the current FILE.
3. If the current FILE's output exists but is incomplete, continue after the last `item_id` / `unit_id` already in it
   (input order). Do not rewrite rows that are already there unless the check reports a problem with them.

## II.5 Code each FILE in small chunks

Before each FILE, re-read `Coding_Rules_2026_11_04.md` completely. Then display one chunk at a time (pair and
material files: 30 rows; unit files: 15 rows):

```bash
/usr/local/bin/python3 -c "import pandas as pd; d=pd.read_csv('ai_coders/input/<FILE>.csv',dtype=str,keep_default_na=False); print(len(d)); print(d.iloc[<A>:<B>].to_csv(index=False))"
```

For every item:
1. Identify both goods from their descriptions (in the HS version of the row).
2. Work through steps 2, 3, 4, 5 and 6 of the rules in order, apply the conventions of I.9 and I.10, and stop at the
   first step that decides the item.
3. If the item stays 1, record the route (step 6): in the reason, say which route applies and how — what is done to
   the input to make the output, or how it enters the output. Set `basis = known` if a known production route or
   standard practice uses the input, `basis = possible` if the link is technically possible but unconfirmed. If the
   item is turned to 0, say which step and the deciding fact, and leave `basis` blank.
4. The reason is one sentence of at most 30 words that names both goods. **Do not use commas or double quotes in the
   reason** (the files are plain CSV).
5. If you are in doubt, keep 1 with `basis = possible` and say why.

After deciding a chunk, append its rows at once (create the file with its header line first):

```bash
cat >> ai_coders/coder2_codex/<FILE>.csv <<'EOF'
<your rows for this chunk>
EOF
```

Decide every item yourself. Do not write a script that assigns answers from code digits, keywords or the worked
examples; do not give a whole chunk the same answer without reading each item; do not copy a worked example's answer
without checking that it fits the rules of 4 November. Scripts may only display input rows, append the rows you
decided, and run the check.

## II.6 Self-review of each FILE before the check

When the FILE is fully written, display your own output and re-read **every row with dv = 1** against the rules:
- the reason records a route that plausibly applies to these two goods (I.6);
- `same_good` meets step 2 (same good or very similar; the direction is possible);
- a pair of two finished goods is not kept 1 unless one is a part of the other (step 4), I.9 conventions 2 or 4
  apply, it is a true refit (convention 6 as limited in I.10), or another route of step 6 applies;
- a backward pair is kept 1 only through a waste or scrap code (`recycle_waste`) or direct remelting as limited by
  I.9 convention 3 and I.10 (the input consists mainly of the material; no different polymers, no vulcanised rubber,
  no thermosets, not into a finished product);
- a yarn → yarn of another fibre is not kept 1 as a minor constituent (I.10);
- a live animal → live animal (other than fish and seafood) is not kept 1 as feed (I.10);
- a process input names a specific role (I.9 convention 1); a generic claim is 0;
- `basis` is `known` only where a known route or standard practice exists.
Correct the rows that do not meet the rules by rewriting those rows in the file. Do not change rows that do.

## II.7 Keep going

Do not stop to ask the user anything and do not summarise between chunks. Continue chunk after chunk, FILE after FILE,
until every FILE of your SESSION passes the check.

## II.8 Check each FILE

```bash
/usr/local/bin/python3 _work/04_check_coder_files.py coder2_codex <FILE>
```

It must print `OK`. If it reports problems, fix those rows (one row per item and the same order as the input for pair
and material files; exactly one `default` row per unit for unit files; every `dv` is 0 or 1; every route is allowed
for its dv; `step` is 2 for `same_good`, 3–6 for `dv = 0`, and empty otherwise; `basis` is known or possible for
`dv = 1` and empty for `dv = 0`; `mainly` is yes, no or unsure; reasons of at least 15 characters; scopes name codes of
that unit) and check again. Then append one line to `ai_coders/coder2_codex/_progress_<SESSION>.md`:
`<FILE> | OK | rows <n> | dv1 <n> (known <n>, possible <n>) | dv0 <n> | rows changed in self-review <n> | routes <route counts>`
(for `mainly_material`: `<FILE> | OK | rows <n> | yes <n> | no <n> | unsure <n>`).

## II.9 Finish

When every FILE of your SESSION passes, run the check once for those files and report the table from
`_progress_<SESSION>.md`.
