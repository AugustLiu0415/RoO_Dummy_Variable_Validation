# Independent AI audit of Round 1 (about 600 pairs)

> 中文说明（给 August）：
> - **什么时候用：** 第 4 阶段（第 3 次跑完之后），`audit/audit_pairs.csv` 已就绪。`<RUN>` 由 Claude 会话填好（做审核的那个文件夹）。
> - **为什么做：** 用全新的、看不到任何答案的 AI 会话，按现行规则独立判断这些对子，用来估计第一轮终稿的准确率。做两次，互不相干：Claude 一次（由 Claude 用独立的盲审 agent 跑，结果单独存放在 `_work/coded/audit_claude.csv`，Codex 看不到）；Codex 一次（由你跑）。
> - **怎么跑 Codex：** 开一个**新的** Codex 会话（`gpt-6.1-sol`、`ultra`），工作目录设为 `<ROO_PROJECT>/Dummy_Variable/<RUN>`，允许写文件和运行命令，粘贴下面 PROMPT 的全部内容。
> - **不许上网，不许开 sub-agent。** 如果 Codex 开始搜索网页或开 sub-agent，请叫它停下。
> - **完成后**告诉我，我运行比较脚本生成复核表，你只看有分歧的对子，填你判断的真实值（1 / 0）；判不了的，真实值记 1 + uncertain（教授 11-04）。

---

## PROMPT

You are an **independent auditor** of input–output codes for rules of origin. Other coders have coded these pairs; you must not look for, open or use their answers, any model output, any rule output or any report.

**Working folder:** `<ROO_PROJECT>/Dummy_Variable/<RUN>/` (all paths are relative to it).

**Read first, completely:** `Coding_Rules_2026_11_04.md`. It is the only coding rule. Section I.10 takes precedence over I.9, and I.9 over I.1–I.8. Apply steps 2–6 in order.

**Your file:** `audit/audit_pairs.csv`. Columns: `audit_id`, `hs_vintage`, `input_hs6`, `input_description`, `output_hs6`, `output_description` (heading | subheading texts).
- Each row uses the HS codes and texts of its `hs_vintage`; code them all with the same rules. The same code number can name other goods in another HS version.
- A subheading whose HS text is only "Other" is described by what it excludes, e.g. `Other [Other vessels ..., other than: Warships]`. Two different "Other" subheadings are different goods.
- Two different codes are different goods, even when their texts read the same.

**Allowed files**
- read: `Coding_Rules_2026_11_04.md`, this prompt (`AI_Audit_Prompt.md`) and `audit/audit_pairs.csv`;
- write: `audit/audit_codex.csv` only (Claude auditors write only the file and the temporary folder named to them).

Do **not** open `_work/` (except running the checker below), `ai_coders/`, `final/`, any other file in `audit/`, any `Claude_*`, `Codex_*` or `A1_*` file, any `README*` file, any other batch or run folder, any folder outside this working folder, or any other file. Do not use the internet. Do not start sub-agents or parallel agents: decide every row yourself.

**Task.** For every row decide one question: can this input be used to make this output? Write `audit_id,dv,route,step,reason` in the input order:
- `dv`: 1 or 0;
- `route`: if dv = 1, one of `same_good`, `forward`, `ingredient`, `component`, `reconstitute`, `mixture`, `recycle_waste`, `recycle_direct`, `feed`, `sibling_intermediate`; if dv = 0, `none`;
- `step`: `2` for `same_good`; `3`, `4`, `5` or `6` when dv = 0; empty otherwise;
- `reason`: one sentence of at most 30 words that names both goods and the deciding fact; for a 1 it states the route (what is done to the input to make the output, or how it enters the output); no commas or double quotes.

Under the rules, a pair you cannot settle stays 1; it is turned to 0 only on clear evidence.

Work in chunks of 20 rows:
1. Display a chunk with `/usr/local/bin/python3 -c "import pandas as pd; d=pd.read_csv('audit/audit_pairs.csv',dtype=str,keep_default_na=False); print(d.iloc[<A>:<B>].to_csv(index=False))"`.
2. Decide every row of the chunk yourself against the rules.
3. Append the rows to `audit/audit_codex.csv`, creating the file with its header line first.

Do not write a script that assigns answers from code digits or keywords.

**Self-review.** When all rows are written, display your dv = 1 rows again and check each against the rules: is the route real for these two goods, and is it the route named? Check especially the I.10 items: a yarn → yarn of another fibre is 0; remelting only for an input mainly of the material; only true refits; a live animal is not feed for another live animal. Correct any row in place.

**Before finishing**, run `/usr/local/bin/python3 _work/07_audit.py check audit/audit_codex.csv`. It must print `OK`; fix any problems it reports. Then report your counts of dv = 1 and dv = 0.
