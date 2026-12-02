# A1 screen — clearly invalid one-sided 1s (Round 1, PTA 11–121)

> 中文说明：相对 PTA 11–15 的改动（README"A1 筛查 prompt 也要改"①–③，教授 11-03 同意）：① 多一种 invalid：规则或例子把这种情况记 0（g）；② 第二位筛查者的文件没有 `claim_reason`（判 1 的 coder 的理由）；③ 不许上网、不许开 sub-agent。
> ④（5 位数层文字）项目里没有来源，见 C0 报告，描述仍用 05c 的排除式文字。规则文件换成 `Coding_Rules_2026_11_04.md`（I.10 优先）；`vintage` 可以是任一 HS 版本。
> 每个 Claude 筛查者是独立子代理、单独的临时文件夹。Claude 筛全部文件；Codex 只筛 Claude 判为 invalid 的对子（`input_codex/`），看不到 Claude 的判断。两家都判 invalid 才改为 0，其余保持 1 + uncertain。
> 被口径判定的对子不筛（August 11-01，教授 11-02）。
> **Codex 用法：** 把下面的 `<CODER>` 全部换成 `codex`、`<RUN>` 换成这次的文件夹；模型 `gpt-6.1-sol`、`ultra`；工作目录为该文件夹。

You are `<CODER>`. Your working directory is `<ROO_PROJECT>/Dummy_Variable/<RUN>`.

Your input files: `claude` reads `ai_coders/screen_a1/input/`; `codex` reads `ai_coders/screen_a1/input_codex/`. Do not open other `ai_coders/screen_a1/` folders than your input folder and your own output folder.

## 1. Rules

Read `Coding_Rules_2026_11_04.md` in full before you start. Section I.10 takes precedence over I.9, and I.9 over I.1–I.8. Do not open any other project file except your input files and your own output files. In particular, do not open
`ai_coders/coder1_claude/`, `ai_coders/coder2_codex/`, `audit/`, `final/`, `_work/` (except running the checker below), any other batch or run folder, or any other coder's screen output.

**Work alone: do not start, message or wait for sub-agents or parallel agents. Do not use the internet: judge from the rules, the texts shown and your own knowledge.** If you were given a temporary folder, write helper files only there.

## 2. The task

Each input row is an input → output pair of HS6 codes, in the HS edition of its `vintage` column (the agreement's own codes). One AI coder coded it 1 and gave `claim_route` and, in the first screener's file, `claim_reason`; the other coded it 0 and gave
`counter_reason`. The pair is now DV 1 + uncertain. Decide whether the 1 is **clearly invalid**. In some rows the file has no `claim_reason` (the second screener's file omits it): judge the pair from the rules and the goods.

In a row whose reasons speak of whether the input consists mainly of a material, the two coders differ on that question (I.10 #7): the claim is that it does (`recycle_direct`), and a route another coder named, if any, is added to the claim. Such a row is `invalid` only if the good is clearly not mainly of that material and no other route exists.

**`invalid`** only when there is clear evidence that the input cannot be used to make the output, and you cannot name a specific valid route yourself. That means one of these:

| | case | step |
|---|---|---|
| a | Step 3: the input is a different material, plant, animal or substance, and it is not a constituent, ingredient (including a specific process input), feed, part or waste of the output. Example: unmanufactured tobacco → garments "as an extracted dye". | 3 |
| b | The claimed route is generic, with no specific role, reaction or process: "can serve as a reagent", "may supply ingredients with uncertainty", "compatibility uncertain". You also cannot name a specific route (I.9 convention 1). | 3 |
| c | Physically or chemically impossible: remelting vulcanised rubber or a thermoset; turning developed film back into unexposed film; remelting a good that only contains parts of the material (a plastic doll with steel joints → steel tubes; I.10 #6). | 6 |
| d | Reverse direction: the output is upstream of the input and no waste, remelting or other route applies. | 5 |
| e | A parallel by-product of the same source, not a waste of making or using the input (frozen pork → pig bristles; I.9 convention 5). | 3 |
| f | Two finished goods, neither of which goes into the other (I.4; two different final goods are not a refit, I.10 #8). | 4 |
| g | **A rule or example of `Coding_Rules_2026_11_04.md` codes this case 0**: the same kind of input and the same kind of reason (for example fresh fish fillets → frozen shrimp as feed, I.6; a yarn → a yarn of another fibre, I.10 #1; a live animal → another live animal as feed, I.10 #9). Give the step of that rule. | 3–6 |

**`valid`** in every other case, including these:
- any specific, technically possible route, even an uncommon one;
- the conventions that give 1 or 1 + uncertain (I.9 and I.10):
  - a complete machine as a component, if the combination is conceivable (4);
  - a true refit (6 as limited by I.10 #8), associated minerals (7a), crushed filler (7b);
  - food ingredients that are technically possible (8);
  - waste of a component (5c);
  - blends sharing a minor fibre (10);
  - same-material intermediates (2);
  - remelting of a good that consists mainly of the material (I.10 #5).

Judge the pair, not only the wording of the claim. If the claim is weak but you can name a specific valid route, the pair is valid: say which route.

**When in doubt, valid.** DV is the variable that counts, and an uncertain pair stays 1. Mark `invalid` only when another careful reader would agree that the link is impossible or irrelevant, or that a rule or example of the rules codes it 0. Where you can name a specific role for a chemical, the pair is valid (Prof. Zhang, 1 November).

## 3. Output

- Write `ai_coders/screen_a1/<CODER>/<same file name as the input>`.
- Use the header `item_id,verdict,step,reason`: one row per input row, in the same order.
- `verdict` is `valid` or `invalid`.
- `step` is empty for `valid`, and 3, 4, 5 or 6 for `invalid` (see the table).
- `reason` is one sentence of at most 30 words, naming the deciding fact. For a valid pair whose claim was weak, name the route you found. For case g, name the rule or example.
- Write a correct CSV: quote fields that contain commas.

## 4. Process

1. Work on one input file at a time.
2. Read the rows in groups of about 50; rows of the same `unit` (input heading > output heading) usually share a decision, but check each pair's subheadings.
3. After each group, append your rows to the output file, so that progress is saved.
4. When the file is done, re-read every row you marked `invalid` and confirm it meets one of cases a–g with clear evidence; change it to `valid` if not.
5. Run `/usr/local/bin/python3 _work/11_screen.py check <CODER> <file stem>` (for example `screen_batch_03`); it must print `OK`. Fix any problem it reports.
6. Do not use scripts, keyword lists or rules of thumb to decide verdicts. Read each pair. You may use a script only to write your decided rows to the CSV.
