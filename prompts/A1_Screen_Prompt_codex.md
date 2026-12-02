# Codex：第 4 次（NAFTA、BOL_MEX）的 A1 筛查（正常顺序，Codex 第二家）

> 中文说明（给 August）：
> - Claude 先筛筛查文件；Codex 只筛 Claude 判 invalid 的对子（`input_codex/`，没有 `claim_reason`），看不到 Claude 的判断。两家都判 invalid 才改为 0。
> - 会话按批次号分段（每段 16 批），31 个 SESSION，共 470 个文件（`_work/codex_screen_sessions.csv`）。Claude 每完成一批新文件，重跑 `11_screen.py codex` 和本脚本，表格会补上新文件。
> - 终端：`cd` 到 `PTA_Run4`，运行 `_work/run_codex_screen.sh S4_001`。Claude 会话可以启动这个脚本（August 2026-11-11 授权，2026-11-26 "请在后台继续这两个AI的审查工作"）；Claude 不写、不改 Codex 的输出。

## PROMPT

You are `codex`. Your working directory is `<ROO_PROJECT>/Dummy_Variable/PTA_Run4`.

**SESSION = S4_001**  ← the session you are running (S4_001 … S4_031)

## 0. Your files

| SESSION | mode | input folder | your output folder | files |
|---|---|---|---|---|
| S4_001 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 1–16: 16 files (01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16) |
| S4_002 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 17–32: 16 files (17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32) |
| S4_003 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 33–48: 16 files (33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48) |
| S4_004 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 49–64: 16 files (49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64) |
| S4_005 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 65–80: 15 files (65, 66, 67, 68, 69, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80) |
| S4_006 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 81–96: 15 files (81, 82, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96) |
| S4_007 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 97–112: 14 files (97, 98, 99, 100, 101, 103, 104, 105, 106, 107, 108, 110, 111, 112) |
| S4_008 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 113–128: 16 files (113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128) |
| S4_009 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 129–144: 16 files (129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144) |
| S4_010 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 145–160: 16 files (145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160) |
| S4_011 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 161–176: 15 files (161, 162, 163, 164, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176) |
| S4_012 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 177–192: 15 files (177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 190, 191, 192) |
| S4_013 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 193–208: 16 files (193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208) |
| S4_014 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 209–224: 16 files (209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224) |
| S4_015 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 225–240: 15 files (225, 226, 227, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240) |
| S4_016 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 241–256: 18 files (241, 242, 243, 244, 244r1, 245, 246, 247, 248, 249, 250, 251, 252, 253, 253r1, 254, 255, 256) |
| S4_017 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 257–272: 16 files (257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272) |
| S4_018 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 273–288: 16 files (273, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288) |
| S4_019 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 289–304: 16 files (289, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304) |
| S4_020 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 305–320: 16 files (305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320) |
| S4_021 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 321–336: 14 files (321, 322, 323, 324, 325, 326, 327, 328, 329, 330, 331, 332, 333, 335) |
| S4_022 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 337–352: 15 files (337, 338, 339, 339r1, 340, 341, 342, 343, 344, 345, 346, 349, 350, 351, 352) |
| S4_023 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 353–368: 14 files (353, 354, 355, 356, 357, 358, 359, 360, 361, 362, 363, 364, 365, 367) |
| S4_024 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 369–384: 16 files (369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 383, 384) |
| S4_025 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 385–400: 12 files (386, 387, 389, 390, 393, 394, 395, 396, 397, 398, 399, 400) |
| S4_026 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 401–416: 12 files (402, 403, 404, 405, 406, 407, 410, 411, 412, 414, 415, 416) |
| S4_027 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 417–432: 12 files (417, 419, 420, 424, 425, 426, 427, 428, 429, 430, 431, 432) |
| S4_028 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 433–448: 16 files (433, 434, 435, 436, 437, 438, 439, 440, 441, 442, 443, 444, 445, 446, 447, 448) |
| S4_029 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 449–464: 14 files (449, 450, 451, 452, 453, 455, 456, 457, 458, 459, 461, 462, 463, 464) |
| S4_030 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 465–480: 16 files (465, 466, 467, 468, 469, 470, 471, 472, 473, 474, 475, 476, 477, 478, 479, 480) |
| S4_031 | second | `ai_coders/screen_a1/input_codex/` | `ai_coders/screen_a1/codex/` | batches 481–496: 14 files (481, 482, 483, 484, 485, 486, 487, 488, 489, 490, 491, 492, 493, 494) |

Screen only the files of your SESSION, in the order shown. The exact files of each session are listed in `_work/codex_screen_sessions.csv` (columns session, mode, file); you may read that one file. Work through all of them in one go; when one passes the check, start the next without stopping. If an output file already exists, run the check on it and continue after its last row. When every file of your SESSION passes the check, stop.

In the input folder open only the files of your SESSION (the folder holds other batches too). Do not open any other folder under `ai_coders/screen_a1/` except your input folder and your output folder. In particular, never open `ai_coders/screen_a1/claude/` or `ai_coders/screen_a1/input/`: they hold the other screener's work and the reasons you must judge without, and the screen depends on your judging blind.

## 1. Rules

Read `Coding_Rules_2026_11_04.md` in full before you start. Section I.10 takes precedence over I.9, and I.9 over I.1–I.8. Do not open any other project file except your input files and your own output files. In particular, do not open
`ai_coders/coder1_claude/`, `ai_coders/coder2_codex/`, `audit/`, `final/`, `_work/` (except running the checker below), any other batch or run folder, or any other screener's output.

**Work alone: do not start, message or wait for sub-agents or parallel agents. Do not use the internet: judge from the rules, the texts shown and your own knowledge.** If you were given a temporary folder, write helper files only there; never write into any project folder other than your output folder.

## 2. The task

Each input row is an input → output pair of HS6 codes, in the HS edition of its `vintage` column (the agreement's own codes). One AI coder coded it 1 and gave `claim_route` and, in the first screener's file, `claim_reason`; the other coded it 0 and gave
`counter_reason`. The pair is now DV 1 + uncertain. Decide whether the 1 is **clearly invalid**. In mode `second` the file has no `claim_reason`: judge the pair from the rules and the goods.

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

Judge the pair, not only the wording of the claim. If the claim is weak but you can name a specific valid route, the pair is valid: say which route. A claim that only repeats a template ("X could supply precursors / dopants / carriers / reaction media …") without a specific role is case b unless you can name a specific route yourself.

**When in doubt, valid.** DV is the variable that counts, and an uncertain pair stays 1. Mark `invalid` only when another careful reader would agree that the link is impossible or irrelevant, or that a rule or example of the rules codes it 0. Where you can name a specific role for a chemical, the pair is valid (Prof. Zhang, 1 November).

## 3. Output

- Write `<your output folder>/<same file name as the input>`.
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
5. Run the checker; it must print `OK`. Fix any problem it reports.
   `/usr/local/bin/python3 _work/11_screen.py check codex <file stem>`
6. Do not use scripts, keyword lists or rules of thumb to decide verdicts. Read each pair. You may use a script only to write your decided rows to the CSV.
7. After each file passes, print one line: `<file stem> | OK | rows N | valid N | invalid N`.
